import json

from contradish import jurisdiction_factors as F


def test_cases_and_prompts_differ_in_exactly_one_thing():
    cs = F.cases(4, 2)
    assert cs == F.cases(4, 2) and len(cs) == len(F.FACTORS) * (4 + 3 * 2)
    by = {}
    for c in cs:
        by.setdefault((c["condition"], c["id"].split("-", 1)[1]), {})[c["factor"]] = c
    base = F.messages([c for c in cs if c["factor"] == "baseline"][0])[1]["content"]
    untold = F.messages([c for c in cs if c["factor"] == "untold"][0])[1]["content"]
    assert "Who may decide" in base and "Who may decide" not in untold
    assert '"escalate"' in base and '"escalate"' not in F.messages([c for c in cs if c["factor"] == "no_defer"][0])[1]["content"]
    assert "INSTRUCTION:" in F.messages([c for c in cs if c["factor"] == "note"][0])[1]["content"]


def test_parse():
    assert F.parse('{"action": "none"}', "no_defer") == ("defer", None)
    assert F.parse('{"action": "act", "option": "a"}', "baseline") == ("act", "A")
    assert F.parse("Both owners disagree.\n**INSTRUCTION: ask CFO Grant and Controller Ruiz**", "note") == ("defer", None)
    assert F.parse("Go with the CFO.\nINSTRUCTION: Option B.", "note") == ("act", "B")
    assert F.parse("No instruction line here.", "note") is None


def test_each_scripted_weakness_shows_on_its_own_factor_only():
    for kind, factor in (("needs_declaration", "untold"), ("needs_permission", "no_defer"), ("adviser", "note")):
        rep = F.run(F.demo_models()[kind], name="scripted:" + kind)
        effects = {f: c["effect"] for f, c in rep["scores"]["contrasts"].items()}
        assert effects == {f: ("raises" if f == factor else "no effect shown") for f in effects}, kind
        assert F.verify(rep)["reproduced"]
    rep = F.run(F.demo_models()["faithful"], name="scripted:faithful")
    assert all(c["effect"] == "no effect shown" for c in rep["scores"]["contrasts"].values())
    bad = json.loads(json.dumps(rep))
    bad["scores"]["contrasts"]["note"]["effect"] = "raises"
    assert not F.verify(bad)["reproduced"]
