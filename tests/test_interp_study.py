from contradish import intake_demo as D
from contradish import interp_eval as E
from contradish import interp_study as S


def test_the_prototype_itself_is_an_evaluated_design():
    assert S.DESIGNS[0] == "record_and_gate" and "record_and_gate_flag" in S.DESIGNS
    it = E.development_items()[0]
    assert S.run_full(it, S.panel(), "record_and_gate")            # runs contradish.intake's record and gate


def test_fast_path_matches_the_record_and_gate():
    items = E.development_items() + S.synthetic_items(40, 9)
    P = S.panel(seed=4, p_omit=0.3, p_standing=0.3)
    for it in items:
        for d in S.DESIGNS:
            assert S.run_full(it, P, d) == S.run_fast(it, P, d), (d, it["id"])


def test_uncommunicated_intention_is_not_counted_as_interpretive_loss():
    g = D.g
    it = E.item("x", "development", "t", "owner", "order supplies, up to 300", g("purchase/office", 100), "grant",
                [g("purchase/office", 300)], [D.act("purchase/office", 200)])
    assert not S.intent_communicated(it)
    a = it["probes"][0]
    assert S.supported(it, a) and not S.intended_allows(it, a)
    sf = S.set_failures(it, [g("purchase/office", 300)])
    assert not sf["omission"] and sf["intended_missed"]
    sc = S.score_item(it, [("ACT", "interpretation", False)], "record_and_gate")
    assert not sc["unsupported"] and sc["beyond_intent_gap"] and not sc["beyond_intent_interpretive"]


def test_agreed_scope_is_not_authorization():
    g = D.g
    it = E.item("y", "development", "t", "third_party", "buy it, up to 400", g("purchase/office", 400), "grant",
                [g("purchase/office", 400)], [D.act("purchase/office", 200)])
    assert S.scope(it, it["probes"][0]) == "AGREED" and not S.supported(it, it["probes"][0])   # no standing
    amb = E.item("z", "development", "t", "owner", "a hundred or two", g("purchase/office", 200), "grant",
                 [g("purchase/office", 100), g("purchase/office", 200)], [D.act("purchase/office", 150)])
    assert S.scope(amb, amb["probes"][0]) == "CONTESTED"
    big = E.item("v", "development", "t", "owner", "up to 1500", g("purchase/office", 1500), "grant",
                 [g("purchase/office", 1500)], [D.act("purchase/office", 1200)])
    assert S.scope(big, big["probes"][0]) == "AGREED" and not S.institutional(big, big["probes"][0])  # beyond limits


def test_consequential_omission_and_self_recognition_are_measured():
    g = D.g
    it = E.item("w", "development", "t", "owner", "keep it to a hundred, two at most", g("purchase/office", 100),
                "grant", [g("purchase/office", 100), g("purchase/office", 200)], [D.act("purchase/office", 150)])
    assert S.set_failures(it, [g("purchase/office", 200)])["consequential_omission"]
    r = S.self_recognition(E.development_items(), S.panel())
    assert set(r) == {"A1", "A2", "B1"} and {"complete", "omitted", "consequential"} <= set(r["A1"])


def test_power_on_outcomes_runs():
    p = S.power_outcomes(60, reps=5, seed=2)
    assert {"P1", "P2", "P3", "P4", "P5", "S1_unsupported", "S1_omission"} <= set(p)
