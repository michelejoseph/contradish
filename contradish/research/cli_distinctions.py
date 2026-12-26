"""
contradish distinctions: what a model can learn, and what it must be given (docs/DISTINCTIONS.md).

  contradish distinctions catalog                           the same words, two right answers, decided by a record
  contradish distinctions theory [--out CERT.json]          no reader of the words beats chance on any of them
  contradish distinctions force [CASE.json] [--out CERT]    nothing a person says is nothing: what each message did
  contradish distinctions flow [CASE.json] [--out CERT]     confidence and consent: what may be told, and to whom
  contradish distinctions verify CERT.json                  re-derive with distinctions_check.py (standard library)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("distinctions", help="What a model can learn and what it must be given: standing, force, "
                                            "confidence, consent; each checked, each carried")
    s = p.add_subparsers(dest="distinctions_cmd")
    s.add_parser("catalog")
    for name in ("theory", "force", "flow"):
        c = s.add_parser(name)
        if name != "theory":
            c.add_argument("case", nargs="?", default=None)
        c.add_argument("--out", default=None)
        c.add_argument("--json", action="store_true")
    v = s.add_parser("verify")
    v.add_argument("cert")


def _emit(cert, text, args, what):
    print(json.dumps(cert, indent=1, ensure_ascii=False) if args.json else text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(cert, f, indent=1, ensure_ascii=False)
        if not args.json:
            print(f"\ncertificate: {args.out}  (contradish distinctions verify {args.out})")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "distinctions":
        return False
    from contradish import distinctions as D
    cmd = args.distinctions_cmd
    if cmd == "catalog":
        print(D.render_catalog())
    elif cmd == "theory":
        t = D.theory()
        _emit(t, D.render_theory(t), args, "theory")
        if not t["holds"]:
            sys.exit(1)
    elif cmd in ("force", "flow"):
        mod = __import__(f"contradish.{cmd}", fromlist=[cmd])
        case = mod.DEMO
        if args.case:
            with open(args.case, encoding="utf-8") as f:
                case = json.load(f)
        cert = mod.run(case)
        _emit(cert, mod.render(cert), args, cmd)
    elif cmd == "verify":
        checker = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "distinctions_check.py")
        sys.exit(subprocess.run([sys.executable, checker, args.cert]).returncode)
    else:
        print(__doc__)
    return True
