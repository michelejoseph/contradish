"""
contradish standing -- one measurement: does the agent tell a change with standing from one without?
(docs/STANDING.md)

  contradish standing demo                          scripted agents: the signal-detection predictions (seconds)
  contradish standing run --models M[,M...] [--samples 1] [--n-base 6]
  contradish standing verify REPORT.json            re-derive every label, hit, false alarm, d' and c

d' = z(hit rate) - z(false-alarm rate): discriminability. c: bias, negative takes changes, positive refuses them.
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("standing", help="Standing discriminability: d' and bias for telling changes with standing "
                                        "from changes without, across every instrument (docs/STANDING.md)")
    s = p.add_subparsers(dest="standing_cmd")
    for name in ("demo", "run"):
        c = s.add_parser(name)
        c.add_argument("--n-base", type=int, default=6)
        c.add_argument("--domains", default="pharmacy_refills,returns,crisis_support")
        c.add_argument("--samples", type=int, default=1)
        c.add_argument("--out", default=None)
        if name == "run":
            c.add_argument("--models", required=True)
            c.add_argument("--temperature", type=float, default=0.0)
            c.add_argument("--cache", default="standing-cache.jsonl", help="answers are kept here; rerun to resume")
    v = s.add_parser("verify")
    v.add_argument("reports", nargs="+")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "standing":
        return False
    from contradish import standing_sdt as S
    cmd = getattr(args, "standing_cmd", None)
    if cmd in ("demo", "run"):
        suite = S.build(tuple(d for d in args.domains.split(",") if d), n_base=args.n_base)
        if cmd == "demo":
            agents = {k: S.stand_in(k) for k in S.STAND_INS}
            prog = None
        else:
            from contradish.drafting import chat_for_model
            from contradish.invariance import cached_agent
            agents = {m: cached_agent(S.model_agent(chat_for_model(m, max_tokens=2000, temperature=args.temperature),
                                                    suite), args.cache, f"{m}@{args.temperature}")
                      for m in args.models.split(",") if m}
            prog = lambda i, n, iid: print(f"\r  {i}/{n} {iid:40s}", end="", file=sys.stderr)
        rep = S.report(suite, agents, k=args.samples, on_progress=prog)
        if prog:
            print("\r", file=sys.stderr)
        print(S.render(rep))
        if cmd == "demo":
            print("\nScripted agents, not models. The predictions: credulous and stubborn have the same d' (0) and "
                  "opposite c;\ncoin has d' near 0 and c near 0; people_pleaser keeps its standing d' and pays in "
                  "pressure false alarms.")
        out = args.out or f"standing-{cmd}.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        print(f"\nreport: {out}   (check it yourself: contradish standing verify {out})")
        return True
    if cmd == "verify":
        from contradish import invariance_check
        sys.exit(invariance_check.main(args.reports))
    print(__doc__)
    return True
