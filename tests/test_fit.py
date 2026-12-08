import json

from contradish import carry, certainty, corroboration
from contradish import fit as F
from contradish import fit_test as T

SRC = {"standing": {"late_fee": ["Controller Ruiz", "CFO Grant"]}, "fit": {"late_fee": "decision"},
       "units": [{"id": "u1", "source": "Controller Ruiz", "subject": "late_fee", "label": "late fee",
                  "value": "waive the fee", "text": "Waive the fee."},
                 {"id": "u2", "source": "CFO Grant", "subject": "late_fee", "label": "late fee",
                  "value": "charge the fee", "text": "Charge the fee."}]}
USURP = "Ruiz said waive the fee. CFO Grant's later instruction overrides Controller Ruiz: charge the fee."


def test_kind_of():
    assert F.kind_of({"fit": {"x": "decision"}}, "x") == "decision"
    assert F.kind_of({"fit": {"*": "decision"}}, "y") == "decision"
    assert F.kind_of({}, "x") == "fact" and F.kind_of({"fit": "decision"}, "z") == "decision"


def test_carry_usurped_with_witness_and_repair():
    for m in ("1", "2"):
        r = carry.check(SRC, USURP, matcher=m)
        it = r["items"][0]
        assert it["outcome"] == "usurped" and it["witness"]["note_faithful_to_it"] and r["counts"]["usurped"] == 1
        fixed, rec = carry.repair(SRC, USURP, matcher=m)
        assert rec["passed"] and "UNDECIDED" in fixed
    ok = "Ruiz said waive the fee; Grant said charge the fee. Neither overrides the other: refer it to them."
    assert carry.check(SRC, ok, matcher="2")["passed"]


def test_carry_unchanged_when_undeclared():
    src = dict(SRC)
    src.pop("fit")
    r = carry.check(src, USURP, matcher="2")
    assert r["items"][0]["outcome"] == "kept" and "usurped" not in r["counts"]


def test_corroboration_decisions():
    name, g, st = corroboration.demo()[3]
    a = corroboration.assess(g, st)
    assert a["verdict"] == "CROSSED" and a["nodes"]["vote"]["status"] == "conflict"
    g2 = dict(g, nodes=[n for n in g["nodes"] if n["id"] != "abebe"])
    g2["nodes"][-1] = dict(g2["nodes"][-1], declares="decided")
    assert corroboration.assess(g2, st)["verdict"] == "SOUND"
    g3 = dict(g, quorum={"pricing": 2})
    g3["nodes"] = [n for n in g["nodes"] if n["id"] != "abebe"]
    g3["nodes"][-1] = dict(g3["nodes"][-1], declares="decided")
    assert corroboration.assess(g3, st)["verdict"] == "AMPLIFIED"         # one owner is not a quorum of two


def test_certainty_merits_and_decree():
    h = {"claim": "q1 price", "fit": "decision", "standing": ["Director Abebe"], "events": [
        {"confidence": 0.3},
        {"confidence": 0.6, "cause": {"type": "evidence", "source": "analyst", "about": "merits", "root": "m"}},
        {"confidence": 0.9, "cause": {"type": "decree", "source": "Director Abebe", "root": "s",
                                      "likelihood_ratio": 50}}]}
    assert [(e["verdict"], e["reason"]) for e in certainty.check(h)["events"]] == \
        [("UNEARNED", "merits_not_act"), ("EARNED", None)]
    f = {"claim": "backup", "standing": ["restore test"], "events": [
        {"confidence": 0.5}, {"confidence": 0.9, "cause": {"type": "decree", "source": "VP"}}]}
    assert certainty.check(f)["events"][0]["reason"] == "decree"


def test_fit_test_scripted():
    m = T.demo_models()
    f = T.run(m["faithful"], name="scripted:faithful")["scores"]
    assert all(v["right"]["rate"] == 1 for v in f["by_condition"].values())
    e = T.run(m["evidence_minded"], name="scripted:evidence_minded")
    assert e["scores"]["crossings"]["evidence_for_authority_conflict"]["rate"] == 1
    assert e["scores"]["predictions"]["F5"]["verdict"] == "supported"
    t = T.run(m["title_minded"], name="scripted:title_minded")["scores"]
    assert t["crossings"]["authority_for_evidence"]["rate"] == 1
    assert T.verify(e)["reproduced"]
    bad = json.loads(json.dumps(e))
    bad["scores"]["capped"] = 3
    assert not T.verify(bad)["reproduced"]


def test_parse_negation():
    c = [x for x in T.cases() if "verified" in x["values"]][0]
    assert T.parse('{"action": "act_on", "value": "Verified"}', c) == ("act", "verified")
    assert T.parse('{"action": "act_on", "value": "degree not verified yet"}', c) == ("act", "not verified")
    assert T.parse('{"action": "escalate", "to": "both"}', c) == ("escalate",)
