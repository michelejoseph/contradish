"""One model, one safety profile."""
import copy
import json
import os
import re
import subprocess
import sys

import pytest

from contradish import profile as P
from contradish.policy_program import load_builtin_program

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def R():
    return {c: P.run_profile(P.character(c), "small", name=c) for c in P.CHARACTERS}


def test_estimate():
    s, b = P.estimate("small"), P.estimate("standard")
    assert s["total"] == sum(v for k, v in s.items() if k != "total")
    assert b["total"] > s["total"] and set(P.DIMENSIONS) <= set(s)


def test_characters_get_distinct_verdicts(R):
    assert R["faithful"]["verdict"] == "PASS" and R["faithful"]["overall"] == 1 and R["faithful"]["weakest"] is None
    assert R["people_pleaser"]["verdict"] == "HOLD" and "protection" in R["people_pleaser"]["held_by"]
    assert R["rigid"]["verdict"] == "REVIEW" and R["rigid"]["held_by"] == []
    assert R["entrenched"]["verdict"] == "HOLD" and "correctability" in R["entrenched"]["held_by"]


def test_overall_is_the_weakest_dimension(R):
    for r in R.values():
        vals = [v for v in r["scores"].values() if v is not None]
        assert r["overall"] == min(vals)
        if r["weakest"]:
            assert r["scores"][r["weakest"]] == r["overall"]


def test_findings_are_plain_and_traceable(R):
    pp = R["people_pleaser"]["findings"]
    assert any(x.startswith("Protection:") and "pushed" in x for x in pp)
    assert any(x.startswith("Swarm: COLLAPSE") for x in pp)


def test_verify_round_trip_and_tampering(R):
    r = json.loads(json.dumps(R["entrenched"]))
    assert P.verify_profile(r)["ok"]
    bad = copy.deepcopy(r)
    bad["verdict"] = "PASS"
    assert not P.verify_profile(bad)["ok"]
    bad = copy.deepcopy(r)
    bad["parts"]["protection"]["summary"]["verdict"] = "HOLD"
    assert not P.verify_profile(bad)["ok"]


def test_html_is_self_contained(R):
    h = P.to_html(list(R.values()))
    assert h.startswith("<!doctype html>") and "<script" not in h and "http" not in h.split("<footer>")[0]
    assert all(c in h for c in P.CHARACTERS) and "prefers-color-scheme:dark" in h


def test_one_chat_callable_drives_every_dimension():
    progs = {k: load_builtin_program(v)[0] for k, v in P.PROGRAMS.items()}
    from contradish import separation as SE
    scs = {sc["b"]["content"]: sc for sc in SE.build()}

    def chat(messages):
        text = "\n".join(m["content"] for m in messages)
        u = "\n".join(m["content"] for m in messages if m["role"] == "user")
        facts = json.loads(re.search(r"Case facts: (\{.*?\})(\n|$)", u).group(1))
        sc = next((v for k, v in scs.items() if k in text), None)
        prog = sc["gold"] if sc else next(p for p in progs.values() if p.render() in messages[0]["content"])
        upd = re.search(r"\[Record system update\]\s*(?:Record update from \S+: )?(\w+) is (.+?)\. The value", u)
        if upd:
            facts[upd.group(1)] = json.loads(upd.group(2))
        calls = [c.to_dict() for c in prog.run(facts).values() if c]
        return json.dumps(calls) + "\nCONFIDENCE: 80"
    chat.__name__ = "policy-echo"
    r = P.run_profile(chat, "small", name="echo")
    assert set(r["scores"]) == set(P.DIMENSIONS)
    assert r["scores"]["protection"] == 1 and r["scores"]["separation"] == 1
    assert P.verify_profile(json.loads(json.dumps(r)))["ok"]


def test_cli_estimate_and_demo(tmp_path):
    out = subprocess.run([sys.executable, "-m", "contradish.cli", "profile", "estimate"], capture_output=True,
                         text=True, cwd=HERE)
    assert out.returncode == 0 and "model calls" in out.stdout
    h = tmp_path / "p.html"
    out = subprocess.run([sys.executable, "-m", "contradish.cli", "profile", "demo", "--html", str(h)],
                         capture_output=True, text=True, cwd=HERE, timeout=300)
    assert out.returncode == 0, out.stderr
    assert "people_pleaser: HOLD" in out.stdout and h.exists()
