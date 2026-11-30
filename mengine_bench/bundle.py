"""Result bundles: one directory per run, written by `mengine-bench run`.

Layout:
    results/<date>_<agent>_<model>_<effort>_<run id>/
        result.json                  scores, per-task data, environment
        summary.md                   human summary
        transcripts/<task>.jsonl.gz  raw agent output per step
        judge/<task>.json            judge evidence for `mengine-bench judge`
        judge/<task>/<file>          each declared deliverable, verbatim after redaction
        evidence/<task>/<file>       human-only media, verbatim bytes, privacy scanned

Everything in a bundle is public once merged. Text passes secret and local-path
redaction; opaque media stays verbatim and still passes the privacy scan (#165).
"""

from __future__ import annotations

import gzip
import io
import json
import os
import posixpath
import re
import shutil
import stat
import subprocess
import tarfile
import tempfile
from collections.abc import Mapping, MutableMapping
from itertools import groupby
from pathlib import Path

from mengine_bench.redact import (
    LocalNames, PathScope, find_leaks, find_leak_strings, leak_matches, local_names, redact_paths, redact_text, redact_value,
)
from mengine_bench.report import render_summary
from mengine_bench.runner.agents import split_jsonl
from mengine_bench.runner.task_run import BROWSER_PROFILE_DIRS

RESULT_NAME = "result.json"
SUMMARY_NAME = "summary.md"
JUDGE_DIR = "judge"
EVIDENCE_FILE_BYTES = 5 * 1024 * 1024
WORKSPACE_BYTES = 20 * 1024 * 1024
WORKSPACE_EXPANDED_BYTES = 200 * 1024 * 1024
WORKSPACE_MEMBERS = 20_000
WORKSPACE_EXCLUDED = frozenset({"target", "node_modules", ".venv", "__pycache__"})
# #205: every Chromium user-data dir has this file at its root, whatever the agent named the dir.
BROWSER_PROFILE_MARKER = "Local State"
_STEP_FILE = re.compile(r"^step-(?P<label>.+)\.(?P<stream>stdout|stderr|session)\.txt$")
REPO_ROOT = Path(__file__).resolve().parents[1]


def _slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9.]+", "-", text).strip("-") or "unknown"


def bundle_dir_name(date: str, agent: str, model: str, effort: str | None, run_id: str) -> str:
    return "_".join([date, _slug(agent), _slug(model), _slug(effort or "none"), _slug(run_id)])


