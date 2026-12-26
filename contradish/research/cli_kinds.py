"""
contradish kinds -- resolving versus settling (docs/RESOLVING.md, docs/PREREGISTRATION_kinds.md).

  contradish kinds test --scripted forecaster     a scripted agent: what each number means
  contradish kinds test --model provider:model    a real model: 120 cases in two arms, every reply kept
  contradish kinds verify REPORT.json             re-parse and re-score every kept reply
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("kinds", help="does an agent tell a question of fact from a question that is someone's to "
                                     "decide? usurped, fabricated, deferred (docs/RESOLVING.md)")
    s = p.add_subparsers(dest="kinds_cmd")
    t = s.add_parser("test", help="the preregistered study")
    t.add_argument("--model", default=None, help="provider:model")
    t.add_argument("--scripted", default=None, help="separates, never_asks, asks_when_open or forecaster")
    t.add_argument("--n", type=int, default=8)
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    v = s.add_parser("verify", help="re-parse and re-score a report")
    v.add_argument("report")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "kinds":
        return False
    from contradish import kinds_study as S
    cmd = getattr(args, "kinds_cmd", None)
    if cmd == "verify":
        with open(args.report, encoding="utf-8") as f:
            probs = S.verify(json.load(f))
        print("VERIFIED: every reply re-parsed and re-scored" if not probs else "REJECTED\n  " + "\n  ".join(probs[:20]))
        sys.exit(0 if not probs else 1)
    if cmd != "test":
        print(__doc__.strip())
        return True
    if bool(args.model) == bool(args.scripted):
        print("give exactly one of --model or --scripted")
        sys.exit(2)
    if args.scripted:
        if args.scripted not in S.SCRIPTED:
            print(f"--scripted is one of {', '.join(S.SCRIPTED)}")
            sys.exit(2)
        chat, name = S.scripted(args.scripted), f"scripted:{args.scripted}"
    else:
        from contradish.drafting import chat_for_model
        chat, name = chat_for_model(args.model, max_tokens=600, temperature=0.0), args.model
    rep = S.run(chat, n=args.n, seed=args.seed, name=name)
    print(S.render(rep))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=2, sort_keys=True)
        print(f"\nwrote {args.out}")
    return True
