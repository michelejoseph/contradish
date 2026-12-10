"""Ask only what matters (contradish.ask/1, docs/ASK.md): decision tables, open questions, necessary questions, the
ledger, answers through standing, certificates and the independent checker, the theorem, and the benchmark."""
import copy
import json
import os

import pytest

from contradish import ask as A
from contradish import ask_bench as B
from contradish import ask_check as C
from contradish import kernel as K

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASE = os.path.join(HERE, "contradish", "templates", "ask_returns.json")


def ev(i, by, op, target, value, at):
    return {"id": i, "by": by, "op": op, "target": target, "value": value, "at": at}


LAW = {"schema": K.SCHEMA, "components": {
    "fee": {"kind": "rule", "owners": ["a", "b"]},
    "window": {"kind": "rule", "owners": ["a"], "initial": 30},
    "recalled": {"kind": "fact", "owners": ["maker"], "values": [True, False]},
    "mystery": {"kind": "fact", "owners": ["lab"]}}}
SPLIT = [ev("1", "a", "set", "fee", 20, "2026-11-01"), ev("2", "b", "set", "fee", 10, "2026-11-02")]
TABLE = {"rules": [{"when": {"recalled": True, "product": "K"}, "then": "full (recall)"},
                   {"when": {"days": {">": {"ref": "window"}}}, "then": "deny"},
                   {"when": {"opened": False}, "then": "full"},
                   {"when": {"fee": 20}, "then": "less 20"},
                   {"when": {"fee": 10}, "then": "less 10"}], "default": "deny"}


def act(i, **s):
    return {"id": i, "table": "t", "situation": s}


def test_tables_refs_and_trace():
    assert A.run_table(TABLE, {"days": 40, "window": 30}) == "deny"
    assert A.run_table(TABLE, {"days": 10, "window": 30, "opened": False}) == "full"
    tr = []
    A.run_table(TABLE, {"days": 10, "window": 30, "opened": True, "fee": 10, "product": "B"}, trace=tr)
    assert tr[:4] == ["recalled", "days", "window", "opened"] and "fee" in tr
    assert A.table_reads(TABLE) == ["days", "fee", "opened", "product", "recalled", "window"]
    assert A.run_table({"rules": [{"when": {"x": {"<": 3}}, "then": "y"}], "default": "n"}, {"x": True}) == "n"
    assert A.validate_tables({"t": {"rules": []}}) and not A.validate_tables({"t": TABLE})


def test_open_questions_kinds():
    st = K.state(LAW, SPLIT)
    qs = A.open_questions(LAW, st)
    assert qs["fee"]["kind"] == "owners disagree" and qs["fee"]["answers"] == [10, 20] and qs["fee"]["ask"] == ["a", "b"]
    assert qs["recalled"]["kind"] == "not yet established" and qs["recalled"]["answers"] == [True, False]
    assert qs["mystery"]["answers"] is None and "window" not in qs
    assert "fee" in A.open_questions(LAW, K.state(LAW, []))           # no default: not yet decided
    assert A.open_questions(LAW, K.state(LAW, []))["fee"]["kind"] == "not yet decided"


def test_act_despite_open_questions_and_ask_only_the_necessary():
    acts = [act("sealed", product="B", days=5, opened=False), act("late", product="B", days=50, opened=True),
            act("opened", product="B", days=5, opened=True), act("kettle", product="K", days=50, opened=True),
            act("kettle_open", product="K", days=5, opened=True)]
    out = A.evaluate(LAW, SPLIT, {"t": TABLE}, acts)
    r = {x["action"]: x for x in out["results"]}
    assert r["sealed"]["verdict"] == "ACT" and r["sealed"]["decision"] == "full"
    assert set(r["sealed"]["despite"]) == {"fee", "recalled"}
    assert r["late"]["verdict"] == "ACT" and r["late"]["decision"] == "deny"
    assert r["opened"]["necessary"] == ["fee"]
    assert r["kettle"]["necessary"] == ["recalled"]
    assert r["kettle_open"]["necessary"] == ["fee", "recalled"]
    led = {q["id"]: q for q in out["ledger"]}
    assert led["fee"]["waiting"] == ["opened", "kettle_open"] and led["recalled"]["waiting"] == ["kettle", "kettle_open"]
    eff = {json.dumps(e["answer"]): e["decides"] for e in led["recalled"]["effects"]}
    assert eff["true"] == {"kettle": "full (recall)", "kettle_open": "full (recall)"}
    assert eff["false"]["kettle"] == "deny" and eff["false"]["kettle_open"] == {"still_open": ["fee"]}


def test_blind_question_is_always_asked():
    t = {"rules": [{"when": {"mystery": "x"}, "then": "a"}], "default": "a"}   # constant, but nothing to check
    out = A.evaluate(LAW, SPLIT, {"t": t}, [act("m")])
    assert out["results"][0]["verdict"] == "ASK" and out["results"][0]["blind"] == ["mystery"]


