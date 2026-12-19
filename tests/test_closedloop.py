import importlib.util
import os
import subprocess
import sys

import pytest

from contradish import closedloop as L

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_closed_loop_and_derived_selector_are_the_same():
    r = L.results(worlds=10)
    assert r["closed loop"] == r["derived selector"]
    assert r["chance path"]["persistent_errors"] < r["closed loop"]["persistent_errors"] / 2
    assert r["chance path"]["captured"] > r["closed loop"]["captured"]


def test_independent_selectors_help_within_their_reach():
    r = L.results(worlds=10)
    assert r["closed loop"]["persistent_errors"] > r["independent selector"]["persistent_errors"] >= \
        r["three independent selectors"]["persistent_errors"] > r["chance path"]["persistent_errors"]


@pytest.mark.skipif(importlib.util.find_spec("z3") is None, reason="z3-solver not installed")
def test_theorems():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "formal", "closed_loop.py")], capture_output=True,
                         text=True, timeout=600)
    assert out.returncode == 0 and "5/5 results; 4/4 hypotheses shown necessary" in out.stdout
