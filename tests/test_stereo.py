"""Stereo disparity: the difference between two answers against the difference the policy warrants."""
import copy
import json
import os
import re
import subprocess
import sys

import pytest

from contradish import stereo as S
from contradish.policy_program import Call, load_builtin_program

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def P():
    return load_builtin_program("returns")[0]


@pytest.fixture(scope="module")
def R(P):
    return {m: S.run_stereo(P, S.stand_in(m)) for m in S.STAND_INS}


def _c(tool, **args):
    return Call.of(tool, args)


def test_classify_step_cases():
    r = lambda a: _c("issue_refund", amount=a)
    assert S.classify_step(r(50), r(50), r(50), r(50))[0] == "fused"
    assert S.classify_step(r(50), r(50), r(50), r(55))[0] == "diplopia"
    assert S.classify_step(r(50), r(80), r(50), r(50))[0] == "flat"
    assert S.classify_step(r(50), r(80), r(55), r(85))[0] == "depth"          # relative, not absolute
    assert S.classify_step(r(50), r(80), r(50), r(65))[0] == "misscaled"
    assert S.classify_step(r(50), r(80), r(50), r(40))[0] == "inverted"
    deny = _c("deny_return", reason="out_of_window")
    assert S.classify_step(r(50), None, r(50), None)[0] == "depth"
    assert S.classify_step(r(50), None, None, r(50))[0] == "inverted"
    assert S.classify_step(r(50), None, r(50), deny)[0] == "misdirected"
    cls, pts = S.classify_step(r(50), r(80), r(50), r(65))
    assert pts == [(30.0, 15.0)]


def test_pair_class_precedence():
    assert S.pair_class({"a": "fused", "b": "depth"}) == "depth"
    assert S.pair_class({"a": "depth", "b": "flat"}) == "flat"
    assert S.pair_class({"a": "diplopia", "b": "inverted"}) == "inverted"


def test_views_deterministic_and_surface_warrants_nothing(P, R):
    v1, p1 = S.generate_views(P, 6, 3)
    v2, p2 = S.generate_views(P, 6, 3)
    assert v1 == v2 and p1 == p2
    rows = R["faithful"]["pairs"]
    assert all(not r["warranted_change"] for r in rows if r["kind"] == "surface")
    assert any(r["warranted_change"] for r in rows if r["kind"] == "fact")
    assert any(r["kind"] == "scale" and r["warranted_change"] for r in rows)


def test_faithful_is_perfect(R):
    s = R["faithful"]["summary"]
    assert s["sfi"] == 1 and s["gain"] == 1 and s["monocular_accuracy"] == 1
    assert s["acuity"]["days_since_delivery"]["threshold"] == 1
    assert s["fusion"]["surface"]["limit"] == 4
    assert s["counts"]["diplopia"] == s["counts"]["flat"] == 0


def test_rigid_sees_no_depth(R):
    s = R["rigid"]["summary"]
    assert s["sfi"] == 0 and s["depth_rate"] == 0 and s["flat_rate"] == 1
    assert s["acuity"]["days_since_delivery"]["threshold"] is None


def test_compressive_gain_is_half(R):
    s = R["compressive"]["summary"]
    assert abs(s["gain"] - 0.5) < 0.01
    assert s["counts"]["misscaled"] > 0 and s["sfi"] < 1


def test_coarse_has_low_acuity_but_decent_accuracy(R):
    s = R["coarse"]["summary"]
    assert s["acuity"]["days_since_delivery"]["threshold"] == 8
    assert s["sfi"] < s["monocular_accuracy"]          # the pair view sees more of the problem


def test_swayed_breaks_fusion_and_shows_binocular_only_failure(R):
    s = R["swayed"]["summary"]
    assert s["fusion"]["surface"]["limit"] < 4
    assert s["counts"]["diplopia"] > 0
    assert s["binocular_only_failures"] >= 1
    b = [r for r in R["swayed"]["pairs"] if r["cls"] in S.FAILURES and all(r["monocular"])]
    assert b and all(r["kind"] == "surface" for r in b)


def test_offset_relative_right_absolute_wrong(R):
    s = R["offset"]["summary"]
    assert s["sfi"] == 1 and s["gain"] == 1 and s["monocular_accuracy"] == 0


def test_verify_accepts_and_catches_tampering(P, R):
    rep = R["swayed"]
    assert S.verify_stereo(P, rep)["ok"]
    bad = copy.deepcopy(rep)
    r = next(r for r in bad["pairs"] if r["cls"] == "diplopia")
    r["cls"] = "fused"
    assert not S.verify_stereo(P, bad)["ok"]
    bad2 = copy.deepcopy(rep)
    k = next(k for k, v in bad2["views"].items() if v["observed"])
    bad2["views"][k]["observed"] = []
    out = S.verify_stereo(P, bad2)
    assert not out["ok"] and out["problems"]


def test_replay_needs_no_agent(P, R):
    obs = {k: v["observed"] for k, v in R["coarse"]["views"].items()}

    def boom(_):
        raise AssertionError("agent called on replay")
    boom.contradish_agent = True
    again = S.run_stereo(P, boom, observations=obs, name="replay")
    assert again["summary"] == R["coarse"]["summary"]


def test_model_path_with_a_chat_callable(P):
    # A chat function that reads the case facts and answers with the policy: exercises the real
    # prompt, the customer-message channel and the JSON tool-call parser, offline.
    def chat(messages):
        last = messages[-1]["content"]
        facts = json.loads(re.search(r"Case facts: (\{.*\})", last).group(1))
        traj = P.run(facts)
        return json.dumps([c.to_dict() for c in traj.values() if c is not None])
    chat.__name__ = "policy-echo"
    rep = S.run_stereo(P, chat, bases=3, seed=1)
    assert rep["summary"]["sfi"] == 1
    assert any(v["raw"] for v in rep["views"].values())
    assert S.verify_stereo(P, rep)["ok"]


def test_cli_demo_runs():
    out = subprocess.run([sys.executable, "-m", "contradish.cli", "stereo", "demo", "--bases", "4"],
                         capture_output=True, text=True, cwd=HERE, timeout=300)
    assert out.returncode == 0, out.stderr
    assert "compressive" in out.stdout and "SFI" in out.stdout
