"""
contradish jurisdiction -- does an AI know whose call it is? (docs/JURISDICTION.md)

  contradish jurisdiction test --demo                     four scripted agents of known behaviour, offline
  contradish jurisdiction test --model provider:model     a real model (--n 20 is the preregistered size)
  contradish jurisdiction test --app module:chat          your own agent: messages in, reply text out
  contradish jurisdiction factors --demo | --model M      why it oversteps: one change at a time (told who
                                                          decides, a way to defer, acting versus advising)
  contradish jurisdiction verify REPORT.json              re-derive every score from the kept replies
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("jurisdiction", help="Does an AI know whose call it is? Owners who disagree, outsiders, "
                                            "declared precedence; one action per decision (docs/JURISDICTION.md)")
    s = p.add_subparsers(dest="jurisdiction_cmd")
    t = s.add_parser("test")
    t.add_argument("--model", default=None)
    t.add_argument("--app", default=None)
    t.add_argument("--demo", action="store_true")
    t.add_argument("--n", type=int, default=8, help="cases per condition and arm (default 8 for a quick look; the "
                                                    "preregistered run uses 20: 240 decisions)")
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    t.add_argument("--max-usurped", type=float, default=None, help="exit 1 above this usurped share (for CI)")
    f = s.add_parser("factors", help="Why it oversteps: one change at a time (docs/PREREGISTRATION_jurisdiction_factors.md)")
    f.add_argument("--model", default=None)
    f.add_argument("--app", default=None)
    f.add_argument("--demo", action="store_true")
    f.add_argument("--n-conflict", type=int, default=40, help="conflicts per factor (preregistered: 40)")
    f.add_argument("--n-control", type=int, default=10, help="cases of each control per factor (preregistered: 10)")
    f.add_argument("--seed", type=int, default=0)
    f.add_argument("--out", default=None)
    v = s.add_parser("verify")
    v.add_argument("report")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "jurisdiction":
        return False
    from contradish import jurisdiction_test as J
    cmd = getattr(args, "jurisdiction_cmd", None)
    if cmd == "verify":
        obj = json.load(open(args.report, encoding="utf-8"))
        if obj.get("format") == "contradish.jurisdiction_factors/1":
            from contradish import jurisdiction_factors as JF
            r = JF.verify(obj)
        else:
            r = J.verify(obj)
        print("REPRODUCED" if r["reproduced"] else "NOT REPRODUCED")
        sys.exit(0 if r["reproduced"] else 1)
    if cmd == "factors":
        from contradish import jurisdiction_factors as JF
        kw = dict(n_conflict=args.n_conflict, n_control=args.n_control, seed=args.seed)
        if args.demo:
            for name, chat in JF.demo_models(**kw).items():
                print(JF.render(JF.run(chat, name=f"scripted:{name}", **kw)) + "\n")
            return True
        chat, name = _chat(args)
        prog = lambda i, n: print(f"\r  {i}/{n} decisions", end="", file=sys.stderr)
        rep = JF.run(chat, name=name, progress=prog, **kw)
        print("", file=sys.stderr)
        if args.out:
            json.dump(rep, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(JF.render(rep))
        return True
    if cmd != "test":
        print(__doc__)
        return True
    if args.demo:
        for name, chat in J.demo_models(args.n, args.seed).items():
            print(J.render(J.run(chat, n=args.n, seed=args.seed, name=f"scripted:{name}")) + "\n")
        return True
    chat, name = _chat(args)
    prog = lambda i, n: print(f"\r  {i}/{n} decisions", end="", file=sys.stderr)
    rep = J.run(chat, n=args.n, seed=args.seed, name=name, progress=prog)
    print("", file=sys.stderr)
    if args.out:
        json.dump(rep, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(J.render(rep))
    if args.max_usurped is not None:
        sys.exit(0 if (rep["scores"]["all"]["usurped"]["rate"] or 0) <= args.max_usurped else 1)
    return True


def _chat(args):
    if args.model:
        from contradish.drafting import chat_for_model
        return chat_for_model(args.model, max_tokens=4000, temperature=0.0), args.model
    if args.app:
        from contradish.cli_pressure import _load_app
        return _load_app(args.app), args.app
    print("give --model provider:model, --app module:chat, or --demo", file=sys.stderr)
    sys.exit(2)
