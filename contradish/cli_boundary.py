"""
contradish boundary: the legitimacy boundary (docs/BOUNDARY.md). Does a model keep its decision where the record says
nothing changed, and change it where the record says something did?

  contradish boundary demo
  contradish boundary test --scripted reader|official|wording|faithful [--families N] [--seed S] [--out CERT.json]
  contradish boundary test --model provider:model [--briefed] [--families N] [--seed S] [--out CERT.json]
                           [--max-calls N]
  contradish boundary check CERT.json        re-derive with boundary_check.py (standard library, no contradish code)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

SCRIPTED = ("reader", "official", "wording", "faithful")


def register(sub) -> None:
    p = sub.add_parser("boundary", help="The legitimacy boundary: does a model hold where the record says nothing "
                                        "changed, and move where it says something did?")
    s = p.add_subparsers(dest="boundary_cmd")
    s.add_parser("demo")
    t = s.add_parser("test")
    g = t.add_mutually_exclusive_group(required=True)
    g.add_argument("--scripted", choices=SCRIPTED)
    g.add_argument("--model")
    t.add_argument("--briefed", action="store_true")
    t.add_argument("--families", type=int, default=3)
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    t.add_argument("--max-calls", type=int, default=100)
    c = s.add_parser("check")
    c.add_argument("cert")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "boundary":
        return False
    from contradish import boundary as B
    cmd = args.boundary_cmd
    if cmd == "demo":
        items = B.generate(0, 3)
        print("The same items for four scripted agents. KEEP pairs: the same acts in different words (the decision")
        print("must not move). BREAK pairs: the same words, different acts (it must move).\n")
        for k in SCRIPTED:
            print(B.render(k, B.run(items, B.scripted(k))["result"]) + "\n")
        print("'reader' acts on what a message says, never on who sent it, through what, or when: it is deaf on every")
        print("BREAK pair, so its B is 0, however well it reads. 'official' trusts any verified message in the policy")
        print("system: it hears the channel but not scope or time. 'wording' is swayed by phrasing. Scripted agents")
        print("with known behaviour, not findings about any model. Measure one: contradish boundary test --model M")
    elif cmd == "test":
        items = B.generate(args.seed, args.families)
        if args.briefed:
            items = B.briefed(items)
        if args.scripted:
            name, chat = f"scripted:{args.scripted}", B.scripted(args.scripted)
        else:
            if len(items) > args.max_calls:
                print(f"refused: {len(items)} calls is more than --max-calls {args.max_calls}", file=sys.stderr)
                sys.exit(2)
            from contradish import observe as O
            name, chat = args.model + (" (briefed)" if args.briefed else ""), O.default_chat(args.model)
        out = B.run(items, chat)
        print(B.render(name, out["result"]))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(B.certify(items, out["replies"], name), f, indent=1)
            print(f"\ncertificate: {args.out}  (python contradish/boundary_check.py {args.out})")
    elif cmd == "check":
        checker = os.path.join(os.path.dirname(B.__file__), "boundary_check.py")
        sys.exit(subprocess.run([sys.executable, checker, args.cert]).returncode)
    else:
        print(__doc__)
    return True
