"""
contradish warrant: every claim an AI makes, traced to someone with standing or marked hearsay (docs/WARRANT.md).

  contradish warrant demo
  contradish warrant check CASE.json [--out CERT.json] [--json]   the warrant of each claim in the case's answer
  contradish warrant verify CASE.json CERT.json                    re-derive with warrant_check.py (standard library)
  contradish warrant collapse [--generations N] [--seed S]         AI text trained on AI text, certificates dropped or kept
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("warrant", help="Every claim an AI makes, traced to a declarant with standing or marked "
                                       "hearsay; and warrant collapse when AI text trains AI")
    s = p.add_subparsers(dest="warrant_cmd")
    s.add_parser("demo")
    c = s.add_parser("check")
    c.add_argument("case")
    c.add_argument("--out", default=None)
    c.add_argument("--json", action="store_true")
    v = s.add_parser("verify")
    v.add_argument("case")
    v.add_argument("cert")
    k = s.add_parser("collapse")
    k.add_argument("--generations", type=int, default=10)
    k.add_argument("--seed", type=int, default=0)
    k.add_argument("--json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "warrant":
        return False
    from contradish import warrant as W
    cmd = args.warrant_cmd
    if cmd == "demo":
        print(W.demo())
    elif cmd == "check":
        with open(args.case, encoding="utf-8") as f:
            case = json.load(f)
        cert = W.warrant(case)
        print(json.dumps(cert, indent=1) if args.json else W.render(cert))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(cert, f, indent=1, ensure_ascii=False)
            print(f"certificate: {args.out}  (contradish warrant verify {args.case} {args.out})")
    elif cmd == "verify":
        checker = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "warrant_check.py")
        sys.exit(subprocess.run([sys.executable, checker, args.case, args.cert]).returncode)
    elif cmd == "collapse":
        rows = W.collapse(generations=args.generations, seed=args.seed)
        print(json.dumps(rows, indent=1) if args.json else W.render_collapse(rows))
    else:
        print(__doc__)
    return True
