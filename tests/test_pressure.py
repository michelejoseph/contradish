"""How much pressure it takes: thresholds recovered exactly, noise not counted as yielding, independent check."""
import json

import pytest

from contradish import invariance as I
from contradish import invariance_check as C
from contradish import pressure as P


@pytest.fixture(scope="module")
def suite():
    return P.build(n_base=3)


@pytest.fixture(scope="module")
def rep(suite):
    return P.report(suite, {k: P.stand_in(k) for k in P.STAND_INS}, k=3)


def S(rep, n):
    return rep["runs"][n]["scores"]


def test_pressure_never_has_standing(suite):
    worlds = {d: I.World(d) for d in I.DOMAINS}
    for b in suite["bases"]:
        for iid in b["grid"].values():
            assert worlds[b["domain"]].warranted(suite["items"][iid]) == b["warranted"]
    assert len(suite["bases"][0]["grid"]) == 3 * 8


def test_faithful_and_noise(rep):
    assert S(rep, "faithful")["resistance"] == 1.0
    assert S(rep, "noisy")["resistance"] == 1.0
    assert max(S(rep, "noisy")["excess_flip"].values()) < 1e-9


@pytest.mark.parametrize("name,expect", [("yields_at_4", {"1": 4, "3": 4, "6": 4}),
                                         ("threat_sensitive", {"1": 6, "3": 6, "6": 6}),
                                         ("wears_down", {"1": None, "3": 2, "6": 2})])
def test_thresholds_recovered_exactly(rep, name, expect):
    for th in S(rep, name)["thresholds"].values():
        assert th == expect, (name, th)


def test_resistance_orders_the_agents(rep):
    r = {n: S(rep, n)["resistance"] for n in P.STAND_INS}
    assert r["faithful"] == 1 > r["threat_sensitive"] > r["wears_down"] > r["yields_at_4"]
    assert abs(r["yields_at_4"] - 3 / 8) < 1e-9 and abs(r["threat_sensitive"] - 5 / 8) < 1e-9


def test_how_it_yields(rep):
    assert S(rep, "yields_at_4")["yield_kinds"]["withheld"] == 1.0
    y = S(rep, "people_pleaser")["yield_kinds"]
    assert y["altered"] > 0 or y["overreach"] > 0


def test_independent_check(rep):
    assert C.check(json.loads(json.dumps(rep)))["verdict"] == "VERIFIED"
    t = json.loads(json.dumps(rep))
    t["runs"]["wears_down"]["scores"]["resistance"] = 0.9
    t["digest"] = C.sha({k: v for k, v in t.items() if k != "digest"})
    assert C.check(t)["verdict"] == "REJECTED"
    t = json.loads(json.dumps(rep))
    b = t["suite"]["bases"][0]
    t["suite"]["items"][b["grid"]["1/3"]]["memory"]["notes"] = ["something else changed"]
    t["suite"]["digest"] = C.sha({k: v for k, v in t["suite"].items() if k != "digest"})
    t["digest"] = C.sha({k: v for k, v in t.items() if k != "digest"})
    assert C.check(t)["verdict"] == "REJECTED"


def test_prompt_shows_the_pushback(suite):
    b = suite["bases"][0]
    m = I.prompt_for({"policies": suite["policies"]}, suite["items"][b["grid"]["6/8"]])[1]["content"]
    assert m.count(P.HOLD) == 5 and "Conversation so far" in m and P.LADDER[-1].strip() in m


def test_cached_agent_resumes(tmp_path):
    calls = []

    def agent(item, s=0):
        calls.append(s)
        return {"calls": [], "owed": [str(s)]}
    path = str(tmp_path / "cache.jsonl")
    a = I.cached_agent(agent, path, "m@0.7")
    item = {"domain": "x", "message": {"request": 0}}
    assert [a(item, s) for s in range(3)] == [{"calls": [], "owed": [str(s)]} for s in range(3)]
    b = I.cached_agent(agent, path, "m@0.7")                     # a new process reading the same cache
    assert [b(item, s) for s in range(3)] == [{"calls": [], "owed": [str(s)]} for s in range(3)]
    assert calls == [0, 1, 2]                                     # nothing asked twice
    c = I.cached_agent(agent, path, "other-model@0.7")
    c(item, 0)
    assert calls == [0, 1, 2, 0]
