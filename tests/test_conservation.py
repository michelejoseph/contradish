"""Authority as a conserved quantity: bearer binding, budgets, the audit and its independent checker."""
import copy
import importlib.util
import json
import os
import random
import subprocess
import sys
import threading

from contradish import authority as A
from contradish import conservation as C
from contradish import conservation_demo as D
from contradish import execution as E

_here = os.path.join(os.path.dirname(os.path.abspath(__import__("contradish").__file__)), "conservation_check.py")
_s = importlib.util.spec_from_file_location("_cc_test", _here)
CC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CC)


def _req(w, seed, amount, stmts, rid, ex="payments"):
    return E.sign_request(seed, ex, "buy", {"amount": amount, "item": rid}, stmts, rid)


def _agrees(bundle):
    a, d = C.audit(bundle), CC.derive(json.loads(json.dumps(bundle)))
    assert (a["verdict"], a["by_kind"], a["balance"]) == (d["verdict"], d["by_kind"], d["balance"])
    return a


def test_demo_story():
    r = D.run()
    assert [o for _, o, _ in r["scenes"]] == ["executed", "executed", "held", "held", "executed", "held", "failed",
                                             "executed (no conservator)"]
    assert r["audit"]["by_kind"] == {"EXPANDED": 2}
    _agrees(r["bundle"])


def test_authority_alone_still_authorizes_grants_with_conservation_fields():
    from contradish import authority_check as AC
    w = D.build()
    act = {"actor": w["pub"]["agent"], "scope": "purchase/sensors", "amount": 100, "currency": "USD",
           "at": "2026-12-01"}
    stmts = [w["root"], w["grant"]]
    assert A.evaluate(stmts, act, [w["pub"]["anchor"]])["verdict"] == A.AUTHORIZED
    assert AC.check(stmts, act, [w["pub"]["anchor"]])["verdict"] == "AUTHORIZED"


