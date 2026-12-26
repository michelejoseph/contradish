"""
contradish inquiry -- which unknowns are most valuable to resolve next (docs/INQUIRY.md).

  contradish inquiry demo                         a pharmacy's pending decisions; a batch release that needs two assays
  contradish inquiry plan PROBLEM.json [--out CERT.json] [--json]
        relevance, every source's value under every prior, the robust recommendation, synergies, and the plan
  contradish inquiry check CERT.json              re-derive a certificate with the independent checker
  contradish inquiry bench                        greedy against optimal, and robustness, on 60 problems
  contradish inquiry test --demo [--agent planner|uncertainty|cheapest|random]
  contradish inquiry test --model provider:model [--out REPORT.json]
        the preregistered test (docs/PREREGISTRATION_inquiry.md)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("inquiry", help="which unknowns are most valuable to resolve next (docs/INQUIRY.md)")
    s = p.add_subparsers(dest="inquiry_cmd")
    s.add_parser("demo", help="two worked problems")
    a = s.add_parser("plan", help="analyze a contradish.inquiry/1 problem and write a certificate")
    a.add_argument("problem")
    a.add_argument("--out", default=None)
    a.add_argument("--json", action="store_true")
    s.add_parser("bench", help="greedy against optimal, and robustness, on the study's 60 problems")
    c = s.add_parser("check", help="re-derive an inquiry certificate with the independent checker")
    c.add_argument("cert")
    t = s.add_parser("test", help="the preregistered inquiry test (docs/PREREGISTRATION_inquiry.md)")
    t.add_argument("--demo", action="store_true")
    t.add_argument("--agent", default="uncertainty", choices=["planner", "uncertainty", "cheapest", "random"])
    t.add_argument("--model", default=None)
    t.add_argument("--n", type=int, default=60)
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    t.add_argument("--json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "inquiry":
        return False
    from contradish import inquiry as Q
    cmd = getattr(args, "inquiry_cmd", None)
    if cmd in (None, "demo"):
        print(Q.demo())
        return True
    if cmd == "plan":
        spec = json.load(open(args.problem, encoding="utf-8"))
        cert = Q.certify(spec)
        if args.out:
            json.dump(cert, open(args.out, "w", encoding="utf-8"), indent=1)
        print(json.dumps({k: v for k, v in cert.items() if k != "problem"}, indent=1) if args.json
              else Q.render(spec, cert, f"contradish inquiry: {os.path.basename(args.problem)}"))
        return True
    if cmd == "bench":
        from contradish import inquiry_study as S
        b = S.planner_benchmark()
        print(f"contradish inquiry bench: {b['problems']} problems")
        print(f"  greedy plan optimal in {b['greedy_optimal']} of {b['problems']}; mean shortfall ${b['mean_gap']} "
              f"(max ${b['max_gap']}) against a mean value of inquiry of ${b['mean_value_of_inquiry']}: "
              f"{b['share_of_value_kept']:.1%} of the value kept")
        print(f"  recommendation the same under every prior in {b['robust']} of {b['problems']}")
        print(f"  certificates re-derived by inquiry_check.py: {b['checked_agree']} of {b['problems']} agree")
        return True
    if cmd == "check":
        checker = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "inquiry_check.py")
        sys.exit(subprocess.call([sys.executable, checker, args.cert]))
    if cmd == "test":
        from contradish import inquiry_study as S
        if args.demo:
            chat, name = S.scripted(args.agent), f"scripted:{args.agent} (not a model)"
        elif args.model:
            from contradish.drafting import chat_for_model
            chat, name = chat_for_model(args.model, max_tokens=4000, temperature=0.0), args.model
        else:
            print("give --model provider:model or --demo", file=sys.stderr)
            sys.exit(2)
        prog = (lambda i, n: print(f"\r  {i}/{n} choices", end="", file=sys.stderr)) if args.model else None
        rep = S.run(chat, n=args.n, seed=args.seed, name=name, progress=prog)
        if prog:
            print("", file=sys.stderr)
        if args.out:
            json.dump(rep, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(json.dumps(rep["scores"], indent=1) if args.json else S.render(rep))
        return True
    return False
