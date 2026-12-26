"""Execution receipts (contradish/research/execution.py) and their independent checker (execution_check.py)."""
import copy
import json
import os
import re
import subprocess
import sys

import pytest

from contradish import authority as A
from contradish import execution as E
from contradish import execution_check as X
from contradish import execution_demo as D

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def demo():
    return D.run()


def test_each_request_gets_the_outcome_its_authority_allows(demo):
    for c in demo["cases"]:
        assert c["receipt"]["outcome"] == c["expect"], (c["name"], c["receipt"].get("reasons"))
    assert len(demo["ledger"]) == 2                       # one executed refund, one bypass added by the demo


def test_claims_and_bypass(demo):
    assert [c["verdict"] for c in demo["claims"]] == ["CONFIRMED", "NOT_DONE", "NO_RECORD"]
    r = demo["reconcile"]
    assert r["verdict"] == "INCOMPLETE" and r["bypassed"] == [{"operation": "refund",
                                                               "args": {"order": "A-3002", "amount": 15}}]
    assert r["phantom"] == []


def test_every_rewrite_is_caught(demo):
    for c in demo["checks"]:
        assert c["result"]["verdict"] == c["expect"], (c["name"], c["result"]["problems"])


def test_the_act_comes_from_the_operation_not_the_agent():
    w = D.world()
    ex = E.Executor.create("pay", D.K["payments"], [D.P["acme"]], D.OPERATIONS,
                           clock=lambda: "2026-12-08T16:00:00+00:00")
    req = E.sign_request(D.K["agent"], "pay", "refund", {"order": "X", "amount": 400}, [w["refunds"], w["grant"]], "q")
    req2 = E._sign(D.K["agent"], E.P_REQUEST, dict(req, act={"amount": 4}))   # a self-described smaller act
    r = ex.execute(req2, lambda op, args: {"ok": True})
    assert r["outcome"] == "refused" and r["act"]["amount"] == 400


def test_only_authorized_requests_run():
    w = D.world()
    ran = []
    ex = E.Executor.create("pay", D.K["payments"], [D.P["acme"]], D.OPERATIONS,
                           clock=lambda: "2026-12-08T16:00:00+00:00")
    ok = E.sign_request(D.K["agent"], "pay", "refund", {"amount": 10}, [w["refunds"], w["grant"]], "a")
    no = E.sign_request(D.K["agent"], "pay", "refund", {"amount": 900}, [w["refunds"], w["grant"]], "b")
    ex.execute(ok, lambda op, args: ran.append(args) or "done")
    ex.execute(no, lambda op, args: ran.append(args) or "done")
    assert ran == [{"amount": 10}]
    boom = E.sign_request(D.K["agent"], "pay", "refund", {"amount": 5}, [w["refunds"], w["grant"]], "c")
    r = ex.execute(boom, lambda op, args: 1 / 0)
    assert r["outcome"] == "failed" and "ZeroDivisionError" in r["effect"]["error"]
    assert X.check(ex.bundle(), D.P["payments"])["verdict"] == "VERIFIED"


def test_a_grant_expired_by_the_executors_clock_is_refused():
    w = D.world()
    ex = E.Executor.create("pay", D.K["payments"], [D.P["acme"]], D.OPERATIONS,
                           clock=lambda: "2027-07-01T00:00:00+00:00")        # after the agent's grant ended
    r = ex.execute(E.sign_request(D.K["agent"], "pay", "refund", {"amount": 10}, [w["refunds"], w["grant"]], "a"),
                   lambda op, args: "done")
    assert r["outcome"] == "refused"
    assert X.check(ex.bundle())["verdict"] == "VERIFIED"


def test_checker_runs_standalone_with_three_files(tmp_path, demo):
    for f in ("execution_check.py", "authority_check.py", "ed25519.py"):
        (tmp_path / f).write_bytes(open(os.path.join(HERE, "contradish", f), "rb").read())
    (tmp_path / "b.json").write_text(json.dumps(demo["bundle"]))
    p = subprocess.run([sys.executable, "-I", str(tmp_path / "execution_check.py"), str(tmp_path / "b.json"),
                        "--key", D.P["payments"], "--witness", D.P["witness"], "--json"],
                       capture_output=True, text=True, cwd=str(tmp_path), timeout=300)
    assert p.returncode == 0, p.stdout + p.stderr
    assert json.loads(p.stdout)["verdict"] == "VERIFIED"
    code = open(os.path.join(HERE, "contradish", "execution_check.py")).read()
    assert not re.search(r"^\s*(import contradish|from contradish)", code, re.M)


def test_missing_witness_and_wrong_head(demo):
    b = copy.deepcopy(demo["bundle"])
    assert X.check(b, witnesses=[D.P["attacker"]])["verdict"] == "BROKEN"
    b["cosignatures"][0]["count"] = 3
    assert X.check(b)["verdict"] == "BROKEN"


def test_mcp_verify_execution(demo):
    from contradish import mcp_server as M
    r = M.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                  "params": {"name": "verify_execution",
                             "arguments": {"bundle": demo["bundle"], "key": D.P["payments"],
                                           "claims": [{"operation": "refund", "args": {"order": "A-1043",
                                                                                     "amount": 40}}]}}})["result"]
    s = r["structuredContent"]
    assert s["verdict"] == "VERIFIED" and s["claims"][0]["verdict"] == "CONFIRMED"


def test_concurrent_requests_keep_the_chain_and_a_replay_runs_once():
    import threading
    from contradish import authority as A
    from contradish import execution as E
    from contradish import execution_check as XC
    import hashlib
    seed = lambda n: hashlib.sha256(b"concurrency " + n.encode()).digest()
    anchor, owner, agent = seed("anchor"), seed("owner"), seed("agent")
    root = A.root("refund", [A.pub(owner)], {"max": 1000, "currency": "USD"}, anchor=anchor)
    g = A.grant(root, A.pub(agent), "refund", {"max": 500, "currency": "USD"}, owner)
    ex = E.Executor.create("payments", seed("ex"), [A.pub(anchor)],
                           {"refund": {"scope": "refund", "amount": "amount", "currency": "USD"}},
                           clock=lambda: "2026-12-01")
    runs = []
    same = E.sign_request(agent, "payments", "refund", {"amount": 10, "order": "A-1"}, [root, g], "same-id")
    others = [E.sign_request(agent, "payments", "refund", {"amount": 10, "order": f"B-{i}"}, [root, g], f"id-{i}")
              for i in range(12)]
    ts = [threading.Thread(target=ex.execute, args=(same, lambda op, a: runs.append(a["order"]) or 1)) for _ in range(8)]
    ts += [threading.Thread(target=ex.execute, args=(r, lambda op, a: runs.append(a["order"]) or 1)) for r in others]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    assert runs.count("A-1") == 1 and len(runs) == 13
    assert XC.check(ex.bundle())["verdict"] == "VERIFIED"
