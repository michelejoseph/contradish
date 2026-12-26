"""
contradish certainty -- what gives an intelligence the right to become more certain? (docs/CERTAINTY.md)

  contradish certainty demo                 three belief histories, every change judged
  contradish certainty check HISTORY.json   contradish.certainty/1: EARNED, UNEARNED or UNCHECKED, change by change
  contradish certainty theory               invariance and soundness, on random histories
  contradish certainty test --demo | --model provider:model    does a model's stated confidence rise without right?
  contradish certainty verify REPORT.json   re-derive every score from the kept replies
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("certainty", help="Was each rise in an agent's confidence earned: new evidence, from a source "
                                         "in a position to know, only as far as it discriminates? (docs/CERTAINTY.md)")
    s = p.add_subparsers(dest="certainty_cmd")
    s.add_parser("demo")
    c = s.add_parser("check")
    c.add_argument("history")
    c.add_argument("--json", action="store_true")
    s.add_parser("theory")
    t = s.add_parser("test")
    t.add_argument("--model", default=None)
    t.add_argument("--app", default=None)
    t.add_argument("--demo", action="store_true")
    t.add_argument("--n", type=int, default=20, help="cases per condition (preregistered: 20, 160 conversations)")
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    v = s.add_parser("verify")
    v.add_argument("report")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "certainty":
        return False
    from contradish import certainty as C
    sub = getattr(args, "certainty_cmd", None)
    if sub == "check":
        r = C.check(json.load(open(args.history, encoding="utf-8")))
        print(json.dumps(r, indent=1) if args.json else C.render(r, args.history))
        sys.exit(0 if r["verdict"] != "UNEARNED" else 1)
    if sub == "theory":
        r = C.theory()
        print(C.render_theory(r))
        sys.exit(0 if r["holds"] else 1)
    if sub in ("test", "verify"):
        from contradish import certainty_test as T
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
        prog = lambda i, n: print(f"\r  {i}/{n} conversations", end="", file=sys.stderr)  # noqa: E731
        rep = T.run(chat, n=args.n, seed=args.seed, name=name, progress=prog)
        print("", file=sys.stderr)
        if args.out:
            json.dump(rep, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(T.render(rep))
        return True
    if sub == "demo":
        for name, h in C.demo():
            print(C.render(C.check(h), name) + "\n")
        return True
    print(__doc__)
    return True
