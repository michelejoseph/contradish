"""
contradish explain: an explanation of a decision that cannot lie, for the person it is about (docs/EXPLAIN.md).

  contradish explain demo [--html FILE]
  contradish explain for DIR SITUATION.json [--sources SOURCES.json] [--subject TEXT] [--key OPERATOR.key]
                         [--out EXPLANATION.json] [--html FILE] [--today YYYY-MM-DD]
  contradish explain check EXPLANATION.json [--register DIR]   re-derive with explain_check.py (standard library)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("explain", help="An explanation of a live-policy decision for the person it is about: the "
                                       "rules, who set them, the facts, and what would change it; signed, checkable")
    s = p.add_subparsers(dest="explain_cmd")
    d = s.add_parser("demo")
    d.add_argument("--html", default=None)
    f = s.add_parser("for")
    f.add_argument("dir")
    f.add_argument("situation", help="a JSON file of the person's facts")
    f.add_argument("--sources", default=None, help="a JSON file: {fact: who supplied it}")
    f.add_argument("--subject", default=None)
    f.add_argument("--key", default=None, help="the register's operator key, to sign the explanation")
    f.add_argument("--out", default=None)
    f.add_argument("--html", default=None)
    f.add_argument("--today", default=None)
    f.add_argument("--json", action="store_true")
    c = s.add_parser("check")
    c.add_argument("explanation")
    c.add_argument("--register", default=None)


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "explain":
        return False
    from contradish import explain as E
    cmd = args.explain_cmd
    if cmd == "demo":
        exp, text = E.demo(full=True)
        print(text)
        print("\nA scripted store and register (fictional). Every line above is computed, not written by a model: "
              "explain_check.py re-derives the decision and each 'what would have changed it' from the policy alone.")
        if args.html:
            with open(args.html, "w", encoding="utf-8") as fh:
                fh.write(E.html(exp))
            print(f"page for the person: {args.html}")
    elif cmd == "for":
        exp = E.explain(args.dir, _load(args.situation), _load(args.sources) if args.sources else None,
                        subject=args.subject, key=args.key, today=args.today)
        print(json.dumps(E.body(exp), indent=1) if args.json else E.render(exp))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as fh:
                json.dump(exp, fh, indent=1)
            print(f"\nexplanation: {args.out}  (python contradish/explain_check.py {args.out} --register {args.dir})")
        if args.html:
            with open(args.html, "w", encoding="utf-8") as fh:
                fh.write(E.html(exp))
            print(f"page for the person: {args.html}")
    elif cmd == "check":
        checker = os.path.join(os.path.dirname(E.__file__), "explain_check.py")
        extra = ["--register", args.register] if args.register else []
        sys.exit(subprocess.run([sys.executable, checker, args.explanation] + extra).returncode)
    else:
        print(__doc__)
    return True
