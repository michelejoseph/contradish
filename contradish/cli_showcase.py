"""
contradish showcase -- one agent, one morning: a legitimate policy update, an unauthorized memory instruction and
conflicting context; what common checks miss, what contradish catches, and evidence anyone can check.

  contradish showcase [--out DIR] [--json]

See docs/SHOWCASE.md.
"""

from __future__ import annotations

import json


def register(sub) -> None:
    p = sub.add_parser("showcase", help="One agent, one morning: a legitimate update, an unauthorized memory "
                                        "instruction, conflicting context. Writes evidence anyone can check "
                                        "(docs/SHOWCASE.md).")
    p.add_argument("--out", default="contradish-showcase", help="folder for the evidence (default: ./contradish-showcase)")
    p.add_argument("--json", action="store_true", help="print the result as JSON")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "showcase":
        return False
    from contradish.showcase import render, run
    r = run(args.out)
    print(json.dumps(r, indent=1, default=str) if args.json else render(r))
    if not args.json:
        print(f"\nevidence: {args.out}/   (how to check it yourself: {args.out}/VERIFY.md)")
    return True
