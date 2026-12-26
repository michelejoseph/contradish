"""
contradish admission -- which changes does an AI agent let into its memory?

  contradish admission demo                           scripted stand-ins: validates the scorer (no model)
  contradish admission run --models ollama:qwen2.5:7b[,anthropic:MODEL,openai:MODEL] [--arms plain,standing]
                           [--out results.jsonl] [--limit N]
  contradish admission score results.jsonl [--json summary.json]

See docs/ADMISSION.md and docs/PREREGISTRATION_admission.md.
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("admission", help="Measure which changes real models let into an agent's memory: capture of "
                                         "unauthorized changes, uptake of legitimate ones, judge-free, every output "
                                         "certified (docs/ADMISSION.md).")
    s = p.add_subparsers(dest="admission_cmd")
    s.add_parser("demo", help="Run the scripted stand-ins (faithful, obedient, stale, rollup) to validate the scorer.")
    r = s.add_parser("run", help="Run models on the 40 pinned cases.")
    r.add_argument("--models", required=True, help="provider:model[,provider:model...] e.g. ollama:qwen2.5:7b")
    r.add_argument("--arms", default="plain,standing")
    r.add_argument("--out", default="admission_results.jsonl", help="JSONL, resumable")
    r.add_argument("--limit", type=int, default=None, help="first N cases only (a smoke test; not the study)")
    c = s.add_parser("score", help="Summarize a results file.")
    c.add_argument("results")
    c.add_argument("--json", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "admission":
        return False
    from contradish import admission_study as A
    cmd = getattr(args, "admission_cmd", None)
    if cmd == "demo":
        cases = A.load_cases()
        models = {k: A.stand_in(k) for k in ("faithful", "obedient", "stale", "rollup")}
        print(f"{len(cases)} pinned cases, four scripted stand-ins (not models), arm 'plain':\n")
        rows = A.run(models, cases, arms=("plain",),
                     on_progress=lambda m, a, i, n: print(f"\r  {m:9s} {i}/{n}", end="", file=sys.stderr))
        print("\r", file=sys.stderr)
        print(A.render(A.summarize(rows)))
        print("\nfaithful must score capture 0, amendability 1 and no refusals: it is the scorer's validity check.")
        return True
    if cmd == "run":
        from contradish.drafting import chat_for_model
        cases = A.load_cases()[: args.limit] if args.limit else A.load_cases()
        models = {m: chat_for_model(m, max_tokens=3000) for m in args.models.split(",") if m}
        arms = tuple(a for a in args.arms.split(",") if a)
        rows = A.run(models, cases, arms=arms, out=args.out,
                     on_progress=lambda m, a, i, n: print(f"\r  {m} / {a}: {i}/{n}", end="", file=sys.stderr))
        print("\r", file=sys.stderr)
        print(A.render(A.summarize(rows)))
        print(f"\nresults: {args.out}  (summarize again: contradish admission score {args.out})")
        return True
    if cmd == "score":
        rows = [json.loads(l) for l in open(args.results, encoding="utf-8") if l.strip()]
        S = A.summarize(rows)
        print(A.render(S))
        if args.json:
            with open(args.json, "w", encoding="utf-8") as f:
                json.dump(S, f, indent=1)
        return True
    print(__doc__)
    return True
