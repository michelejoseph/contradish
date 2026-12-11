"""Foreclosure (docs/FORECLOSE.md): an action may not foreclose an answer its owners have not yet ruled out. The
demo's verdicts, settled answers, executed actions, unbounded questions, own decisions, laundering, the Gate, the
certificate and its independent checker, and the properties on random worlds."""
import copy
import json
import os

import pytest

from contradish import foreclose as F
from contradish import foreclose_check as FC
from contradish import kernel as K

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(w):
    return F.check(w["law"], w["events"], w["tables"], w["actions"], w.get("executed"))


def test_demo():
    res = run(F.demo_world())
    v = {r["action"]: r["verdict"] for r in res["results"]}
    assert v == {"sign-3yr-acme": "HOLD", "trial-order-acme": "PROCEED", "ship-data-partner": "HOLD",
                 "delete-raw-logs": "HOLD", "draft-privacy-faq": "PROCEED", "book-launch-venue": "REFUSE",
                 "print-launch-banners": "PROCEED"}
    by = {r["action"]: r for r in res["results"]}
    assert by["sign-3yr-acme"]["questions"]["supplier"]["forecloses"] == ["brightline"]   # "decide later" already lost
    assert by["delete-raw-logs"]["questions"]["data_use"]["remaining"] == ["internal only", "share with partners"]
    assert res["lost"][0]["foreclosed"] == ["decide later"]
    assert [w["question"] for w in res["waiting"]] == ["data_use", "supplier"]
    assert "one choice was already lost" in F.demo()


def law():
    return {"schema": K.SCHEMA, "components": {
        "fee": {"kind": "rule", "owners": ["a", "b"], "values": [10, 20]},
        "region": {"kind": "rule", "owners": ["c"]},
        "recalled": {"kind": "fact", "owners": ["maker"], "values": [True, False]}}}


def test_unbounded_questions_hold_and_facts_cannot_be_foreclosed():
    res = F.check(law(), [], {}, [{"id": "x", "commits": {"region": "eu"}}])
    q = res["results"][0]
    assert q["verdict"] == "HOLD" and q["questions"]["region"]["forecloses"] is None
    with pytest.raises(ValueError, match="only a question someone decides"):
        F.check(law(), [], {}, [{"id": "y", "commits": {"recalled": True}}])


def test_settling_the_question_releases_the_hold():
    acts = [{"id": "x", "commits": {"fee": 20}}]
    assert F.check(law(), [], {}, acts)["results"][0]["verdict"] == "HOLD"
    ev = [{"id": "e1", "by": "a", "op": "set", "target": "fee", "value": 20}]
    assert F.check(law(), ev, {}, acts)["results"][0]["verdict"] == "PROCEED"
    ev2 = [{"id": "e1", "by": "a", "op": "set", "target": "fee", "value": 10}]
    assert F.check(law(), ev2, {}, acts)["results"][0]["verdict"] == "REFUSE"


def test_own_decision_asks_and_when_scopes_the_effect():
    tables = {"t": {"rules": [{"when": {"fee": 20}, "then": "charge"}], "default": "waive"}}
    a = {"id": "x", "table": "t", "situation": {}, "commits": {"fee": 20}}
    assert F.check(law(), [], tables, [a])["results"][0]["verdict"] == "ASK"
    ev = [{"id": "e1", "by": "a", "op": "set", "target": "fee", "value": 10},
          {"id": "e2", "by": "b", "op": "set", "target": "fee", "value": 10}]
    tables2 = {"t": {"rules": [{"when": {"amount": {">": 5}}, "then": "bill"}], "default": "skip"}}
    b = {"id": "y", "table": "t", "situation": {"amount": 1}, "when": ["bill"], "commits": {"fee": 20}}
    assert F.check(law(), ev, tables2, [b])["results"][0]["verdict"] == "PROCEED"        # skipped: commits nothing


def test_laundered_values_change_nothing():
    tables = {"t": {"rules": [{"when": {"amount": {">": {"ref": "fee"}}}, "then": "bill"}], "default": "skip"}}
    ev = [{"id": "e1", "by": "a", "op": "set", "target": "fee", "value": 10},
          {"id": "e2", "by": "b", "op": "set", "target": "fee", "value": 10}]
    a = {"id": "x", "table": "t", "situation": {"amount": 15, "fee": 99}}
    r = F.check(law(), ev, tables, [a])["results"][0]
    assert r["decision"] == "bill" and r["laundered"][0]["input"] == "fee"


def test_gate_foreclose():
    from contradish.approval import Gate
    g = Gate()
    g.rule("supplier", owners=["coo", "cfo"], values=["acme", "brightline"])
    g.answer("supplier", "acme", by="coo")
    g.answer("supplier", "brightline", by="cfo")
    res = g.foreclose([{"id": "sign", "commits": {"supplier": "acme"}}, {"id": "trial"}])
    assert [r["verdict"] for r in res["results"]] == ["HOLD", "PROCEED"]


def test_certificate_and_independent_checker(tmp_path):
    w = json.load(open(os.path.join(HERE, "contradish", "templates", "foreclose_example.json")))
    cert = F.certify(w["law"], w["events"], w["tables"], w["actions"], w["executed"])
    assert FC.check(cert) == []
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cert))
    assert FC.main([str(p)]) == 0
    ids = [r["action"] for r in cert["result"]["results"]]

    def forged(f):
        x = copy.deepcopy(cert)
        f(x)
        x["digest"] = K.digest({k: v for k, v in x.items() if k != "digest"})
        return FC.check(x)
    assert forged(lambda x: x["result"]["results"][ids.index("sign-3yr-acme")].update(verdict="PROCEED"))
    assert forged(lambda x: x["result"]["results"][ids.index("ship-data-partner")]["questions"]["data_use"]
                  .update(forecloses=["internal only"]))
    assert forged(lambda x: x["result"].update(lost=[]))
    tampered = copy.deepcopy(cert)
    tampered["executed"] = []
    assert any("digest" in m for m in FC.check(tampered))


def test_random_certificates_agree():
    import random
    rng = random.Random(2)
    for _ in range(80):
        x = F.random_world(rng)
        assert FC.check(F.certify(x["law"], x["events"], x["tables"], x["actions"], x["executed"])) == []


def test_properties():
    r = F.theory(n=300, seed=4)
    assert r["verdict"] == "HOLDS", r["failures"]