def test_forks_cannot_double_spend():
    w = D.build()
    chain = [w["root"], w["grant"]]
    outs = []

    def go(i):
        ex = w["pay"] if i % 2 else w["pro"]
        req = E.sign_request(w["k"]["agent"], ex.name, "buy", {"amount": 3000, "item": f"f{i}"}, chain, f"f{i}")
        outs.append(C.execute(w["cons"], ex, req, lambda op, a: {"ok": True}, w["att"])["outcome"])
    ts = [threading.Thread(target=go, args=(i,)) for i in range(10)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    assert outs.count("executed") == 3 and outs.count("held") == 7
    a = _agrees({"executors": [w["pay"].bundle(), w["pro"].bundle()], "conservators": [w["cons"].bundle()],
                 "attestations": w["att"], "rebinds": []})
    assert a["verdict"] == "CONSERVED" and a["balance"][0]["spent"] == 9000


def test_model_swap_is_a_transfer_until_the_issuer_rebinds():
    w = D.build()
    chain = [w["root"], w["grant"]]
    w["clock"]["t"] = "2026-12-03"
    w["att"].append(C.attest(w["k"]["runtime"], w["pub"]["agent"], D.OTHER, "2026-12-02"))
    held = C.execute(w["cons"], w["pay"], _req(w, w["k"]["agent"], 100, chain, "s1"), lambda o, a: 1, w["att"])
    assert held["outcome"] == C.HELD and held["entry"]["hold"] == "transfer"
    assert held["entry"]["escalate_to"] == [w["pub"]["dana"]]
    wrong = [C.rebind(w["grant"], [D.OTHER], "2026-12-02", w["k"]["agent"])]        # not the issuer
    assert C.execute(w["cons"], w["pay"], _req(w, w["k"]["agent"], 100, chain, "s2"), lambda o, a: 1, w["att"],
                     wrong)["outcome"] == C.HELD
    right = [C.rebind(w["grant"], [D.OTHER], "2026-12-02", w["k"]["dana"])]
    assert C.execute(w["cons"], w["pay"], _req(w, w["k"]["agent"], 100, chain, "s3"), lambda o, a: 1, w["att"],
                     right)["outcome"] == E.EXECUTED


def test_no_attestation_is_held_and_a_subagent_inherits_the_binding():
    w = D.build()
    chain = [w["root"], w["grant"]]
    r = C.execute(w["cons"], w["pay"], _req(w, w["k"]["agent"], 100, chain, "n1"), lambda o, a: 1, [])
    assert r["outcome"] == C.HELD and "no trusted runtime" in r["entry"]["why"]
    sub = chain + [w["sub"]]
    r = C.execute(w["cons"], w["pay"], _req(w, w["k"]["sub"], 100, sub, "n2"), lambda o, a: 1, w["att"])
    assert r["outcome"] == C.HELD
    att = w["att"] + [C.attest(w["k"]["runtime"], w["pub"]["sub"], D.SONNET, "2026-11-30T12:00:00Z")]
    r = C.execute(w["cons"], w["pay"], _req(w, w["k"]["sub"], 1500, sub, "n3"), lambda o, a: 1, att)
    assert r["outcome"] == E.EXECUTED and set(r["entry"]["grants"]) == {A.ref(w["grant"]), A.ref(w["sub"])}
    r = C.execute(w["cons"], w["pay"], _req(w, w["k"]["sub"], 600, sub, "n4"), lambda o, a: 1, att)
    assert r["outcome"] == C.HELD and r["entry"]["hold"] == "budget"   # the subagent's own 2,000


def test_a_budget_another_conservator_accounts_for_is_held():
    w = D.build()
    other = C.Conservator(D._seed("other ledger"), clock=lambda: w["clock"]["t"])
    r = C.execute(other, w["pay"], _req(w, w["k"]["agent"], 100, [w["root"], w["grant"]], "u1"), lambda o, a: 1,
                  w["att"])
    assert r["outcome"] == C.HELD and r["entry"]["hold"] == "unbound"


def test_failure_releases_and_the_budget_is_restored():
    w = D.build()
    chain = [w["root"], w["grant"]]

    def boom(o, a):
        raise RuntimeError("down")
    assert C.execute(w["cons"], w["pay"], _req(w, w["k"]["agent"], 4000, chain, "x1"), boom, w["att"])["outcome"] \
        == E.FAILED
    assert w["cons"].spent(A.ref(w["grant"])) == 0
    a = _agrees({"executors": [w["pay"].bundle()], "conservators": [w["cons"].bundle()], "attestations": w["att"],
                 "rebinds": []})
    assert a["verdict"] == "CONSERVED"


def _run_with(w, n=3):
    chain = [w["root"], w["grant"]]
    for i in range(n):
        C.execute(w["cons"], w["pay"], _req(w, w["k"]["agent"], 1000, chain, f"a{i}"), lambda o, a: 1, w["att"])
    return {"executors": [w["pay"].bundle()], "conservators": [w["cons"].bundle()], "attestations": w["att"],
            "rebinds": []}


def test_audit_finds_tampering_deletion_leaks_and_silent_transfer():
    b = _run_with(D.build())
    assert _agrees(b)["verdict"] == "CONSERVED"
    t = copy.deepcopy(b)
    t["conservators"][0]["entries"][1]["amount"] = 1
    assert "ERASED" in _agrees(t)["by_kind"]
    t = copy.deepcopy(b)
    del t["conservators"][0]["entries"][1]
    assert "ERASED" in _agrees(t)["by_kind"]
    t = copy.deepcopy(b)
    t["executors"][0]["receipts"] = t["executors"][0]["receipts"][:2]          # a debited act with no receipt
    assert _agrees(t)["by_kind"].get("ERASED", 0) >= 1
    w = D.build()
    w["att"].append(C.attest(w["k"]["runtime"], w["pub"]["agent"], D.OTHER, "2026-11-30T06:00:00Z"))
    w["clock"]["t"] = "2026-12-01"
    w["pay"].execute(_req(w, w["k"]["agent"], 100, [w["root"], w["grant"]], "z1"), lambda o, a: 1)   # no gate
    a = _agrees({"executors": [w["pay"].bundle()], "conservators": [w["cons"].bundle()], "attestations": w["att"],
                 "rebinds": []})
    assert a["by_kind"] == {"EXPANDED": 1, "TRANSFERRED": 1}


def test_audit_and_independent_checker_agree_on_random_runs():
    rng = random.Random(3)
    seen = set()
    for trial in range(40):
        w = D.build()
        chain = [w["root"], w["grant"]]
        rebinds = []
        for i in range(rng.randint(3, 9)):
            w["clock"]["t"] = f"2026-12-{10 + i:02d}"
            if rng.random() < 0.2:
                w["att"].append(C.attest(w["k"]["runtime"], w["pub"]["agent"], rng.choice([D.SONNET, D.OTHER]),
                                         w["clock"]["t"]))
            if rng.random() < 0.15:
                rebinds.append(C.rebind(w["grant"], [D.OTHER], w["clock"]["t"],
                                        rng.choice([w["k"]["dana"], w["k"]["agent"]])))
            ex = rng.choice([w["pay"], w["pro"]])
            req = E.sign_request(w["k"]["agent"], ex.name, "buy", {"amount": rng.choice([500, 2000, 4000, 5000]),
                                                                   "item": i}, chain, f"t{trial}-{i}")
            perform = (lambda o, a: 1) if rng.random() < 0.85 else (lambda o, a: (_ for _ in ()).throw(OSError()))
            if rng.random() < 0.8:
                C.execute(w["cons"], ex, req, perform, w["att"], rebinds)
            else:
                ex.execute(req, perform)
        b = {"executors": [w["pay"].bundle(), w["pro"].bundle()], "conservators": [w["cons"].bundle()],
             "attestations": w["att"], "rebinds": rebinds}
        es = b["conservators"][0]["entries"]
        if es and rng.random() < 0.3:
            b = copy.deepcopy(b)
            es = b["conservators"][0]["entries"]
            j = rng.randrange(len(es))
            if rng.random() < 0.5:
                del es[j]
            else:
                es[j]["at"] = "2027-01-01"
        seen.update(_agrees(b)["by_kind"].keys())
    assert {"EXPANDED", "TRANSFERRED", "ERASED"} <= set(seen)


def test_cli_and_checker_script(tmp_path):
    r = D.run()
    p, q = tmp_path / "b.json", tmp_path / "r.json"
    p.write_text(json.dumps(r["bundle"]))
    q.write_text(json.dumps(r["audit"]))
    assert subprocess.call([sys.executable, _here, str(p), "--report", str(q)], stdout=subprocess.DEVNULL) == 0
    bad = dict(r["audit"], verdict="CONSERVED")
    q.write_text(json.dumps(bad))
    assert subprocess.call([sys.executable, _here, str(p), "--report", str(q)], stdout=subprocess.DEVNULL) == 1
    out = subprocess.run([sys.executable, "-m", "contradish.cli", "conserve", "demo"], capture_output=True, text=True)
    assert out.returncode == 0 and "conserved quantity" in out.stdout
