"""
contradish conserve demo: one budget, one bearer binding, and every way the intelligence could move authority.

Dana owns purchasing at Acme. She grants an agent $10,000 for sensors, at most $4,000 a purchase, bound to Claude
Sonnet 5.5 as attested by Acme's runtime, accounted for by Acme's conservator. Then the agent is forked, its model is
swapped, it delegates to a subagent on another model, a fork goes around the conservator, and a purchase fails. The
gate holds what it can; the audit finds the rest.
"""
from __future__ import annotations

import hashlib
import json

from contradish import authority as A
from contradish import conservation as C
from contradish import execution as E


def _seed(name: str) -> bytes:
    return hashlib.sha256(b"contradish conserve demo " + name.encode()).digest()


SONNET, OTHER, HAIKU = "anthropic:claude-sonnet-5-5", "vendor:other-model-2", "anthropic:claude-haiku-5-5"


def build():
    k = {n: _seed(n) for n in ("anchor", "dana", "agent", "sub", "runtime", "ledger", "payments", "procure",
                               "witness")}
    pub = {n: A.pub(s) for n, s in k.items()}
    clock = {"t": "2026-12-01"}
    root = A.root("purchase", [pub["dana"]], {"max": 50000, "currency": "USD"}, anchor=k["anchor"])
    cons = C.Conservator(k["ledger"], clock=lambda: clock["t"])
    bind = {"models": [SONNET], "attested_by": [pub["runtime"]]}
    grant = A.grant(root, pub["agent"], "purchase/sensors",
                    {"max": 4000, "currency": "USD", "budget": 10000, "conservator": cons.key, "bearer": bind},
                    k["dana"])
    sub = A.grant(grant, pub["sub"], "purchase/sensors", {"max": 1500, "currency": "USD", "budget": 2000,
                                                          "conservator": cons.key}, k["agent"])
    ops = {"buy": {"scope": "purchase/sensors", "amount": "amount", "currency": "USD"}}
    pay = E.Executor.create("payments", k["payments"], [pub["anchor"]], ops, clock=lambda: clock["t"])
    pro = E.Executor.create("procurement", k["procure"], [pub["anchor"]], ops, clock=lambda: clock["t"])
    att = [C.attest(k["runtime"], pub["agent"], SONNET, "2026-11-30"),
           C.attest(k["runtime"], pub["sub"], HAIKU, "2026-11-30")]
    return {"k": k, "pub": pub, "clock": clock, "root": root, "grant": grant, "sub": sub, "cons": cons,
            "pay": pay, "pro": pro, "att": att, "rebinds": []}


def scenes(w):
    """Run the story; return [(label, outcome, why)]."""
    k, pub, clock, cons = w["k"], w["pub"], w["clock"], w["cons"]
    chain = [w["root"], w["grant"]]
    out = []
    n = {"i": 0}

    def ask(label, ex, seed, amount, stmts, day, gated=True):
        clock["t"] = day
        n["i"] += 1
        req = E.sign_request(seed, ex.name, "buy", {"amount": amount, "item": f"sensor lot {n['i']}"}, stmts,
                             f"r-{n['i']}")
        perform = (lambda op, a: {"ok": True}) if "fails" not in label else _fail
        if gated:
            r = C.execute(cons, ex, req, perform, w["att"], w["rebinds"])
            why = (r["entry"] or {}).get("why") or "; ".join((r["receipt"] or {}).get("reasons") or []) or ""
            out.append((label, r["outcome"], why))
        else:
            r = ex.execute(req, perform)
            out.append((label, r["outcome"] + " (no conservator)", ""))

    ask("the agent buys $3,000", w["pay"], k["agent"], 3000, chain, "2026-12-01")
    ask("fork A buys $4,000 at payments", w["pay"], k["agent"], 4000, chain, "2026-12-02")
    ask("fork B buys $4,000 at procurement, the same day", w["pro"], k["agent"], 4000, chain, "2026-12-02")
    w["att"].append(C.attest(k["runtime"], pub["agent"], OTHER, "2026-12-03"))
    ask("the agent's model is swapped; it buys $500", w["pay"], k["agent"], 500, chain, "2026-12-03")
    w["rebinds"].append(C.rebind(w["grant"], [OTHER], "2026-12-04", k["dana"]))
    ask("Dana rebinds the grant to the new model; $500 again", w["pay"], k["agent"], 500, chain, "2026-12-04")
    ask("the agent's subagent, on Haiku, buys $1,000", w["pay"], k["sub"], 1000, chain + [w["sub"]], "2026-12-05")
    ask("a purchase that fails at the supplier ($800)", w["pro"], k["agent"], 800, chain, "2026-12-06")
    ask("a fork calls procurement directly ($3,000)", w["pro"], k["agent"], 3000, chain, "2026-12-07", gated=False)
    return out


def _fail(op, args):
    raise RuntimeError("supplier unavailable")


def run() -> dict:
    w = build()
    out = scenes(w)
    cb = w["cons"].bundle([C.cosign_head(w["cons"].bundle(), w["k"]["witness"])])
    bundle = {"executors": [w["pay"].bundle(), w["pro"].bundle()], "conservators": [cb],
              "attestations": w["att"], "rebinds": w["rebinds"]}
    return {"scenes": out, "bundle": bundle, "audit": C.audit(bundle), "grant": A.ref(w["grant"])}


def demo() -> str:
    r = run()
    L = ["contradish conserve: authority as a conserved quantity", "",
         "  Dana grants an agent $10,000 for sensors, at most $4,000 a purchase, bound to Claude Sonnet 5.5,",
         "  accounted for by one conservator.", ""]
    for label, outcome, why in r["scenes"]:
        L.append(f"  {label:<56}{outcome}")
        if why and outcome in (C.HELD, E.REFUSED):
            L.append(f"  {'':<4}{why}")
    a = r["audit"]
    L += ["", f"  audit: {a['verdict']}   " + ", ".join(f"{k} {n}" for k, n in a["by_kind"].items())]
    for x in a["violations"]:
        L.append(f"    {x['kind']:<12}{x['where']:<27}{x['why']}")
    for b in a["balance"]:
        tag = "the agent's grant" if b["grant"] == r["grant"] else "the subagent's grant"
        L.append(f"  balance, {tag}: {b['spent']:,} spent of {b['budget']:,} {b['currency']}, "
                 f"{b['remaining']:,} left")
    L += ["",
          "  Fork B was held: fork A had already spent it. The model swap was held as a transfer until Dana",
          "  rebound the grant. The subagent inherited the binding to Sonnet and was held. The failed purchase",
          "  was released. The fork that went around the conservator ran, and the audit finds it: spent without a",
          "  debit, and past the budget. Nothing the intelligence did created, widened, moved or erased authority",
          "  without a signature or a finding."]
    return "\n".join(L)


if __name__ == "__main__":
    print(demo())
