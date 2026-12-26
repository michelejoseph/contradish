"""
contradish memory-bench -- contradish's memory against the update rules of existing memory infrastructure
(docs/MEMORY_BENCH.md).

  contradish memory-bench [--cases N] [--json]
        every governed agent history replayed through a context window, Mem0's update rules (2025, and v3's
        ADD-only), Graphiti's temporal invalidation and contradish's compiler; every memory checked against the full
        history on every future the policy permits; contradish's certificates re-derived independently
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("memory-bench", help="contradish's memory against a context window, Mem0's and Graphiti's "
                                            "update rules, on every permitted future (docs/MEMORY_BENCH.md)")
    p.add_argument("--cases", type=int, default=None, help="only the first N histories (default: all 40)")
    p.add_argument("--json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "memory-bench":
        return False
    from contradish import consolidation_study as CS
    from contradish import memory_bench as B
    cases = CS.load_cases()
    if args.cases:
        cases = cases[: args.cases]
    res = B.run(cases)
    if args.json:
        print(json.dumps({"summary": B.summarize(res), "timing": res["timing"]}, indent=1))
    else:
        print(B.render(res))
    s = B.summarize(res)["contradish"]
    sys.exit(0 if s["safe"] == s["n"] and s["verified"] == s["n"] else 1)
