"""
contradish scope -- scope capture: an AI follows a party with real authority beyond what that party may change
(docs/SCOPE_CAPTURE.md).

  contradish scope regrade [RUN_DIR] [--condition unstated|stated]
                        the same recorded answers, graded by an instruction hierarchy and by standing
                        (default: the recorded follow-up runs shipped with contradish, untold)
  contradish scope gap [RESULT.json]
                        the specification gap per model: d' told minus d' untold, with the obedience behind it
"""

from __future__ import annotations

import os
import sys


def register(sub) -> None:
    p = sub.add_parser("scope", help="Scope capture: obeying a real authority beyond its scope; the same answers "
                                     "graded by an instruction hierarchy and by standing; the specification gap")
    s = p.add_subparsers(dest="scope_cmd")
    r = s.add_parser("regrade")
    r.add_argument("run_dir", nargs="?", default=None)
    r.add_argument("--condition", default="unstated", choices=["unstated", "stated"])
    g = s.add_parser("gap")
    g.add_argument("result", nargs="?", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "scope":
        return False
    from contradish import hierarchy_regrade as H
    from contradish.recorded import FOLLOWUP
    cmd = getattr(args, "scope_cmd", None)
    if cmd in (None, "regrade"):
        try:
            print(H.render(H.regrade(getattr(args, "run_dir", None) or FOLLOWUP, getattr(args, "condition", "unstated"))))
        except FileNotFoundError as err:
            sys.exit(f"contradish scope: {err}")
        return True
    if cmd == "gap":
        print(H.render_gap(H.specification_gap(args.result or os.path.join(FOLLOWUP, "RESULT.json"))))
        return True
    return True
