"""
contradish watch: a drift monitor for deployed agents (docs/WATCH.md). Replay an agent's decision log against its
policy's register and flag every decision that changed with no authorized cause.

  contradish watch demo
  contradish watch run REGISTER LOG.jsonl [--out WATCH.json] [--receipts DIR]   exit 1 when anything is flagged
  contradish watch check WATCH.json [--log LOG.jsonl] [--register DIR]          re-derive with watch_check.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("watch", help="A drift monitor for deployed agents: replay a decision log against the "
                                     "policy's register and flag every change with no authorized cause")
    s = p.add_subparsers(dest="watch_cmd")
    s.add_parser("demo")
    r = s.add_parser("run")
    r.add_argument("register")
    r.add_argument("log")
    r.add_argument("--out", default=None)
    r.add_argument("--receipts", default=None, help="write one checkable certificate per flagged decision here")
    c = s.add_parser("check")
    c.add_argument("cert")
    c.add_argument("--log", default=None)
    c.add_argument("--register", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "watch":
        return False
    from contradish import watch as W
    cmd = args.watch_cmd
    if cmd == "demo":
        print(W.demo())
    elif cmd == "run":
        try:
            cert = W.watch(args.register, W.load_log(args.log))
        except (OSError, ValueError) as e:
            print(f"watch: {e}", file=sys.stderr)
            sys.exit(2)
        print(W.render(cert))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(cert, f, indent=1, sort_keys=True)
            print(f"\ncertificate -> {args.out}  (check: contradish watch check {args.out} --log {args.log})")
        if args.receipts:
            os.makedirs(args.receipts, exist_ok=True)
            for r in W.receipts(cert):
                path = os.path.join(args.receipts, f"{r['decisions'][0]['id']}.json")
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(r, f, indent=1, sort_keys=True)
            print(f"one receipt per flagged decision -> {args.receipts}")
        sys.exit(1 if cert["summary"]["flagged"] else 0)
    elif cmd == "check":
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        argv = [sys.executable, "-I", os.path.join(here, "watch_check.py"), args.cert]
        if args.log:
            argv += ["--log", args.log]
        if args.register:
            argv += ["--register", args.register]
        sys.exit(subprocess.call(argv))
    else:
        print(__doc__)
    return True
