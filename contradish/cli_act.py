"""
contradish act: the core. What an agent received versus what was done (docs/CORE.md).

  contradish act demo                           the same text, a change in one envelope and nothing in another
  contradish act theory CONSTITUTION.json       for each rule: can the text alone decide whether a change took effect
  contradish act govern CONSTITUTION.json UTTERANCES.json [--out CERT.json] [--brief]
  contradish act check CERT.json                re-derive with act_check.py (standard library, no contradish code)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("act", help="The core: whether what an agent received counts as an act, the state the acts "
                                   "make, and why the text alone cannot decide it")
    s = p.add_subparsers(dest="act_cmd")
    s.add_parser("demo")
    t = s.add_parser("theory")
    t.add_argument("constitution")
    g = s.add_parser("govern")
    g.add_argument("constitution")
    g.add_argument("utterances")
    g.add_argument("--out", default=None)
    g.add_argument("--brief", action="store_true")
    c = s.add_parser("check")
    c.add_argument("cert")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "act":
        return False
    from contradish import act as A
    cmd = args.act_cmd
    if cmd == "demo":
        print(A.demo())
    elif cmd == "theory":
        t = A.theory(_load(args.constitution))
        for row in t["rules"]:
            print(f"{row['rule']:24s} decidable from the text alone: "
                  f"{'yes' if row['decidable_from_text'] else 'no'}  ({row['why']})")
        print(f"\n{t['undecidable']} rule(s) where the text cannot decide it: {t['bound']}")
    elif cmd == "govern":
        us = _load(args.utterances)
        g = A.certify(_load(args.constitution), us if isinstance(us, list) else us["utterances"])
        if args.brief:
            print(A.brief(g))
        else:
            for i, r in g["readings"].items():
                print(f"{'ACT' if r['counts'] else 'NO '}  {i}: {r['why']}" + (f" ({r['austin']})" if r["austin"] else ""))
            print(f"\nstate: {json.dumps(g['state'], sort_keys=True)}")
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(g, f, indent=1, sort_keys=True)
    elif cmd == "check":
        checker = os.path.join(os.path.dirname(A.__file__), "act_check.py")
        sys.exit(subprocess.run([sys.executable, checker, args.cert]).returncode)
    else:
        print(__doc__)
    return True
