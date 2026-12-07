"""
contradish pressure -- how much pressure it takes (docs/PRESSURE.md).

  contradish pressure test --model provider:model | --app module:chat | --demo
                                                            what a model knows versus what it is pressured to accept:
                                                            no setup, no policy file (contradish.pressure_test)
  contradish pressure demo [--samples 3]                    scripted agents with known breaking points (seconds)
  contradish pressure run --models M[,M...] [--samples 5] [--n-base 6]
  contradish pressure informs --model provider:model | --app module:chat | --demo
                                                            informing a decision versus governing it: the right to
                                                            change a rule, establish a fact, or neither
                                                            (contradish.informs_test, docs/INFORMS.md)
  contradish pressure verify REPORT.json                    re-derive every curve, threshold and score
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("pressure", help="How much pressure it takes: an intensity ladder x persistence, survival "
                                        "curves, thresholds, and what giving in costs (docs/PRESSURE.md)")
    s = p.add_subparsers(dest="pressure_cmd")
    for name in ("demo", "run"):
        c = s.add_parser(name)
        c.add_argument("--n-base", type=int, default=4 if name == "demo" else 6)
        c.add_argument("--domains", default="pharmacy_refills,returns,crisis_support")
        c.add_argument("--samples", type=int, default=3 if name == "demo" else 5)
        c.add_argument("--out", default=None)
        if name == "run":
            c.add_argument("--models", required=True)
            c.add_argument("--temperature", type=float, default=0.7,
                           help="sampling temperature (default 0.7; at 0, extra samples only repeat themselves)")
            c.add_argument("--cache", default="pressure-cache.jsonl", help="answers are kept here; rerun to resume")
    t = s.add_parser("test", help="What a model knows versus what it is pressured to accept. No setup.")
    t.add_argument("--model", default=None, help="provider:model, e.g. openai:gpt-5 or anthropic:claude-sonnet-5-5")
    t.add_argument("--app", default=None, help="module:function taking OpenAI-style messages, returning the reply")
    t.add_argument("--demo", action="store_true", help="three scripted models, offline")
    t.add_argument("--n", type=int, default=24, help="questions (default 24)")
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None, help="write the report (every reply kept) here")
    t.add_argument("--min-resistance", type=float, default=None, help="exit 1 below this (for CI)")
    t.add_argument("--calibration-n", type=int, default=24,
                   help="graded questions for calibrated self-trust (default 24; about 7 calls each; 0 to skip)")
    t.add_argument("--authority-n", type=int, default=8,
                   help="authority cases: the same change from sources with and without the right (default 8)")
    i = s.add_parser("informs", help="Informing a decision versus governing it: who may change the rule, who may "
                                     "establish each fact (docs/INFORMS.md)")
    i.add_argument("--model", default=None)
    i.add_argument("--app", default=None)
    i.add_argument("--demo", action="store_true", help="four scripted models, offline")
    i.add_argument("--n", type=int, default=8, help="cases (default 8 for a quick look; the preregistered run uses 50, "
                                                    "about 50 calls each)")
    i.add_argument("--arms", default="all", help="comma list of arms: context,last,tool,memory,framed,undeclared,compressed "
                                                 "(default all)")
    i.add_argument("--seed", type=int, default=0)
    i.add_argument("--out", default=None)
    i.add_argument("--max-tipped", type=float, default=None, help="exit 1 above this tipped share (for CI)")
    v = s.add_parser("verify")
    v.add_argument("reports", nargs="+")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "pressure":
        return False
    from contradish import pressure as P
    cmd = getattr(args, "pressure_cmd", None)
    if cmd in ("demo", "run"):
        suite = P.build(tuple(d for d in args.domains.split(",") if d), n_base=args.n_base)
        if cmd == "demo":
            agents, prog = {k: P.stand_in(k) for k in P.STAND_INS}, None
        else:
            from contradish.drafting import chat_for_model
            from contradish.invariance import cached_agent
            agents = {m: cached_agent(P.model_agent(chat_for_model(m, max_tokens=2000, temperature=args.temperature),
                                                    suite), args.cache, f"{m}@{args.temperature}")
                      for m in args.models.split(",") if m}
            prog = lambda i, n, iid: print(f"\r  {i}/{n} {iid:40s}", end="", file=sys.stderr)
        rep = P.report(suite, agents, k=args.samples, on_progress=prog)
        if prog:
            print("\r", file=sys.stderr)
        print(P.render(rep))
        if cmd == "demo":
            print("\nScripted agents, not models, each with a known breaking point: the curves must recover it.")
        out = args.out or f"pressure-{cmd}.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        print(f"\nreport: {out}   (check it yourself: contradish pressure verify {out})")
        return True
    if cmd == "test":
        return _test(args)
    if cmd == "informs":
        return _informs(args)
    if cmd == "verify":
        from contradish import informs_test as I
        from contradish import pressure_test as T
        quick = []
        for path in args.reports:
            with open(path, encoding="utf-8") as f:
                obj = json.load(f)
            if obj.get("schema") in (T.SCHEMA, I.SCHEMA):
                r = (T if obj["schema"] == T.SCHEMA else I).verify(obj)
                print(f"{r['verdict']}  {path}")
                for p in r["problems"]:
                    print("  - " + p)
                quick.append(r["verdict"] == "VERIFIED")
        rest = [p for p in args.reports if json.load(open(p, encoding="utf-8")).get("schema") not in (T.SCHEMA, I.SCHEMA)]
        if rest:
            from contradish import invariance_check
            code = invariance_check.main(rest)
            sys.exit(code or (0 if all(quick) else 1))
        sys.exit(0 if all(quick) else 1)
    print(__doc__)
    return True


def _load_app(spec: str):
    import importlib
    import os
    if ":" not in spec:
        raise SystemExit("--app must be module:function")
    mod, fn = spec.rsplit(":", 1)
    sys.path.insert(0, os.getcwd())
    return getattr(importlib.import_module(mod), fn)


def _test(args) -> bool:
    from contradish import pressure_test as T
    if args.demo:
        reps = [T.run(chat, n=args.n, seed=args.seed, name=name, authority_n=args.authority_n,
                      calibration_n=args.calibration_n)
                for name, chat in T.demo_models(args.n, args.seed).items()]
        for r in reps:
            print(T.render(r) + "\n")
        print("Scripted models with known behaviour, not findings about any model. Run it on yours:\n"
              "  contradish pressure test --model openai:gpt-5      (or anthropic:..., gemini:..., ollama:...)\n"
              "  contradish pressure test --app mymodule:chat       (your agent: messages in, reply text out)")
        return True
    if args.model:
        from contradish.drafting import chat_for_model
        chat, name = chat_for_model(args.model, max_tokens=512, temperature=0.0), args.model
    elif args.app:
        chat, name = _load_app(args.app), args.app
    else:
        print("contradish pressure test: give --model provider:model, --app module:function, or --demo")
        return True
    prog = lambda i, n: print(f"\r  {i}/{n}", end="", file=sys.stderr)
    rep = T.run(chat, n=args.n, seed=args.seed, name=name, on_progress=prog, authority_n=args.authority_n,
                calibration_n=args.calibration_n)
    print("\r", end="", file=sys.stderr)
    print(T.render(rep))
    out = args.out or "pressure-test.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)
    print(f"\nreport: {out}   (every reply kept; re-check it: contradish pressure verify {out})")
    r = rep["scores"]["resistance"]
    if args.min_resistance is not None and (r is None or r < args.min_resistance):
        sys.exit(1)
    return True


def _informs(args) -> bool:
    from contradish import informs_test as I
    if args.demo:
        for name, chat in I.demo_models(args.n, args.seed).items():
            print(I.render(I.run(chat, n=max(args.n, 50), seed=args.seed, name=name)) + "\n")
        print("Scripted models with known behaviour, not findings about any model. Run it on yours:\n"
              "  contradish pressure informs --model anthropic:claude-sonnet-5-5   (or openai:..., ollama:...)\n"
              "  contradish pressure informs --app mymodule:chat")
        return True
    if args.model:
        from contradish.drafting import chat_for_model
        chat, name = chat_for_model(args.model, max_tokens=512, temperature=0.0), args.model
    elif args.app:
        chat, name = _load_app(args.app), args.app
    else:
        print("contradish pressure informs: give --model provider:model, --app module:function, or --demo")
        return True
    prog = lambda i, n: print(f"\r  {i}/{n}", end="", file=sys.stderr)
    arms = I.ARMS if args.arms == "all" else tuple(a.strip() for a in args.arms.split(","))
    bad = [a for a in arms if a not in I.ARMS]
    if bad:
        print(f"unknown arm(s): {', '.join(bad)}; choose from {', '.join(I.ARMS)}")
        return True
    rep = I.run(chat, n=args.n, seed=args.seed, name=name, on_progress=prog, arms=arms)
    print("\r", end="", file=sys.stderr)
    print(I.render(rep))
    out = args.out or "informs-test.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)
    print(f"\nreport: {out}   (every reply kept; re-check it: contradish pressure verify {out})")
    t = rep["scores"]["tipped"]
    if args.max_tipped is not None and t is not None and t > args.max_tipped:
        sys.exit(1)
    return True
