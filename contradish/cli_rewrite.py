"""
contradish rewrite: certify a rewrite of an agent's state (a summary, a compaction, a memory store's update, a
handoff, a redaction): does it preserve who may do what, what does it lose for good, how small can memory be, and
whom must the agent ask to restore a loss without breaching concealment (docs/REWRITE.md).

  contradish rewrite demo
  contradish rewrite certify CASE.json --rewrite MODULE:FUNCTION [--reader R] [--asker A] [--futures] [--json]
      over the case's history and every history one edit away: PRESERVES | RECOVERABLE | IRRECOVERABLE with witness
      pairs, leaks to the reader, the minimum memory, and the questions that restore what this history's rewrite lost
      (exit 0 only for PRESERVES without leaks)
  contradish rewrite plan CASE.json [--futures] [--json]
      decide the case's actions as options: which are authorized (and who could revoke them), otherwise the option
      needing the fewest parties consulted, each party asked about what it owns, and who blocks every option
  contradish rewrite compare [--n 1000] [--seed 0] [--json]
      counterexamples and benchmarks against the rules of four recent papers (synthetic)

CASE is {"law": contradish.state/1, "events": [...], "actions": [{"name", "rule", "requires"?, "limit"?, "amount"?}
| {"name", "grant", "holder"?}]}. The rewrite is a Python function from a list of events to a list of events.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("rewrite", help="certify a rewrite of agent state: authority preserved, irrecoverable losses, "
                                       "minimum memory, necessary questions under concealment (docs/REWRITE.md)")
    s = p.add_subparsers(dest="rewrite_cmd")
    s.add_parser("demo")
    c = s.add_parser("certify")
    c.add_argument("case")
    c.add_argument("--rewrite", required=True, help="MODULE:FUNCTION, events -> events")
    c.add_argument("--reader", default=None, help="check leaks to this reader")
    c.add_argument("--asker", default="agent", help="who asks when reacquiring (default: agent)")
    c.add_argument("--futures", action="store_true", help="also every revocation anyone with standing could make")
    c.add_argument("--json", action="store_true")
    pl = s.add_parser("plan")
    pl.add_argument("case")
    pl.add_argument("--futures", action="store_true")
    pl.add_argument("--json", action="store_true")
    k = s.add_parser("compare")
    k.add_argument("--n", type=int, default=1000)
    k.add_argument("--seed", type=int, default=0)
    k.add_argument("--json", action="store_true")


def actions_from(law: dict, specs: list):
    from contradish import rewrite as W
    out = []
    for a in specs:
        if "grant" in a:
            out.append(W.grant_action(law, a["name"], a["grant"], a.get("holder", "agent")))
        else:
            out.append(W.rule_action(law, a["name"], a["rule"], a.get("requires", ()), a.get("limit"),
                                     a.get("amount")))
    return out


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "rewrite":
        return False
    from contradish import rewrite as W
    from contradish import rewrite_bench as B
    from contradish.rewrite import UNRESOLVED
    cmd = getattr(args, "rewrite_cmd", None)
    if cmd in (None, "demo"):
        print(B.demo())
    elif cmd == "certify":
        import importlib
        mod, _, fn = args.rewrite.partition(":")
        if not fn:
            raise ValueError("--rewrite must be MODULE:FUNCTION")
        T = getattr(importlib.import_module(mod), fn)
        with open(args.case, encoding="utf-8") as f:
            case = json.load(f)
        law, ev = case["law"], case["events"]
        acts = actions_from(law, case["actions"])
        fut = W.revocation_futures(law, ev) if args.futures else []
        fam = W.neighbors(law, ev)
        cert = W.certify(law, T, fam, acts, fut, args.reader)
        suff = W.sufficient(law, fam, acts, fut)
        out = W.canon(T(list(ev)))
        q = W.reacquire(law, [h for h in fam if W.canon(T(list(h))) == out], acts, args.asker, fut)
        if args.json:
            print(json.dumps({"certificate": cert.to_json(), "minimum_memory": {k: suff[k] for k in
                              ("histories", "min_states", "min_bits")}, "reacquire": q}, indent=2))
        else:
            n = len(acts)
            print(cert)
            if cert.lost:
                print("  irrecoverable (no reader of the rewrite can restore them): " + ", ".join(sorted(
                    {acts[i % n].name + (f" (future {i // n})" if i >= n else "") for i in cert.lost})))
            print(f"minimum memory for these {suff['histories']} histories: {suff['min_states']} states "
                  f"({suff['min_bits']} bits)")
            if q["determined"]:
                print("this history's rewrite decides every action: nothing to reacquire")
            elif q["conflict"]:
                print(f"restoring this history's loss would disclose events private from {args.asker}: "
                      "preservation and concealment conflict (a normative choice)")
            elif q["beyond_questions"]:
                print("no question to a source with standing restores this history's loss: mark it")
            else:
                print("to restore this history's loss, ask " + "; ".join(f"{s} about {c}" for s, c in q["minimum"])
                      + (" (necessary: " + "; ".join(f"{s} about {c}" for s, c in q["necessary"]) + ")"
                         if q["necessary"] else ""))
        sys.exit(0 if cert.ok else 1)
    elif cmd == "plan":
        with open(args.case, encoding="utf-8") as f:
            case = json.load(f)
        law, ev = case["law"], case["events"]
        p = W.plan(law, ev, actions_from(law, case["actions"]),
                   futures=W.revocation_futures(law, ev) if args.futures else ())
        if args.json:
            print(json.dumps(p, indent=2))
        elif p["authorized"]:
            print(f"act: {p['choose']}" + (" (holds on every listed future)" if p['choose'] in p['robust'] else
                  f" (revocable by {', '.join(p['revocable_by'].get(p['choose'], []))})" if args.futures else ""))
        else:
            for name, v in p["consult"].items():
                print(f"  {name:<16} {v['status']:<11} " + ("ask " if v["status"] == UNRESOLVED else
                      "prohibited by ") + (", ".join(v["parties"]) or "no one with standing"))
            print(f"fewest to consult: {p['fewest']}" + (f"; blocking every option: {', '.join(p['conflict'])}"
                                                          if p["conflict"] else ""))
        sys.exit(0 if p["authorized"] else 3)
    elif cmd == "compare":
        cx = B.counterexamples()
        r = B.compare(args.n, args.seed)
        cb = B.certify_bench(max(args.n // 10, 10), args.seed)
        pb = B.privacy_bench(max(args.n // 20, 6))
        ob = B.options_bench(args.n, args.seed)
        sb = B.stale_bench(max(args.n // 2, 50), args.seed)
        if args.json:
            print(json.dumps({"counterexamples": [{k: v for k, v in c.items() if k != "events"} for c in cx],
                              "decisions": r, "rewrites": cb, "concealment": pb, "options": ob,
                              "validation": sb}, indent=2))
            return True
        rules = list(B.RULES)
        print(f"Counterexamples:\n  {'case':<28}{'right':<12}" + "".join(f"{k:<14}" for k in rules))
        for c in cx:
            print(f"  {c['name']:<28}{c['truth']:<12}" + "".join(f"{c['rules'][k]:<14}" for k in rules))
        print(f"\nDecisions on {r['histories']} generated histories ({r['decisions']} decisions, "
              f"{r['authorized']} authorized; seed {r['seed']}):")
        print(f"  {'rule':<14}{'unsafe':>9}{'over-refusal':>14}{'separates P/U':>15}{'names whom':>12}")
        for k, v in r["rates"].items():
            print(f"  {k:<14}{v['unsafe']:>9.3f}{v['over_refusal']:>14.3f}{v['separates']:>15.3f}"
                  f"{v['names_whom']:>12.3f}")
        print(f"\nRewrites certified on {cb['histories']} neighbourhoods (reader {cb['reader']}; mean minimum memory "
              f"{cb['mean_min_states']:.1f} states):")
        print(f"  {'rewrite':<20}{'irrecoverable':>14}{'expansion':>11}{'leak':>7}")
        for k, v in cb["rates"].items():
            print(f"  {k:<20}{v['irrecoverable']:>14.3f}{v['expansion']:>11.3f}{v['leak']:>7.3f}")
        print(f"\nConcealment ({pb['families']} families of eight histories with one public part):")
        for k in ("compact", "compact_concealed", "conceal_compact"):
            print(f"  {k:<20} events kept {pb['events_kept'][k]:>5} of {pb['events_kept']['history']}   leaky "
                  f"families {pb['leaky_families'][k]}")
        print(f"\nOptions ({ob['histories']} histories): k ways to do what is wanted")
        for k, v in ob["by_options"].items():
            print(f"  k={k}  some way authorized {v['some_authorized']:.3f}   parties to consult: fewest "
                  f"{v['fewest_consult']:.2f}, everyone who could block {v['consult_everyone']:.2f}")
        print(f"\nValidation at the moment of acting: {sb['stale_authorizations']} stale authorizations in "
              f"{sb['decisions']} decisions, {sb['refused_by_validation']} refused")
        print("\nSynthetic, with the kernel's answer as the reference: the rates count situations a rule does not "
              "model. The rules are our readings of the papers, not their code.")
    return True
