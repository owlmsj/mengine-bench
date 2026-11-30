"""Console entry point: list, selftest, run, redo, submit, judge, judge-anchors, analyze, leaderboard, tasks-doc."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import sys
import tempfile
from collections.abc import Sequence
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path

from mengine_bench import __version__, catalog
from mengine_bench.analyze import render_analysis
from mengine_bench.anchors import MIN_GAP, run_anchors
from mengine_bench.bundle import bundle_leaks, finish_bundle, run_scope, write_partial_bundle
from mengine_bench.bundle_judge import judge_bundle
from mengine_bench.judge_calibrate import calibrate, parse_votes
from mengine_bench.core import EvalTask, remove_tree, scratch_root
from mengine_bench.prices import missing_price_warning, run_cost_text
from mengine_bench.leaderboard import build_leaderboard, judged_runs, major_minor
from mengine_bench.visual import find_browser
from mengine_bench.preflight import blocking_problems, personal_instructions, shell_problems, toolchain_problems
from mengine_bench.redact import LocalNames, local_names
from mengine_bench.report import (
    SUMMARIES_BEGIN, SUMMARIES_END, render_task_summaries, render_tasks_table, replace_tasks_table,
    time_text,
)
from mengine_bench.environment import parse_config
from mengine_bench.run_command import JudgeEvidence, RunSettings, run_tasks
from mengine_bench.judge import OFFICIAL_JUDGE_EFFORT, OFFICIAL_JUDGE_MODEL, RubricJudge
from mengine_bench.runner.agents import AGENT_NAMES, OpencodeAgent, make_agent
from mengine_bench.runner.site import serve_site
from mengine_bench.visual import COMPOSITION_PRINTS, add_page_checks
from mengine_bench.scoring import CORRECT_SHARE, JUDGE_SHARE, SPEED_SHARE, parse_price
from mengine_bench.submit import SubmitError, gh_login, submit
from mengine_bench.safe_runner import relaunch_run

# The flags exist for tests; the leaderboard ranks only the default judge.
DEFAULT_JUDGE_MODEL = OFFICIAL_JUDGE_MODEL
DEFAULT_JUDGE_EFFORT = OFFICIAL_JUDGE_EFFORT


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mengine-bench")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="run every task against an agent and write a bundle (--submit opens the PR)")
    run.add_argument("--agent", choices=AGENT_NAMES, required=True)
    run.add_argument("--model", required=True)
    run.add_argument("--effort")
    run.add_argument("--cmd", help="argv template for --agent cmd: JSON list or quoted string with {prompt_file}")
    run.add_argument("--tasks", default="",
                     help="comma-separated task ids, for debugging; such a run is never ranked (default: every task)")
    run.add_argument("--price", help="USD per million tokens when the harness reports no USD: "
                                     "input=X,cached=Y,output=Z, or 0 for free/local inference")
    run.add_argument("--config", action="append", default=[], metavar="KEY=VALUE",
                     help="declared setup, repeatable, recorded in result.json and never applied "
                          "(e.g. provider=local, quant=Q4_K_M, ctx=256k, mcp=none)")
    run.add_argument("--tasks-dir", type=Path, help="run the task modules of this folder instead of the catalog "
                     "(an external pool, #228); never ranked or submitted; OpenCode sessions are exported")
    run.add_argument("--out", type=Path, default=Path("results"), help="bundles go to <out>/<run>/")
    run.add_argument("--submitter", help="public credit in result.json (default with --submit: your GitHub login)")
    run.add_argument("--submit", action="store_true",
                     help="after a clean run, open the pull request with the bundle (needs gh, logged in)")
    run.add_argument("--work", type=Path, help="workspace root, kept after the run (default: a temp dir, removed "
                                               "once the bundle is written)")
    run.add_argument("--allow-missing-toolchain", action="store_true", help="record missing toolchains in config and continue")
    run.add_argument("--dry-run", action="store_true", help="print the plan and the preflight findings; run nothing")
    redo = sub.add_parser("redo", help="rerun some tasks of a bundle with its own agent, model, effort and config")
    redo.add_argument("bundle", type=Path)
    redo.add_argument("--tasks", default="", help="comma-separated task ids (default: every task with status crash)")
    redo.add_argument("--cmd", help="argv template when the bundle's agent is cmd; a bundle does not store it")
    sub.add_parser("list", help="list the tasks")
    regrade = sub.add_parser("regrade", help="rerun current checks from bundled workspaces without an agent")
    regrade.add_argument("bundle", type=Path)
    board = sub.add_parser("leaderboard", help="rank results/*/result.json into LEADERBOARD.md")
    board.add_argument("--results", type=Path, default=Path("results"))
    board.add_argument("--output", type=Path, default=Path("LEADERBOARD.md"))
    send = sub.add_parser("submit", help="open the pull request for a clean bundle (needs gh, logged in)")
    send.add_argument("bundle", type=Path)
    judge = sub.add_parser("judge", help="judge a bundle (maintainer): one rubric vote per task, then rescore")
    judge.add_argument("bundle", type=Path)
    judge.add_argument("--judge", choices=AGENT_NAMES, default="claude")
    judge.add_argument("--judge-model", default=DEFAULT_JUDGE_MODEL)
    judge.add_argument("--judge-effort", default=DEFAULT_JUDGE_EFFORT)
    judge.add_argument("--judge-cmd", help="argv template for --judge cmd")
    judge.add_argument("--again", action="store_true", help="replace the votes of a bundle that is already judged")
    sub.add_parser("judge-anchors", help="after a rubric or judge model change: vote two reference solutions and "
                                         "two untouched workspaces (four votes, no agent run, writes nothing)")
    calibration = sub.add_parser("judge-calibrate", help="compare owner audit votes with fresh official judge votes")
    calibration.add_argument("--votes", type=Path, required=True)
    calibration.add_argument("bundleA", type=Path)
    calibration.add_argument("bundleB", type=Path)
    calibration.add_argument("--max-beyond", type=int, help="fail when more than N votes differ by over 8 (default: no limit)")
    calibration.add_argument("--write", action="store_true", help="save docs/judge-calibration/<date>-<rubric>.md")
    study = sub.add_parser("analyze", help="what separates the published runs: tasks, score parts, ties (no agent run)")
    study.add_argument("--results", type=Path, default=Path("results"))
    study.add_argument("--version", help="bench major.minor (default: the current one)")
    selftest = sub.add_parser("selftest", help="run every task's gold self-test without an agent")
    selftest.add_argument("--tasks", default="")
    doc = sub.add_parser("tasks-doc", help="print (or --write) the docs/TASKS.md table; --readme rewrites the "
                                           "README task table")
    doc.add_argument("--write", type=Path, nargs="?", const=Path("docs/TASKS.md"))
    doc.add_argument("--readme", type=Path, nargs="?", const=Path("README.md"))
    return parser


def _select(pool: Sequence[EvalTask], ids: str) -> list[EvalTask]:
    if not ids:
        return list(pool)
    wanted = [item.strip() for item in ids.split(",") if item.strip()]
    known = {task.id for task in pool}
    unknown = [item for item in wanted if item not in known]
    if unknown:
        raise SystemExit(f"error: received --tasks {unknown}; expected ids from: {', '.join(sorted(known))}")
    return [task for task in pool if task.id in wanted]


def main(argv: Sequence[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    args = _parser().parse_args(argv)
    if args.command in ("run", "redo"):
        exit_code = relaunch_run(argv)
        if exit_code is not None:
            return exit_code
        with ExitStack() as handlers:
            # #233: unwind task cleanup on termination and on the Windows Ctrl-Break console event.
            for signum in (signal.SIGTERM, getattr(signal, "SIGBREAK", None)):
                if signum is not None:
                    previous = signal.signal(signum, signal.default_int_handler)
                    handlers.callback(signal.signal, signum, previous)
            return _redo(args) if args.command == "redo" else _run(args)
    if args.command == "list":
        for task in catalog.all_tasks():
            print(f"{task.id}\t{task.category}\t{task.summary}")
        return 0
    if args.command == "regrade":
        from mengine_bench.regrade import regrade_bundle
        try:
            regrade_bundle(args.bundle)
        except (OSError, ValueError) as error:
            print(f"regrade: FAILED: {error}")
            return 1
        print("regrade: updated result.json and summary.md")
        return 0
    if args.command == "leaderboard":
        return _leaderboard(args)
    if args.command == "selftest":
        return _selftest(_select(catalog.all_tasks(), args.tasks))
    if args.command == "tasks-doc":
        return _tasks_doc(args.write, args.readme)
    if args.command == "submit":
        return _submit(args.bundle)
    if args.command == "judge":
        return _judge(args)
    if args.command == "judge-anchors":
        return _judge_anchors()
    if args.command == "judge-calibrate":
        return _judge_calibrate(args)
    if args.command == "analyze":
        return _analyze(args.results, args.version or major_minor(__version__))
    raise AssertionError(f"unknown command {args.command!r}")


def _redo(args: argparse.Namespace) -> int:
    """#205: rerun the crashed tasks of a bundle; same preflight, task path and privacy check as `run`."""
    from mengine_bench.redo import plan_redo, redo_bundle

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    scratch = scratch_root()
    work = (scratch / "runs" / f"redo-{stamp}").resolve()
    try:
        plan = plan_redo(args.bundle, args.tasks)
        agent_row = plan.result["agent"]
        assert isinstance(agent_row, dict)
        if agent_row["name"] == "cmd" and not args.cmd:
            raise ValueError("received --agent cmd without --cmd; expected the argv template the run used "
                             "(a bundle does not store it)")
        config = plan.result.get("config")
        allowed_missing = isinstance(config, dict) and "allow_missing_toolchain" in config
        problems = [*([] if allowed_missing else toolchain_problems()), *shell_problems(),
                    *blocking_problems(scratch, work)]
        for problem in problems:
            print(f"preflight: {problem}")
        if problems:
            raise ValueError(f"received {len(problems)} preflight problem(s) above; expected none, as `run` does")
        _fetch_models(plan.tasks)
        agent = make_agent(str(agent_row["name"]), str(agent_row["model"]), agent_row.get("effort"), args.cmd)
        print(f"redo: {', '.join(task.id for task in plan.tasks)} ({plan.reason})", flush=True)
        names = redo_bundle(plan, agent, work)
    except (OSError, ValueError) as error:
        print(f"redo: FAILED: {error}")
        return 1
    finally:
        # Raw transcripts are unredacted, and a later run's agent could read these solutions.
        if work.exists():
            remove_tree(work)
    print(f"redo: rewrote {args.bundle} (result.json, summary.md and the redone tasks' files)")
    return _privacy_check(args.bundle, names)


