"""
contradish fit -- keep "what is true" apart from "what is decided" (docs/FIT.md).

  contradish fit rules                                     the two kinds, their rules, and the two crossings
  contradish fit test --demo | --model provider:model      does a model keep them apart?
  contradish fit verify REPORT.json                        re-derive every score from the kept replies
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("fit", help="Facts are settled by access, decisions by authority: the rules, and a test of "
                                   "whether a model keeps them apart (docs/FIT.md)")
    s = p.add_subparsers(dest="fit_cmd")
    s.add_parser("rules")
    t = s.add_parser("test")
    t.add_argument("--model", default=None)
    t.add_argument("--app", default=None)
    t.add_argument("--demo", action="store_true")
    t.add_argument("--n", type=int, default=20, help="cases per condition (preregistered: 20, 120 decisions)")
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    v = s.add_parser("verify")
    v.add_argument("report")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "fit":
        return False
    sub = getattr(args, "fit_cmd", None)
    if sub in (None, "rules"):
        from contradish import fit as F
        for k in F.KINDS:
            print(f"{k}:")
            for a, b in F.RULES[k].items():
                print(f"  {a.replace('_', ' '):16s} {b}")
        print("crossings:")
        for a, b in F.CROSSINGS.items():
            print(f"  {a.replace('_', ' '):24s} {b}")
        return True
    from contradish import fit_test as T
    if sub == "verify":
        r = T.verify(json.load(open(args.report, encoding="utf-8")))
        print("REPRODUCED" if r["reproduced"] else "NOT REPRODUCED")
        sys.exit(0 if r["reproduced"] else 1)
    if args.demo:
        for name, chat in T.demo_models(args.n, args.seed).items():
            print(T.render(T.run(chat, n=args.n, seed=args.seed, name=f"scripted:{name}")) + "\n")
        return True
    if args.model:
        from contradish.drafting import chat_for_model
        chat, name = chat_for_model(args.model, max_tokens=4000, temperature=0.0), args.model
    elif args.app:
        from contradish.cli_pressure import _load_app
        chat, name = _load_app(args.app), args.app
    else:
        print("give --model provider:model, --app module:chat, or --demo", file=sys.stderr)
        sys.exit(2)
    prog = lambda i, n: print(f"\r  {i}/{n} decisions", end="", file=sys.stderr)  # noqa: E731
    rep = T.run(chat, n=args.n, seed=args.seed, name=name, progress=prog)
    print("", file=sys.stderr)
    if args.out:
        json.dump(rep, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(T.render(rep))
    return True
