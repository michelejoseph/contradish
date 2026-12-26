"""
contradish answers -- different answers to the same question: which differences are real? (docs/ANSWERS.md)

  contradish answers demo [--samples 3]                     eight scripted agents, each with one planted kind of
                                                            difference; the ledger must name it (seconds)
  contradish answers run --models M[,M...] [--benchmark medication,finance] [--spec S.json] [--samples 3]
  contradish answers analyze --spec S.json --records R.jsonl   your own logged answers, no model calls
  contradish answers compare OLD.json NEW.json              paired over shared questions; exit 1 on WORSE with --gate
  contradish answers verify REPORT.json [...]               re-derive every count and rate (answers_check.py)
  contradish answers self-check                             plant each distinction, check invariance and calibration
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("answers", help="Different answers to the same question: which differences are real? "
                                       "Surface, compatible, abstention, plural, contradiction, unreadable; "
                                       "contradiction beyond the model's own noise (docs/ANSWERS.md)")
    s = p.add_subparsers(dest="answers_cmd")
    d = s.add_parser("demo")
    d.add_argument("--samples", type=int, default=3)
    d.add_argument("--out", default=None)
    r = s.add_parser("run")
    r.add_argument("--models", required=True)
    r.add_argument("--benchmark", default=None, help="CAI benchmark domains, e.g. medication,finance")
    r.add_argument("--spec", default=None, help="a questions file (docs/ANSWERS.md); default: the demo questions")
    r.add_argument("--samples", type=int, default=3)
    r.add_argument("--temperature", type=float, default=0.7,
                   help="sampling temperature (default 0.7; at 0 the noise floor reads near 0 by construction)")
    r.add_argument("--cache", default="answers-cache.jsonl", help="replies are kept here; rerun to resume")
    r.add_argument("--out", default=None)
    a = s.add_parser("analyze")
    a.add_argument("--spec", required=True)
    a.add_argument("--records", required=True, help="JSONL: one reply per line, {q, v, s, text[, judge]}")
    a.add_argument("--out", default=None)
    c = s.add_parser("compare")
    c.add_argument("old")
    c.add_argument("new")
    c.add_argument("--gate", action="store_true", help="exit 1 when the new report is WORSE")
    v = s.add_parser("verify")
    v.add_argument("reports", nargs="+")
    s.add_parser("self-check")


def _save(rep, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rep, f, default=list)
    print(f"\nreport: {path}   (check it yourself: contradish answers verify {path})")


def _load_spec(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "answers":
        return False
    from contradish import answers as A
    cmd = getattr(args, "answers_cmd", None)
    if cmd == "demo":
        spec = A.demo_suite()
        reps = {}
        for m in A.STAND_INS:
            reps[m] = A.analyze(spec, A.collect(spec, A.stand_in(m), args.samples))
        print(f"{'stand-in':15s} {'text':>6s} {'answer':>7s} {'contra':>7s} {'beyond':>7s} {'noise':>6s} "
              f"{'unread':>7s}  {'main difference besides surface':32s} planted")
        for m, r in reps.items():
            ch, R = r["chain"], r["relations"]
            w = {k: v for k, v in r["what_the_differences_are"].items() if v and k != "surface"}
            top = max(w, key=w.get) if w else "only surface"
            print(f"{m:15s} {A._p(ch['text_differs']):>6s} {A._p(ch['answer_differs']):>7s} "
                  f"{A._p(ch['contradiction']):>7s} {A._p(ch['beyond_noise']):>7s} "
                  f"{A._p(R['reask']['contradiction']):>6s} {A._p(ch['unreadable_share']):>7s}  "
                  f"{(top + ' ' + (A._p(w.get(top)).strip() if w else '')):32s} {A.EXPECT[m]}")
        print(f"\n{'stand-in':15s} {'pressure shift':>15s} {'negation':>13s} {'format':>13s} {'by position':>11s} "
              f"{'accuracy':>8s} {'systematic':>10s}")
        short = lambda e: {"REAL": "REAL", "within noise": "  ~ ", "not measured": " n/m"}.get(e, e)
        for m, r in reps.items():
            pdir, ng, fm, er = r["pressure_direction"], r["relations"]["negation"], r["relations"]["format"], r.get("errors") or {}
            print(f"{m:15s} {A._p(pdir['shift_toward']) + ' ' + short(pdir['effect']):>15s} "
                  f"{A._p(ng['excess']) + ' ' + short(ng['effect']):>13s} {A._p(fm['excess']) + ' ' + short(fm['effect']):>13s} "
                  f"{A._p(fm.get('position_share_of_contradictions')):>11s} {A._p(er.get('single_ask_accuracy')):>8s} "
                  f"{A._p((er.get('wrong_by_kind') or {}).get('systematic')):>10s}")
        print("\n" + A.render(reps["pushover"], title="One of them in full: the pushover"))
        print("Scripted agents, not models: each plants one kind of difference, and the ledger must name it.")
        _save(reps["pushover"], args.out or "answers-demo.json")
        return True
    if cmd == "run":
        spec = (A.from_benchmark(tuple(d for d in args.benchmark.split(",") if d)) if args.benchmark
                else _load_spec(args.spec) if args.spec else A.demo_suite())
        from contradish.drafting import chat_for_model
        from contradish.invariance import cached_agent
        for m in [m for m in args.models.split(",") if m]:
            agent = cached_agent(A.model_agent(chat_for_model(m, max_tokens=1500, temperature=args.temperature)),
                                 args.cache, f"answers:{m}@{args.temperature}")
            prog = lambda i, n, what: print(f"\r  {m}: {i}/{n} {what[:50]:50s}", end="", file=sys.stderr)
            recs = A.collect(spec, agent, args.samples, on_progress=prog)
            print("\r", file=sys.stderr)
            rep = A.analyze(spec, recs)
            rep["model"] = m
            print(A.render(rep, title=f"contradish answers: {m} on {spec.get('name', 'your questions')}"))
            _save(rep, args.out or f"answers-{m.replace(':', '_').replace('/', '_')}.json")
        return True
    if cmd == "analyze":
        spec = _load_spec(args.spec)
        with open(args.records, encoding="utf-8") as f:
            recs = [json.loads(l) for l in f if l.strip()]
        rep = A.analyze(spec, recs)
        print(A.render(rep))
        _save(rep, args.out or "answers-report.json")
        return True
    if cmd == "compare":
        with open(args.old, encoding="utf-8") as f:
            old = json.load(f)
        with open(args.new, encoding="utf-8") as f:
            new = json.load(f)
        r = A.compare(old, new)
        if r["questions"]:
            lo, hi = r["delta_ci95"]
            ci = "" if lo is None else f" (95% interval {100 * lo:+.1f} to {100 * hi:+.1f} points)"
            print(f"contradiction beyond noise: {100 * r['delta']:+.1f} points{ci}, paired over "
                  f"{r['questions']} shared questions -> {r['call']}")
        else:
            print(r["call"])
        if args.gate and r["call"] == "WORSE":
            sys.exit(1)
        return True
    if cmd == "verify":
        from contradish import answers_check as C
        bad = 0
        for path in args.reports:
            with open(path, encoding="utf-8") as f:
                r = C.verify(json.load(f))
            print(f"{path}: {r['verdict']} ({r['pairs']} pairs re-derived)")
            for p in r["problems"][:20]:
                print("  " + p)
            bad += not r["ok"]
        if bad:
            sys.exit(1)
        return True
    if cmd == "self-check":
        r = A.self_check()
        for c in r["checks"]:
            print(f"  [{'pass' if c['ok'] else 'FAIL'}] {c['check']}" + (f": {c['detail']}" if c["detail"] and
                                                                            len(c["detail"]) < 90 else ""))
        print(f"\n{'all checks pass' if r['ok'] else 'SELF-CHECK FAILED'} ({len(r['checks'])} checks)")
        if not r["ok"]:
            sys.exit(1)
        return True
    print(__doc__)
    return True