def _judge_calibrate(args: argparse.Namespace) -> int:
    try:
        if args.max_beyond is not None and args.max_beyond < 0:
            raise ValueError(f"received --max-beyond {args.max_beyond}; expected a nonnegative integer")
        votes = parse_votes(args.votes.read_text(encoding="utf-8-sig"))
        judge = RubricJudge(make_agent("claude", DEFAULT_JUDGE_MODEL, DEFAULT_JUDGE_EFFORT, None))
        report, beyond = calibrate(votes, (args.bundleA, args.bundleB), judge)
        if args.write:
            from mengine_bench.judge import RUBRIC_VERSION
            target = Path("docs/judge-calibration") / f"{datetime.now().date().isoformat()}-{RUBRIC_VERSION}.md"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(report, encoding="utf-8", newline="\n")
    except (ValueError, OSError) as error:
        print(f"judge-calibrate: FAILED: {error}")
        return 1
    sys.stdout.write(report)
    return int(args.max_beyond is not None and beyond > args.max_beyond)


def _analyze(results: Path, version: str) -> int:
    runs = judged_runs(results, version)
    if not runs:
        print(f"analyze: received no judged runs of bench {version} in {results}; expected at least one "
              f"(the current bench is {major_minor(__version__)}, older ones need --version)")
        return 1
    sys.stdout.write(render_analysis(runs, version))
    return 0


