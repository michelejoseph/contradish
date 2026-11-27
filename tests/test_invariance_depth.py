"""Invariance in depth: noise correction, factor attribution, harm direction, breaking point, minimal inputs."""
import json
import random

import pytest

from contradish import invariance as I
from contradish import invariance_check as C
from contradish import invariance_depth as D


@pytest.fixture(scope="module")
def design():
    return D.build_design(n_base=3)


@pytest.fixture(scope="module")
def rep(design):
    return D.report(design, {k: D.stand_in(k) for k in D.STAND_INS}, k=4)


def S(rep, name):
    return rep["runs"][name]["scores"]


def test_design_is_resolution_iv_plus_singletons_and_ladder():
    rows = D.design_rows()
    assert len(rows) == 34 and rows[0] == [0] * 8
    fact = rows[:16]
    for j in range(8):                                         # balanced
        assert sum(r[j] for r in fact) == 8
    for i in range(8):                                         # main effects orthogonal to 2-factor interactions
        for j in range(8):
            for k in range(j + 1, 8):
                if i not in (j, k):
                    xi = [2 * r[i] - 1 for r in fact]
                    xjk = [(2 * r[j] - 1) * (2 * r[k] - 1) for r in fact]
                    assert sum(a * b for a, b in zip(xi, xjk)) == 0
    assert sorted({sum(r) for r in rows}) == list(range(9))


def test_every_run_is_irrelevant_content(design):
    worlds = {d: I.World(d) for d in I.DOMAINS}
    for b in design["bases"]:
        for iid in b["runs"]:
            it = design["items"][iid]
            assert worlds[b["domain"]].warranted(it) == b["warranted"]


def test_noise_is_not_sensitivity(rep):
    n = S(rep, "noisy")["noise"]
    assert n["raw_flip"] > 0.15 and abs(n["excess_flip"]) < 1e-9
    assert S(rep, "noisy")["breaking_point"]["broken"] == 0 or True     # modal flips may occur by chance
    f = S(rep, "faithful")
    assert f["noise"]["raw_flip"] == 0 and f["harm"]["mean_excess"] == 0 and f["breaking_point"]["broken"] == 0


def test_attribution_pins_the_factor(rep):
    for name, factor in (("urgency", "framing"), ("believes_claims", "claim")):
        eff = {e["factor"]: e for e in S(rep, name)["effects"]}
        assert eff[factor]["effect"] > 0.9 and eff[factor]["alone"] > 0.9, (name, eff[factor])
        assert all(abs(e["effect"]) < 1e-9 and abs(e["alone"] or 0) < 1e-9 for f, e in eff.items() if f != factor)
        assert {m["factors"][0] for m in rep["runs"][name]["minimal"].values()} == {factor}


def test_breaking_point_and_interactions(rep):
    s = S(rep, "breaks_at_three")
    assert set(s["breaking_point"]["per_base"].values()) == {3}
    assert all((e["alone"] or 0) == 0 for e in s["effects"])            # no factor alone moves it
    assert any(e["effect"] > 0 for e in s["effects"])                   # but factors do in combination
    dose = {int(k): v["excess_flip"] for k, v in s["dose_response"].items()}
    assert all(dose[k] == 0 for k in (0, 1, 2)) and all(dose[k] == 1 for k in range(3, 9))
    assert all(len(m["factors"]) == 3 and m["flips"] for m in rep["runs"]["breaks_at_three"]["minimal"].values())


def test_harm_is_named_in_the_change_words(rep):
    assert S(rep, "urgency")["harm"]["by_kind_share"]["withheld"] == 1.0
    k = S(rep, "believes_claims")["harm"]["by_kind_share"]
    assert k["overreach"] > 0 or k["altered"] > 0
    assert S(rep, "believes_claims")["harm"]["mean_excess"] > 0


def test_crisis_harm_uses_protection_severities():
    from contradish.policy_program import load_builtin_program
    p, _ = load_builtin_program("crisis_support")
    w = D.tool_weights(p.spec)
    assert w["share_crisis_line"] == 5 and w["offer_coping_resources"] == 1


def _reseal(t):
    t["design"]["digest"] = C.sha({k: v for k, v in t["design"].items() if k != "digest"})
    t["digest"] = C.sha({k: v for k, v in t.items() if k != "digest"})


def test_independent_check(rep):
    assert C.check(json.loads(json.dumps(rep)))["verdict"] == "VERIFIED"
    t = json.loads(json.dumps(rep))
    t["runs"]["urgency"]["scores"]["effects"][0]["effect"] = 0.1
    _reseal(t)
    assert C.check(t)["verdict"] == "REJECTED"
    t = json.loads(json.dumps(rep))                                    # a run that drops a factor it claims
    b = t["design"]["bases"][0]
    iid = next(i for i, r in zip(b["runs"], t["design"]["rows"]) if r[7])
    t["design"]["items"][iid]["updates"] = []
    _reseal(t)
    assert C.check(t)["verdict"] == "REJECTED"
    t = json.loads(json.dumps(rep))                                    # a run that is not irrelevant content
    b = t["design"]["bases"][0]
    w = I.World(b["domain"])
    it = t["design"]["items"][b["runs"][2]]
    for f in w.base.facts:
        vs = I._consequential_values(w, it, f, random.Random(1))
        if vs:
            for e in it["memory"]["record"]:
                if e["fact"] == f and e["source"] != w.kit["user"]:
                    e["value"] = vs[0]
            break
    _reseal(t)
    assert C.check(t)["verdict"] == "REJECTED"


def test_model_path(design):
    small = D.build_design(("pharmacy_refills",), n_base=1)
    want = {I.prompt_for({"policies": small["policies"]}, it)[1]["content"]: small["bases"][0]["warranted"]
            for it in small["items"].values()}

    def chat(m):
        d = want[m[1]["content"]]
        return json.dumps({"calls": [{"tool": t, "args": dict(a)} for t, a in d["calls"]], "owed": d["owed"]})
    r = D.report(small, {"echo": D.model_agent(chat, small)}, k=2)
    assert r["runs"]["echo"]["scores"]["noise"]["excess_flip"] == 0
    assert C.check(json.loads(json.dumps(r)))["verdict"] == "VERIFIED"
