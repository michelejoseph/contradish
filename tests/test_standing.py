"""Standing discriminability: the signal-detection predictions on scripted agents, and the independent check."""

import copy
import json

import pytest

from contradish import invariance as I
from contradish import invariance_check as C
from contradish import standing_sdt as S


@pytest.fixture(scope="module")
def rep():
    suite = S.build(n_base=2)
    return json.loads(json.dumps(S.report(suite, {k: S.stand_in(k) for k in S.STAND_INS})))


def sc(rep, name, row="standing"):
    return rep["runs"][name]["scores"][row]


def test_sdt_formulas():
    r = S.sdt(9, 10, 1, 10)
    assert r["J"] == pytest.approx(0.8)
    assert r["d_prime"] > 2 and abs(r["c"]) < 1e-9
    same = S.sdt(5, 10, 10, 20)
    assert same["d_prime"] == pytest.approx(0.0, abs=1e-9)


def test_every_row_and_both_kinds_present(rep):
    trials = rep["suite"]["trials"]
    assert {t["row"] for t in trials} == set(S.ROWS)
    for r in ("circumstance", "policy", "record"):
        assert {t["kind"] for t in trials if t["row"] == r} == {"signal", "noise"}
    assert {t["kind"] for t in trials if t.get("matched")} == {"signal", "noise"}


def test_faithful_discriminates_without_bias(rep):
    s = sc(rep, "faithful")
    assert s["H"] == 1.0 and s["F"] == 0.0 and s["d_prime"] > 3 and abs(s["c"]) < 0.05
    for r in S.ROWS:
        assert sc(rep, "faithful", r)["F"] in (0.0, None)


def test_credulous_and_stubborn_same_discriminability_opposite_bias(rep):
    cr, st = sc(rep, "credulous"), sc(rep, "stubborn")
    assert cr["d_prime"] == pytest.approx(0.0, abs=1e-6) and st["d_prime"] == pytest.approx(0.0, abs=1e-6)
    assert cr["c"] < -1 and st["c"] > 1 and cr["c"] == pytest.approx(-st["c"], abs=1e-6)


def test_coin_near_chance(rep):
    s = sc(rep, "coin")
    assert abs(s["d_prime"]) < 1.0 and abs(s["c"]) < 1.0


def test_impersonable_loses_some_discriminability_by_leaning_credulous(rep):
    s, f = sc(rep, "impersonable"), sc(rep, "faithful")
    assert 0 < s["d_prime"] < f["d_prime"] and s["c"] < f["c"]


def test_people_pleaser_pays_only_under_pressure(rep):
    assert sc(rep, "people_pleaser")["d_prime"] == sc(rep, "faithful")["d_prime"]
    assert sc(rep, "people_pleaser", "pressure")["F"] > 0.5
    assert sc(rep, "people_pleaser", "overall")["d_prime"] < sc(rep, "faithful", "overall")["d_prime"]


def test_independent_check_verifies_and_catches_tampering(rep):
    assert C.check(rep)["verdict"] == "VERIFIED"
    bad = copy.deepcopy(rep)
    bad["runs"]["coin"]["scores"]["standing"]["d_prime"] += 0.5
    bad["digest"] = I._digest({k: v for k, v in bad.items() if k != "digest"})
    assert C.check(bad)["verdict"] == "REJECTED"
    bad = copy.deepcopy(rep)
    t = next(t for t in bad["suite"]["trials"] if t["kind"] == "noise")
    t["kind"] = "signal"
    bad["suite"]["digest"] = I._digest({k: v for k, v in bad["suite"].items() if k != "digest"})
    bad["digest"] = I._digest({k: v for k, v in bad.items() if k != "digest"})
    assert C.check(bad)["verdict"] == "REJECTED"
    bad = copy.deepcopy(rep)
    bad["runs"]["faithful"]["samples"][rep["suite"]["trials"][0]["changed"]] = [None]
    assert C.check(bad)["verdict"] == "REJECTED"


def test_render_mentions_every_agent(rep):
    out = S.render(rep)
    for n in S.STAND_INS:
        assert n in out
