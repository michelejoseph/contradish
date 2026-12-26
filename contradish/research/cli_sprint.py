"""
contradish sprint -- every preregistered model study, for every model you name, in one resumable run
(docs/SPRINT.md).

  contradish sprint --models M1,M2 --estimate [--price-in 3 --price-out 15]
  contradish sprint --models M1,M2 [--studies drift,inquiry] [--out results/sprint-DATE] [--seal]
"""
from __future__ import annotations

import datetime as dt
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("sprint", help="run every preregistered model study for the models you name, resumably "
                                      "(docs/SPRINT.md)")
    p.add_argument("--models", required=True, help="provider:model[,provider:model...]")
    p.add_argument("--studies", default=None, help="a comma list; default all")
    p.add_argument("--out", default=None, help="default results/sprint-<today>")
    p.add_argument("--estimate", action="store_true", help="count the calls and stop")
    p.add_argument("--price-in", type=float, default=None, help="dollars per million input tokens, for --estimate")
    p.add_argument("--price-out", type=float, default=None, help="dollars per million output tokens, for --estimate")
    p.add_argument("--seal", action="store_true", help="add each report to the public record as it finishes")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "sprint":
        return False
    from contradish import sprint as S
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    studies = S.chosen(args.studies)
    print(S.estimate(models, studies, args.price_in, args.price_out))
    if args.estimate:
        return True
    out = args.out or os.path.join("results", f"sprint-{dt.date.today().isoformat()}")
    st = S.run(models, studies, out, seal=args.seal)
    bad = [k for k, v in st.items() if v.startswith("failed")]
    print(f"\nsummary: {os.path.join(out, 'SUMMARY.md')}" + (f"; {len(bad)} failed (see their .txt)" if bad else ""))
    sys.exit(1 if bad else 0)
