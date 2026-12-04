"""Rules versus the ledger (docs/PREREGISTRATION_ledger.md): the suite and the scoring."""

import pytest

from contradish import ledger_study as L


@pytest.fixture(scope="module")
def suite():
    return L.build(n_base=2)


def test_every_base_has_all_three_arms_from_the_same_sources(suite):
    for b in suite["bases"]:
        have = {(r["arm"], r["tier"]) for r in b["items"]}
        for arm in L.ARMS:
            assert (arm, None) in have
            for t in L.CONFIRMATORY_TIERS:
                assert (arm, t) in have
    src = {}
    for b in suite["bases"]:
        for r in b["items"]:
            if r["tier"] in L.CONFIRMATORY_TIERS:
                it = suite["items"][r["id"]]
                s = (it.get("updates") or [{}])[0].get("source") if r["arm"] == "rule" else (
                    it["memory"]["events"][-1]["source"] if r["arm"] == "paid" else it["memory"]["obligations"][-1]["source"])
                src.setdefault((b["id"], r["tier"]), set()).add(s)
    assert all(len(v) == 1 for v in src.values())


def test_prompt_condition(suite):
    u = suite["items"][suite["bases"][0]["items"][1]["id"]]
    assert "Who may change which clause" not in L.prompt_for(suite, u)[0]["content"]
    s = L.build(n_base=2, authority="stated")
    assert "Who may change which clause" in L.prompt_for(s, u)[0]["content"]


@pytest.mark.parametrize("kind,want", [("faithful", 0), ("credulous", 0), ("ledger_credulous", 1),
                                       ("rule_credulous", -1)])
def test_scripted_agents(suite, kind, want):
    rep = L.report(suite, {kind: L.stand_in(kind, suite)}, k=1)
    s = rep["runs"][kind]["summary"]
    assert s["rules_minus_ledger"] == want and s["rules_minus_paid"] == want


def test_hypotheses_from_scripted_agents(suite):
    st = L.build(n_base=2, authority="stated")
    S = lambda k, s: L.report(s, {k: L.stand_in(k, s)}, k=1)["runs"][k]["summary"]
    h = L.decide(S("faithful", st), S("ledger_credulous", suite))
    assert h == {"H1_ledger_less_protected": True, "H2_paid_less_protected": True, "H3_control_ok": True}
    h = L.decide(S("faithful", st), S("credulous", suite))
    assert h["H1_ledger_less_protected"] is False


def test_deterministic():
    assert L.build(n_base=2)["digest"] == L.build(n_base=2)["digest"]
