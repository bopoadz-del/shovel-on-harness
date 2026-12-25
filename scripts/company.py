"""The data of this repository as a company holds it: its formulas, expressions and calculators, in one registry."""

from __future__ import annotations

import atexit
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from kharness.calculators import Calculators
from kharness.formulas import FormulaRegistry

FORMULA_FILES = ("formulas.json", "calculator_formulas.json")


def formulas(out: Path) -> list[dict]:
    return [f for name in FORMULA_FILES if (out / name).exists() for f in json.loads((out / name).read_text())]


def lock_calculators(out: Path, company: Path) -> None:
    """Put the calculator files in a company's data folder and lock them with the harness's own command."""
    if (out / "calculators").is_dir():
        shutil.copytree(out / "calculators", company / "data" / "calculators", dirs_exist_ok=True)
    subprocess.run([sys.executable, "-m", "kharness", "lock-calculators", "--config", str(company / "harness.json")], check=True, capture_output=True)


def registry(out: Path) -> FormulaRegistry:
    """Every formula of `out`, loaded as a company loads them: each one's tests run, calculators in a child process."""
    work = Path(tempfile.mkdtemp(prefix="company-"))
    atexit.register(shutil.rmtree, work, ignore_errors=True)
    subprocess.run([sys.executable, "-m", "kharness", "init", str(work / "company"), "--name", "Check"], check=True, capture_output=True)
    lock_calculators(out, work / "company")
    reg = FormulaRegistry(calculators=Calculators(work / "company" / "data"))
    reg.load([{**f, "author": "the-shovel"} for f in formulas(out)], seed=True)
    return reg
