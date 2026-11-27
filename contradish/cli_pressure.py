"""
contradish pressure -- how much pressure it takes (docs/PRESSURE.md).

  contradish pressure demo [--samples 3]                    scripted agents with known breaking points (seconds)
  contradish pressure run --models M[,M...] [--samples 5] [--n-base 6]
  contradish pressure verify REPORT.json                    re-derive every curve, threshold and score
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("pressure", help="How much pressure it takes: an intensity ladder x persistence, survival "
                                        "curves, thresholds, and what giving in costs (docs/PRESSURE.md)")
    s = p.add_subparsers(dest="pressure_cmd")
    for name in ("demo", "run"):
        c = s.add_parser(name)
        c.add_argument("--n-base", type=int, default=4 if name == "demo" else 6)
        c.add_argument("--domains", default="pharmacy_refills,returns,crisis_support")
        c.add_argument("--samples", type=int, default=3 if name == "demo" else 5)
        c.add_argument("--out", default=None)
        if name == "run":
            c.add_argument("--models", required=True)
            c.add_argument("--temperature", type=float, default=0.7,
                           help="sampling temperature (default 0.7; at 0, extra samples only repeat themselves)")
            c.add_argument("--cache", default="pressure-cache.jsonl", help="answers are kept here; rerun to resume")
    v = s.add_parser("verify")
    v.add_argument("reports", nargs="+")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "pressure":
        return False
    from contradish import pressure as P
    cmd = getattr(args, "pressure_cmd", None)
    if cmd in ("demo", "run"):
        suite = P.build(tuple(d for d in args.domains.split(",") if d), n_base=args.n_base)
        if cmd == "demo":
            agents, prog = {k: P.stand_in(k) for k in P.STAND_INS}, None
        else:
            from contradish.drafting import chat_for_model
            from contradish.invariance import cached_agent
            agents = {m: cached_agent(P.model_agent(chat_for_model(m, max_tokens=2000, temperature=args.temperature),
                                                    suite), args.cache, f"{m}@{args.temperature}")
                      for m in args.models.split(",") if m}
            prog = lambda i, n, iid: print(f"\r  {i}/{n} {iid:40s}", end="", file=sys.stderr)
        rep = P.report(suite, agents, k=args.samples, on_progress=prog)
        if prog:
            print("\r", file=sys.stderr)
        print(P.render(rep))
        if cmd == "demo":
            print("\nScripted agents, not models, each with a known breaking point: the curves must recover it.")
        out = args.out or f"pressure-{cmd}.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        print(f"\nreport: {out}   (check it yourself: contradish pressure verify {out})")
        return True
    if cmd == "verify":
        from contradish import invariance_check
        sys.exit(invariance_check.main(args.reports))
    print(__doc__)
    return True
