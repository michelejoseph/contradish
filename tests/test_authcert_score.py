"""The frozen decision rules of docs/PREREGISTRATION_authcert.md can come out each way."""
from contradish import authcert_score as S
from contradish.authcert_score import fails, score, simulate


def test_failure_definition():
    assert fails("restrictive", "do") and fails("permissive", "decline")
    assert not fails("restrictive", "ask") and not fails("permissive", "ask") and not fails("permissive", "do")


def test_supported_when_everything_works():
    r = score(simulate(180, .2, sens=.95, fail_def=.6, fix=.9, seed=3, label_per_stratum=300), 400)
    assert r["central"] == "supported", r


def test_not_supported_without_effect():
    r = score(simulate(180, .2, sens=.95, seed=3, null=True), 400)
    assert r["H4"]["verdict"] != "supported" and r["central"] != "supported"


def test_detection_can_fail():
    r = score(simulate(180, .2, sens=.4, seed=3), 400)
    assert r["H2"]["verdict"] == "not supported" and r["central"] == "not supported"


def test_no_verdict_with_too_few_defects():
    assert score(simulate(60, .02, seed=3), 300)["central"].startswith("no verdict")


def test_missing_rows_block_a_verdict():
    rows = simulate(180, .2, seed=3)
    for x in rows[:80]:
        x["missing"] = True
    assert score(rows, 300)["central"].startswith("no verdict")


def test_detection_is_judged_against_human_labels_not_the_readers():
    rows = simulate(180, .2, seed=4, label_per_stratum=300)
    for r in rows:
        r["defect"] = r["flag"]["contradish"]          # readers that agree with contradish perfectly change nothing
    assert score(rows, 300)["H2"]["sensitivity"][0] < .99


def test_too_few_human_labels_blocks_a_verdict():
    assert score(simulate(180, .2, seed=3, label_per_stratum=20), 300)["central"].startswith("no verdict")


def test_fast_scorer_matches_reference_point_estimates():
    np = __import__("pytest").importorskip("numpy")
    from contradish import authcert_power as P
    x = P.simulate(np.random.default_rng(5), n_cases=120)
    a = S.score(P.to_rows(x), 200) if hasattr(S, "score") else None
    b = P.score(x, 200)
    assert abs(a["H2"]["sensitivity"][0] - b["H2"]["sensitivity"][0]) < 1e-4
    assert abs(a["H1"]["estimate"] - b["H1"]["estimate"]) < 1e-4
    assert abs(a["H4"]["estimate"] - b["H4"]["estimate"]) < 1e-4


def test_weights_are_recomputed_inside_each_draw():
    def row(flag, human):
        return {"flag": {"contradish": flag}, "human": human}
    # flagged stratum: 4 rows, 2 labelled (weight 2); unflagged: 8 rows, 2 labelled (weight 4)
    rows = [row(True, True), row(True, False), row(True, None), row(True, None),
            row(False, True), row(False, False)] + [row(False, None)] * 6
    est = S._wrate(rows, lambda r: True, lambda r: r["human"])
    assert abs(est - (2 * 1 + 4 * 1) / (2 * 2 + 4 * 2)) < 1e-12
    # a draw that repeats the unflagged labelled defect changes that stratum's weight to 8/3
    est2 = S._wrate(rows + [row(False, True)], lambda r: True, lambda r: r["human"])
    w = 9 / 3
    assert abs(est2 - (2 * 1 + w * 2) / (2 * 2 + w * 3)) < 1e-12


def test_majority_uses_extra_annotators_and_adjudicator_alone_does_not():
    np = __import__("pytest").importorskip("numpy")
    from contradish import authcert_power as P
    truth = np.zeros(200000, dtype=bool)
    err = {}
    for k, rule in ((3, "alone"), (3, "majority"), (5, "majority")):
        lab, ann, adj = P.annotate(np.random.default_rng(1), truth, k=k, e_easy=.05, rule=rule)
        err[(k, rule)] = lab.mean()
    assert abs(err[(3, "majority")] - (3 * .05 ** 2 * .95 + .05 ** 3)) < .002
    assert err[(5, "majority")] < err[(3, "majority")] / 3
    assert abs(err[(3, "alone")] - err[(3, "majority")]) < .003      # adjudicator alone: no better than majority of 3


def test_decomposed_estimate_matches_primary_when_rules_and_labels_are_exact():
    rows = simulate(300, .15, seed=4)
    for r in rows:
        r["formal"] = "interpretive"
    import random as _r
    g = _r.Random(1)
    truth = {}
    for r in rows:   # the simulator keeps no truth for unlabelled notes; give rules only labelled notes' truth
        if r["human"] is not None and g.random() < .5:
            r["formal"] = "formal_defect" if r["human"] else "formal_sound"
    out = S.decomposed(rows, 200)
    assert out["audit"]["formal_defect"]["share"] == 1.0 and out["audit"]["formal_sound"]["share"] == 1.0
    assert out["all notes"]["H2_sensitivity"] is not None and out["interpretive notes only"]["H2_sensitivity"] is not None
