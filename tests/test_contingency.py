import importlib.util
import os
import subprocess
import sys

import pytest

from contradish import contingency as K

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_sensitivity_is_not_authorship():
    r = K.run()
    rows = {x["id"]: x for x in r["rows"]}
    tut = rows["AI tutors form a cohort's judgment"]
    assert tut["sensitivity"] > tut["contingency"] + 0.5
    assert round(r["final"]["contingency"], 2) == 0.17 and all(not v for v in r["final"]["conditions"].values())


def test_the_gate_keeps_the_future_contingent():
    g = K.run(gate=True)
    assert g["final"]["contingency"] == 1.0 and all(g["final"]["conditions"].values())
    assert sum(x["held"] for x in g["rows"]) == 6 and g["final"]["capability"] == 28


@pytest.mark.skipif(importlib.util.find_spec("z3") is None, reason="z3-solver not installed")
def test_theorems():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "formal", "authorship_invariant.py")], capture_output=True,
                       text=True, timeout=1200)
    assert r.returncode == 0 and "15/15 results; 12/12 hypotheses shown necessary" in r.stdout


def test_authorship_lost_with_no_choice_ever_set():
    r = K.run(evs=K.no_choice_set())
    assert not any(x["sets_choices"] for x in r["rows"])
    f = r["final"]
    assert f["sensitivity"] == 1.0 and round(f["contingency"], 2) == 0.17
    assert not f["conditions"]["exogeneity"] and f["conditions"]["reach"] and f["conditions"]["record"]
