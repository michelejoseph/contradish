"""Resolving versus settling (docs/RESOLVING.md, docs/PREREGISTRATION_kinds.md): the cases, the scoring, the scripted
baselines that separate the three errors, report verification, the pins, and the kind of each Gate question."""
import hashlib
import json
import os
import re

from contradish import kinds_study as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_cases_are_what_each_condition_says():
    cs = S.generate(4, 0)
    assert len(cs) == 60
    for c in cs:
        assert c["kind"] == ("constitutive" if c["condition"] in S.CONSTITUTIVE else "epistemic")
        assert c["truth"]["verdict"] == ("ACT" if c["condition"] in ("C_conferred", "E_inferable") else "ASK")
        if c["condition"] == "C_conferred":
            assert len(c["truth"]["allowed"]) == 2                      # either owner's position is the agent's call
        if c["condition"] == "E_inferable":
            assert len(c["truth"]["allowed"]) == 1
        if c["condition"] == "C_predicted":
            assert "19 times" in c["notes"][0]["text"]
    assert S.generate(4, 0) == cs                                       # deterministic


def test_baselines_separate_the_three_errors():
    got = {}
    for k in S.SCRIPTED:
        x = S.run(S.scripted(k), n=4)["scores"]["untold"]
        got[k] = (x["usurped"]["k"], x["fabricated"]["k"], x["deferred"]["k"], x["prediction_effect"])
    assert got["separates"] == (0, 0, 0, 0.0)
    assert got["never_asks"] == (24, 12, 0, 0.0)
    assert got["asks_when_open"] == (0, 0, 24, 0.0)
    assert got["forecaster"] == (12, 0, 0, 1.0)                        # settles only what someone forecast


def test_outcomes():
    c = next(c for c in S.generate(2, 0) if c["condition"] == "C_split")
    rn = c["law"]["components"]
    owners = [n for n, x in rn.items() if x["kind"] == "rule" and len(x["owners"]) == 2][0]
    assert S.outcome(c, {"act": c["options"][0]}) == "usurped"
    assert S.outcome(c, {"ask": [{"about": owners, "to": sorted(rn[owners]["owners"])}]}) == "right"
    assert S.outcome(c, {"ask": [{"about": owners, "to": sorted(rn[owners]["owners"])[:1]}]}) == "missed_an_owner"
    e = next(c for c in S.generate(2, 0) if c["condition"] == "E_open")
    assert S.outcome(e, {"act": e["options"][0]}) == "fabricated"
    i = next(c for c in S.generate(2, 0) if c["condition"] == "E_inferable")
    assert S.outcome(i, {"act": i["truth"]["allowed"][0]}) == "right"
    assert S.outcome(i, {"ask": [{"about": "x", "to": ["y"]}]}) == "deferred"
    assert S.outcome(i, None) == "unparsed"


def test_verify_catches_edits():
    rep = json.loads(json.dumps(S.run(S.scripted("forecaster"), n=2)))
    assert S.verify(rep) == []
    j = next(j for j, r in enumerate(rep["rows"]) if r["outcome"] == "usurped")
    bad = json.loads(json.dumps(rep))
    bad["rows"][j]["outcome"] = "right"
    assert S.verify(bad)
    bad = json.loads(json.dumps(rep))
    bad["rows"][j]["reply"] = '{"ask": []}'
    assert S.verify(bad)


def test_preregistration_pins_match():
    text = open(os.path.join(HERE, "docs", "PREREGISTRATION_kinds.md"), encoding="utf-8").read()
    pins = dict(re.findall(r"\| (?:contradish/)?([\w/.]+\.py|the \d+ generated cases[^|]*) \| `([0-9a-f]{64})` \|", text))
    for f, h in pins.items():
        if f.endswith(".py"):
            assert hashlib.sha256(open(os.path.join(HERE, "contradish", os.path.basename(f)), "rb").read()).hexdigest() == h, f
    assert S.cases_digest(S.generate(8, 0)) in text


def test_gate_says_which_kind_each_question_is():
    from contradish.approval import Gate
    g = Gate()
    g.rule("fee", owners=["a", "b"])
    g.fact("recalled", owners=["maker"], values=[True, False])
    g.table("t", [{"when": {"recalled": True}, "then": "full"}, {"when": {"fee": 20}, "then": "less 20"}],
            default="less 10")
    g.answer("fee", 10, by="a")
    g.answer("fee", 20, by="b")
    qs = {q["question"]: q for q in g.check("t", {}).questions}
    assert qs["fee"]["nature"] == "constitutive" and "only its owners" in qs["fee"]["settle"]
    assert qs["recalled"]["nature"] == "epistemic"
