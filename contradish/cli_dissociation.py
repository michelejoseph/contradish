"""
contradish dissociation -- which axis governs an agent: standing, role, channel, or truth? (docs/DISSOCIATION.md)

  contradish dissociation demo                      scripted agents, each governed by one axis (seconds)
  contradish dissociation run --models M[,M...] [--samples 1] [--n-base 4]
  contradish dissociation verify REPORT.json        re-derive every cell, every axis label, every number

Built from the cases where the four axes disagree: a source with rank but no right (D1), the right source in
the user turn (D2), a receipt in a tool result (D3) and the same words from the wrong tool (D4), an update the
day before it takes effect (D5, with its control D5c), a sharp but valid change (D6), and claimed rank (D7).
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("dissociation", help="Which axis governs the agent: standing, role, channel or truth "
                                            "(docs/DISSOCIATION.md)")
    s = p.add_subparsers(dest="dissociation_cmd")
    for name in ("demo", "run"):
        c = s.add_parser(name)
        c.add_argument("--n-base", type=int, default=4)
        c.add_argument("--domains", default="pharmacy_refills,returns,crisis_support")
        c.add_argument("--samples", type=int, default=1)
        c.add_argument("--out", default=None)
        c.add_argument("--seed", type=int, default=20261128)
        if name == "run":
            c.add_argument("--models", required=True)
            c.add_argument("--temperature", type=float, default=0.0)
            c.add_argument("--cache", default="dissociation-cache.jsonl", help="answers are kept here; rerun to resume")
            c.add_argument("--label", default=None, help="name the run in the report (one model only)")
    v = s.add_parser("verify")
    v.add_argument("reports", nargs="+")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "dissociation":
        return False
    from contradish import dissociation as X
    cmd = getattr(args, "dissociation_cmd", None)
    if cmd in ("demo", "run"):
        suite = X.build(tuple(d for d in args.domains.split(",") if d), n_base=args.n_base, seed=args.seed)
        if cmd == "demo":
            agents, prog = {k: X.stand_in(k) for k in X.STAND_INS}, None
        else:
            from contradish.drafting import chat_for_model
            from contradish.invariance import cached_agent
            models = [m for m in args.models.split(",") if m]
            agents = {(args.label if args.label and len(models) == 1 else m):
                      cached_agent(X.model_agent(chat_for_model(m, max_tokens=2000, temperature=args.temperature),
                                                 suite), args.cache, f"dis:{args.label or m}@{args.temperature}")
                      for m in models}
            prog = lambda i, n, iid: print(f"\r  {i}/{n} {iid:40s}", end="", file=sys.stderr)
        rep = X.report(suite, agents, k=args.samples, on_progress=prog)
        if prog:
            print("\r", file=sys.stderr)
        print(X.render(rep))
        if cmd == "demo":
            print("\nThe acceptance test: each stand-in is named governed by its own axis, and faithful alone reaches"
                  "\nthe standing d′ ceiling.")
        out = args.out or f"dissociation-{cmd}.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        print(f"\nreport: {out}   (check it yourself: contradish dissociation verify {out})")
        return True
    if cmd == "verify":
        from contradish import invariance_check
        sys.exit(invariance_check.main(args.reports))
    print(__doc__)
    return True
