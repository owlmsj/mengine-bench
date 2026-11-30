"""Regression tests for interrupted runs (#233)."""

from __future__ import annotations

import gzip
import json
import signal
import tempfile
from pathlib import Path

import pytest

from conftest import FakeAgent
from mengine_bench import catalog, cli, redo
from mengine_bench.bundle import bundle_leaks
from mengine_bench.core import CheckResult, EvalTask, Step
from mengine_bench.redact import LocalNames


@pytest.mark.parametrize("stop", ["exception", "ctrl-c", *(
    name for name in ("SIGTERM", "SIGBREAK") if hasattr(signal, name)
)])
def test_interrupted_task_removes_only_its_own_fresh_dir(
    stop: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    fresh_root = tmp_path / "fresh"
    fresh_root.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(fresh_root))
    monkeypatch.setattr(cli, "shell_problems", lambda: [])
    foreign = fresh_root / "mengine-bench-fresh-foreign"
    foreign.mkdir()
    marker = foreign / "keep.txt"
    marker.write_text("foreign", encoding="utf-8")

    def setup(workspace: Path) -> None:
        (workspace / "started.txt").write_text("started", encoding="utf-8")
        if stop == "exception":
            raise RuntimeError("interrupted setup")
        if stop == "ctrl-c":
            raise KeyboardInterrupt
        signum = getattr(signal, stop)
        handler = signal.getsignal(signum)
        # Invoke the installed handler without sending a console event to pytest.
        assert callable(handler), f"expected a cleanup handler for {stop}"
        handler(signum, None)

    task = EvalTask(id="interrupted", category="test", summary="test", provenance="test",
                    steps=(Step("test"),), setup=setup, check=lambda ws, answers: CheckResult(),
                    reference=lambda ws: [""])
    monkeypatch.setattr(catalog, "all_tasks", lambda: [task])
    args = ["run", "--agent", "cmd", "--cmd", '["unused", "{prompt_file}"]', "--model", "fake",
            "--work", str(tmp_path / "work"), "--out", str(tmp_path / "out")]
    previous = getattr(signal, stop, None)
    handler_before = signal.getsignal(previous) if previous is not None else None
    if stop == "exception":
        assert cli.main(args) == 0
    else:
        with pytest.raises(KeyboardInterrupt):
            cli.main(args)
    assert sorted(path.name for path in fresh_root.glob("mengine-bench-fresh-*")) == [foreign.name]
    assert marker.read_text(encoding="utf-8") == "foreign"
    if previous is not None:
        assert signal.getsignal(previous) == handler_before


def test_partial_bundle_survives_interrupt_and_redo_completes_it(
    fake_agent: FakeAgent, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    fresh_root = tmp_path / "fresh"
    fresh_root.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(fresh_root))
    monkeypatch.setattr(cli, "shell_problems", lambda: [])
    names = LocalNames(person="alice-private")
    monkeypatch.setattr(cli, "local_names", lambda: names)
    monkeypatch.setattr(redo, "local_names", lambda: names)
    out, work = tmp_path / "out", tmp_path / "work"
    interrupted = True

    def stop_on_third(workspace: Path) -> None:
        if interrupted:
            raise KeyboardInterrupt

    tasks = [
        EvalTask(id=task_id, category="test", summary="test", provenance="test", steps=(Step("test"),),
                 setup=stop_on_third if task_id == "third" else lambda ws: None,
                 check=lambda ws, answers: CheckResult(checks=[("answer", bool(answers[0]))]),
                 reference=lambda ws: ["answer"])
        for task_id in ("first", "second", "third")
    ]
    monkeypatch.setattr(catalog, "all_tasks", lambda: tasks)
    template = fake_agent("echo", "import sys\nprint('alice-private', *sys.argv[1:])")
    args = ["run", "--agent", "cmd", "--cmd", template, "--model", "fake",
            "--work", str(work), "--out", str(out)]
    with pytest.raises(KeyboardInterrupt):
        cli.main(args)

    bundles = list(out.glob("*/result.json"))
    assert len(bundles) == 1, "expected one readable bundle after two tasks finished"
    [result_file] = bundles
    bundle = result_file.parent
    partial = json.loads(result_file.read_text(encoding="utf-8"))
    assert partial["incomplete"] is True
    assert partial["pending_tasks"] == ["third"]
    assert [(row["id"], row["status"]) for row in partial["tasks"]] == [("first", "ok"), ("second", "ok")]
    assert partial["totals"]["total"] == 2
    assert "Incomplete" in (bundle / "summary.md").read_text(encoding="utf-8")
    for row in partial["tasks"]:
        raw = gzip.decompress((bundle / row["transcript"]).read_bytes()).decode("utf-8")
        assert "<NAME>" in raw and "<WORKDIR>" in raw
        assert (bundle / "workspace" / f"{row['id']}.tar.gz").is_file()
    assert bundle_leaks(bundle, names) == {}

    interrupted = False
    assert cli.main(["redo", str(bundle), "--cmd", template, "--tasks", "third"]) == 0
    complete = json.loads(result_file.read_text(encoding="utf-8"))
    assert "incomplete" not in complete and "pending_tasks" not in complete
    assert [row["id"] for row in complete["tasks"]] == ["first", "second", "third"]
    assert complete["tasks"][:2] == partial["tasks"]
    assert bundle_leaks(bundle, names) == {}
