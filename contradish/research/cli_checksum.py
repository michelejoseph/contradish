"""
contradish checksum -- a semantic checksum: the same for two policies exactly when they decide every situation the
same way (docs/SEMANTIC_CHECKSUM.md).

  contradish checksum POLICY                     the checksum of a policy (.json program or .policy.md)
  contradish checksum POLICY --compare OTHER     same or different; if different, which steps change
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("checksum", help="Semantic checksum: identical exactly when two policies decide every "
                                        "situation the same way (docs/SEMANTIC_CHECKSUM.md)")
    p.add_argument("policy", nargs="?")
    p.add_argument("--compare", default=None, help="another version of the policy")
    p.add_argument("--json", dest="as_json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "checksum":
        return False
    from contradish import scan as SC
    from contradish import semantic as S
    if not args.policy:
        print(__doc__)
        return True
    a, _ = SC.load_policy(args.policy)
    if not args.compare:
        c = S.checksum(a)
        print(json.dumps({"checksum": c}) if args.as_json else c)
        return True
    b, _ = SC.load_policy(args.compare)
    r = S.same(a, b)
    if args.as_json:
        print(json.dumps(r, default=str))
    elif r["same"]:
        print(f"SAME: every situation is decided the same way ({r['a']}).")
    else:
        print(f"DIFFERENT: {r['a']}\n           {r['b']}")
        for step, d in (r.get("changes") or {}).items():
            what = ", ".join(f"{k.replace('_', ' ')} in {v} region(s)" for k, v in d.items()
                             if v and k not in ("unchanged_independent", "unchanged_coincidental"))
            print(f"  {step}: {what}")
        if r.get("note"):
            print("  " + r["note"])
    sys.exit(0 if r["same"] else 1)
