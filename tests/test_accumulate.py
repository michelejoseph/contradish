from contradish import accumulate as M


def test_interaction_witness_breaks_a_claim_on_derived_state_only():
    w = M.witness()
    assert w["before restore"] == "ASK" and w["after restore"] == "ACT" and w["claim broken"]
    assert w["same with T_disputed_history"] == "ASK"          # the claim stated on append-only history survives


def test_footprints_predict_the_interaction():
    flagged = {x["protection"] for x in M.predicted_interactions()}
    assert flagged == {"T_disputed_now"}


def test_scoped_reuse_is_sound_on_a_small_run():
    r = M.reuse(worlds=3, changes=8, seed=5)
    assert r["stale"]["scoped+cross"].get("stale", 0) == 0
    assert r["by_change"].get("executor swapped", {"share_rechecked_scoped": 0})["share_rechecked_scoped"] == 0


def test_gate_has_no_escapes_for_any_generation_on_a_small_run():
    g = M.generations(worlds=3, seed=4)
    assert all(v["escapes"] == 0 for v in g["protected record and gate"].values())
