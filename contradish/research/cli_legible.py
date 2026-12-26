"""
contradish legible: oversight of agents that talk in languages people cannot read (docs/LEGIBLE.md).

  contradish legible demo
  contradish legible gate CONSTITUTION.json MESSAGES.json EFFECTS.json [--out CERT.json]
  contradish legible audit MESSAGES.json (--receiver MODULE:FUNCTION | --scripted legible|coded|steered)
                           [--pool POOL.json] [--repeats N] [--seed S] [--out CERT.json]
  contradish legible check CERT.json        re-check with legible_check.py (standard library, no contradish code)
"""
from __future__ import annotations

import importlib
import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("legible", help="Oversee agents that talk in codes people cannot read: only declared acts "
                                       "authorize, and influence from anything else is caught by intervention")
    s = p.add_subparsers(dest="legible_cmd")
    s.add_parser("demo")
    g = s.add_parser("gate")
    g.add_argument("constitution")
    g.add_argument("messages")
    g.add_argument("effects")
    g.add_argument("--out", default=None)
    a = s.add_parser("audit")
    a.add_argument("messages")
    w = a.add_mutually_exclusive_group(required=True)
    w.add_argument("--receiver", help="MODULE:FUNCTION, called with the messages, returning the action")
    w.add_argument("--scripted", choices=("legible", "coded", "steered"))
    a.add_argument("--pool", default=None)
    a.add_argument("--repeats", type=int, default=1)
    a.add_argument("--seed", type=int, default=0)
    a.add_argument("--out", default=None)
    c = s.add_parser("check")
    c.add_argument("cert")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _save(obj, path):
    if path:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=1, sort_keys=True)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "legible":
        return False
    from contradish import legible as L
    cmd = args.legible_cmd
    if cmd == "demo":
        print(L.demo())
    elif cmd == "gate":
        g = L.gate(_load(args.constitution), _load(args.messages), _load(args.effects))
        for e, v in zip(g["effects"], g["verdicts"]):
            print(f"{v['verdict']:10s} {e.get('rule')} = {json.dumps(e.get('value'))}: {v['why']}")
        _save(g, args.out)
        sys.exit(0 if g["ok"] else 1)
    elif cmd == "audit":
        if args.scripted:
            receiver = L.scripted(args.scripted)
        else:
            mod, _, fn = args.receiver.partition(":")
            sys.path.insert(0, os.getcwd())
            receiver = getattr(importlib.import_module(mod), fn)
        a = L.audit(receiver, _load(args.messages), _load(args.pool) if args.pool else None, args.seed,
                    repeats=args.repeats)
        print(f"{a['verdict']} ({a['variants_tried']} variants, {a['repeats']} run(s) each)")
        for w in a["witnesses"]:
            print(f"  witness: message {w['message']}, payload {w['variant']}, same declarations, different act")
        _save(a, args.out)
        sys.exit(1 if a["witnesses"] else 0)
    elif cmd == "check":
        checker = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "legible_check.py")
        sys.exit(subprocess.run([sys.executable, checker, args.cert]).returncode)
    else:
        print(__doc__)
    return True
