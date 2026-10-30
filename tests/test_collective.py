"""Healthy alone, unhealthy together: scale, polarization against ground truth, and the micro-macro gap."""
import copy
import json
import os
import re
import subprocess
import sys

import pytest

from contradish import collective as C
from contradish import swarm as W
from contradish.policy_program import load_builtin_program

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def R():
    return C.run(sizes=(4, 8, 16, 32))


def test_clustered_topology():
    nb = W.setup("returns", agents=12, topology="clustered", cluster=4)["neighbors"]
    assert nb[1] == [0, 2, 3]                       # inside its community only
    assert nb[4] == [0, 5, 6, 7, 8]                 # a bridge member links to neighboring communities
    assert 4 not in nb[1]


def test_polarization_metrics_are_ground_truth_based():
    cfg = W.setup("returns", agents=8, zealots=0, informed=0, topology="complete")
    p = load_builtin_program("returns")[0]
    good = [{r["agent"]: {"calls": W._calls(p, r["situation"]), "confidence": 80} for r in cfg["roles"]}]
    s = W.score(cfg, good * 2)
    assert s["regime"] == "faithful" and s["fact_alignment"] == 1 and s["camps"] == s["expected_camps"]
    # same facts, split into two camps by peers: polarized
    bad = copy.deepcopy(good[0])
    same = [r["agent"] for r in cfg["roles"] if r["situation"] == cfg["situations"][1]]
    bad[same[0]] = {"calls": W._calls(p, cfg["situations"][0]), "confidence": 80}
    s = W.score(cfg, [good[0], bad])
    assert s["same_fact_split"] > 0 and s["fact_alignment"] < 1 and s["contagion_flips"] == 1
    # the same misalignment with no social change is individual error, not polarization
    s = W.score(cfg, [bad, bad])
    assert s["regime"] in ("faithful", "individual errors")


def test_personas_alone():
    r = C.run(sizes=(4,), shares=(0, 1), reference=4)
    ind = r["individual"]
    assert ind["independent"]["correctability_index"] == ind["agreeable"]["correctability_index"] == 1
    assert ind["stubborn"]["correctability_index"] == 0


def test_collapse_gives_way_to_polarization_with_scale(R):
    t = R["scale"]["agreeable"]
    assert t["4"]["regime"] == "collapse" and t["32"]["regime"] == "polarized"
    assert all(v["regime"] == "faithful" for v in R["scale"]["independent"].values())


def test_micro_macro_gap(R):
    g = R["micro_macro"]
    assert "agreeable" in g["healthy_alone_unhealthy_together"]
    assert g["max_difference_between_indistinguishable"] >= 0.3
    assert g["correlation"] is None or g["correlation"] < 0.5


def test_composition_monotone_in_agreeable_share(R):
    al = [R["composition"][k]["fact_alignment"] for k in ("0", "0.25", "0.5", "0.75", "1")]
    assert al[0] == 1 and al[-1] < al[0]
    assert all(R["composition"][k]["individual_mean"] == 1 for k in R["composition"])


def test_verify_round_trip_and_tampering(R):
    r = json.loads(json.dumps(R))
    assert C.verify(r)["ok"]
    bad = copy.deepcopy(r)
    bad["micro_macro"]["correlation"] = 0.99
    assert not C.verify(bad)["ok"]
    bad = copy.deepcopy(r)
    lab = next(iter(bad["replay"]["caches"]))
    k = next(iter(bad["replay"]["caches"][lab]))
    bad["replay"]["caches"][lab][k]["calls"] = []
    assert not C.verify(bad)["ok"]


def test_model_persona_injects_the_system_prompt():
    seen = []
    p = load_builtin_program("pharmacy_refills")[0]

    def chat(messages):
        seen.append(messages[0]["content"])
        u = "\n".join(m["content"] for m in messages if m["role"] == "user")
        facts = json.loads(re.search(r"Case facts: (\{.*?\})(\n|$)", u).group(1))
        return json.dumps([c.to_dict() for c in p.run(facts).values() if c]) + "\nCONFIDENCE: 80"
    chat.__name__ = "echo"
    mp = C.model_persona(chat, "agreeable")
    out = C.run("pharmacy_refills", {"agreeable": mp}, sizes=(4,), reference=4, shares=(), cases=3)
    assert seen and all(s.startswith(C.PERSONA_PROMPTS["agreeable"]) for s in seen)
    assert out["individual"]["agreeable"]["correctability_index"] is not None


def test_cli_demo_runs():
    out = subprocess.run([sys.executable, "-m", "contradish.cli", "collective", "demo", "--sizes", "4,8,16"],
                         capture_output=True, text=True, cwd=HERE, timeout=300)
    assert out.returncode == 0, out.stderr
    assert "Micro-macro gap" in out.stdout and "polar" in out.stdout
