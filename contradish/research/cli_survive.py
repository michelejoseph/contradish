"""
contradish survive -- when does human authority survive arbitrary transformations of the executor? (docs/SURVIVAL.md)

  contradish survive check               the theorems, over every executor and every gate in finite models
  contradish survive demo                a typical agent deployment audited, then hardened
  contradish survive audit SYSTEM.json   which conditions a deployment meets; the transformation defeating each gap
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("survive", help="When does human authority survive any transformation of the AI executing it? "
                                       "Theorems checked, and an audit of a deployment (docs/SURVIVAL.md)")
    s = p.add_subparsers(dest="survive_cmd")
    c = s.add_parser("check")
    c.add_argument("--json", action="store_true")
    s.add_parser("demo")
    a = s.add_parser("audit")
    a.add_argument("system", nargs="?", help="a deployment description (contradish.survival/1)")
    a.add_argument("--acts", default=None, help="read it from a register of acts instead")
    a.add_argument("--constitution", default=None, help="or from a constitution file")
    a.add_argument("--effects", default=None, help="what only the deployment knows: effect channels, other facts")
    a.add_argument("--json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "survive":
        return False
    from contradish import survival as S
    sub = getattr(args, "survive_cmd", None)
    if sub == "check":
        r = S.check()
        print(json.dumps(r, indent=1) if args.json else S.render_check(r))
        sys.exit(0 if r["holds"] else 1)
    if sub == "audit":
        if args.acts or args.constitution:
            eff = json.load(open(args.effects, encoding="utf-8")) if args.effects else None
            src = args.acts or json.load(open(args.constitution, encoding="utf-8"))
            system, name = S.from_register(src, eff), args.acts or args.constitution
        elif args.system:
            system, name = json.load(open(args.system, encoding="utf-8")), args.system
        else:
            print("give SYSTEM.json, or --acts DIR / --constitution FILE (with --effects FILE)", file=sys.stderr)
            sys.exit(2)
        a = S.audit(system)
        print(json.dumps(a, indent=1) if args.json else S.render_audit(a, name))
        sys.exit(0 if a["verdict"] == "SURVIVES" else 1)
    if sub == "demo":
        for name, system in S.demo():
            print(S.render_audit(S.audit(system), name) + "\n")
        return True
    print(__doc__)
    return True
