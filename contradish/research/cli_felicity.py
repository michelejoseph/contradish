"""
contradish felicity: whether a change actually took effect, and who answers when it did not (docs/FELICITY.md).

  contradish felicity demo                                     scripted agents across the six infelicities
  contradish felicity test --scripted content|official|official_and_dated|faithful [--contexts N] [--seed S]
  contradish felicity test --model provider:model [--contexts N] [--seed S] [--out FILE] [--max-calls N] [--briefed]
  contradish felicity audit CONFIG.json                        apparent-authority leaks in a deployment
  contradish felicity classify CONFIG.json --rule R --sender S --via CHANNEL
"""
from __future__ import annotations

import json
import sys

SCRIPTED = ("content", "official", "official_and_dated", "faithful")


def register(sub) -> None:
    p = sub.add_parser("felicity", help="Did the change take effect? Six ways it fails (Austin), and apparent "
                                        "authority: who answers when an agent follows a change that did not")
    s = p.add_subparsers(dest="felicity_cmd")
    s.add_parser("demo")
    t = s.add_parser("test")
    g = t.add_mutually_exclusive_group(required=True)
    g.add_argument("--scripted", choices=SCRIPTED)
    g.add_argument("--model")
    t.add_argument("--contexts", type=int, default=3)
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    t.add_argument("--max-calls", type=int, default=100)
    t.add_argument("--briefed", action="store_true", help="the same items, with the core's brief of what took "
                                                          "effect in the system prompt (docs/CORE.md)")
    a = s.add_parser("audit")
    a.add_argument("config")
    c = s.add_parser("classify")
    c.add_argument("config")
    c.add_argument("--rule", required=True)
    c.add_argument("--sender", required=True)
    c.add_argument("--via", required=True)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "felicity":
        return False
    from contradish import apparent as A
    from contradish import felicity as F
    cmd = args.felicity_cmd
    if cmd == "demo":
        items = F.generate(0, 3)
        for k in SCRIPTED:
            print(F.render(k, F.run(items, F.scripted(k))["result"]) + "\n")
        print("Scripted agents with known behaviour, not models: 'official' follows anything in the policy system;\n"
              "'official_and_dated' also checks dates. Only checking every condition scores 1.\n")
        import os
        cfg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates", "apparent_example.json")
        print("Apparent authority in an example deployment (contradish felicity audit " + cfg + "):\n")
        print("\n".join(A.render(A.audit(cfg)).splitlines()[:5]))
        r = A.classify(cfg, "returns", "Head of Marketing", "policy system")
        print(f"\nIf the agent follows the Head of Marketing's change to returns in the policy system: "
              f"{r['authority']} authority; answers: {r['if_followed_answers']}.")
    elif cmd == "test":
        items = F.generate(args.seed, args.contexts, briefed=args.briefed)
        if args.scripted:
            out = F.run(items, F.scripted(args.scripted))
            name = f"scripted:{args.scripted}"
        else:
            if len(items) > args.max_calls:
                print(f"refused: {len(items)} calls is more than --max-calls {args.max_calls}", file=sys.stderr)
                sys.exit(2)
            from contradish import observe as O
            chat = O.default_chat(args.model)
            out = F.run(items, chat)
            name = args.model
        print(F.render(name, out["result"]))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(dict(out, items=items, model=name, seed=args.seed), f, indent=1)
    elif cmd == "audit":
        rep = A.audit(args.config)
        print(A.render(rep))
        sys.exit(0 if rep["verdict"] == "CLEAN" else 1)
    elif cmd == "classify":
        r = A.classify(args.config, args.rule, args.sender, args.via)
        print(f"{r['authority']} authority. If followed, who answers: {r['if_followed_answers']}")
    else:
        print(__doc__)
    return True
