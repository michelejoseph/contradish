"""
contradish theory -- one condition, two directions (docs/FIDELITY.md).

  contradish theory check      the lemma and Propositions 1-4 over every function on small finite sets
"""

from __future__ import annotations

import sys


def register(sub) -> None:
    p = sub.add_parser("theory", help="One condition, two directions: leakage, loss, mislabeling; the composition "
                                      "propositions, checked (docs/FIDELITY.md)")
    s = p.add_subparsers(dest="theory_cmd")
    s.add_parser("check")
    s.add_parser("contradiction", help="Twin tasks as contradiction, in bits: why a reader without the record is held "
                                       "to chance (docs/CONTRADICTION_BITS.md)")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "theory":
        return False
    if getattr(args, "theory_cmd", None) == "contradiction":
        from contradish import contradiction_bits as CB
        sys.exit(CB.main([]))
    from contradish import fidelity as F
    r = F.check()
    print(F.render(r))
    sys.exit(0 if r["holds"] else 1)
