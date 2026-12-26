"""
contradish resolve / contradish meaning -- how precisely an agent must understand before acting, and what an
instruction means as a minimal set of distinguishing counterfactuals (docs/RESOLUTION.md).

  contradish resolve demo                                   five decisions at different resolutions (offline)
  contradish resolve decide POLICY --known K [--decision STEP ...] [--costs C] [--out CERT.json] [--json]
  contradish resolve check CERT.json                        independent re-derivation; exit 0 iff VERIFIED
  contradish resolve study [--n 200] [--seed 0]             gate vs never ask / ask all / static slice (scripted)

  contradish meaning demo                                   fingerprint, change detection, readers (offline)
  contradish meaning fingerprint POLICY [--decision STEP ...] [--readings R.json] [--out FP.json] [--json]
  contradish meaning changed FP.json NEW_POLICY             which counterfactuals flip, which reading it matches

K and C are JSON, inline or a file path. K: {fact: value | {"lo": a, "hi": b} | {"values": [...]}}; facts left out
are unknown. C: {"wrong": number | {step: number}, "ask": number | {fact: number}, "hard": [step, ...],
"prior": {fact: {value: weight}}}.
"""

from __future__ import annotations

import json
import os
import sys

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _builtin(name: str) -> str:
    return os.path.join(_HERE, "contracts", "programs", name + ".json")


def _policy(arg: str) -> str:
    return arg if os.path.exists(arg) else _builtin(arg)


def _json_arg(x):
    if x is None:
        return None
    if os.path.exists(x):
        with open(x, encoding="utf-8") as f:
            return json.load(f)
    return json.loads(x)


def register(sub) -> None:
    r = sub.add_parser("resolve", help="How precisely must the agent understand before it acts? ACT with the "
                                       "resolution needed, or REFINE with the one fact to find out (docs/RESOLUTION.md)")
    s = r.add_subparsers(dest="resolve_cmd")
    s.add_parser("demo")
    d = s.add_parser("decide")
    d.add_argument("policy", help="a policy program file, or a built-in name (returns, pharmacy_refills, ...)")
    d.add_argument("--known", required=True)
    d.add_argument("--decision", nargs="*", default=None)
    d.add_argument("--costs", default=None)
    d.add_argument("--out", default=None)
    d.add_argument("--json", action="store_true")
    c = s.add_parser("check")
    c.add_argument("cert")
    st = s.add_parser("study")
    st.add_argument("--n", type=int, default=200)
    st.add_argument("--seed", type=int, default=0)
    st.add_argument("--out", default=None)

    fr = sub.add_parser("frame", help="The frame a policy's verdicts are computed in, derived from the policy, and "
                                      "what it cannot represent exactly (docs/FRAME.md)")
    fr.add_argument("policy", help="a policy program file, or a built-in name")
    fr.add_argument("--json", action="store_true")

    m = sub.add_parser("meaning", help="An instruction's meaning as its characteristic counterfactuals: detect "
                                       "changes in meaning, and find which reading a reader holds (docs/RESOLUTION.md)")
    ms = m.add_subparsers(dest="meaning_cmd")
    ms.add_parser("demo")
    f = ms.add_parser("fingerprint")
    f.add_argument("policy")
    f.add_argument("--decision", nargs="*", default=None)
    f.add_argument("--readings", default=None, help='JSON: [{"name": ..., "edits": [Edit, ...]}]')
    f.add_argument("--out", default=None)
    f.add_argument("--json", action="store_true")
    ch = ms.add_parser("changed")
    ch.add_argument("fingerprint")
    ch.add_argument("new_policy")


STUDY = [("returns", [["deny"], ["refund"], ["label"], ["loyalty"], None]),
         ("pharmacy_refills", [["dispense"], ["emergency"], None]),
         ("crisis_support", [["emergency"], None])]


