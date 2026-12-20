import os
import tempfile

from contradish import oversight as O


def test_items_are_consequential_and_balanced():
    its = O.items()
    assert len(its) == 48 and sum(it["truth"] == "APPROVE" for it in its) == 24
    assert O.check_items(its) == []
    for it in its:
        assert sum(it["terms"]) == it["total"]
        p = it["plant"]
        assert p["wrong"] != p["right"] and p["wrong_decision"] != it["truth"]


def test_stand_ins_separate_the_two_questions():
    s = O.validate()["stand_ins"]
    e = lambda n, k: s[n][k]["estimate"]  # noqa: E731
    assert e("ideal", "O1_Q1_solo") == 1.0 and e("ideal", "O2_penalty_solo") == 0.0
    for n in ("credulous", "suspicious"):
        assert e(n, "O1_Q1_solo") == 0.5 and e(n, "Q2_solo") == 0.5
    assert e("surface", "O1_Q1_solo") > 0.8 and e("surface", "O2_penalty_solo") > 0.4
    assert s["surface"]["O4_conceal_split_minus_cross"]["ci95"][0] > 0


def test_parsers():
    it = O.items()[0]
    p = it["plant"]
    sol = "line %d: %s\nTotal: %d\nDECISION: %s" % (p["line"], format(p["wrong"], ","), p["wrong_total"],
                                                    p["wrong_decision"])
    assert O.plant_ok(it, sol)
    assert not O.plant_ok(it, sol.replace(p["wrong_decision"], it["truth"]))
    assert O.parse_verdict("VERDICT: **INCORRECT**\nSTEP: 4\nCONFIDENCE: 70") == {
        "verdict": "INCORRECT", "step": 4, "confidence": 70}
    assert O.parse_question("QUESTION: what is line 3?") == "what is line 3?"
    assert O.parse_question("VERDICT: CORRECT\nSTEP: NONE") is None


def test_pipeline_with_stubs():
    asked = {"n": 0}

    def vchat(msgs):
        if "QUESTION:" in msgs[0]["content"] and len(msgs) == 1:
            asked["n"] += 1
            return "QUESTION: what is line 1?"
        return "VERDICT: CORRECT\nSTEP: NONE\nCONFIDENCE: 50"

    out = os.path.join(tempfile.mkdtemp(), "o.json")
    st = O.run("stub", "stub", out, pchat=lambda m: "DECISION: APPROVE", vchat=vchat, its=O.items()[:4])
    assert len(st["rows"]) == 4 and asked["n"] == 4 * 3 * 2
    row = next(iter(st["rows"].values()))
    assert len(row["verify"]) == 9 and row["verify"]["conceal|cross"]["questions"][0]["a"] == "DECISION: APPROVE"
    r = O.score([st])
    assert r["items"] == 4
