"""
contradish authority -- authority as a portable, verifiable, composable object (docs/AUTHORITY.md).

  contradish authority demo                 delegation, amplification, forgery, revocation, conflict, precedence, quorum
  contradish authority fuzz [--n 300]       random worlds and every three-owner decision state: the properties hold
  contradish authority check BUNDLE.json    {"statements", "act", "anchors"} -> AUTHORIZED | NOT_AUTHORIZED | CONFLICT
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("authority", help="Authority as an object: signed roots, grants that only narrow, quorum, "
                                         "declared precedence, conflict yields nothing (docs/AUTHORITY.md)")
    s = p.add_subparsers(dest="authority_cmd")
    s.add_parser("demo")
    f = s.add_parser("fuzz")
    f.add_argument("--n", type=int, default=300)
    f.add_argument("--seed", type=int, default=0)
    c = s.add_parser("check")
    c.add_argument("bundle")
    c.add_argument("--json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "authority":
        return False
    cmd = getattr(args, "authority_cmd", None)
    if cmd in (None, "demo"):
        from contradish import authority_demo as D
        print(D.render(D.run()))
        return True
    if cmd == "fuzz":
        from contradish import authority_demo as D
        r = D.fuzz(args.n, args.seed)
        t = r["tally"]
        print(f"{t['worlds']} random worlds: {t['AUTHORIZED']} authorized, {t['NOT_AUTHORIZED']} not authorized, "
              f"{t['CONFLICT']} conflicts")
        print("two implementations agree; no amplification; order invariant; revocation monotone; a dissent never "
              "authorizes; time fails closed; offsets do not matter: " +
              ("all hold" if not r["problems"] else f"{len(r['problems'])} PROBLEMS"))
        for p in r["problems"][:10]:
            print("  ", p)
        w = D.decision_sweep()
        print(f"{w['worlds']} decision states over three owners, every one: implementations agree and a dissent never "
              "authorizes: " + ("all hold" if not w["problems"] else f"{len(w['problems'])} PROBLEMS"))
        for p in w["problems"][:10]:
            print("  ", p)
        sys.exit(0 if not r["problems"] and not w["problems"] else 1)
    if cmd == "check":
        from contradish import authority as A
        b = json.load(open(args.bundle, encoding="utf-8"))
        r = A.evaluate(b["statements"], b["act"], b["anchors"])
        print(json.dumps(r, indent=1) if args.json else r["verdict"] + "".join(f"\n  {x}" for x in r.get("reasons", [])))
        sys.exit(0 if r["verdict"] == "AUTHORIZED" else 1)
    return True
