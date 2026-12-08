"""
contradish declare -- the standing declaration: who may change what (docs/STANDING_DECLARATION.md).

  contradish declare init POLICY [--out WHO.json] [--owner NAME] [--user NAME]
                                         a contradish.standing/1 skeleton with every decision left to make
  contradish declare check example         the shipped example declaration, on the example policy
  contradish declare check WHO.json --policy POLICY [--json]
                                         format, references, the declaration check and the floor;
                                         exit 0 SOUND, 1 OPEN, 2 INVALID
  contradish declare rank WHO.json [--policy POLICY]
                                         is it expressible as an instruction hierarchy (one ranking of
                                         sources)? If not, the two sources that prove it (docs/RANKING.md)
  contradish declare rank starters       the same, for every shipped starter policy
  contradish declare schema              print the JSON Schema
"""

from __future__ import annotations

import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("declare", help="The standing declaration: who may change which rule, establish which fact "
                                       "and keep the ledger (docs/STANDING_DECLARATION.md)")
    p.add_argument("action", nargs="?", choices=["init", "check", "rank", "schema"])
    p.add_argument("path", nargs="?")
    p.add_argument("--policy", default=None)
    p.add_argument("--out", default=None)
    p.add_argument("--owner", default="policy_owner")
    p.add_argument("--user", default="TODO_person_served",
                   help="how your system names the person the agent serves (customer, patient, requester)")
    p.add_argument("--json", dest="as_json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "declare":
        return False
    from contradish import scan as SC
    from contradish import standing_decl as S
    if args.action == "schema":
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "templates", "standing-1.schema.json"), encoding="utf-8") as f:
            print(f.read(), end="")
        return True
    if args.action == "rank" and args.path:
        from contradish import ranking as K
        if args.path == "starters":
            r = K.survey(K.starter_paths())
            print(json.dumps(r, indent=1) if args.as_json else K.render(r))
            return True
        obj = S.load(args.path) if args.path.endswith((".json", ".yaml", ".yml")) else None
        if obj is None or "clauses" in obj:
            obj, _ = SC.load_policy(args.path)
            pol = obj
        else:
            pol = SC.load_policy(args.policy)[0] if args.policy else None
        r = K.rankable(K.rights(obj, pol))
        print(json.dumps(r, indent=1) if args.as_json else K.render(r, os.path.basename(args.path)))
        sys.exit(0 if r["rankable"] else 1)
    if args.action == "init" and args.path:
        spec, _ = SC.load_policy(args.path)
        text = json.dumps(S.skeleton(spec, args.owner, args.user), indent=2) + "\n"
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"wrote {args.out}: replace every TODO source, then run "
                  f"contradish declare check {args.out} --policy {args.path}")
        else:
            print(text, end="")
        return True
    if args.action == "check" and args.path == "example" and not args.policy:
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
        args.path = os.path.join(here, "scan_sources_example.json")
        args.policy = os.path.join(here, "example_policy.policy.md")
    if args.action == "check" and args.path and args.policy:
        spec, ups = SC.load_policy(args.policy)
        try:
            doc = S.load(args.path)
        except ValueError as err:
            doc = None
            r = {"schema": S.SCHEMA + "/check", "verdict": "INVALID", "errors": [f"not JSON: {err}"], "findings": [],
                 "floor": []}
        if doc is not None:
            r = S.check(doc, spec, ups)
        print(json.dumps(r, indent=1) if args.as_json else S.render(r))
        sys.exit({"SOUND": 0, "OPEN": 1}.get(r["verdict"], 2))
    print(__doc__)
    return True
