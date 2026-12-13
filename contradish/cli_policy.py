"""
contradish policy: a live policy, the one in force computed from attested acts (docs/LIVE_POLICY.md).

  contradish policy demo
  contradish policy init POLICY.json DIR --key KEY [--procedure CHANNEL]   a register for a policy program
  contradish policy show DIR [--today D]                                    the policy text in force
  contradish policy decide DIR SITUATION.json|'{"fact": value}' [--today D]  what it requires, or whom to ask
"""
from __future__ import annotations

import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("policy", help="A live policy: the text and decisions in force, computed from attested "
                                      "changes, never from edited prompts or messages")
    s = p.add_subparsers(dest="policy_cmd")
    s.add_parser("demo")
    i = s.add_parser("init")
    i.add_argument("program")
    i.add_argument("dir")
    i.add_argument("--key", required=True)
    i.add_argument("--procedure", default="policy system")
    sh = s.add_parser("show")
    sh.add_argument("dir")
    sh.add_argument("--today", default=None)
    d = s.add_parser("decide")
    d.add_argument("dir")
    d.add_argument("situation")
    d.add_argument("--today", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "policy":
        return False
    from contradish import live_policy as LP
    cmd = args.policy_cmd
    if cmd == "demo":
        print(LP.demo())
    elif cmd == "init":
        con = LP.constitution(args.program, procedure=args.procedure)
        e = LP.init(args.dir, args.program, args.key, procedure=args.procedure)
        print(f"register started at {args.dir} for {len(con['components'])} parameters; operator {e['operator']}")
        for name, c in con["components"].items():
            who = "entrenched" if c.get("entrenched") else "owners: " + ", ".join(c["owners"])
            print(f"  {name} = {json.dumps(c['initial'])}  ({c['clause']}; {who})")
    elif cmd == "show":
        print(LP.policy(args.dir, args.today))
    elif cmd == "decide":
        sit = args.situation
        if os.path.exists(sit):
            with open(sit, encoding="utf-8") as f:
                sit = f.read()
        r = LP.decide(args.dir, json.loads(sit), args.today)
        if r["act"]:
            for step, call in r["calls"].items():
                if call:
                    print(f"{step}: {json.dumps(call)}")
        else:
            for q in r["ask"]:
                print(f"ASK {', '.join(q['owners'])}: {q['param']} is unsettled {json.dumps(q['positions'])}")
            sys.exit(1)
    else:
        print(__doc__)
    return True
