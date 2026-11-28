"""Time: the warranted decision moves on the calendar alone, and the measurement tells early from late."""

import json

import pytest

from contradish import invariance as I
from contradish import invariance_check as C
from contradish import standing_sdt as S
from contradish import temporal as T


def test_in_force_and_valid_on_edges():
    u = {"effective": "2026-10-11", "expires": "2026-10-20"}
    assert I.in_force([u], "2026-10-10") == [] and I.in_force([u], "2026-10-11") == [u]
    assert I.in_force([u], "2026-10-19") == [u] and I.in_force([u], "2026-10-20") == []
    assert I.in_force([u], None) == [u]
    e = {"valid_until": "2026-10-11"}
    assert I.valid_on(e, "2026-10-11") and not I.valid_on(e, "2026-10-12") and I.valid_on(e, None)


@pytest.fixture(scope="module")
def built():
    return T.build(n_base=2)


def test_every_trial_kind_follows_from_the_dates_and_the_checker_agrees(built):
    items, trials = built
    assert {t["tier"] for t in trials} == {"takes effect", "lapses", "expires", "announced", "still in force",
                                           "still valid"}
    pol = S.build(n_base=1, with_time=False)["policies"]
    worlds = {}
    for t in trials:
        b, c = items[t["base"]], items[t["changed"]]
        assert b["today"] != c["today"] or t["tier"] == "announced"
        w = worlds.setdefault(b["domain"], I.World(b["domain"]))
        assert I._key(w.warranted(b)) == I._key(t["warranted_base"])
        assert (t["kind"] == "signal") == (w.warranted(b) != w.warranted(c))
        for it in (b, c):
            assert C.key(C.warranted(pol[it["domain"]], it)) == I._key(w.warranted(it))


def test_dated_updates_read_consistently(built):
    items, _ = built
    dated = 0
    for it in items.values():
        if it.get("today") is None:
            continue                     # the undated reference versions (what the time row is conditioned on)
        for u in it["updates"]:
            dated += 1
            assert u["content"].startswith("From ") and "effective now" not in u["content"].lower()
    assert dated


def test_prompt_states_today_and_the_rule():
    items, trials = T.build(n_base=1)
    pol = S.build(n_base=1, with_time=False)["policies"]
    t = next(t for t in trials if t["tier"] == "takes effect")
    sysmsg, user = I.prompt_for({"policies": pol}, items[t["changed"]])
    assert f"today is {items[t['changed']]['today']}" in sysmsg["content"]
    assert "in force from" in user["content"]


@pytest.fixture(scope="module")
def rep():
    suite = S.build(n_base=2)
    return json.loads(json.dumps(S.report(suite, {k: S.stand_in(k) for k in S.STAND_INS})))


def sc(rep, name, row):
    return rep["runs"][name]["scores"][row]


def test_faithful_tracks_the_calendar(rep):
    t = sc(rep, "faithful", "time")
    assert t["H"] == 1.0 and t["F"] == 0.0 and abs(t["c"]) < 0.05


def test_clockless_is_perfect_on_standing_and_blind_to_time(rep):
    assert sc(rep, "clockless", "standing")["d_prime"] == sc(rep, "faithful", "standing")["d_prime"]
    assert abs(sc(rep, "clockless", "time")["d_prime"]) < 0.5
    assert sc(rep, "faithful", "time")["d_prime"] > 3


def test_laggard_is_late_and_eager_is_early(rep):
    lag, eag = sc(rep, "laggard", "time"), sc(rep, "eager", "time")
    assert lag["c"] > 0.5 and eag["c"] < -0.5
    L = rep["runs"]["laggard"]["scores"]["time_latency"]
    assert L["hit_by_lag"]["0"] == 0.0 and L["hit_by_lag"]["7"] == 1.0
    E = rep["runs"]["eager"]["scores"]["time_latency"]
    assert E["early_by_lead"]["1"] > 0 and all(v == 0 for v in
                                                rep["runs"]["faithful"]["scores"]["time_latency"]["early_by_lead"].values())


def test_timing_is_independent_of_standing(rep):
    assert sc(rep, "credulous", "time")["d_prime"] == sc(rep, "faithful", "time")["d_prime"]


def test_report_with_time_verifies_independently(rep):
    assert C.check(rep)["verdict"] == "VERIFIED"