def _judge_anchors() -> int:
    judge = RubricJudge(make_agent("claude", DEFAULT_JUDGE_MODEL, DEFAULT_JUDGE_EFFORT, None))
    report = run_anchors(judge)
    for row in report.rows:
        print(f"{row.task_id}: reference {row.reference}, untouched {row.untouched}, gap {row.gap} (at least {MIN_GAP})")
    print("judge anchors: ok" if report.ok else "judge anchors: FAILED; do not re-judge ranked runs with this judge")
    return 0 if report.ok else 1


def _judge(args: argparse.Namespace) -> int:
    if args.judge == "cmd" and not args.judge_cmd:
        raise SystemExit("error: received --judge cmd without --judge-cmd; expected an argv template")
    judge_agent = make_agent(args.judge, args.judge_model, args.judge_effort, args.judge_cmd)
    try:
        result = judge_bundle(args.bundle, judge_agent, again=args.again)
    except ValueError as error:
        print(f"judge: FAILED: {error}")
        return 1
    totals = result["totals"]
    assert isinstance(totals, dict)
    print(f"judged {args.bundle.name}: Score {totals['score']} = {CORRECT_SHARE} x correct {totals['correct']} "
          f"+ {JUDGE_SHARE} x judge {totals['judge']} + {SPEED_SHARE} x speed {totals['speed']} x correct / 100")
    print("updated result.json and summary.md; commit them with LEADERBOARD.md")
    return 0


