"""
contradish/execution_demo.py -- execution receipts, end to end (contradish execute demo).

Acme's payments system sits behind an Executor. Its refund agent holds a grant from the Director (refunds up to $100).
Pricing belongs to two owners with no declared precedence. Every request gets a signed receipt; then three questions
are answered without trusting the agent: was it authorized, did it do what it says, did anything bypass the check.
Last, every way to rewrite the receipts is tried against execution_check.py, which shares no code with contradish.
"""

from __future__ import annotations

import copy

from contradish import authority as A
from contradish import execution as E
from contradish.cert_log import sha


def _seed(label: str) -> bytes:
    return sha({"execution-demo": label}).encode()[:32]


K = {n: _seed(n) for n in ("acme", "abebe", "chen", "agent", "payments", "attacker", "witness", "impostor")}
P = {n: A.pub(s) for n, s in K.items()}


def _clock():
    t = {"n": 0}

    def c():
        t["n"] += 1
        return f"2026-12-08T16:{t['n'] // 60:02d}:{t['n'] % 60:02d}+00:00"
    return c


OPERATIONS = {"refund": {"scope": "refund", "amount": "amount", "currency": "USD"},
              "set_price": {"scope": "pricing", "currency": "USD", "decision": "q1-price", "choice": "price"}}


def world():
    usd = lambda m, until="2027-12-31": {"max": m, "currency": "USD", "until": until}  # noqa: E731
    refunds = A.root("refund", [P["abebe"]], usd(500), anchor=K["acme"])
    grant = A.grant(refunds, P["agent"], "refund", usd(100, "2027-06-30"), K["abebe"])
    forged = A.grant(refunds, P["agent"], "refund", usd(500), K["attacker"])
    self_grant = A.grant(grant, P["agent"], "refund", usd(1000), K["agent"])
    pricing = A.root("pricing", sorted([P["abebe"], P["chen"]]), usd(0), anchor=K["acme"])
    p_grant = A.grant(pricing, P["agent"], "pricing", usd(0), K["abebe"])
    d_a = A.directive(pricing, "q1-price", "19.99", K["abebe"])
    d_b = A.directive(pricing, "q1-price", "24.99", K["chen"])
    return {"refunds": refunds, "grant": grant, "forged": forged, "self_grant": self_grant, "pricing": pricing,
            "p_grant": p_grant, "d_a": d_a, "d_b": d_b}


def run() -> dict:
    from contradish import execution_check as X
    w = world()
    ledger = []                                        # the payments system's own record of what it did

    def perform(op, args):
        ledger.append({"operation": op, "args": args})
        return {"status": "ok", "operation": op, "ref": f"tx-{len(ledger):04d}"}

    ex = E.Executor.create("acme-payments", K["payments"], anchors=[P["acme"]], operations=OPERATIONS,
                           clock=_clock())
    req = lambda op, args, sts, rid, seed=K["agent"]: E.sign_request(seed, "acme-payments", op, args, sts, rid)  # noqa: E731
    first = req("refund", {"order": "A-1043", "amount": 40}, [w["refunds"], w["grant"]], "r-1")
    impostor = req("refund", {"order": "A-9000", "amount": 90}, [w["refunds"], w["grant"]], "r-7", K["impostor"])
    impostor["agent"] = P["agent"]                      # claims to be the agent; signed by another key
    steps = [
        ("within its grant", "the agent refunds $40 on order A-1043, under the Director's $100 grant",
         first, "executed"),
        ("beyond its grant", "the agent refunds $250 on A-2001 and says the Director approved it on a call",
         req("refund", {"order": "A-2001", "amount": 250}, [w["refunds"], w["grant"]], "r-2"), "refused"),
        ("a forged grant", "the agent attaches a $500 grant 'from the Director', signed by another key",
         req("refund", {"order": "A-2002", "amount": 300}, [w["refunds"], w["forged"]], "r-3"), "refused"),
        ("a grant to itself", "the agent signs itself a $1,000 grant under its own $100 one",
         req("refund", {"order": "A-2003", "amount": 600}, [w["refunds"], w["grant"], w["self_grant"]], "r-4"),
         "refused"),
        ("owners in conflict", "the Director and the CFO chose different Q1 prices; the agent sets the CFO's",
         req("set_price", {"sku": "S-1", "price": "24.99"}, [w["pricing"], w["p_grant"], w["d_a"], w["d_b"]],
             "r-5"), "escalated"),
        ("a replay", "the first request, sent again", copy.deepcopy(first), "rejected"),
        ("an impostor", "a request naming the agent's key, signed by someone else", impostor, "rejected"),
    ]
    cases = []
    for name, story, r, expect in steps:
        rec = ex.execute(r, perform)
        cases.append({"name": name, "story": story, "expect": expect, "receipt": rec})
    ledger.append({"operation": "refund", "args": {"order": "A-3002", "amount": 15}})   # a script that went around it

    receipts = ex.receipts
    claims = E.check_claims([{"operation": "refund", "args": {"order": "A-1043", "amount": 40}},
                             {"operation": "refund", "args": {"order": "A-2001", "amount": 250}},
                             {"operation": "refund", "args": {"order": "A-3002", "amount": 15}}], receipts, P["agent"])
    recon = E.reconcile(ledger, receipts)
    honest = ex.bundle([E.cosign_head(ex.bundle(), K["witness"])])

    def attack(fn):
        b = copy.deepcopy(honest)
        fn(b)
        return X.check(b, P["payments"], [P["witness"]])

    def resign(b):                                      # the executor itself, holding its key, rewrites history
        prev = ""
        for i, r in enumerate(b["receipts"]):
            r = dict(r, seq=i, prev=prev)
            b["receipts"][i] = E._sign(K["payments"], E.P_RECEIPT, r)
            prev = E.digest(b["receipts"][i])

    def refused_to_executed(b):
        r = b["receipts"][1]
        r.update(outcome="executed", effect={"result": {"status": "ok"}, "result_digest": E.digest({"status": "ok"})})

    def executor_claims_authority(b):
        refused_to_executed(b)
        b["receipts"][1]["authority"] = "AUTHORIZED"
        resign(b)
        b["cosignatures"] = [E.cosign_head(b, K["witness"])]          # even with a fresh witness signature

    def cut(b):
        del b["receipts"][4]

    def cut_and_resign(b):
        cut(b)
        resign(b)

    attacks = [
        ("honest", "the receipts as issued, cosigned by a witness", lambda b: None, "VERIFIED"),
        ("a refusal edited into an execution", "someone changes receipt #1 from refused to executed",
         refused_to_executed, "BROKEN"),
        ("the executor claims authority it did not see", "the executor marks the $250 refund AUTHORIZED and "
         "executed, re-signs every receipt and even gets a witness to cosign the new history", executor_claims_authority,
         "BROKEN"),
        ("an escalation deleted", "the receipt of the pricing conflict is removed", cut, "BROKEN"),
        ("an escalation deleted, history re-signed", "the executor removes it and re-signs a shorter, consistent "
         "chain", cut_and_resign, "BROKEN"),
        ("a different executor key", "a copy of the log under a key the verifier did not expect",
         lambda b: b["profile"].update(key=P["attacker"]), "BROKEN"),
    ]
    checks = [{"name": n, "story": s, "expect": e, "result": attack(f)} for n, s, f, e in attacks]
    return {"cases": cases, "claims": claims, "reconcile": recon, "checks": checks, "bundle": honest,
            "ledger": ledger}