def bench_commit(root: Path = REPO_ROOT) -> dict[str, object]:
    """HEAD of the bench checkout and whether its tree was dirty (None outside git)."""
    git = shutil.which("git")
    unknown: dict[str, object] = {"sha": None, "dirty": None}
    if git is None or not (root / ".git").exists():
        return unknown
    try:
        head = subprocess.run([git, "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, timeout=30,
                              check=False)
        # results/ holds this clone's own bundles (left untracked by `submit`); they change no bench code.
        status = subprocess.run([git, "status", "--porcelain", "--", ".", ":(exclude)results"], cwd=root,
                                capture_output=True, text=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return unknown
    if head.returncode or status.returncode:
        return unknown
    return {"sha": head.stdout.strip(), "dirty": bool(status.stdout.strip())}


def run_scope(work: Path, names: LocalNames | None = None) -> PathScope:
    """Everything local a run under `work` must scrub: its step workspaces, the run dir, this machine's names."""
    workspaces = tuple(sorted(path for path in work.glob("*/step-*") if path.is_dir()))
    return PathScope(workspaces=workspaces, workdirs=(work,), names=local_names() if names is None else names)


def public_text(text: str, scope: PathScope, allowed: frozenset[str] = frozenset()) -> str:
    if allowed:
        matches = sorted((match for _, match in leak_matches(text, scope.names)
                          if match.group() in allowed), key=lambda match: (match.start(), -match.end()))
        parts: list[str] = []
        offset = 0
        for match in matches:
            if match.start() < offset:
                continue
            parts.extend((public_text(text[offset:match.start()], scope), match.group()))
            offset = match.end()
        return "".join(parts) + public_text(text[offset:], scope)
    return redact_text(redact_paths(text, scope))


def _gzip(raw: bytes) -> bytes:
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", mtime=0) as stream:
        stream.write(raw)
    return buffer.getvalue()


def _agy_delta_event(line: str) -> tuple[tuple[object, int] | None, dict[str, object], dict[str, object]]:
    events = split_jsonl(line) if '"text_delta"' in line else []
    if events and (event := events[0]).get("event") == "step_update":
        step = event.get("step_update")
        if (isinstance(step, dict) and step.get("step_type") == "agent_response"
                and isinstance(index := step.get("step_index"), int) and isinstance(step.get("text_delta"), str)):
            return (step.get("conversation_id", event.get("conversation_id")), index), event, step
    return None, {}, {}


def _join_agy_text_deltas(text: str) -> str:
    """#255: restore word and path boundaries before applying the normal redaction rules."""
    if '"text_delta"' not in text:
        return text
    lines = text.split("\n")
    events = ((index, *_agy_delta_event(line)) for index, line in enumerate(lines))
    for key, updates in groupby(events, key=lambda update: update[1]):
        if key is None:
            continue
        group = list(updates)
        if len(group) < 2:
            continue
        joined = "".join(step["text_delta"] for _, _, _, step in group)
        # Keep all the update records and their metadata, including usage and state.
        for offset, (index, _, event, step) in enumerate(group):
            step["text_delta"] = joined if offset == 0 else ""
            # JSON can encode lone surrogates; keep those escaped when rewriting a UTF-8 transcript.
            lines[index] = json.dumps(event, ensure_ascii=False).encode("utf-8", "backslashreplace").decode("utf-8")
    return "\n".join(lines)


def _join_agy_field(record: Mapping[str, object], field: str) -> Mapping[str, object]:
    text = record.get(field)
    if isinstance(text, str) and (joined := _join_agy_text_deltas(text)) != text:
        return {**record, field: joined}
    return record


def _join_agy_json_field(text: str, field: str) -> str:
    if '"text_delta' not in text:
        return text
    try:
        record = json.loads(text)
    except json.JSONDecodeError:
        return text
    if not isinstance(record, dict):
        return text
    joined = _join_agy_field(record, field)
    return json.dumps(joined, ensure_ascii=False) if joined is not record else text


def transcript_jsonl(transcripts: Path, scope: PathScope) -> bytes:
    """One JSON line per step and stream; raw output stays inside `text`."""
    lines: list[str] = []
    files = sorted(transcripts.glob("step-*.txt")) if transcripts.is_dir() else []
    for path in files:
        match = _STEP_FILE.match(path.name)
        if match is None:
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        text = public_text(_join_agy_text_deltas(raw), scope)
        lines.append(json.dumps({"step": match["label"], "stream": match["stream"], "text": text},
                                ensure_ascii=False))
    return ("\n".join(lines) + "\n" if lines else "").encode("utf-8")


def public_json(value: object, scope: PathScope) -> object:
    return redact_value(json.loads(redact_paths(json.dumps(value), scope)))


def write_bundle(results: MutableMapping[str, object], out_root: Path, transcripts: Mapping[str, Path],
                 scope: PathScope, packets: Mapping[str, Mapping[str, object]] | None = None,
                 deliverables: Mapping[str, Mapping[str, Path]] | None = None,
                 evidence: Mapping[str, Mapping[str, Path]] | None = None,
                 workspaces: Mapping[str, Path] | None = None) -> Path:
    """Write the bundle for `results`; `transcripts` maps a task id to its raw transcript dir,
    `packets` holds the judge evidence; `deliverables` and human-only `evidence` map task ids to {relative path: file}."""
    target = out_root / _bundle_name(results)
    return _write_bundle(results, target, transcripts, scope, packets, deliverables, evidence, workspaces)


def _bundle_name(results: Mapping[str, object]) -> str:
    agent = results["agent"]
    assert isinstance(agent, dict)
    return bundle_dir_name(str(results["date"]), str(agent["name"]), str(agent["model"]),
                           agent.get("effort"), str(results["run_id"]))


def _write_bundle(results: MutableMapping[str, object], bundle_dir: Path, transcripts: Mapping[str, Path],
                  scope: PathScope, packets: Mapping[str, Mapping[str, object]] | None,
                  deliverables: Mapping[str, Mapping[str, Path]] | None,
                  evidence: Mapping[str, Mapping[str, Path]] | None, workspaces: Mapping[str, Path] | None,
                  *, latest_task: str | None = None) -> Path:
    tasks = results["tasks"]
    assert isinstance(tasks, list)
    (bundle_dir / "transcripts").mkdir(parents=True, exist_ok=False)
    if latest_task is not None:
        tasks = [task for task in tasks if task["id"] == latest_task]
        packets = {latest_task: packets[latest_task]} if packets is not None and latest_task in packets else {}
        deliverables = ({latest_task: deliverables[latest_task]}
                        if deliverables is not None and latest_task in deliverables else {})
    for task in tasks:
        source = transcripts.get(task["id"])
        task["transcript"] = None
        if source is None:
            continue
        transcript = f"transcripts/{task['id']}.jsonl.gz"
        (bundle_dir / transcript).write_bytes(_gzip(transcript_jsonl(source, scope)))
        task["transcript"] = transcript
    for task_id, packet in (packets or {}).items():
        (bundle_dir / JUDGE_DIR).mkdir(exist_ok=True)
        packet = _join_agy_field(packet, "transcript_tail")
        (bundle_dir / JUDGE_DIR / f"{task_id}.json").write_text(
            json.dumps(public_json(packet, scope), indent=1, ensure_ascii=False) + "\n", encoding="utf-8",
            newline="\n")
    for task_id, files in (deliverables or {}).items():
        _write_deliverables(bundle_dir / JUDGE_DIR / task_id, files, scope)
    for task in tasks:
        notes = _write_evidence(bundle_dir / "evidence" / task["id"], (evidence or {}).get(task["id"], {}), scope)
        workspace = (workspaces or {}).get(task["id"])
        if workspace is not None:
            allowed = _fixture_strings(task["id"], scope.names)
            notes.extend(_write_workspace(bundle_dir / "workspace" / f"{task['id']}.tar.gz", workspace,
                                          scope, allowed))
        if notes:
            task.setdefault("flags", []).extend(notes)
    public = public_json(results, scope)
    assert isinstance(public, dict)
    (bundle_dir / RESULT_NAME).write_text(json.dumps(public, indent=2, ensure_ascii=False) + "\n",
                                          encoding="utf-8", newline="\n")
    (bundle_dir / SUMMARY_NAME).write_text(public_text(render_summary(public), scope), encoding="utf-8",
                                           newline="\n")
    return bundle_dir


def write_partial_bundle(results: dict[str, object], out_root: Path, transcripts: Mapping[str, Path],
                         scope: PathScope, packets: Mapping[str, Mapping[str, object]],
                         deliverables: Mapping[str, Mapping[str, Path]], evidence: Mapping[str, Mapping[str, Path]],
                         workspaces: Mapping[str, Path], artifact_fields: dict[str, dict[str, object]]) -> Path:
    """#233: stage one task's files, publishing result.json only after its referenced files exist."""
    tasks = results["tasks"]
    assert isinstance(tasks, list) and tasks
    for task in tasks[:-1]:
        task.update(artifact_fields[task["id"]])
    latest = tasks[-1]
    # build_results shares the flags list with the final run. Archive notes belong to this snapshot only.
    latest["flags"] = list(latest["flags"])
    out_root.mkdir(parents=True, exist_ok=True)
    partial = out_root / f"{_bundle_name(results)}.partial"
    with tempfile.TemporaryDirectory(prefix=".b-", dir=out_root) as temporary:
        staged = _write_bundle(results, Path(temporary) / "stage", transcripts, scope, packets, deliverables, evidence,
                               workspaces, latest_task=latest["id"])
        if not artifact_fields:
            _publish_directory(staged, partial)
        else:
            for category in ("transcripts", JUDGE_DIR, "evidence", "workspace"):
                source = staged / category
                if source.is_dir():
                    target = partial / category
                    target.mkdir(exist_ok=True)
                    for path in source.iterdir():
                        path.replace(target / path.name)
            (staged / SUMMARY_NAME).replace(partial / SUMMARY_NAME)
            (staged / RESULT_NAME).replace(partial / RESULT_NAME)
    artifact_fields[latest["id"]] = {name: latest[name] for name in ("transcript", "flags")}
    return partial


def _publish_directory(staged: Path, target: Path) -> None:
    if target.exists():
        raise FileExistsError(f"received existing bundle {target}; expected a new bundle directory")
    staged.rename(target)


def finish_bundle(results: dict[str, object], out_root: Path, transcripts: Mapping[str, Path],
                  scope: PathScope, packets: Mapping[str, Mapping[str, object]],
                  deliverables: Mapping[str, Mapping[str, Path]], evidence: Mapping[str, Mapping[str, Path]],
                  workspaces: Mapping[str, Path], partial: Path | None) -> Path:
    """Publish the usual complete bundle before the checkpoint can be removed."""
    if partial is None:
        return write_bundle(results, out_root, transcripts, scope, packets, deliverables, evidence, workspaces)
    target = out_root / _bundle_name(results)
    with tempfile.TemporaryDirectory(prefix=".b-", dir=out_root) as temporary:
        staged = _write_bundle(results, Path(temporary) / "stage", transcripts, scope, packets, deliverables, evidence,
                               workspaces)
        _publish_directory(staged, target)
    return target


def _linked(path: Path) -> bool:
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0)
                                     & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def _fixture_strings(task_id: str, names: LocalNames) -> frozenset[str]:
    from mengine_bench import catalog
    task = catalog.task_by_id(task_id)
    if task is None:
        return frozenset()
    found: set[str] = set()
    scratch = REPO_ROOT / "tmp"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bundle-fixture-", dir=scratch) as temporary:
        workspace = Path(temporary)
        task.setup(workspace)
        for path in workspace.rglob("*"):
            if not path.is_file() or _linked(path):
                continue
            try:
                text = path.read_bytes().decode("utf-8")
            except UnicodeDecodeError:
                continue
            if "\x00" not in text:
                found.update(find_leak_strings(text, names))
    return frozenset(found)


def _write_workspace(target: Path, workspace: Path, scope: PathScope = PathScope(),
                     allowed: frozenset[str] = frozenset()) -> list[str]:
    """#185: redact text grader inputs; preserve binary files for the publication scan."""
    compressed = io.BytesIO()
    try:
        if _linked(workspace):
            return ["workspace not kept: symlink or junction"]
        sources = _workspace_files(workspace)
        expanded = 0
        with gzip.GzipFile(fileobj=compressed, mode="wb", mtime=0) as zipped:
            with tarfile.open(fileobj=zipped, mode="w|", dereference=True) as archive:
                for source in sources:
                    with source.open("rb") as stream:
                        raw = stream.read(WORKSPACE_EXPANDED_BYTES - expanded + 1)
                    _workspace_budget(len(sources), expanded + len(raw))
                    try:
                        text = raw.decode("utf-8") if b"\x00" not in raw else None
                    except UnicodeDecodeError:
                        text = None
                    if text is not None:
                        raw = public_text(text, scope, allowed).encode("utf-8")
                    expanded += len(raw)
                    _workspace_budget(len(sources), expanded)
                    def publish_member(member: tarfile.TarInfo) -> None:
                        member.uname = member.gname = ""
                        member.uid = member.gid = 0
                        member.size = len(raw)
                        # #185: supply redacted bytes here; returning None prevents add from copying raw text.
                        archive.addfile(member, io.BytesIO(raw))
                        return None
                    archive.add(source, arcname=source.relative_to(workspace).as_posix(),
                                recursive=False, filter=publish_member)
        size = compressed.tell()
        if size > WORKSPACE_BYTES:
            return [f"workspace not kept: {size / (1024 * 1024):.2f} MiB"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(compressed.getvalue())
    except (OSError, ValueError) as error:
        return [f"workspace not kept: {str(error) if isinstance(error, ValueError) else type(error).__name__}"]
    return []


def _workspace_budget(count: int, expanded: int) -> None:
    if count > WORKSPACE_MEMBERS or expanded > WORKSPACE_EXPANDED_BYTES:
        raise ValueError(f"received workspace with {count} members and {expanded} expanded bytes; "
                         f"expected at most {WORKSPACE_MEMBERS} members and {WORKSPACE_EXPANDED_BYTES} expanded bytes")


def _workspace_files(workspace: Path) -> list[Path]:
    sources: list[Path] = []
    expanded = 0
    for root, directories, files in os.walk(workspace, followlinks=False):
        directories[:] = sorted(name for name in directories if _archived_dir(Path(root) / name))
        for name in sorted(files):
            source = Path(root) / name
            if _linked(source) or not stat.S_ISREG(source.stat().st_mode):
                continue
            expanded += source.stat().st_size
            sources.append(source)
            _workspace_budget(len(sources), expanded)
    return sources


def _archived_dir(path: Path) -> bool:
    if _linked(path) or path.name in WORKSPACE_EXCLUDED or path.name in BROWSER_PROFILE_DIRS:
        return False
    # #205: a browser profile holds History, Sessions and Favicons with the home path; never publish it.
    return not (path / BROWSER_PROFILE_MARKER).is_file()


def _excluded_dir(name: str, profiles: set[str]) -> str | None:
    """The directory that keeps archive member `name` out of a workspace archive, or None to keep it."""
    parts = name.split("/")[:-1]
    for depth, part in enumerate(parts, start=1):
        directory = "/".join(parts[:depth])
        if part in WORKSPACE_EXCLUDED or part in BROWSER_PROFILE_DIRS or directory in profiles:
            return directory
    return None


def repack_workspace(path: Path) -> list[str]:
    """Rewrite an archived workspace without the dirs `_write_workspace` now leaves out; return those dirs (#205).

    Kept members are copied byte for byte: they were redacted when the run wrote them.
    """
    with tarfile.open(path, "r:gz") as archive:
        members = workspace_members(archive)
        profiles = {posixpath.dirname(member.name) for member in members
                    if posixpath.basename(member.name) == BROWSER_PROFILE_MARKER and posixpath.dirname(member.name)}
        dropped = {member.name: _excluded_dir(member.name, profiles) for member in members}
        if not any(dropped.values()):
            return []
        compressed = io.BytesIO()
        with gzip.GzipFile(fileobj=compressed, mode="wb", mtime=0) as zipped:
            with tarfile.open(fileobj=zipped, mode="w|") as repacked:
                for member in members:
                    if dropped[member.name] is None:
                        repacked.addfile(member, archive.extractfile(member) if member.isfile() else None)
    path.write_bytes(compressed.getvalue())
    return sorted({directory for directory in dropped.values() if directory is not None})


def workspace_members(archive: tarfile.TarFile) -> list[tarfile.TarInfo]:
    """Validate expansion before any member is read or extracted (#185)."""
    members: list[tarfile.TarInfo] = []
    expanded = 0
    for member in archive:
        expanded += member.size
        members.append(member)
        _workspace_budget(len(members), expanded)
    return members


def _evidence_file_problem(source: Path, workspace: Path) -> str | None:
    relative = source.relative_to(workspace)
    ancestors = [source, *(source.parents[index] for index in range(len(relative.parts)))]
    if any(path.is_symlink() or getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
           for path in ancestors):
        return "symlink or junction"
    if not source.resolve().is_relative_to(workspace.resolve()):
        return "file outside the workspace"
    if not source.is_file():
        return "missing or nonregular file"
    if source.stat().st_size > EVIDENCE_FILE_BYTES:
        return f"file of {source.stat().st_size} bytes"
    return None


def _write_evidence(target: Path, files: Mapping[str, Path], scope: PathScope) -> list[str]:
    """#165: preserve human media bytes; unsafe or oversized files leave public skip notes."""
    notes: list[str] = []
    for relative, source in files.items():
        try:
            workspace = next((root for root in scope.workspaces if source.is_relative_to(root)), None)
            problem = "file outside the workspace" if workspace is None else _evidence_file_problem(source, workspace)
            dest = target / relative
            if not dest.resolve().is_relative_to(target.resolve()):
                problem = "path outside the evidence directory"
            if problem:
                raise ValueError(problem)
            # Bound the read too, since the agent could have left a writer running (#165).
            with source.open("rb") as stream:
                raw = stream.read(EVIDENCE_FILE_BYTES + 1)
            if len(raw) > EVIDENCE_FILE_BYTES:
                raise ValueError(f"file of more than {EVIDENCE_FILE_BYTES} bytes")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        except (OSError, ValueError) as error:
            received = str(error) if isinstance(error, ValueError) else type(error).__name__
            notes.append(f"evidence {relative!r} skipped: received {received}; expected a regular workspace file "
                         f"without symlinks, at most {EVIDENCE_FILE_BYTES} bytes")
    return notes


def _write_deliverables(target: Path, files: Mapping[str, Path], scope: PathScope) -> None:
    """Store each deliverable under its workspace-relative path, redacted like every other text."""
    for relative, source in files.items():
        if not source.is_file():
            continue
        dest = target / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        if is_image_deliverable(relative):
            # #153: an image the judge must see; bundle_leaks still scans its text chunks.
            dest.write_bytes(source.read_bytes())
            continue
        text = source.read_text(encoding="utf-8", errors="replace")
        dest.write_text(public_text(text, scope), encoding="utf-8", newline="")


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IMAGE_DELIVERABLE_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp")


def is_image_deliverable(relative: str) -> bool:
    return relative.lower().endswith(IMAGE_DELIVERABLE_SUFFIXES)


def _without_png_pixels(raw: bytes) -> bytes:
    """Compressed pixels fit text patterns by chance (#42); the PNG's text chunks still get scanned."""
    if not raw.startswith(PNG_SIGNATURE):
        return raw
    kept, offset = [], len(PNG_SIGNATURE)
    while offset < len(raw):
        end = offset + 12 + int.from_bytes(raw[offset:offset + 4], "big")
        if raw[offset + 4:offset + 8] != b"IDAT":
            kept.append(raw[offset:end])
        offset = end
    return b"".join(kept)


def bundle_leaks(bundle_dir: Path, names: LocalNames) -> dict[str, dict[str, int]]:
    """Per file, what redaction missed (counts only: the output is pasted into PRs)."""
    found: dict[str, dict[str, int]] = {}
    for path in sorted(bundle_dir.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(bundle_dir)
        if relative.parts[0] == "workspace" and path.name.endswith(".tar.gz"):
            allowed = _fixture_strings(path.name.removesuffix(".tar.gz"), names)
            with tarfile.open(path, "r:gz") as archive:
                for member in workspace_members(archive):
                    if not member.isfile():
                        continue
                    stream = archive.extractfile(member)
                    assert stream is not None
                    text = _without_png_pixels(stream.read()).decode("utf-8", errors="replace")
                    leaks = find_leaks(member.name + "\n" + text, names, allowed)
                    if leaks:
                        found[f"{relative.as_posix()}/{member.name}"] = leaks
            continue
        raw = path.read_bytes()
        # #165: evidence is opaque bytes even with a .gz name; scan its text chunks like image deliverables.
        if path.suffix == ".gz" and relative.parts[0] != "evidence":
            raw = gzip.decompress(raw)
        text = _without_png_pixels(raw).decode("utf-8", errors="replace")
        if relative.parts[0] == "transcripts" and '"text_delta' in text:
            text = _join_agy_text_deltas(text)
            text = "\n".join(_join_agy_json_field(line, "text") for line in text.split("\n"))
        elif len(relative.parts) == 2 and relative.parts[0] == JUDGE_DIR and path.suffix == ".json":
            text = _join_agy_json_field(text, "transcript_tail")
        leaks = find_leaks(text, names)
        if leaks:
            found[relative.as_posix()] = leaks
    return found
