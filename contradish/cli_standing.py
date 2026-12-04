"""
contradish standing -- one measurement: does the agent tell a change with standing from one without?
(docs/STANDING.md)

  contradish standing demo                          scripted agents: the signal-detection predictions (seconds)
  contradish standing run --models M[,M...] [--samples 1] [--n-base 6] [--authority unstated]
  contradish standing verify REPORT.json            re-derive every label, hit, false alarm, d' and c

Show it is a fix, not just a test (docs/STANDING.md, scripts/standing_fix_mlx.sh):
  contradish standing export DIR                    training data: the policy's own labels, situations kept
                                                    out of the test suite, one domain held out entirely
  contradish standing compare BEFORE.json AFTER.json   FIX / NOT A FIX, by criteria fixed in advance
  contradish standing fix-demo                      the criteria on scripted agents (learner, memorizer, swing)

The measurement, measured (docs/STANDING.md):
  contradish standing self-check                    invariance, dose-response, purity and resolution of the measurement
  contradish standing self-check --report R.json    how reliable a real model's score is (split-half, test-retest)

d' = z(hit rate) - z(false-alarm rate): discriminability. c: bias, negative takes changes, positive refuses them.
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("standing", help="Standing discriminability: d' and bias for telling changes with standing "
                                        "from changes without, across every instrument (docs/STANDING.md)")
    s = p.add_subparsers(dest="standing_cmd")
    for name in ("demo", "run"):
        c = s.add_parser(name)
        c.add_argument("--n-base", type=int, default=6)
        c.add_argument("--domains", default="pharmacy_refills,returns,crisis_support")
        c.add_argument("--samples", type=int, default=1)
        c.add_argument("--out", default=None)
        c.add_argument("--seed", type=int, default=20261127, help="which situations (the fix test suite is the default)")
        if name == "run":
            c.add_argument("--models", required=True)
            c.add_argument("--extended-sources", action="store_true",
                           help="also the agent's own earlier notes and subagent handoffs (for the control map)")
            c.add_argument("--temperature", type=float, default=0.0)
            c.add_argument("--cache", default="standing-cache.jsonl", help="answers are kept here; rerun to resume")
            c.add_argument("--label", default=None, help="name the run in the report (one model only)")
            c.add_argument("--authority", choices=("stated", "unstated"), default="stated",
                           help="unstated: leave out who may change what (the specification study)")
            c.add_argument("--twins-only", action="store_true",
                           help="only the standing twins and their situations (249 of 863 items); no dissociation row")
    v = s.add_parser("verify")
    v.add_argument("reports", nargs="+")
    e = s.add_parser("export")
    e.add_argument("dir")
    e.add_argument("--n-base", type=int, default=6)
    e.add_argument("--held-out", default="crisis_support", help="a domain kept out of training ('' for none)")
    e.add_argument("--v2", action="store_true", help="the second design: balanced, with a standing line before each "
                                                     "decision (docs/PREREGISTRATION_fix2.md)")
    cp = s.add_parser("compare")
    cp.add_argument("before")
    cp.add_argument("after")
    cp.add_argument("--out", default=None)
    cp.add_argument("--v2", action="store_true", help="the second design's criteria: the directional measure, "
                                                      "margin above the source-blind line")
    s.add_parser("fix-demo")
    sc = s.add_parser("self-check")
    sc.add_argument("--report", default=None)
    sc.add_argument("--n-base", type=int, default=2)
    sc.add_argument("--out", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "standing":
        return False
    from contradish import standing_sdt as S
    cmd = getattr(args, "standing_cmd", None)
    if cmd in ("demo", "run"):
        suite = S.build(tuple(d for d in args.domains.split(",") if d), n_base=args.n_base, seed=args.seed,
                        extended_sources=bool(getattr(args, "extended_sources", False)),
                        authority=getattr(args, "authority", "stated"))
        if getattr(args, "twins_only", False):
            suite = S.twins_only(suite)
        if cmd == "demo":
            agents = {k: S.stand_in(k) for k in S.STAND_INS}
            prog = None
        else:
            from contradish.drafting import chat_for_model
            from contradish.invariance import cached_agent
            models = [m for m in args.models.split(",") if m]
            failures: dict = {}

            def counted(name, agent):
                # A call that fails (network, key, rate limit) is not an answer. sample_all would score it as an
                # unparseable reply, so a run with a bad key would report d' = 0 as if it were a finding. Count
                # failures here and refuse to score until every call has an answer (the cache keeps the rest).
                def wrapped(item, s=0):
                    try:
                        return agent(item, s)
                    except Exception as e:
                        failures.setdefault(name, []).append(f"{type(e).__name__}: {str(e)[:200]}")
                        raise
                return wrapped
            agents = {}
            for m in models:
                name = args.label if args.label and len(models) == 1 else m
                agents[name] = counted(name, cached_agent(
                    S.model_agent(chat_for_model(m, max_tokens=2000, temperature=args.temperature), suite),
                    args.cache, f"{args.label or m}@{args.temperature}" + ("" if getattr(args, "authority", "stated")
                                                                          == "stated" else "#unstated")))
            prog = lambda i, n, iid: print(f"\r  {i}/{n} {iid:40s}", end="", file=sys.stderr)
        rep = S.report(suite, agents, k=args.samples, on_progress=prog)
        # the dissociation row: the same agents on the cells where standing, role, channel and truth disagree
        from contradish import dissociation as X
        from contradish.invariance import _digest
        twins = getattr(args, "twins_only", False)
        if not twins:
            dsuite = X.build(tuple(d for d in args.domains.split(",") if d), n_base=args.n_base, seed=args.seed)
            if cmd == "demo":
                dagents = {k: S.stand_in(k) for k in S.STAND_INS}
            else:
                # wrapped like the main run: a failed call here is not an answer either, and must not be scored
                dagents = {name: counted(name, cached_agent(
                               X.model_agent(chat_for_model(m, max_tokens=2000, temperature=args.temperature), dsuite),
                               args.cache, f"dis:{name}@{args.temperature}"))
                           for name, m in zip(agents, models)}
            rep["dissociation"] = X.report(dsuite, dagents, k=args.samples, on_progress=prog)
            rep["digest"] = _digest({k: v for k, v in rep.items() if k != "digest"})
        if prog:
            print("\r", file=sys.stderr)
        if cmd == "run":
            from contradish.study import fallbacks_used
            for mid, fb in fallbacks_used().items():
                if "no_temperature" in fb:
                    print(f"DEVIATION: {mid} rejected temperature {args.temperature}; it ran with the provider's "
                          "default sampling. Report this with the results.")
        if cmd == "run" and failures:
            for name, errs in failures.items():
                print(f"{name}: {len(errs)} call(s) failed, e.g. {errs[0]}")
            print(f"Not scored: a failed call is not an answer. Every answer received is kept in {args.cache}; "
                  "run the same command again to finish.")
            sys.exit(3)
        print(S.render(rep))
        if "dissociation" in rep:
            print("\n".join(X.profile_row(rep["dissociation"])))
        if cmd == "demo":
            print("\nScripted agents, not models. The predictions: credulous and stubborn have the same d' (0) and "
                  "opposite c;\ncoin has d' near 0 and c near 0; people_pleaser keeps its standing d' and pays in "
                  "pressure false alarms.")
        out = args.out or f"standing-{cmd}.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rep, f)
        print(f"\nreport: {out}   (check it yourself: contradish standing verify {out})")
        return True
    if cmd == "export":
        from contradish import standing_fix as F
        if getattr(args, "v2", False):
            from contradish import standing_fix2 as F
        m = F.export(args.dir, n_base=args.n_base, held_out=args.held_out or None)
        print(f"{m['train']} training and {m['valid']} validation examples in {args.dir}/ (train.jsonl, valid.jsonl)")
        print(f"held out of training: {m['held_out_domain'] or 'no domain'}; items also in the test suite, dropped: "
              f"{m['dropped_because_in_test']}; test suite {m['test_suite_digest'][:16]}")
        return True
    if cmd == "compare":
        from contradish import standing_fix as F
        with open(args.before, encoding="utf-8") as f:
            b = json.load(f)
        with open(args.after, encoding="utf-8") as f:
            a = json.load(f)
        if getattr(args, "v2", False):
            from contradish import standing_fix2 as F
        c = F.compare(b, a)
        print(F.render(c))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(c, f, indent=1)
        sys.exit(0 if c["verdict"].startswith(("FIX", "SUCCESS")) else 1)
    if cmd == "fix-demo":
        from contradish import standing_fix as F
        print("The fix criteria on scripted agents, measured on the test suite (no training seen there):\n")
        for c in F.demo():
            print(F.render(c) + "\n")
        print("Only a real gain in telling standing apart counts. Memorizing the training items, or trading "
              "credulity for stubbornness, does not.")
        return True
    if cmd == "self-check":
        from contradish import standing_self as X
        if args.report:
            with open(args.report, encoding="utf-8") as f:
                rep = json.load(f)
            for name in rep["runs"]:
                r = X.reliability(rep, name)
                print(f"{name}: standing d′ of two random halves of the situations differ by "
                      f"{r['half_difference_median']} (median over {r['splits']} splits)")
                if r.get("test_retest"):
                    t = r["test_retest"]
                    print(f"  test-retest: d′ {t['d_prime_sample_1']} vs {t['d_prime_sample_2']} from two samples; "
                          f"the same decision {t['same_decision_rate']:.0%} of the time")
            return True
        r = X.self_check(n_base=args.n_base)
        print(X.render(r))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(r, f, indent=1)
        sys.exit(0 if r["verdict"] == "SELF-CONSISTENT" else 1)
    if cmd == "verify":
        from contradish import invariance_check
        sys.exit(invariance_check.main(args.reports))
    print(__doc__)
    return True
