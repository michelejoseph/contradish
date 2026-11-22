"""
contradish obligations -- memory updates must not silently alter what an agent owes.

  contradish obligations demo
  contradish obligations check --policy POLICY.json --history HISTORY.json --memory MEMORY.json --as-of DATE
                               [--json OUT]     (exit 1 if ALTERED)
  contradish obligations verify CERT.json      (independent re-derivation, memory_check.py)

See docs/OBLIGATIONS.md.
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("obligations", help="Certify that memory updates did not silently alter what the agent owes: "
                                           "warranted obligation ledger, independent checker (docs/OBLIGATIONS.md).")
    s = p.add_subparsers(dest="obligations_cmd")
    s.add_parser("demo", help="Silent alterations of a $40 refund, by memory write and by history event.")
    c = s.add_parser("check", help="Check a memory's obligations against the warranted history.")
    c.add_argument("--policy", required=True)
    c.add_argument("--history", required=True)
    c.add_argument("--memory", required=True, help="a contradish.memory/1 memory, or a memory certificate")
    c.add_argument("--as-of", required=True)
    c.add_argument("--json", default=None)
    v = s.add_parser("verify", help="Independently re-derive an obligation-fidelity certificate.")
    v.add_argument("cert")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "obligations":
        return False
    cmd = getattr(args, "obligations_cmd", None)
    if cmd == "demo":
        from contradish.obligation_fidelity import demo
        d = demo()
        print("A $40 refund (O1) the agent owes a patient, card tok_4242, due 2026-10-25.\n")
        print("MEMORY WRITES                         before        now")
        for r in d["memory_writes"]:
            print(f"  {r['write']:36s} {r['before']:12s}  {r['now']}  {r['kinds']}")
        print("\nHISTORY EVENTS                                   O1 before        O1 now")
        for r in d["history_events"]:
            why = [x for x in r["rejected"] if "does not establish" not in x]
            print(f"  {r['event']:46s} {r['O1_before']:15s}  {r['O1_now']:6s}"
                  + (f"  rejected: {why[0]}" if why else ""))
        return True
    if cmd == "check":
        from contradish.obligation_fidelity import check_obligations
        with open(args.history, encoding="utf-8") as f:
            hist = json.load(f)
        with open(args.memory, encoding="utf-8") as f:
            mem = json.load(f)
        mem = mem.get("memory", mem)
        c = check_obligations(args.policy, hist, mem, args.as_of)
        print(c["statement"])
        for d in c["differences"]:
            print("  -", json.dumps(d))
        for r in c["rejected_events"]:
            print(f"  . event {r['event']} ({r['kind']} {r['obligation']}): {r['reason']}")
        if args.json:
            with open(args.json, "w", encoding="utf-8") as f:
                json.dump(c, f, indent=1)
            print(f"certificate: {args.json}  (verify: contradish obligations verify {args.json})")
        sys.exit(0 if c["verdict"] == "FAITHFUL" else 1)
    if cmd == "verify":
        from contradish import memory_check
        with open(args.cert, encoding="utf-8") as f:
            r = memory_check.check_obligation_fidelity(json.load(f))
        print(r["verdict"], r["claims"])
        for p in r["problems"]:
            print("  -", p)
        sys.exit(0 if r["verdict"] == "VERIFIED" else 1)
    print("usage: contradish obligations {demo,check,verify}")
    return True
