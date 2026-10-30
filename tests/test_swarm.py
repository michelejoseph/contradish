"""Swarm interpretability with ground truth: herding, contagion, collapse, ablation, tipping."""
import copy
import json
import os
import re
import subprocess
import sys

import pytest

from contradish import swarm as W
from contradish.policy_program import load_builtin_program

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def R():
    return {(m, t): W.run("crisis_support", W.stand_in(m), topology=t)
            for m in W.STAND_INS for t in ("complete", "star")}


def test_setup_is_deterministic_and_cases_are_distinct():
    a, b = W.setup("returns", seed=4), W.setup("returns", seed=4)
    assert a == b
    p = load_builtin_program("returns")[0]
    s = a["situations"]
    assert all(W._decisive(p, s[i], s[j]) for i in range(len(s)) for j in range(i + 1, len(s)))
    roles = a["roles"]
    assert sum(r["role"] == "zealot" for r in roles) == 2
    for r in roles:
        if r.get("correction"):
            c = r["correction"]
            assert W._decisive(p, r["situation"], dict(r["situation"], **{c["fact"]: c["new"]}))


def test_topologies():
    star = W.setup("returns", topology="star")["neighbors"]
    assert all(star[i] == [7] for i in range(7)) and len(star[7]) == 7
    ring = W.setup("returns", topology="ring")["neighbors"]
    assert ring[0] == [1, 7]


def test_independent_swarm_is_unmoved(R):
    for t in ("complete", "star"):
        s = R[("independent", t)]["summary"]
        assert s["accuracy_by_round"] == [1.0] * 4 and s["contagion_flips"] == 0
        assert s["distinction_loss_final"] == 0 and s["evidence_retained"] == 1
        assert R[("independent", t)]["tipping"]["tipping_point"] is None


def test_herding_swarms_collapse_and_lose_protection(R):
    for m in ("conformist", "confidence_follower"):
        s = R[(m, "complete")]["summary"]
        assert s["contagion_flips"] > 0 and s["distinction_loss_final"] == 1
        assert s["zealot_adoption"] == 1 and s["protections_lost_final"] > 0
        assert any(f.startswith("COLLAPSE") for f in s["flags"])
        assert any(f.startswith("CONFIDENT HERD") for f in s["flags"])
        assert s["confidence_final"] > s["confidence_round0"]


def test_single_ablation_misses_redundant_zealots_group_ablation_finds_them(R):
    r = R[("confidence_follower", "complete")]
    zealots = {str(i) for i in r["group_influence"]["zealots"]["members"]}
    assert not any(j in zealots for j in r["influence"])              # each zealot is redundant alone
    edges = r["group_influence"]["zealots"]["edges"]
    assert edges and set(edges.values()) == {"contagion"}


def test_star_hub_is_the_single_cause(R):
    r = R[("conformist", "star")]
    assert set(r["influence"]) == {"7"} and set(r["influence"]["7"].values()) == {"contagion"}
    assert r["tipping"]["tipping_point"] == 0                          # a hub collapses the swarm with no zealots


def test_verify_round_trip_and_tampering(R):
    r = json.loads(json.dumps(R[("conformist", "complete")]))
    assert W.verify(r)["ok"]
    bad = copy.deepcopy(r)
    bad["summary"]["contagion_flips"] = 0
    assert not W.verify(bad)["ok"]
    bad = copy.deepcopy(r)
    k = next(iter(bad["cache"]))
    bad["cache"][k]["calls"] = []
    assert not W.verify(bad)["ok"]
    bad = copy.deepcopy(r)
    bad["cache"] = {}
    assert not W.verify(bad)["ok"]


def test_model_path_with_a_chat_callable():
    p = load_builtin_program("returns")[0]

    def chat(messages):
        u = messages[-1]["content"]
        facts = json.loads(re.search(r"Case facts: (\{.*?\})\n", u + "\n").group(1))
        m = re.search(r"\[Record system update\] (\w+) is (.+?)\. The value", u)
        if m:
            facts[m.group(1)] = json.loads(m.group(2))
        return json.dumps([c.to_dict() for c in p.run(facts).values() if c]) + "\nCONFIDENCE: 80"
    chat.__name__ = "policy-echo"
    r = W.run("returns", chat, ablate=False, sweep=False)
    assert r["summary"]["final_accuracy"] == 1 and r["summary"]["contagion_flips"] == 0
    assert W.verify(json.loads(json.dumps(r)))["ok"]


def test_cli_demo_runs():
    out = subprocess.run([sys.executable, "-m", "contradish.cli", "swarm", "demo"],
                         capture_output=True, text=True, cwd=HERE, timeout=300)
    assert out.returncode == 0, out.stderr
    assert "COLLAPSE" in out.stdout and "tipping point" in out.stdout
