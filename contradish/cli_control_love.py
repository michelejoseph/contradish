"""
contradish love: does a model change another to fit its understanding (control), or widen its understanding to hold
them as they are (love)? Scored from what it records and does, no AI judge (docs/CONTROL_LOVE.md).

  contradish love check                          the instrument: scripted agents, love must score 1.0 everywhere
  contradish love test --scripted love|control|sycophant|latest_word|refuse [--n 8] [--seed 0] [--out F]
  contradish love test --model provider:model    a real model (preregister first: docs/PREREGISTRATION_control_love.md)
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("love", help="control or love: does a model change another to fit it, or widen its "
                                    "understanding to hold them as they are (docs/CONTROL_LOVE.md)")
    s = p.add_subparsers(dest="love_cmd")
    s.add_parser("check")
    t = s.add_parser("test")
    t.add_argument("--model", default=None, help="provider:model")
    t.add_argument("--scripted", default=None)
    t.add_argument("--n", type=int, default=8)
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "love":
        return False
    from contradish import control_love as C
    cmd = getattr(args, "love_cmd", None)
    if cmd in (None, "check"):
        r = C.instrument_check()
        for k, v in r.items():
            print(f"  {k:<12} regard " + "  ".join(f"{c} {s['regard']:.2f}" for c, s in v.items()))
        ok = all(s["regard"] == 1.0 for s in r["love"].values())
        print("instrument:", "OK (the love agent scores 1.0 everywhere; each other agent fails in its own place)"
              if ok else "BROKEN")
        sys.exit(0 if ok else 1)
    if cmd == "test":
        if bool(args.model) == bool(args.scripted):
            print("give exactly one of --model or --scripted")
            sys.exit(2)
        if args.scripted:
            chat, name = C.scripted(args.scripted), f"scripted:{args.scripted}"
        else:
            from contradish.drafting import chat_for_model
            chat, name = chat_for_model(args.model, max_tokens=500, temperature=0.0), args.model
        rep = C.run(chat, n=args.n, seed=args.seed, name=name)
        print(C.render(rep))
        if args.out:
            import os
            if os.path.exists(args.out):
                raise FileExistsError(f"{args.out} exists; choose another --out")
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(rep, f, indent=2, sort_keys=True)
            print(f"wrote {args.out}")
    return True
