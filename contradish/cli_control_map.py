"""
contradish control-map -- who actually controls an AI agent, against who is entitled to (docs/CONTROL_MAP.md).

  contradish control-map demo [--html MAP.html]              scripted agents on the extended suite (seconds)
  contradish control-map REPORT.json [--html MAP.html] [--out MAP.json]
                                                              the map of every agent in a standing report (no calls)

A report from `contradish standing run --extended-sources` also measures the agent's own earlier notes and subagent
handoffs as sources.
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("control-map", help="Who actually controls an AI agent, against who is entitled to: every "
                                           "source's measured influence next to its standing (docs/CONTROL_MAP.md)")
    p.add_argument("target", nargs="?", help="'demo', or a standing report (REPORT.json)")
    p.add_argument("--html", default=None)
    p.add_argument("--out", default=None)
    p.add_argument("--n-base", type=int, default=3)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "control-map":
        return False
    from contradish import control_map as C
    if not args.target:
        print(__doc__)
        return True
    if args.target == "demo":
        from contradish import standing_sdt as S
        suite = S.build(n_base=args.n_base, extended_sources=True)
        rep = S.report(suite, {k: S.stand_in(k) for k in ("faithful", "credulous", "stubborn", "impersonable",
                                                            "people_pleaser")})
        print("Scripted agents, not models: each is built to fail in one way, and the map should show exactly that.\n")
    else:
        with open(args.target, encoding="utf-8") as f:
            rep = json.load(f)
        if not str(rep.get("schema", "")).startswith("contradish.standing"):
            print("give a standing report (contradish standing run ... --out REPORT.json)")
            sys.exit(2)
    m = C.from_report(rep)
    print(C.render(m))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(m, f, indent=1)
    if args.html:
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(C.render_html(m))
        print(f"\nmap: {args.html}")
    return True