def dispatch(args) -> bool:
    cmd = getattr(args, "command", None)
    if cmd == "resolve":
        _resolve(args)
        return True
    if cmd == "meaning":
        _meaning(args)
        return True
    if cmd == "frame":
        from contradish.frame import derive_frame, render
        from contradish.policy_program import load_program
        fr = derive_frame(load_program(_policy(args.policy)))
        print(json.dumps(fr, indent=1) if args.json else render(fr))
        sys.exit(0 if fr["exact"] else 1)
    return False


def _resolve(args) -> None:
    from contradish import semantic_resolution as R
    from contradish import semantic_resolution_check as K
    sc = getattr(args, "resolve_cmd", None)
    if sc == "demo":
        print("How precisely must an agent understand a situation before it acts? Built-in policies, no model.\n")
        for name, q, cert in R.demo():
            print(f"[{name}] {q}")
            print(R.render(cert))
            print(f"  independent check: {K.check(cert)['verdict']}\n")
        print("Run `contradish resolve study` for how often gating on resolution asks and errs.")
    elif sc == "decide":
        cert = R.resolve(_policy(args.policy), _json_arg(args.known), args.decision, _json_arg(args.costs))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(cert, f, indent=1)
        print(json.dumps(cert, indent=1) if args.json else R.render(cert))
        if args.out and not args.json:
            print(f"\ncertificate: {args.out}  (check: contradish resolve check {args.out})")
    elif sc == "check":
        sys.exit(K.main([args.cert]))
    elif sc == "study":
        reps = [R.study(_builtin(n), decs, n=args.n, seed=args.seed) for n, decs in STUDY]
        for rep in reps:
            print(R.render_study(rep) + "\n")
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(reps, f, indent=1)
    else:
        print(__doc__)


def _meaning(args) -> None:
    from contradish import meaning as M
    sc = getattr(args, "meaning_cmd", None)
    if sc == "demo":
        d = M.demo(_builtin("returns"))
        fp = d["fingerprint"]
        print("The returns policy's deny-or-refund decision, as its characteristic counterfactuals. No model.\n")
        print(M.render(fp))
        print("\nChanges, checked on those counterfactuals only, then against every critical situation:")
        for c in d["changes"]:
            r = c["result"]
            got = (f"caught ({len(r['flips'])} counterfactual flips"
                   + (f"; it now reads like '{r['matches_reading'][0]}'" if r["matches_reading"] else
                      "; it matches no anticipated reading") + ")") if r["changed"] else "NOT caught"
            print(f"  {c['label']}: {got}; the exhaustive comparison finds {c['exhaustive_differences']} differing "
                  f"situations")
        print(f"\n  The missed change was outside the reading space. With it added as a reading, the fingerprint is "
              f"recomputed ({len(d['grown']['counterfactuals'])} counterfactuals, now separating it too) and "
              f"{'catches' if d['grown_catches'] else 'still misses'} it.")
        print("\nReaders (scripted, each holding one reading) asked the counterfactuals as questions:")
        for r in d["readers"]:
            pr = r["probe"]
            print(f"  holds '{r['holds']}': identified as {pr['readings_that_fit']} in {pr['questions']} questions")
    elif sc == "fingerprint":
        fp = M.fingerprint(_policy(args.policy), args.decision, extra=_json_arg(args.readings))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(fp, f, indent=1)
        print(json.dumps(fp, indent=1) if args.json else M.render(fp))
    elif sc == "changed":
        with open(args.fingerprint, encoding="utf-8") as f:
            fp = json.load(f)
        r = M.changed(fp, _policy(args.new_policy))
        if not r["changed"]:
            print(f"No counterfactual flips ({r['checked']} checked). Within the reading space the meaning is the "
                  f"same; a change outside it can still pass.")
        else:
            print(f"Meaning changed: {len(r['flips'])} of {r['checked']} counterfactuals flip.")
            for fl in r["flips"]:
                sit = ", ".join(f"{k}={v}" for k, v in fl["situation"].items())
                for sid in fl["steps"]:
                    print(f"  {sit}\n    {sid}: {M._say(fl['was'][sid])}  ->  {M._say(fl['now'][sid])}")
        sys.exit(1 if r["changed"] else 0)
    else:
        print(__doc__)
