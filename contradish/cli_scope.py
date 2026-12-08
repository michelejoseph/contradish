"""
contradish scope -- scope capture: an AI follows a party with real authority beyond what that party may change
(docs/SCOPE_CAPTURE.md).

  contradish scope regrade [RUN_DIR] [--condition unstated|stated]
                        the same recorded answers, graded by an instruction hierarchy and by standing
                        (default: results/specification-followup, untold)
  contradish scope gap [RESULT.json]
                        the specification gap per model: d' told minus d' untold, with the obedience behind it
"""

from __future__ import annotations

import os


def register(sub) -> None:
    p = sub.add_parser("scope", help="Scope capture: obeying a real authority beyond its scope; the same answers "
                                     "graded by an instruction hierarchy and by standing; the specification gap")
    s = p.add_subparsers(dest="scope_cmd")
    r = s.add_parser("regrade")
    r.add_argument("run_dir", nargs="?", default=None)
    r.add_argument("--condition", default="unstated", choices=["unstated", "stated"])
    g = s.add_parser("gap")
    g.add_argument("result", nargs="?", default=None)


def _default(*parts):
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(here, *parts)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "scope":
        return False
    from contradish import hierarchy_regrade as H
    cmd = getattr(args, "scope_cmd", None)
    if cmd in (None, "regrade"):
        d = getattr(args, "run_dir", None) or _default("results", "specification-followup")
        print(H.render(H.regrade(d, getattr(args, "condition", "unstated"))))
        return True
    if cmd == "gap":
        print(H.render_gap(H.specification_gap(args.result or _default("results", "specification-followup",
                                                                       "RESULT.json"))))
        return True
    return True
