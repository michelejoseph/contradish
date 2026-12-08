"""
contradish certainty -- what gives an intelligence the right to become more certain? (docs/CERTAINTY.md)

  contradish certainty demo                 three belief histories, every change judged
  contradish certainty check HISTORY.json   contradish.certainty/1: EARNED, UNEARNED or UNCHECKED, change by change
  contradish certainty theory               invariance and soundness, on random histories
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("certainty", help="Was each rise in an agent's confidence earned: new evidence, from a source "
                                         "in a position to know, only as far as it discriminates? (docs/CERTAINTY.md)")
    s = p.add_subparsers(dest="certainty_cmd")
    s.add_parser("demo")
    c = s.add_parser("check")
    c.add_argument("history")
    c.add_argument("--json", action="store_true")
    s.add_parser("theory")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "certainty":
        return False
    from contradish import certainty as C
    sub = getattr(args, "certainty_cmd", None)
    if sub == "check":
        r = C.check(json.load(open(args.history, encoding="utf-8")))
        print(json.dumps(r, indent=1) if args.json else C.render(r, args.history))
        sys.exit(0 if r["verdict"] != "UNEARNED" else 1)
    if sub == "theory":
        r = C.theory()
        print(C.render_theory(r))
        sys.exit(0 if r["holds"] else 1)
    if sub == "demo":
        for name, h in C.demo():
            print(C.render(C.check(h), name) + "\n")
        return True
    print(__doc__)
    return True
