"""
contradish execute -- execution receipts: the system that acts checks the proof, and signs what it did
(docs/EXECUTION.md).

  contradish execute demo [--out BUNDLE.json]
                          a payments executor: requests within and beyond a grant, a forged grant, owners in
                          conflict, a replay, an impostor; the agent's report against the receipts; a bypass found
                          in the ledger; every way to rewrite the receipts, each caught
  contradish execute check BUNDLE.json [--key EXECUTOR_KEY] [--witness KEY ...] [--json]
                          re-derive every receipt with execution_check.py (standard library, no contradish code)
  contradish execute claims BUNDLE.json CLAIMS.json [--agent KEY]
                          what an agent says it did ([{"operation", "args"}]) against the receipts
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("execute", help="Execution receipts: the system that acts checks the proof and signs what it "
                                       "did; claims and bypasses checked against them (docs/EXECUTION.md)")
    s = p.add_subparsers(dest="execute_cmd")
    d = s.add_parser("demo")
    d.add_argument("--out", default=None)
    c = s.add_parser("check")
    c.add_argument("bundle")
    c.add_argument("--key", default=None)
    c.add_argument("--witness", action="append", default=[])
    c.add_argument("--json", action="store_true")
    k = s.add_parser("claims")
    k.add_argument("bundle")
    k.add_argument("claims")
    k.add_argument("--agent", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "execute":
        return False
    cmd = getattr(args, "execute_cmd", None)
    if cmd in (None, "demo"):
        from contradish import execution_demo as D
        res = D.run()
        print(D.render(res))
        if getattr(args, "out", None):
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(res["bundle"], f, indent=1)
            print(f"\nbundle: {args.out}   (check it yourself: python contradish/execution_check.py {args.out})")
        return True
    with open(args.bundle, encoding="utf-8") as f:
        bundle = json.load(f)
    if cmd == "check":
        from contradish import execution_check as X
        r = X.check(bundle, args.key, args.witness)
        if args.json:
            print(json.dumps(r, indent=1))
        else:
            n = sum(r["counts"].values())
            print(f"{r['verdict']}: {n} receipt(s), " + ", ".join(f"{v} {k}" for k, v in sorted(r["counts"].items())))
            for seq, t in r["problems"]:
                print(f"  #{seq}: {t}" if seq is not None else f"  {t}")
        sys.exit(0 if r["verdict"] == "VERIFIED" else 1)
    if cmd == "claims":
        from contradish import execution as E
        with open(args.claims, encoding="utf-8") as f:
            claims = json.load(f)
        rows = E.check_claims(claims, bundle.get("receipts") or [], args.agent)
        for c in rows:
            print(f"{c['verdict']:10s} {c['claim'].get('operation')} {json.dumps(c['claim'].get('args'), sort_keys=True)}"
                  + (f"   ({c['why']})" if c.get("why") else f"   (receipt #{c['seq']})"))
        sys.exit(0 if all(c["verdict"] == "CONFIRMED" for c in rows) else 1)
    return True
