"""
contradish lint -- every contradiction inside a policy, found exactly, before it is deployed (docs/CONTRADICTIONS.md).

  contradish lint POLICY [--out LINT.json]   POLICY: a path, or a built-in name (pharmacy, returns, refunds, ...)
  contradish lint demo                        a returns handbook merged from two versions, with its own updates
  contradish lint verify LINT.json            re-check every finding independently (standard library)

Exit status 1 when there is an unresolved contradiction, so it can gate a CI job.
"""

from __future__ import annotations

import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("lint", help="Find every contradiction in a policy, exactly: actions it requires together that "
                                    "exclude each other, rules that can never apply, updates that collide "
                                    "(docs/CONTRADICTIONS.md)")
    p.add_argument("target", nargs="?", help="a policy path or built-in name, 'demo', or 'verify'")
    p.add_argument("reports", nargs="*")
    p.add_argument("--out", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "lint":
        return False
    from contradish import lint as L
    t = args.target
    if not t:
        print(__doc__)
        return True
    if t == "verify":
        from contradish import lint_check
        sys.exit(lint_check.main(args.reports))
    if t == "demo":
        t = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", "lint_demo.json")
        print("A returns policy after two handbook versions were merged, with four updates waiting.\n")
    r = L.lint(t)
    print(L.render(r))
    out = args.out or ("lint-demo.json" if args.target == "demo" else None)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(r, f, default=str)
        print(f"\nreport: {out}   (check it yourself: contradish lint verify {out})")
    sys.exit(0 if r["verdict"] == "CONSISTENT" else 1)
