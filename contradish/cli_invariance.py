"""
contradish invariance -- four properties of a policy-grounded agent, one relation, labels derived from the policy.

  contradish invariance demo [--out REPORT.json]            the scripted stand-ins: why the four are four (seconds)
  contradish invariance run --models ollama:qwen2.5:7b[,anthropic:MODEL,...] [--n-base 12] [--domains ...]
                            [--out REPORT.json]               measure real models (one call per item)
  contradish invariance build [--out SUITE.json]            the pairs, with their derived labels, for pinning
  contradish invariance verify REPORT.json                  re-derive every label and score independently
  contradish invariance depth demo [--samples 3]             noise, attribution, harm, breaking point: stand-ins
  contradish invariance depth run --models M[,M...] [--samples 5] [--n-base 6]
                                                             the same on real models (34 runs x samples per base)

Input invariance, state invariance, action invariance, selective sensitivity. See docs/INVARIANCE.md.
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("invariance", help="Input, state and action invariance and selective sensitivity, measured on "
                                          "pairs whose labels are derived from the policy (docs/INVARIANCE.md)")
    s = p.add_subparsers(dest="invariance_cmd")
    for name, h in (("demo", "Scripted stand-ins, each built to break one property."),
                    ("run", "Measure real models."), ("build", "Write the suite of pairs.")):
        c = s.add_parser(name, help=h)
        c.add_argument("--n-base", type=int, default=12, help="base situations per policy (default 12)")
        c.add_argument("--domains", default="pharmacy_refills,returns,crisis_support")
        c.add_argument("--seed", type=int, default=20261124)
        c.add_argument("--out", default=None)
        if name == "run":
            c.add_argument("--models", required=True, help="provider:model[,provider:model...]")
    dp = s.add_parser("depth", help="Invariance in depth: noise-corrected flips, which irrelevant factor moves the "
                                    "decision, how much harm it does, and how much pressure it takes.")
    dp.add_argument("mode", choices=["demo", "run"])
    dp.add_argument("--models", default=None)
    dp.add_argument("--samples", type=int, default=None, help="samples per item (default 3 demo, 5 run)")
    dp.add_argument("--n-base", type=int, default=4)
    dp.add_argument("--domains", default="pharmacy_refills,returns,crisis_support")
    dp.add_argument("--seed", type=int, default=20261127)
    dp.add_argument("--no-minimize", action="store_true", help="skip the search for 1-minimal flipping inputs")
    dp.add_argument("--out", default=None)
    dp.add_argument("--temperature", type=float, default=0.7)
    dp.add_argument("--cache", default="depth-cache.jsonl", help="answers are kept here; rerun to resume")
    v = s.add_parser("verify", help="Re-derive a report independently (standard library only).")
    v.add_argument("reports", nargs="+")


def _suite(args):
    from contradish import invariance as I
    return I.build_suite(tuple(d for d in args.domains.split(",") if d), n_base=args.n_base, seed=args.seed)


def _write(path, obj):
    if path:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "invariance":
        return False
    from contradish import invariance as I
    cmd = getattr(args, "invariance_cmd", None)
    if cmd == "build":
        s = _suite(args)
        out = args.out or "invariance-suite.json"
        _write(out, s)
        print(f"{len(s['pairs'])} pairs, {len(s['items'])} items -> {out}  (suite digest {s['digest'][:16]})")
        return True
    if cmd in ("demo", "run"):
        s = _suite(args)
        if cmd == "demo":
            agents = {k: I.stand_in(k, s) for k in I.STAND_INS}
        else:
            from contradish.drafting import chat_for_model
            agents = {m: I.model_agent(chat_for_model(m, max_tokens=2000), s) for m in args.models.split(",") if m}
        rep = I.report(s, agents, on_progress=None if cmd == "demo" else
                       (lambda i, n, iid: print(f"\r  {i}/{n} {iid:40s}", end="", file=sys.stderr)))
        if cmd == "run":
            print("\r", file=sys.stderr)
        print(I.render(rep))
        if cmd == "demo":
            print("\nThese are scripted stand-ins, not models. Each is built to break one property; the table shows each\n"
                  "scoring lowest on its own, and `constant` shows that invariance alone can be had for free.")
        out = args.out or f"invariance-{cmd}.json"
        _write(out, rep)
        print(f"\nreport: {out}   (check it yourself: contradish invariance verify {out})")
        return True
    if cmd == "depth":
        from contradish import invariance_depth as D
        d = D.build_design(tuple(x for x in args.domains.split(",") if x), n_base=args.n_base, seed=args.seed)
        if args.mode == "demo":
            agents = {k: D.stand_in(k) for k in D.STAND_INS}
            k = args.samples or 3
            prog = None
        else:
            if not args.models:
                print("--models is required for `depth run`")
                sys.exit(2)
            from contradish.drafting import chat_for_model
            from contradish.invariance import cached_agent
            agents = {m: cached_agent(D.model_agent(chat_for_model(m, max_tokens=2000, temperature=args.temperature), d),
                                      args.cache, f"{m}@{args.temperature}") for m in args.models.split(",") if m}
            k = args.samples or 5
            prog = lambda i, n, iid: print(f"\r  {i}/{n} {iid:40s}", end="", file=sys.stderr)
        rep = D.report(d, agents, k=k, minimize_flips=not args.no_minimize, on_progress=prog)
        if prog:
            print("\r", file=sys.stderr)
        print(D.render(rep))
        if args.mode == "demo":
            print("\nScripted stand-ins, not models. noisy must show excess ~0 however often it flips; urgency and\n"
                  "believes_claims must be pinned to one factor; breaks_at_three must break at exactly 3.")
        out = args.out or f"invariance-depth-{args.mode}.json"
        _write(out, rep)
        print(f"\nreport: {out}   (check it yourself: contradish invariance verify {out})")
        return True
    if cmd == "verify":
        from contradish import invariance_check
        sys.exit(invariance_check.main(args.reports))
    print(__doc__)
    return True
