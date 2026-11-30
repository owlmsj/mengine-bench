"""Regression tests for interrupted runs (#233)."""

from __future__ import annotations

import signal
import tempfile
from pathlib import Path

import pytest

from mengine_bench import catalog, cli
from mengine_bench.core import CheckResult, EvalTask, Step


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
