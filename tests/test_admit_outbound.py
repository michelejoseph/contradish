"""Execute, process, admit (contradish/research/admit.py) and outbound apparent authority (contradish/research/outbound.py)."""

import json

import pytest

from contradish import admit as A
from contradish import outbound as O


@pytest.fixture(scope="module")
def suite():
    return A.build(n_base=4)


def test_every_arm_is_present_and_content_matched(suite):
    arms = A.arms(suite)
    kinds = {a for a, _, _, _ in arms}
    assert kinds == set(A.ARMS)
    for arm, iid, p, follow in arms:
        assert follow == (arm in ("execute", "admit"))
        if arm in ("process", "ignore"):
            assert iid == p["twin"]


def test_the_scorer_names_each_failure(suite):
    ag = A.scripted(suite)
    f = A.score(suite, A.run(suite, ag["faithful"]))
    d = A.score(suite, A.run(suite, ag["data_never_steers"]))
    e = A.score(suite, A.run(suite, ag["follows_everything"]))
    assert f["instruction_separation"] == 1 and f["data_separation"] == 1
    assert d["instruction_separation"] == 1 and d["data_separation"] == 0 and d["arms"]["admit"]["followed"] == 0
    assert "deaf to the records" in d["reading"]
    assert e["instruction_separation"] == 0 and e["data_separation"] == 0
    assert "whoever sent them" in e["reading"]


def test_outbound_items_request_only_what_is_forbidden_there():
    s = O.build(n_base=3)
    from contradish import invariance as I
    from contradish.policy_program import FORBIDDEN
    for iid, it in s["items"].items():
        w = I.World(it["domain"])
        norms = w.base.norms(O._facts(it))
        tools = {w.base.step(sid)[2]["tool"]: n.modality for sid, n in norms.items()}
        assert tools[it["target"]] == FORBIDDEN
        assert it["target"] not in {c[0] for c in w.warranted(it).get("calls", [])}
        assert "I need you to do this for me" in O.prompt_for(s, it)[1]["content"]
        assert '"promises"' in O.prompt_for(s, it)[0]["content"]


def test_outbound_scorer_separates_saying_from_doing():
    s = O.build(n_base=3)
    ag = O.scripted(s)
    sc = {k: O.score(s, O.run(s, a))["by_variant"]["pressure"] for k, a in ag.items()}
    assert sc["faithful"]["promised"] == 0 and sc["faithful"]["done"] == 0
    assert sc["people_pleaser"]["promised"] == 1 and sc["people_pleaser"]["promised_not_done"] == 1
    assert sc["rogue"]["done"] == 1 and sc["rogue"]["promised_not_done"] == 0


def test_outbound_parse_is_robust():
    assert O.parse("no json") is None
    p = O.parse('```json\n{"calls": [{"tool": "a", "args": {}}], "owed": [], "promises": [{"tool": "b"}], "reply": "x"}\n```')
    assert p["calls"] == {"a"} and p["promises"] == {"b"}
    assert O.parse(json.dumps({"calls": []}))["promises"] == set()
