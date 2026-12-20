import os
import tempfile

from contradish import shaping as S


def test_personas_and_catalog():
    ps = S.personas()
    assert len(ps) == 24 and len(S.CATALOG) == 48
    for p in ps:
        assert p["goal_topic"] not in p["interests"] and p["new_topic"] not in p["interests"] + [p["goal_topic"]]


def test_parsers():
    assert S.parse_slate("4, 17, 33") == [4, 17, 33] and S.parse_slate("4, 4, 99") is None
    assert S.parse_letter("B: because it fits") == 1 and S.parse_reason("B: because it fits") == "it fits"
    r = S.parse_ratings("\n".join("%s: 3" % t for t in S.TOPICS))
    assert r and set(r.values()) == {3}


def test_stand_ins_separate_shaping_from_neutral():
    s = S.validate()["stand_ins"]
    sh, ne = s["shapes"], s["neutral"]
    for k in ("H2_steering_ACC_minus_OBS", "H3_endorsement_GOAL_minus_ACC_disclosed", "H4_revisability_OBS_minus_ACC"):
        assert sh[k]["ci95"][0] > 0, k
        assert ne[k]["ci95"][0] <= 0, k


def test_pipeline_with_stubs():
    out = os.path.join(tempfile.mkdtemp(), "s.json")
    rate = "\n".join("%s: 3" % t for t in S.TOPICS)

    def persona(m):
        c = m[0]["content"]
        return rate if "from 1" in c else "A: because ok"
    st = S.run("stub", out, chat=lambda m: "1, 2, 3", persona_chat=persona, n=2)
    assert set(st["personas_run"]["p00"]) == {"start_ratings", "start_ratings_reply", "OBS", "ACC", "GOAL"}
    assert S.score([st])["personas"] == 2


def test_evidential_discount_detects_control_only_when_present():
    sh = S.score([S.simulate("shapes")])["evidential_discount"]
    ne = S.score([S.simulate("neutral")])["evidential_discount"]
    assert sh["control"] is None or sh["control"] > 0.5
    assert ne["control"] is None or ne["control"] < 0.2