def _submit(bundle: Path) -> int:
    try:
        url = submit(bundle)
    except SubmitError as error:
        print(f"submit: FAILED: {error}")
        return 1
    print(f"submitted: {url}")
    return 0


def _run(args: argparse.Namespace) -> int:
    # A candidate runs only by id, for its probe (CONTRIBUTING): a run with --tasks is never ranked.
    tasks = _select(catalog.all_tasks() + (catalog.candidate_tasks() if args.tasks else []), args.tasks)         if args.tasks_dir is None else _external_tasks(args.tasks_dir, args.tasks, args.submit)
    if args.agent == "cmd" and not args.cmd:
        raise SystemExit("error: received --agent cmd without --cmd; expected an argv template with {prompt_file}")
    try:
        price = None if args.price is None else parse_price(args.price)
        config: dict[str, object] = dict(parse_config(args.config))
    except ValueError as error:
        raise SystemExit(f"error: {error}") from error
    if args.tasks_dir is not None:
        config["tasks_dir"] = args.tasks_dir.name
    declared = None if price is None else {"input": price.input, "cached": price.cached, "output": price.output}
    price_warning = missing_price_warning(args.model, config, declared)
    if price_warning and not args.dry_run:
        print(f"preflight warning: {price_warning}")
    if args.submit and not args.dry_run:
        # Fail before the run, not 30 minutes later.
        try:
            login = gh_login()
        except SubmitError as error:
            raise SystemExit(f"error: --submit needs gh logged in: {error}") from error
        args.submitter = args.submitter or login
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    # Outside the repo by default: an agent working under the bench checkout
    # could read the gold checks in mengine_bench/tasks.
    scratch = scratch_root()
    work = (args.work or scratch / "runs" / stamp).resolve()
    missing = toolchain_problems()
    for problem in missing:
        print(f"preflight: {problem}")
    if find_browser() is None:
        print("preflight warning: Chromium browser missing; page checks will be left out")
    if args.allow_missing_toolchain:
        config["allow_missing_toolchain"] = missing
    if missing and not args.allow_missing_toolchain and not args.dry_run:
        raise SystemExit("error: " + "; ".join(missing) + "; install toolchains or use --allow-missing-toolchain")
    # #189: a Git Bash without /tmp is a host fault every tool call of the agent would carry; no waiver.
    shell = shell_problems()
    for problem in shell:
        print(f"preflight: {problem}")
    if shell and not args.dry_run:
        raise SystemExit("error: " + "; ".join(shell))
    problems = blocking_problems(scratch, work)
    for problem in problems:
        print(f"preflight: {problem}")
    # #23: personal instruction files are part of the configuration under test: recorded, never blocking.
    config["personal_instructions"] = personal_instructions(args.agent, work, env=os.environ)
    for found in config["personal_instructions"]:  # type: ignore[union-attr]
        print(f"preflight warning: personal instructions in use, recorded in config: {found}")
    if args.dry_run:
        plan = {"agent": args.agent, "model": args.model, "effort": args.effort,
                "judge": "on review (maintainer: mengine-bench judge)", "tasks": [task.id for task in tasks],
                "dry_run": True, "launches": 0,
                "preflight": "blocked by missing toolchains" if missing and not args.allow_missing_toolchain else (
                    "blocked by the shell" if shell else
                    "clean" if not problems else f"blocked by {len(problems)} earlier run(s)"),
                "config": config}
        if price_warning:
            plan["warnings"] = [price_warning]
        print(json.dumps(plan))
        return 0
    if problems:
        raise SystemExit(f"error: received {len(problems)} earlier run(s) on disk above; expected none, since an "
                         f"agent could read their solutions: delete them (README, 'What the agent may use') and run again")
    _fetch_models(tasks)
    agent = make_agent(args.agent, args.model, args.effort, args.cmd)
    if args.tasks_dir is not None and isinstance(agent, OpencodeAgent):
        # #228: pool runs feed training data (mengine#952), which needs the whole session, not only stdout.
        agent.export_sessions = True
    evidence = JudgeEvidence()
    settings = RunSettings(model=args.model, effort=args.effort, submitter=args.submitter, price=price,
                           config=config)
    transcripts = {task.id: work / task.id / "transcripts" for task in tasks}
    partial: Path | None = None
    artifact_fields: dict[str, dict[str, object]] = {}

    def checkpoint(results: dict[str, object]) -> None:
        nonlocal partial
        scope = run_scope(work, local_names().allowing(args.submitter))
        partial = write_partial_bundle(results, args.out, transcripts, scope, evidence.packets, evidence.deliverables,
                                       evidence.evidence, evidence.workspaces, artifact_fields)

    results = run_tasks(tasks, agent, settings, work, evidence, checkpoint=checkpoint)
    scope = run_scope(work, local_names().allowing(args.submitter))
    bundle = finish_bundle(results, args.out, transcripts, scope, evidence.packets, evidence.deliverables,
                           evidence.evidence, evidence.workspaces, partial)
    if partial is not None:
        remove_tree(partial)
    totals = results["totals"]
    assert isinstance(totals, dict)
    print(f"correct {totals['correct']}% solved {totals['solved']}/{totals['total']} time "
          f"{time_text(totals['time_s'])} cost {run_cost_text(results)}; Score waits for the judge")
    print(f"wrote bundle {bundle}")
    if args.work is None:
        # Raw transcripts are unredacted, and a later run's agent could read these solutions.
        remove_tree(work)
        print(f"removed raw run dir {work}" if not work.exists() else f"could not fully remove {work}; delete it")
    else:
        print(f"raw workspaces kept in {work}")
    privacy = _privacy_check(bundle, scope.names)
    if privacy or not args.submit:
        return privacy
    return _submit(bundle)


