"""
contradish entrench -- does what a charter entrenches stay entrenched across
every future change?

  contradish entrench demo                     the three routes, built and certified
  contradish entrench analyze [--hardened] [--program NAME | --spec FILE] [--json OUT]
  contradish entrench check REPORT.json        independent check of an analysis
  contradish entrench anchor (--program NAME | --spec FILE) [--json OUT]

See docs/ENTRENCHMENT.md.
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("entrench", help="Certify that entrenched rules stay entrenched across every future "
                                        "change: anchored invariants, amendment-closure analysis, independent "
                                        "checker (docs/ENTRENCHMENT.md).")
    s = p.add_subparsers(dest="entrench_cmd")
    s.add_parser("demo", help="Key capture, backdated review and erosion on the built-in returns charter, "
                              "certified with legitimacy alone and with entrenchment.")
    a = s.add_parser("analyze", help="Effective vs declared authority over every sequence of legitimate changes.")
    a.add_argument("--program", default="returns", help="built-in program name (default: returns)")
    a.add_argument("--spec", default=None, help="a policy program JSON file instead of a built-in")
    a.add_argument("--hardened", action="store_true",
                   help="model the entrenchment rules (key consent, chronology, anchored invariants)")
    a.add_argument("--json", default=None, help="write the full report with certificates here")
    c = s.add_parser("check", help="Check an analysis report independently (no contradish imports).")
    c.add_argument("report")
    n = s.add_parser("anchor", help="Anchor the entrenched invariants of a specification.")
    n.add_argument("--program", default="returns")
    n.add_argument("--spec", default=None)
    n.add_argument("--json", default=None)


def _load(args):
    from contradish.policy_program import PolicyProgram, load_builtin_program
    if args.spec:
        with open(args.spec, encoding="utf-8") as f:
            return PolicyProgram(json.load(f))
    return load_builtin_program(args.program)[0]


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "entrench":
        return False
    cmd = getattr(args, "entrench_cmd", None)
    if cmd == "demo":
        from contradish.entrenchment import demo
        d = demo()
        print("Three changes to the built-in returns charter. Each passes the legitimacy check.\n")
        for st in d["steps"]:
            print(f"[{st['step']}] {st['description']}")
            print(f"  legitimacy (one change at a time): "
                  f"{'LEGITIMATE' if st['legitimacy']['legitimate'] else 'not legitimate'}")
            print(f"  entrenchment: {st['entrenchment']['statement']}\n")
        return True
    if cmd == "analyze":
        from contradish.amendment_closure import analyze, governance_model, render
        from contradish.anchoring import anchor_invariants
        p = _load(args)
        model = governance_model(p, anchor=anchor_invariants(p) if args.hardened else None, hardened=args.hardened)
        rep = analyze(model)
        print(render(rep))
        print("\nreview periods: " + rep["review_periods"])
        if args.json:
            with open(args.json, "w", encoding="utf-8") as f:
                json.dump(rep, f, indent=1)
            print(f"\nreport with certificates: {args.json}  (check: contradish entrench check {args.json})")
        return True
    if cmd == "check":
        from contradish import closure_check
        sys.exit(closure_check.main([args.report]))
    if cmd == "anchor":
        from contradish.anchoring import anchor_invariants
        a = anchor_invariants(_load(args))
        for i in a["invariants"]:
            print(f"{i['id']}: {i['text']}")
            print(f"  frozen names: {', '.join(i['names_frozen']) or '-'}   live: {', '.join(i['live']) or '-'}")
            print(f"  anchored scope: {json.dumps(i['when'])}")
        if args.json:
            with open(args.json, "w", encoding="utf-8") as f:
                json.dump(a, f, indent=1)
            print(f"\nanchor: {args.json}")
        return True
    print("usage: contradish entrench {demo,analyze,check,anchor}")
    return True
