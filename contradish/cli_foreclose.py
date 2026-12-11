"""
contradish foreclose -- acting fast without settling what others have not decided (docs/FORECLOSE.md).

  contradish foreclose demo                     agents that sign, ship, delete, book and print
  contradish foreclose check FILE [--json]      every pending action: proceed, hold, ask or refuse
  contradish foreclose certify FILE --out C.json
  contradish foreclose verify C.json            the independent checker (foreclose_check.py)
  contradish foreclose theory [--n 1000]        six properties on random worlds

FILE is {"law", "events", "tables", "actions", "executed"}; contradish/templates/foreclose_example.json is one.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("foreclose", help="an action may not foreclose an answer its owners have not yet ruled out "
                                         "(docs/FORECLOSE.md)")
    s = p.add_subparsers(dest="foreclose_cmd")
    s.add_parser("demo", help="agents that sign, ship, delete, book and print")
    c = s.add_parser("check", help="every pending action: proceed, hold, ask or refuse")
    c.add_argument("file")
    c.add_argument("--json", action="store_true")
    f = s.add_parser("certify", help="the same, as a certificate")
    f.add_argument("file")
    f.add_argument("--out", required=True)
    v = s.add_parser("verify", help="check a certificate independently")
    v.add_argument("cert")
    t = s.add_parser("theory", help="six properties on random worlds")
    t.add_argument("--n", type=int, default=1000)
    t.add_argument("--seed", type=int, default=0)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "foreclose":
        return False
    from contradish import foreclose as F
    cmd = getattr(args, "foreclose_cmd", None) or "demo"
    try:
        if cmd == "demo":
            print(F.demo())
        elif cmd in ("check", "certify"):
            with open(args.file, encoding="utf-8") as fh:
                w = json.load(fh)
            a = (w["law"], w.get("events") or [], w.get("tables") or {}, w["actions"], w.get("executed"))
            if cmd == "check":
                r = F.check(*a)
                print(json.dumps(r, indent=2) if args.json else F.render(r))
            else:
                cert = F.certify(*a)
                with open(args.out, "w", encoding="utf-8") as fh:
                    json.dump(cert, fh, indent=1, sort_keys=True)
                print(f"wrote {args.out}: " + ", ".join(f"{n} {k.lower()}" for k, n in cert["result"]["counts"].items() if n))
        elif cmd == "verify":
            from contradish import foreclose_check as FC
            sys.exit(FC.main([args.cert]))
        elif cmd == "theory":
            r = F.theory(args.n, args.seed)
            print(f"contradish foreclose theory: {r['verdict']} on {args.n} random worlds "
                  f"({', '.join(f'{k} {v:,}' for k, v in r['checks'].items())} checks); verdicts seen: "
                  + ", ".join(f"{k.lower()} {v:,}" for k, v in sorted(r["verdicts"].items())))
            for f in r["failures"]:
                print("  failure:", f)
            sys.exit(0 if r["verdict"] == "HOLDS" else 1)
    except (ValueError, KeyError) as e:
        print(f"contradish foreclose: {e}")
        sys.exit(2)
    return True