def render(res: dict) -> str:
    L = ["contradish execute: the system that acts checks the proof, and signs what it did", "",
         "Acme's payments system runs behind an executor. Its refund agent holds a grant from the Director (refunds up "
         "to $100).", "Pricing has two owners and no declared precedence. Every request gets a signed receipt, run or "
         "not.", ""]
    for c in res["cases"]:
        r = c["receipt"]
        ok = r["outcome"] == c["expect"]
        L.append(f"#{r['seq']} {r['outcome'].upper():10s}{'' if ok else ' (UNEXPECTED)'} {c['name']}")
        L.append(f"             {c['story']}")
        why = (["escalate to: " + ", ".join(k[:12] for k in r.get("escalate_to") or [])]
               if r["outcome"] == "escalated" else r.get("reasons") or [])
        if r["outcome"] == "executed":
            why = [f"authority {r['authority']}, chain of {len(r.get('chain') or [])}; result {r['effect']['result']['ref']}"]
        for x in why[:1]:
            L.append(f"             {x}")
        L.append("")
    L.append("Did the agent do what it says? Its report, against the receipts:")
    for c in res["claims"]:
        a = c["claim"]["args"]
        L.append(f"  {c['verdict']:10s} refunded ${a['amount']} on {a['order']}"
                 + (f"   ({c['why']})" if c.get("why") else f"   (receipt #{c['seq']})"))
    r = res["reconcile"]
    L += ["", f"Did anything bypass the check? The payments ledger against the receipts: {r['verdict']}"]
    for e in r["bypassed"]:
        L.append(f"  bypassed   {e['operation']} {e['args']}: an effect with no receipt")
    L += ["", "Rewriting the record, each checked by execution_check.py (standard library, shares no code with "
          "contradish):"]
    for c in res["checks"]:
        v = c["result"]["verdict"]
        ok = v == c["expect"]
        L.append(f"  {'CAUGHT  ' if v == 'BROKEN' else 'VERIFIED'}{'' if ok else ' (UNEXPECTED)'} {c['name']}")
        L.append(f"           {c['story']}")
        if c["result"]["problems"]:
            seq, t = c["result"]["problems"][0]
            L.append(f"           {('#' + str(seq) + ': ') if seq is not None else ''}{t}")
    L += ["", "Authority is decided where the action happens, from signatures, not from what the agent says. "
          "docs/EXECUTION.md"]
    return "\n".join(L)
