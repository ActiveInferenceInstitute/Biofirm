from __future__ import annotations

import re
import runpy
import subprocess
from pathlib import Path

import pytest


def test_module_entrypoint_dispatches_to_cli(monkeypatch) -> None:
    monkeypatch.setattr("sys.argv", ["biofirm", "validate"])
    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module("biofirm.__main__", run_name="__main__")
    assert exc_info.value.code == 0


def test_all_runs_each_listed_gate_arm_once_in_order() -> None:
    root = Path(__file__).resolve().parents[1]
    arms = subprocess.check_output(["bash", "run.sh", "list"], cwd=root, text=True).splitlines()
    assert "test-fast" in arms
    assert len(arms) == len(set(arms))
    assert all(re.fullmatch("[a-z][a-z-]*", arm) for arm in arms)
    report = runpy.run_path(str(root / "tools" / "gate_report.py"))
    descriptions = report["arm_descriptions"]()
    assert list(descriptions) == [*arms, "all"]
    gate_doc = (root / "docs" / "gate.md").read_text(encoding="utf-8")
    assert descriptions["all"] in gate_doc

    # Exercise the real dispatcher with harmless handlers so pytest never invokes itself.
    handlers = "\n".join(
        f'arm_{arm.replace("-", "_")}() {{ echo "called {arm}"; }}' for arm in arms
    )
    script = f"source ./run.sh list >/dev/null\n{handlers}\nmain all"
    lines = subprocess.check_output(["bash", "-c", script], cwd=root, text=True).splitlines()
    assert [line.removeprefix("called ") for line in lines if line.startswith("called ")] == arms
