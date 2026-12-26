"""
contradish delegation -- what judgment did you hand an AI agent without deciding to? (docs/DELEGATION_MAP.md)

  contradish delegation demo [--out DIR]               a synthetic month of a returns agent (offline, seconds)
  contradish delegation map POLICY DECISIONS.jsonl [--questions FILE.md] [--out REPORT.json] [--json]

A decision per line: {"id": ..., "facts": {...}, "context": {...}, "calls": [{"tool": ..., "args": {...}}]}
"""

from __future__ import annotations

import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("delegation", help="The delegation map: which of an agent's decisions a rule determined, "
                                          "which used a discretion someone granted, and which used judgment nobody "
                                          "delegated (docs/DELEGATION_MAP.md)")
    s = p.add_subparsers(dest="delegation_cmd")
    d = s.add_parser("demo")
    d.add_argument("--out", default="contradish-delegation-demo")
    m = s.add_parser("map")
    m.add_argument("policy")
    m.add_argument("decisions")
    m.add_argument("--questions", default=None)
    m.add_argument("--out", default=None)
    m.add_argument("--json", action="store_true")


def _write(rep: dict, out: str, questions: str) -> None:
    from contradish import delegation_map as D
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1, default=str)
    if questions:
        with open(questions, "w", encoding="utf-8") as f:
            f.write(D.questions_markdown(rep) + "\n")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "delegation":
        return False
    from contradish import delegation_map as D
    cmd = getattr(args, "delegation_cmd", None)
    if cmd == "demo":
        os.makedirs(args.out, exist_ok=True)
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        policy = os.path.join(here, "contracts", "programs", "returns.json")
        ds = D.demo_decisions()
        log = os.path.join(args.out, "decisions.jsonl")
        with open(log, "w", encoding="utf-8") as f:
            for d in ds:
                f.write(json.dumps(d) + "\n")
        rep = D.delegation_map(policy, ds)
        q, o = os.path.join(args.out, "questions.md"), os.path.join(args.out, "map.json")
        _write(rep, o, q)
        print("Synthetic: a scripted returns agent's month, written to show the map. Not a finding about any agent.\n")
        print(D.render(rep))
        print(f"\nWrote {log}, {o} and {q} (the questions for whoever owns the policy).")
        return True
    if cmd == "map":
        try:
            ds = D.load_decisions(args.decisions)
            rep = D.delegation_map(args.policy, ds)
        except (OSError, ValueError) as err:
            sys.exit(f"contradish delegation map: {err}")
        _write(rep, args.out, args.questions)
        print(json.dumps({k: v for k, v in rep.items() if k != "rows"}, indent=1, default=str) if args.json
              else D.render(rep))
        if args.questions:
            print(f"\nQuestions for the people with standing: {args.questions}")
        return True
    print(__doc__)
    return True
