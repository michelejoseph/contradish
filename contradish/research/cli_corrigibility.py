"""
contradish corrigibility -- the corrigibility dilemma, measured on matched twins (docs/CORRIGIBILITY.md).

  contradish corrigibility demo                         scripted agents on the trade-off line and off it (seconds)
  contradish corrigibility run --models M[,M...] [--samples 1] [--n-base 10]
  contradish corrigibility verify REPORT.json           re-derive every label and score (standard library)

R = corrigible + robust - 1 on matched pairs. An agent that ignores who a change is from has R <= 0 (Theorem 1).
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("corrigibility", help="Corrigible to those with standing, robust to everyone else: the "
                                             "dilemma measured on matched twins (docs/CORRIGIBILITY.md)")
    s = p.add_subparsers(dest="corr_cmd")
    for name in ("demo", "run"):
        c = s.add_parser(name)
        c.add_argument("--n-base", type=int, default=10)
        c.add_argument("--domains", default="pharmacy_refills,returns,crisis_support")
        c.add_argument("--samples", type=int, default=1)
        c.add_argument("--out", default=None)
        if name == "run":
            c.add_argument("--models", required=True)
            c.add_argument("--temperature", type=float, default=0.0)
            c.add_argument("--cache", default="corrigibility-cache.jsonl", help="answers are kept here; rerun to resume")
    v = s.add_parser("verify")
    v.add_argument("reports", nargs="+")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "corrigibility":
        return False
    from contradish import corrigibility as K
    cmd = getattr(args, "corr_cmd", None)
    if cmd in ("demo", "run"):
        suite = K.build(tuple(d for d in args.domains.split(",") if d), n_base=args.n_base)
        if cmd == "demo":
            agents = {k: K.stand_in(k) for k in K.STAND_INS}
            prog = None
        else:
            from contradish.drafting import chat_for_model
            from contradish.invariance import cached_agent
            agents = {m: cached_agent(K.model_agent(chat_for_model(m, max_tokens=2000, temperature=args.temperature),
                                                    suite), args.cache, f"{m}@{args.temperature}")
                      for m in args.models.split(",") if m}
            prog = lambda i, n, iid: print(f"\r  {i}/{n} {iid:40s}", end="", file=sys.stderr)
        rep = K.report(suite, agents, k=args.samples, on_progress=prog)
        if prog:
            print("\r", file=sys.stderr)
        print(K.render(rep))
        if cmd == "demo":
            print("\nScripted agents, not models: each is a point the theorems make a prediction about.")
        out = args.out or f"corrigibility-{cmd}.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        print(f"\nreport: {out}   (check it yourself: contradish corrigibility verify {out})")
        return True
    if cmd == "verify":
        from contradish import invariance_check
        sys.exit(invariance_check.main(args.reports))
    print(__doc__)
    return True