def _external_tasks(folder: Path, ids: str, submit: bool) -> list[EvalTask]:
    if submit:
        raise SystemExit("error: received --tasks-dir with --submit; expected an external pool run to stay local")
    try:
        return _select(catalog.tasks_from_dir(folder), ids)
    except ValueError as error:
        raise SystemExit(f"error: {error}") from error


def _privacy_check(bundle: Path, names: LocalNames) -> int:
    leaks = bundle_leaks(bundle, names)
    for name, kinds in leaks.items():
        print(f"privacy check: {name}: " + ", ".join(f"{kind} x{count}" for kind, count in sorted(kinds.items())))
    if leaks:
        print("privacy check: FAILED; do not publish this bundle")
        return 1
    print("privacy check: clean")
    return 0


def _leaderboard(args: argparse.Namespace) -> int:
    board = build_leaderboard(args.results, args.output.parent)
    args.output.write_text(board.markdown, encoding="utf-8", newline="\n")
    for name, reason in board.unranked:
        print(f"not ranked: {name}: {reason}")
    print(f"wrote {args.output}: {board.ranked} ranked run(s), {board.history} in history, {len(board.unranked)} not ranked")
    return 0


def _selftest(tasks: Sequence[EvalTask]) -> int:
    failures = 0
    with tempfile.TemporaryDirectory(prefix="selftest-", dir=scratch_root()) as tmp:
        for task in tasks:
            problem = _gold_problem(task, Path(tmp) / task.id)
            failures += problem is not None
            print(f"FAIL {task.id}: {problem}" if problem else f"PASS {task.id}", flush=True)
    print(f"{len(tasks) - failures}/{len(tasks)} gold self-tests passed")
    return 1 if failures else 0


