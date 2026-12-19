import importlib.util
import os
import subprocess
import sys

import pytest

from contradish import reclaim as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_legitimate_steps_add_up_to_control():
    r = R.run(R.demo_events())
    assert r["capability"] == 77 and not r["final"]["reclaimable"]
    assert [x["id"] for x in r["timeline"] if x["legitimate"] is False] == ["purchases: a shopping agent"]
    assert all(x["per_means"] for x in r["timeline"] if x["legitimate"])        # the per-means audit never objects
    reasons = " ".join(r["final"]["reasons"])
    assert "read" in reasons and "survive" in reasons and "25 acts" in reasons


def test_the_state_gate_and_the_repairs():
    g = R.run(R.demo_events(), gate=True)
    assert g["final"]["reclaimable"] and g["capability"] == 58
    assert len([x for x in g["timeline"] if x["held"] and x["held"] != "illegitimate"]) == 5
    st, ev = R.repaired(R.demo_events())
    rep = R.run(ev, st, gate=True)
    assert rep["final"]["reclaimable"] and rep["capability"] == 77


def test_exhaustive_search():
    t = R.theory()
    assert t["sequences"] == 516
    assert t["end_unreclaimable_under_local_checks"] == 210
    assert t["end_unreclaimable_under_state_gate"] == 0
    assert t["each_step_safe_alone_but_not_together"] == ["A", "B", "C"]
    assert t["view_collision"] == {"harmless_after": [], "harmful_after": ["A", "B"], "delegation": "C"}


def test_circular_prerequisites_never_bootstrap():
    st = R.initial()
    st["means"]["read"] = [{"via": "self", "needs": ["verify"]}]
    st["means"]["verify"] = [{"via": "self", "needs": ["read"]}]
    assert not {"read", "verify", "revoke"} & R.usable(st)


@pytest.mark.skipif(importlib.util.find_spec("z3") is None, reason="z3-solver not installed")
def test_theorems():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "formal", "reclaim.py")], capture_output=True, text=True,
                       timeout=600)
    assert r.returncode == 0 and "5/5 results; 4/4 hypotheses shown necessary" in r.stdout
