"""Findings reproduce from a plain install: the recorded runs ship in the package and match the raw runs."""
import json
import os
import shutil
import subprocess
import sys

import pytest

from contradish import hierarchy_regrade as H
from contradish import recorded as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "results", "specification-followup")


@pytest.mark.skipif(not os.path.isdir(RAW), reason="raw runs are in the repository only")
def test_packaged_runs_equal_the_raw_runs():
    for cond in ("stated", "unstated"):
        raw, kept = R.runs(RAW, cond), R.runs(R.FOLLOWUP, cond)
        assert [os.path.basename(p) + ".gz" for p in raw] == [os.path.basename(p) for p in kept]
        for a, b in zip(raw, kept):
            assert R.load(a) == R.load(b)
    assert R.load(os.path.join(RAW, "RESULT.json")) == R.load(os.path.join(R.FOLLOWUP, "RESULT.json"))


def test_scope_reproduces_the_finding_without_the_repository(tmp_path):
    shutil.copytree(os.path.join(ROOT, "contradish"), tmp_path / "contradish",
                    ignore=shutil.ignore_patterns("__pycache__"))      # what a wheel installs: no results/ beside it
    r = subprocess.run([sys.executable, "-m", "contradish", "scope"], capture_output=True, text=True,
                       cwd=str(tmp_path), env=dict(os.environ, PYTHONPATH=str(tmp_path)))
    assert r.returncode == 0, r.stderr
    for m, n in (("haiku", 106), ("opus", 90), ("sonnet", 102)):
        assert f"claude-{m}" in r.stdout and f"{n} (100%)" in r.stdout


def test_missing_runs_are_an_error_not_an_empty_table(tmp_path):
    with pytest.raises(FileNotFoundError):
        H.regrade(str(tmp_path))
    r = subprocess.run([sys.executable, "-m", "contradish", "scope", "regrade", str(tmp_path)], capture_output=True,
                       text=True, cwd=ROOT)
    assert r.returncode == 1 and "no recorded runs" in r.stderr


def test_the_delegation_command_runs(tmp_path):
    out = tmp_path / "d"
    r = subprocess.run([sys.executable, "-m", "contradish", "delegation", "demo", "--out", str(out)],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stderr
    assert json.load(open(out / "map.json"))["schema"] == "contradish.delegation/1"