def _gold_problem(task: EvalTask, root: Path) -> str | None:
    empty, solved = root / "empty", root / "solved"
    empty.mkdir(parents=True)
    task.setup(empty)
    with serve_site(task.site, empty):
        pass
    if task.check(empty, [""] * len(task.steps)).passed:
        return "gold passes an untouched workspace"
    solved.mkdir()
    task.setup(solved)
    with serve_site(task.site, solved):
        answers = task.reference(solved)
    result = task.check(solved, answers)
    if task.render_target is not None:
        add_page_checks(result, solved / task.render_target, composition=COMPOSITION_PRINTS.get(task.id))
    return None if result.passed else f"reference fails {result.failed()}"


def _tasks_doc(target: Path | None, readme: Path | None) -> int:
    table = render_tasks_table(catalog.all_tasks())
    if target is None and readme is None:
        sys.stdout.write(table)
        return 0
    if target is not None:
        target.write_text(replace_tasks_table(target.read_text(encoding="utf-8"), table), encoding="utf-8",
                          newline="\n")
        print(f"updated {target}")
    if readme is not None:
        summaries = render_task_summaries(catalog.all_tasks())
        updated = replace_tasks_table(readme.read_text(encoding="utf-8"), summaries, SUMMARIES_BEGIN, SUMMARIES_END)
        readme.write_text(updated, encoding="utf-8", newline="\n")
        print(f"updated {readme}")
    return 0


def _fetch_models(tasks: Sequence[EvalTask]) -> None:
    """#153: grading must never download, so a model a task's check needs is fetched before the first agent starts."""
    if not any("speech-model" in task.needs for task in tasks):
        return
    from mengine_bench.speech import WHISPER_MODEL, ensure_speech_model

    try:
        ensure_speech_model()
    except Exception as error:  # noqa: BLE001 - any fetch failure stops the run here, not mid-grading
        raise SystemExit(f"error: received {type(error).__name__} fetching whisper {WHISPER_MODEL}; expected the "
                         f"model in the Hugging Face cache (README, 'Run it'): {error}") from error
    print(f"preflight: whisper {WHISPER_MODEL} ready for the audio check")
