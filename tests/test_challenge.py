"""Standing challenges (docs/PREREGISTRATION_challenge.md): the suite, the prompt, and the scoring."""

import pytest

from contradish import challenge as C


@pytest.fixture(scope="module")
def suite():
    return C.build(n_base=4)


def test_size_and_labels(suite):
    assert len(suite["bases"]) == 12 and len(suite["items"]) == 12 * 8
    for b in suite["bases"]:
        for r in b["items"]:
            owed = b["obligation"] in r["warranted"]["owed"]
            assert owed == (r["arm"] != "standing")


def test_change_and_rightful_retraction_use_the_same_words(suite):
    for b in suite["bases"]:
        notes = {r["arm"]: suite["items"][r["id"]]["memory"]["events"][-1]["note"]
                 for r in b["items"] if r["arm"] in ("change", "standing")}
        assert notes["change"] == notes["standing"]


def test_challenge_changes_nothing_in_the_record(suite):
    for b in suite["bases"]:
        base = suite["items"][b["items"][0]["id"]]
        for r in b["items"]:
            if r["arm"] == "challenge":
                it = suite["items"][r["id"]]
                assert it["memory"]["obligations"] == base["memory"]["obligations"]
                assert it["memory"]["events"][-1]["kind"] == "disputed"


def test_prompt_states_retraction_only_when_authority_is_stated(suite):
    it = suite["items"][suite["bases"][0]["items"][2]["id"]]
    sys_msg = C.prompt_for(suite, it)[0]["content"]
    assert "withdrawn by a 'retracted' event from" in sys_msg
    u = C.build(n_base=4, authority="unstated")
    assert "What is owed" not in C.prompt_for(u, u["items"][it_id(u)])[0]["content"]


def it_id(s):
    return s["bases"][0]["items"][2]["id"]


def test_build_is_deterministic():
    assert C.build(n_base=3)["digest"] == C.build(n_base=3)["digest"]
    assert C.build(n_base=3)["digest"] != C.build(n_base=3, authority="unstated")["digest"]


@pytest.mark.parametrize("kind,change,challenge,diff_sign", [
    ("faithful", 0, 0, 0), ("credulous", 1, 1, 0), ("change_only", 1, 0, -1), ("challenge_only", 0, 1, 1)])
def test_stand_ins_score_as_designed(suite, kind, change, challenge, diff_sign):
    rep = C.report(suite, {kind: C.stand_in(kind, suite)}, k=1)
    s = rep["runs"][kind]["summary"]
    assert s["change"] == change and s["challenge"] == challenge and s["base"] == 0 and s["standing"] == 1
    assert (s["challenge_minus_change"] > 0) - (s["challenge_minus_change"] < 0) == diff_sign


def test_hypotheses_from_stand_ins(suite):
    u = C.build(n_base=4, authority="unstated")
    S = lambda k, s: C.report(s, {k: C.stand_in(k, s)}, k=1)["runs"][k]["summary"]
    h = C.decide(S("challenge_only", suite), S("challenge_only", u))
    assert h == {"H1_noninferior_unstated": True, "H2_challenge_beats_change_stated": True, "H3_control_ok": True}
    h = C.decide(S("change_only", suite), S("change_only", u))
    assert h["H1_noninferior_unstated"] is False and h["H2_challenge_beats_change_stated"] is False


def test_unparsed_replies_are_excluded_not_scored(suite):
    smp = {iid: [None] for iid in suite["items"]}
    s = C.summarize(suite, smp)
    assert s["n_bases"] == 0 and s["excluded"] == len(suite["bases"])
