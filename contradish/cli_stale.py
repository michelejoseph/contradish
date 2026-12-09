"""
contradish stale -- decisions that outlive their present (docs/STALE.md).

  contradish stale demo                          a pharmacy's agents, a record that syncs late, a rule decided now and
                                                 effective later
  contradish stale check FILE [--now T] [--json] recheck every stamped decision in FILE against everything known now
  contradish stale certify FILE [--now T] --out CERT.json
  contradish stale verify CERT.json              the independent checker (stale_check.py)
  contradish stale theory [--n 1000]             five properties on random histories

FILE is {"law", "tables", "events", "stamps"}: events may carry known_at and effective_from beside at; stamps come
from contradish.stale.stamp() or Gate.check(..., at=...). contradish/templates/stale_example.json is one.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("stale", help="decisions that outlive their present: recheck what agents decided against "
                                     "events that arrived later (docs/STALE.md)")
    s = p.add_subparsers(dest="stale_cmd")
    s.add_parser("demo", help="a pharmacy's agents and a record that syncs late")
    c = s.add_parser("check", help="recheck every stamped decision in a file")
    c.add_argument("file")
    c.add_argument("--now", default=None)
    c.add_argument("--json", action="store_true")
    f = s.add_parser("certify", help="the same, as a certificate")
    f.add_argument("file")
    f.add_argument("--now", default=None)
    f.add_argument("--out", required=True)
    v = s.add_parser("verify", help="check a certificate independently")
    v.add_argument("cert")
    t = s.add_parser("theory", help="five properties on random histories")
    t.add_argument("--n", type=int, default=1000)
    t.add_argument("--seed", type=int, default=0)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "stale":
        return False
    from contradish import stale as T
    cmd = getattr(args, "stale_cmd", None) or "demo"
    try:
        if cmd == "demo":
            print(T.demo())
        elif cmd in ("check", "certify"):
            with open(args.file, encoding="utf-8") as fh:
                w = json.load(fh)
            if cmd == "check":
                sw = T.sweep(w["stamps"], w["law"], w["events"], w["tables"], args.now)
                print(json.dumps(sw, indent=2) if args.json else T.render(sw))
            else:
                cert = T.certify(w["law"], w["events"], w["tables"], w["stamps"], args.now)
                with open(args.out, "w", encoding="utf-8") as fh:
                    json.dump(cert, fh, indent=1, sort_keys=True)
                print(f"wrote {args.out}: " + ", ".join(f"{n} {k.lower().replace('_', ' ')}"
                                                       for k, n in cert["result"]["counts"].items() if n))
        elif cmd == "verify":
            from contradish import stale_check as TC
            sys.exit(TC.main([args.cert]))
        elif cmd == "theory":
            r = T.theory(args.n, args.seed)
            print(f"contradish stale theory: {r['verdict']} on {args.n} random histories "
                  f"({', '.join(f'{k} {v:,}' for k, v in r['checks'].items())} checks); verdicts seen: "
                  + ", ".join(f"{k.lower()} {v}" for k, v in r["verdicts"].items()))
            for f in r["failures"]:
                print("  failure:", f)
            sys.exit(0 if r["verdict"] == "HOLDS" else 1)
    except (ValueError, KeyError) as e:
        print(f"contradish stale: {e}")
        sys.exit(2)
    return True
