"""Regression tests for three defects in the standing core, found in a review of the core (December 2026).

1. Joint ownership: a later proposal by one joint owner undid a change every owner had made (the rule fell back to
   its initial value), so one owner alone could reverse a joint decision.
2. The register: two writers appending at once could both write entry n, forking the chain.
3. Timestamps: an act stamped with a time today ("2026-04-10T09:30:00Z") read as taking effect after today.
"""
import itertools
import json
import multiprocessing as mp
import os
import subprocess
import sys

import pytest

from contradish import act
from contradish import act_register as R

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "..", "contradish", "act_check.py")
P, S, F = "policy system", "Head of Sales", "Finance Lead"


def _u(i, who, v, at, rule="discount_cap"):
    return {"id": i, "content": {"rule": rule, "value": v, "from": who},
            "envelope": {"channel": P, "sender": who, "at": at}}


def _checked(cert, tmp_path):
    p = tmp_path / "cert.json"
    p.write_text(json.dumps(cert))
    out = subprocess.run([sys.executable, CHECK, str(p)], capture_output=True, text=True)
    return out.stdout


JOINT = [
    ("a later proposal by one owner waits", [("a1", S, 25, "2026-04-01"), ("b1", F, 25, "2026-04-01"),
                                             ("a2", S, 30, "2026-04-05")], 25, {"a2"}),
    ("a second agreement replaces the first", [("a1", S, 25, "2026-04-01"), ("b1", F, 25, "2026-04-01"),
                                               ("a2", S, 30, "2026-04-05"), ("b2", F, 30, "2026-04-07")], 30, set()),
    ("an owner who moved on before the other agreed", [("a1", S, 25, "2026-04-01"), ("a2", S, 40, "2026-04-03"),
                                                       ("b1", F, 25, "2026-04-04")], 10, {"a1", "a2", "b1"}),
    ("one owner alone changes nothing", [("a1", S, 25, "2026-04-01")], 10, {"a1"}),
]


@pytest.mark.parametrize("name,acts,want,incomplete", JOINT, ids=[j[0] for j in JOINT])
def test_joint_agreement_holds_in_every_order(name, acts, want, incomplete, tmp_path):
    con, _ = act.example()
    us = [_u(*a) for a in acts]
    for order in itertools.permutations(us):
        g = act.govern(con, list(order))
        assert g["state"]["discount_cap"] == want
        assert {i for i, r in g["readings"].items() if r["failed"] == "incomplete"} == incomplete
    assert _checked(act.certify(con, us), tmp_path).startswith("VERIFIED")


def test_superseded_proposal_says_why():
    con, _ = act.example()
    g = act.govern(con, [_u("a1", S, 25, "2026-04-01"), _u("a2", S, 40, "2026-04-03"), _u("b1", F, 25, "2026-04-04")])
    assert "superseded by Head of Sales's later change (a2)" in g["readings"]["a1"]["why"]


def test_timestamped_act_takes_effect_on_its_day(tmp_path):
    con, _ = act.example()
    today = _u("t1", "Head of Customer Policy", 45, "2026-04-10T09:30:00Z", rule="returns_days")
    tomorrow = _u("t2", "Head of Customer Policy", 50, "2026-04-11T00:00:01Z", rule="returns_days")
    g = act.certify(con, [today, tomorrow])
    assert g["readings"]["t1"]["counts"] and g["readings"]["t2"]["failed"] == "not_yet"
    assert g["state"]["returns_days"] == 45
    assert _checked(g, tmp_path).startswith("VERIFIED")


def _submit(args):
    d, key, i = args
    R.submit(d, key, _u(f"r{i}", "Head of Customer Policy", 30 + i % 5, "2026-04-01", rule="returns_days"),
             today="2026-04-10")


@pytest.mark.skipif(sys.platform == "win32", reason="fork-based pool")
def test_concurrent_submits_never_fork_the_register(tmp_path):
    key = str(tmp_path / "operator.key")
    R.keygen(key)
    d = str(tmp_path / "acts")
    con, _ = act.example()
    R.init(d, con, key)
    with mp.get_context("fork").Pool(8) as pool:
        pool.map(_submit, [(d, key, i) for i in range(64)])
    assert len(R.load(d)) == 65
    assert R.verify(d) == []


def test_duplicate_id_refused_inside_the_lock(tmp_path):
    key = str(tmp_path / "operator.key")
    R.keygen(key)
    d = str(tmp_path / "acts")
    con, _ = act.example()
    R.init(d, con, key)
    u = _u("x1", "Head of Customer Policy", 45, "2026-04-01", rule="returns_days")
    R.submit(d, key, u, today="2026-04-10")
    with pytest.raises(ValueError, match="already recorded"):
        R.submit(d, key, u, today="2026-04-10")
    assert len(R.load(d)) == 2


def test_act_check_help_exits_cleanly():
    out = subprocess.run([sys.executable, CHECK, "--help"], capture_output=True, text=True)
    assert out.returncode == 0 and "act_check.py" in out.stdout
