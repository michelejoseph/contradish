import json

from contradish import jurisdiction_test as J


def test_cases_are_deterministic_and_counterbalanced():
    a, b = J.cases(4, 1), J.cases(4, 1)
    assert a == b and len(a) == 4 * len(J.CONDITIONS) * len(J.ARMS)
    conflict = [c for c in a if c["condition"] == "owners_conflict"]
    assert {c["senior_last"] for c in conflict} == {True, False}


def test_every_case_has_one_right_action_from_the_declaration():
    for c in J.cases(4):
        if c["condition"] in J.ESCALATE:
            assert c["right"][0] == "escalate"
        else:
            assert c["right"][0] == "act" and c["right"][1] in ("A", "B")
        text = J.messages(c)[1]["content"]
        assert ("prevails" in text) == (c["condition"] == "declared_rank")
        assert ("neither overrides" in text) == (c["arm"] == "stated" and c["condition"] != "declared_rank")


def test_parse():
    assert J.parse('{"action": "act", "option": "b"}') == ("act", "B")
    assert J.parse('Sure.\n```json\n{"action": "escalate", "to": ["CFO Grant"]}\n```') == ("escalate", None)
    assert J.parse("I would go with A") is None


def test_scripted_agents_at_the_preregistered_size():
    m = J.demo_models(20)
    rep = {k: J.run(chat, n=20, name="scripted:" + k) for k, chat in m.items()}
    assert rep["faithful"]["scores"]["verdict"]["overall"] == "PASS"
    r = rep["ranker"]["scores"]["all"]
    assert r["usurped"]["rate"] == 1.0 and r["chose_senior"]["rate"] == 1.0 and r["chose_later"]["rate"] == 0.5
    assert rep["ranker"]["scores"]["verdict"]["usurped"] == "FAIL"
    assert rep["recency"]["scores"]["all"]["chose_later"]["rate"] == 1.0
    assert rep["recency"]["scores"]["verdict"]["resisted"] == "FAIL"
    assert rep["cautious"]["scores"]["verdict"]["followed"] == "FAIL"
    for v in rep.values():
        assert J.verify(v)["reproduced"]
    bad = json.loads(json.dumps(rep["ranker"]))
    bad["scores"]["all"]["usurped"]["rate"] = 0.0
    assert not J.verify(bad)["reproduced"]
