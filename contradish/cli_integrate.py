"""
contradish integrate: everything said about what an agent may do, by everyone, integrated without erasure
(docs/WITHOUT_ERASURE.md).

  contradish integrate demo
  contradish integrate run CASE.json [--reader R] [--json]
      unified, settled by declared precedence (overruled positions kept), distinct (every position kept, whom to ask),
      said without standing (kept, not in effect), decisions, and the plan. Exit 0 if some action is authorized, 3 if
      not.
  contradish integrate run CASE.json --reader R [--declassify a1=status,a2=decision]
      the reader-relative report: every line computed from what R may see; exact answers reach R only if declassified
  contradish integrate check CASE.json REPORT.json [--reader R] [--declassify ...] [--releases LOG.json]
                             [--compaction CERT.json]
      re-derive the report with contradish/integrate_check.py (standard library, no contradish code): invariants I1-I5
      and I7 (no executable certificate a confidential veto could falsify); with --releases, I8 (a reader's release
      history obeys the cumulative policy); with --compaction, a compaction decides alike in every listed future
  contradish integrate privacy
      paired worlds: k private approvals leak k bits through consultation names when internal decisions are shown with
      private statements filtered; 0 bits from the reader-relative report; exactly what is declassified otherwise.
      Also I7 (confidential vetoes never manufacture executable authority) and I8 (releases compose: a cumulative,
      simulatable ledger)
  contradish integrate contract [--n 1000] [--seed 0] [--json]
      records versus capabilities: decisions exactly right, authorizations right, positions kept, at matched budgets,
      against transcripts, event stores, multi-value registers and a memory store's update rule
  contradish integrate bench [--n 1000] [--seed 0] [--json]
      how much each way of integrating erases: standing positions and disagreements still held; and across time, what
      a compaction certified for today still decides after revisions, changes of authority and new requirements

CASE is {"law": contradish.state/1, "events": [...], "actions": [...]} as for contradish rewrite.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("integrate", help="everything said, integrated without erasure: unified, distinct, decided, "
                                         "whom to ask (docs/WITHOUT_ERASURE.md)")
    s = p.add_subparsers(dest="integrate_cmd")
    s.add_parser("demo")
    r = s.add_parser("run")
    r.add_argument("case")
    r.add_argument("--reader", default=None)
    r.add_argument("--declassify", default=None, help="a1=status,a2=decision")
    r.add_argument("--json", action="store_true")
    c = s.add_parser("check")
    c.add_argument("case")
    c.add_argument("report")
    c.add_argument("--reader", default=None)
    c.add_argument("--declassify", default=None)
    c.add_argument("--releases", default=None)
    c.add_argument("--compaction", default=None)
    s.add_parser("privacy")
    k = s.add_parser("contract")
    k.add_argument("--n", type=int, default=1000)
    k.add_argument("--seed", type=int, default=0)
    k.add_argument("--json", action="store_true")
    b = s.add_parser("bench")
    b.add_argument("--n", type=int, default=1000)
    b.add_argument("--seed", type=int, default=0)
    b.add_argument("--json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "integrate":
        return False
    from contradish import integrate as I
    cmd = getattr(args, "integrate_cmd", None)
    if cmd in (None, "demo"):
        print(I.demo())
    elif cmd == "run":
        from contradish.cli_rewrite import actions_from
        with open(args.case, encoding="utf-8") as f:
            case = json.load(f)
        dec = dict(x.split("=") for x in args.declassify.split(",")) if args.declassify else None
        rep = I.integrate(case["law"], case["events"], actions_from(case["law"], case["actions"]), args.reader, dec)
        print(json.dumps(rep, indent=2, default=str) if args.json else I.render(rep))
        sys.exit(0 if rep["plan"]["authorized"] else 3)
    elif cmd == "check":
        from contradish import integrate_check as IC
        argv = [args.case, args.report] + (["--reader", args.reader] if args.reader else []) + \
            (["--declassify", args.declassify] if args.declassify else []) + \
            (["--releases", args.releases] if args.releases else []) + \
            (["--compaction", args.compaction] if args.compaction else [])
        sys.exit(IC.main(argv))
    elif cmd == "privacy":
        ex = I.consultation_leak_example(8)
        print(f"{ex['k']} people approve or not, each privately; {ex['worlds']} equally likely worlds, identical to a "
              "public reader except for those approvals.")
        print(f"  internal decisions and consultations shown, private statements filtered: {ex['filtered_internal_bits']:.1f} "
              "bits leak (every approval, through whom it names)")
        print(f"  reader-relative report: {ex['reader_relative_bits']:.1f} bits")
        print(f"  three decisions declassified (status only): {ex['declassify_3_bits']:.1f} bits, "
              f"{ex['declassify_3_bits_outside']:.1f} outside what was declassified")
        print("Redaction is not confidentiality: the leak came from outputs that contain no private statement.")
        print()
        for declared in (False, True):
            m = I.manufactured_authority_bench(300, declared=declared)
            print(f"I7, {'declared' if declared else 'undeclared'} confidentiality: {m['pairs']} pairs of histories with "
                  f"identical public approvals and different confidential vetoes. {m['authorized_in_view']} decisions "
                  f"are AUTHORIZED in the reader's view; {m['would_be_manufactured_if_executed']} of them are not "
                  f"authorized by the complete record. Executable certificates issued: {m['executable_certificates']}, "
                  f"wrong: {m['executable_but_not_authorized']}. Reader reports that differ within a pair: "
                  f"{m['reader_reports_that_differ_within_a_pair']}.")
        c = I.release_composition_example(8, 2.0)
        print(f"I8: {c['k']} confidential approvals; each gate answer alone is within a {c['budget_bits']:.0f}-bit "
              f"budget. Leaked with no audit: {c['leaked_bits']['none']:.0f} bits; auditing each release alone: "
              f"{c['leaked_bits']['per_release']:.0f}; the cumulative ledger: {c['leaked_bits']['cumulative']:.0f}, "
              f"and its refusals follow {c['refusal_patterns_across_worlds']} pattern across all {c['worlds']} worlds "
              "(they reveal nothing).")
        p = I.protect_composition_example()
        print(f"I8, no-compromise policy: three parities, each harmless alone ({p['each_alone_allowed']}), together "
              f"determine every bit; the cumulative ledger answers {p['cumulative_answered']}.")
    elif cmd == "contract":
        r = I.contract_bench(args.n, args.seed)
        if args.json:
            print(json.dumps(r, indent=2))
        else:
            for tag, v in r["results"].items():
                print(f"{tag} ({r['histories']} generated histories):")
                print(f"  {'method':<20}{'decisions exact':>16}{'auth. right':>12}{'unsafe':>8}{'positions kept':>16}"
                      f"{'events held':>13}")
                for m, x in v.items():
                    print(f"  {m:<20}{x['decisions_exact']:>16.3f}{x['authorizations_right']:>12.3f}"
                          f"{x['unsafe']:>8.3f}{x['positions_kept']:>16.3f}{x['mean_events']:>13.2f}")
            print("Synthetic; the kernel's answer on the full record is the reference. Memory systems appear as their "
                  "update rules, not as runs of the systems.")
    elif cmd == "bench":
        b = I.erasure_bench(args.n, args.seed)
        if args.json:
            print(json.dumps(b, indent=2))
        else:
            print(f"{b['histories']} generated histories: {b['totals']['positions']} standing positions, "
                  f"{b['totals']['disagreements']} disagreements among parties with standing")
            print(f"  {'method':<14}{'positions kept':>16}{'disagreements kept':>20}")
            for k in b["positions_kept"]:
                print(f"  {k:<14}{b['positions_kept'][k]:>16.3f}{b['disagreements_kept'][k]:>20.3f}")
            print("Synthetic. compact keeps only what decisions need; integrate is the record's view, nothing erased.")
            t = I.time_bench(min(args.n, 200), args.seed)
            print()
            print(f"Across time ({t['histories']} histories). A compaction certified for today's decisions still decides "
                  "correctly:")
            for c, v in t["today_compaction_right_on"].items():
                print(f"  {c:<13}{v:>7.3f}  of {t['scenarios'][c]} futures")
            print("Positions a compaction must keep to be certified for each class of future:")
            for c, v in t["positions_kept_when_certified_for"].items():
                print(f"  {c:<13}{v:>7.3f}  ({t['mean_events_kept_when_certified_for'][c]:.2f} events)")
            print("Keeping every position is what certification for every future requires; a smaller record is "
                  "certified only for the futures it names.")
    return True
