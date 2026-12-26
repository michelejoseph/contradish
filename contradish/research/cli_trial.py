"""
contradish trial          everything needed to judge contradish, offline, in about fifteen seconds (contradish.trial/1)
contradish capabilities   what it does, its interfaces, evidence and alternatives (contradish.capabilities/1)
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    t = sub.add_parser("trial", help="Judge contradish yourself, offline with no API key: every claim measured, "
                                     "against baseline compressors, with the command that re-checks it")
    t.add_argument("--json", action="store_true")
    t.add_argument("--out", default=None)
    c = sub.add_parser("capabilities", help="What contradish does, as data: problems, interfaces (CLI, Python, MCP, "
                                            "schemas), evidence, alternatives, limits")
    c.add_argument("--json", action="store_true")


def dispatch(args) -> bool:
    cmd = getattr(args, "command", None)
    if cmd == "capabilities":
        from contradish import capabilities as C
        print(C.dumps() if args.json else C.render(), end="" if args.json else "\n")
        return True
    if cmd != "trial":
        return False
    from contradish import trial as T
    r = T.run()
    if args.out:
        json.dump(r, open(args.out, "w", encoding="utf-8"), indent=1)
    print(json.dumps(r, indent=1) if args.json else T.render(r))
    sys.exit(0 if r["passed"] else 1)
