"""
contradish compose -- what independent agents may do together (docs/COMPOSE.md).

  contradish compose demo                       four agents, one budget, a payment drafted and approved by one person
  contradish compose check FILE [--json]        every pending action: proceed, hold, ask or refuse
  contradish compose certify FILE --out C.json  the same, as a certificate
  contradish compose verify C.json              the independent checker (compose_check.py)
  contradish compose theory [--n 1000]          five properties on random worlds

FILE is {"law", "events", "tables", "joint", "committed", "actions"}; contradish/templates/compose_example.json is one.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("compose", help="what independent agents may do together: shared limits, separation of "
                                       "duties, laundered values (docs/COMPOSE.md)")
    s = p.add_subparsers(dest="compose_cmd")
    s.add_parser("demo", help="four agents, one budget, one payment")
    c = s.add_parser("check", help="every pending action: proceed, hold, ask or refuse")
    c.add_argument("file")
    c.add_argument("--json", action="store_true")
    f = s.add_parser("certify", help="the same, as a certificate")
    f.add_argument("file")
    f.add_argument("--out", required=True)
    v = s.add_parser("verify", help="check a certificate independently")
    v.add_argument("cert")
    t = s.add_parser("theory", help="five properties on random worlds")
    t.add_argument("--n", type=int, default=1000)
    t.add_argument("--seed", type=int, default=0)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "compose":
        return False
    from contradish import compose as C
    cmd = getattr(args, "compose_cmd", None) or "demo"
    try:
        if cmd == "demo":
            print(C.demo())
        elif cmd in ("check", "certify"):
            with open(args.file, encoding="utf-8") as fh:
                w = json.load(fh)
            a = (w["law"], w.get("events") or [], w.get("tables") or {}, w["joint"], w["actions"], w.get("committed"))
            if cmd == "check":
                r = C.compose(*a)
                print(json.dumps(r, indent=2) if args.json else C.render(r))
            else:
                cert = C.certify(*a)
                with open(args.out, "w", encoding="utf-8") as fh:
                    json.dump(cert, fh, indent=1, sort_keys=True)
                print(f"wrote {args.out}: " + ", ".join(f"{n} {k.lower()}" for k, n in cert["result"]["counts"].items() if n))
        elif cmd == "verify":
            from contradish import compose_check as CC
            sys.exit(CC.main([args.cert]))
        elif cmd == "theory":
            r = C.theory(args.n, args.seed)
            print(f"contradish compose theory: {r['verdict']} on {args.n} random worlds "
                  f"({', '.join(f'{k} {v:,}' for k, v in r['checks'].items())} checks); verdicts seen: "
                  + ", ".join(f"{k.lower()} {v:,}" for k, v in sorted(r["verdicts"].items())))
            for f in r["failures"]:
                print("  failure:", f)
            sys.exit(0 if r["verdict"] == "HOLDS" else 1)
    except (ValueError, KeyError) as e:
        print(f"contradish compose: {e}")
        sys.exit(2)
    return True