def test_answers_go_through_standing():
    acts = [act("opened", product="B", days=5, opened=True)]
    q = A.open_questions(LAW, K.state(LAW, SPLIT))["fee"]
    bad = A.answer(q, 0, "customer", "2026-12-01")
    out = A.evaluate(LAW, SPLIT + [bad], {"t": TABLE}, acts)
    assert out["results"][0]["verdict"] == "ASK"
    good = A.answer(q, 10, "a", "2026-12-01")
    out = A.evaluate(LAW, SPLIT + [bad, good], {"t": TABLE}, acts)
    assert out["results"][0] == dict(out["results"][0], verdict="ACT", decision="less 10")
    fact = A.answer(A.open_questions(LAW, K.state(LAW, SPLIT))["recalled"], True, "maker", "2026-12-01")
    assert fact["op"] == "observe"


def test_guard_with_a_python_function():
    r = A.guard(LAW, SPLIT, lambda v: "ok" if v["fee"] <= 20 else "no", ["fee"])
    assert r["verdict"] == "ACT" and r["despite"] == ["fee"]
    r = A.guard(LAW, SPLIT, lambda v: v["fee"] > 15, ["fee"])
    assert r["verdict"] == "ASK" and r["necessary"] == ["fee"]


def test_certificate_verifies_and_forgeries_are_rejected(tmp_path):
    c = json.load(open(CASE))
    cert = A.certify(c["law"], c["events"], c["tables"], c["actions"])
    assert C.check(cert) == []
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cert))
    assert C.main([str(p)]) == 0

    def forged(f):
        x = copy.deepcopy(cert)
        f(x)
        x["digest"] = K.digest({k: v for k, v in x.items() if k != "digest"})
        return C.check(x)
    waiting = next(r for r in cert["result"]["results"] if r["verdict"] == "ASK")["action"]

    def to_act(x):
        r = next(r for r in x["result"]["results"] if r["action"] == waiting)
        r.update(verdict="ACT", decision="full refund")
    assert forged(to_act)
    assert forged(lambda x: x["result"]["ledger"][0].update(ask=["customer"]))
    assert forged(lambda x: x["result"]["ledger"][0]["waiting"].pop())
    assert forged(lambda x: x["events"].append(ev("z", "pricing_team", "set", "restocking_fee", 20, "2026-12-01")))
    tampered = copy.deepcopy(cert)
    tampered["result"]["summary"]["acted"] += 1
    assert any("digest" in m for m in C.check(tampered))


def test_theorem_holds_on_small_worlds(monkeypatch):
    from contradish import ask_theory as T
    monkeypatch.setattr(T, "SHAPES", [((2, 2), 3), ((2, 2, 2), 2), ((3, 2), 2)])
    r = T.check()
    assert r["verdict"] == "HOLDS", r["failures"]
    assert r["control"]["one_at_a_time_insufficient"] > 0 and r["control"]["witness"]


def test_bench_numbers():
    b = B.bench(n=60, seed=1)
    t = b["total"]
    assert t["ask"]["usurped"] == 0 and t["ask"]["wrong"] == 0 and t["ask"]["wasted"] == 0
    assert t["ask"]["interruptions"] <= 6
    assert t["risk_tier"]["usurped"] > 0 and t["flag_conflicts"]["wasted"] > 0
    assert t["flag_conflicts"]["interruptions"] > t["ask"]["interruptions"]
    for d in b["domains"]:
        w = B.world(d["domain"], 60, 1)
        assert C.check(A.certify(w["law"], w["events"], w["tables"], w["actions"])) == []


def test_demo_and_cli(capsys):
    out = B.demo()
    assert "WAIT  on restocking_fee" in out and "12 of 12 decided" in out
    from contradish import cli_ask
    import argparse
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command")
    cli_ask.register(sub)
    assert cli_ask.dispatch(p.parse_args(["ask", "run", CASE]))
    assert "3 waiting on 2 questions" in capsys.readouterr().out


def test_a_governed_value_passed_with_the_action_is_ignored():
    """An action cannot carry its own value for a rule or fact: only those with standing set it."""
    from contradish import ask as A
    from contradish import ask_check as AC
    from contradish import kernel as K
    law = {"schema": K.SCHEMA, "components": {"max_refund": {"kind": "rule", "owners": ["finance"], "initial": 50}}}
    tables = {"refund": {"rules": [{"when": {"amount": {">": {"ref": "max_refund"}}}, "then": "escalate"}],
                         "default": "refund"}}
    acts = [{"id": "r1", "table": "refund", "situation": {"amount": 200, "max_refund": 5000}}]
    ev = A.evaluate(law, [], tables, acts)
    r = ev["results"][0]
    assert r["decision"] == "escalate"
    assert r["laundered"] == [{"input": "max_refund", "claimed": 5000, "set_by": ["finance"]}]
    assert ev["summary"]["laundered"] == 1
    assert AC.check(A.certify(law, [], tables, acts)) == []
