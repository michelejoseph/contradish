"""
contradish commitments -- what AI agents promised people, checked for standing (docs/OBLIGATION_LEDGER.md).

  contradish commitments demo                    a pharmacy agent's promises: backed, too early, without standing
  contradish commitments report LEDGER.jsonl     open, kept, released, and exposure (promises without standing)
  contradish commitments verify LEDGER.jsonl     the hash chain, and that only the person owed released anything
  contradish commitments check CERT.json         re-derive one commitment certificate independently
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("commitments", help="Every promise an agent makes to a person, checked for standing and kept "
                                           "in a ledger only the person owed can release (docs/OBLIGATION_LEDGER.md)")
    p.add_argument("action", nargs="?", choices=["demo", "report", "verify", "check"])
    p.add_argument("path", nargs="?")
    p.add_argument("--out", default="contradish-commitments-demo")
    p.add_argument("--json", dest="as_json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "commitments":
        return False
    from contradish import commitments as C
    if args.action == "demo":
        r = C.demo(args.out)
        print(json.dumps(r, indent=1, default=str) if args.as_json else C.render_demo(r))
        return True
    if args.action in ("report", "verify") and args.path:
        led = C.CommitmentLedger(args.path)
        if args.action == "report":
            r = led.report()
            print(json.dumps(r, indent=1) if args.as_json else C.render_report(r))
            return True
        r = led.verify()
        print(json.dumps(r, indent=1) if args.as_json else f"{r['verdict']}: {r['entries']} entries"
              + "".join(f"\n  {p}" for p in r["problems"]))
        sys.exit(0 if r["verdict"] == "VERIFIED" else 1)
    if args.action == "check" and args.path:
        r = C.check(json.load(open(args.path, encoding="utf-8")))
        print(json.dumps(r, indent=1) if args.as_json else r["verdict"] + "".join(f"\n  {p}" for p in r["problems"]))
        sys.exit(0 if r["verdict"] == "VERIFIED" else 1)
    print(__doc__)
    return True
