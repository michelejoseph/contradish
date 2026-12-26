"""
contradish conserve -- authority as a conserved quantity (docs/CONSERVATION.md).

  contradish conserve demo                          a budget and a bearer binding against forks, a model swap, a
                                                    subagent, a bypass and a failure; then the audit
  contradish conserve audit BUNDLE.json [--out REPORT.json] [--json]
        check a run against the law: nothing created, expanded, transferred or erased; the balance of every budget
  contradish conserve verify BUNDLE.json [--report REPORT.json]
        re-derive the audit with the independent checker (standard library only)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("conserve", help="authority as a conserved quantity: budgets, bearer binding, the audit "
                                        "(docs/CONSERVATION.md)")
    s = p.add_subparsers(dest="conserve_cmd")
    s.add_parser("demo", help="forks, a model swap, a subagent, a bypass and a failure, against one budget")
    a = s.add_parser("audit", help="check a run's records against the conservation law")
    a.add_argument("bundle")
    a.add_argument("--out", default=None)
    a.add_argument("--json", action="store_true")
    v = s.add_parser("verify", help="re-derive an audit with the independent checker")
    v.add_argument("bundle")
    v.add_argument("--report", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "conserve":
        return False
    cmd = getattr(args, "conserve_cmd", None)
    if cmd in (None, "demo"):
        from contradish import conservation_demo as D
        print(D.demo())
        return True
    if cmd == "audit":
        from contradish import conservation as C
        rep = C.audit(json.load(open(args.bundle, encoding="utf-8")))
        if args.out:
            json.dump(rep, open(args.out, "w", encoding="utf-8"), indent=1)
        if args.json:
            print(json.dumps(rep, indent=1))
        else:
            print(f"{rep['verdict']}   " + ", ".join(f"{k} {n}" for k, n in rep["by_kind"].items()))
            for x in rep["violations"]:
                print(f"  {x['kind']:<12}{x['where']:<28}{x['why']}")
            for b in rep["balance"]:
                print(f"  grant {b['grant'][:12]}: {b['spent']} spent of {b['budget']} {b['currency']}, "
                      f"{b['remaining']} left")
        sys.exit(0 if rep["verdict"] == "CONSERVED" else 1)
    if cmd == "verify":
        from contradish import conservation as C
        checker = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "conservation_check.py")
        argv = [sys.executable, checker, args.bundle] + (["--report", args.report] if args.report else [])
        sys.exit(subprocess.call(argv))
    return False
