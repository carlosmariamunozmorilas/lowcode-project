"""The catalogue build script checks itself with explicit errors, not `assert`
(to-do items 59 and 70, Bandit finding B12).

Python drops every `assert` when run with -O, so the checks would vanish silently
and a wrong catalogue could be written."""

import ast
import subprocess  # nosec B404
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "build_metric_templates.py"


def test_the_script_has_no_assert():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    asserts = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assert)]
    assert asserts == []


def test_the_checks_still_run_under_python_O():
    # --check only compares; it writes nothing. Exit 0 means the checks passed and
    # the two generated files are up to date, even with optimisation on.
    # Runs this repository's own script with the current Python: no outside input.
    result = subprocess.run(  # noqa: S603  # nosec B603
        [sys.executable, "-O", str(SCRIPT), "--check"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout + result.stderr
