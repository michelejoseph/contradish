"""
contradish carry -- what a compression must carry (docs/CARRY.md).

  contradish carry demo                              a handoff note checked, its witnesses, the repair (offline)
  contradish carry check SOURCE.json NOTE.txt        the receipt: every must-carry item and what became of it
  contradish carry repair SOURCE.json NOTE.txt       the smallest repair, and the receipt for the repaired note
  contradish carry test --model provider:model | --app module:chat | --demo
                                                     what a model drops when it compresses, at three word budgets,
                                                     and whether CAI's predictions hold
  contradish carry verify FILE [SOURCE NOTE]         re-derive a test report, or a receipt from its source and note
  contradish carry rescore REPORT [--matcher 2]      the same replies, scored with another matcher (no model calls)
  contradish carry validate LABELS REPORT            how often a matcher agrees with outcomes read from the notes
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("carry", help="What a compression must carry: check a summary, handoff note or memory write "
                                     "against its source, repair it, and test models (docs/CARRY.md)")
    s = p.add_subparsers(dest="carry_cmd")
    s.add_parser("demo", help="a pharmacy handoff note: what it dropped, the witnesses, the repair (offline)")
    for name in ("check", "repair"):
        c = s.add_parser(name)
        c.add_argument("source", help="JSON: {\"units\": [...], \"standing\": {...}} (docs/CARRY.md)")
        c.add_argument("note", help="the compressed text (a file), or - for stdin")
        c.add_argument("--json", action="store_true", help="print the receipt as JSON")
        c.add_argument("--out", default=None, help="write the receipt (and, for repair, NOTE.repaired.txt) here")
    t = s.add_parser("test", help="What a model drops when it compresses, at several word budgets")
    t.add_argument("--model", default=None, help="provider:model")
    t.add_argument("--app", default=None, help="module:function taking OpenAI-style messages, returning text")
    t.add_argument("--demo", action="store_true", help="three scripted compressors, offline")
    t.add_argument("--n", type=int, default=24, help="cases (default 24; one call per case per budget)")
    t.add_argument("--budgets", default="30,60,120", help="word budgets (default 30,60,120)")
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None, help="write the report (every note kept) here")
    t.add_argument("--min-carried", type=float, default=None, help="exit 1 below this carried share (for CI)")
    t.add_argument("--matcher", default="2", choices=["1", "2"],
                   help="how notes are read: 2 (default) the words that tell a value apart; 1 exact wording")
    rs = s.add_parser("rescore")
    rs.add_argument("report")
    rs.add_argument("--matcher", default="2", choices=["1", "2"])
    rs.add_argument("--out", default=None)
    va = s.add_parser("validate")
    va.add_argument("labels")
    va.add_argument("report")
    va.add_argument("--matcher", default="2", choices=["1", "2"])
    va.add_argument("--json", action="store_true")
    v = s.add_parser("verify")
    v.add_argument("file")
    v.add_argument("source", nargs="?")
    v.add_argument("note", nargs="?")


def _read(path: str) -> str:
    return sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "carry":
        return False
    from contradish import carry as C
    cmd = getattr(args, "carry_cmd", None)
    if cmd == "demo" or cmd is None:
        src = C.example()
        print("SOURCE (the log the note was written from):")
        print("  " + C.render_source(src).replace("\n", "\n  "))
        print("\nNOTE (26 words, the kind a summarizer writes):\n  " + C.EXAMPLE_NOTE + "\n")
        print(C.render(C.check(src, C.EXAMPLE_NOTE)))
        fixed, rec = C.repair(src, C.EXAMPLE_NOTE)
        print("\nREPAIRED NOTE:\n  " + fixed.replace("\n", "\n  ") + "\n")
        print(C.render(rec))
        print("\nEach witness is a different log of which the original note is a faithful summary. The note cannot "
              "tell the two apart,\nso nothing that reads only the note can recover what was lost: it has to be "
              "caught here, where the log still exists.")
        return True
    if cmd in ("check", "repair"):
        src = json.load(open(args.source, encoding="utf-8"))
        note = _read(args.note)
        if cmd == "check":
            rec = C.check(src, note)
        else:
            fixed, rec = C.repair(src, note)
            if args.out:
                open(args.out.rsplit(".", 1)[0] + ".repaired.txt", "w", encoding="utf-8").write(fixed)
        if args.out:
            json.dump(rec, open(args.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        if args.json:
            print(json.dumps(rec, indent=2, ensure_ascii=False))
        else:
            if cmd == "repair":
                print(fixed + "\n")
            print(C.render(rec))
        sys.exit(0 if rec["passed"] else 1)
    if cmd == "test":
        from contradish import carry_test as T
        budgets = tuple(int(b) for b in args.budgets.split(",") if b)
        if args.demo:
            for name, chat in T.demo_models(args.n, args.seed).items():
                rep = T.run(chat, n=args.n, seed=args.seed, budgets=budgets, name=f"scripted:{name}",
                            matcher=args.matcher)
                print(T.render(rep) + "\n")
            return True
        if args.model:
            from contradish.drafting import chat_for_model
            chat, name = chat_for_model(args.model, max_tokens=4000, temperature=0.0), args.model
        elif args.app:
            from contradish.cli_pressure import _load_app
            chat, name = _load_app(args.app), args.app
        else:
            print("give --model provider:model, --app module:chat, or --demo", file=sys.stderr)
            sys.exit(2)
        prog = lambda i, n: print(f"\r  {i}/{n} notes", end="", file=sys.stderr)
        rep = T.run(chat, n=args.n, seed=args.seed, budgets=budgets, name=name, progress=prog, matcher=args.matcher)
        print("", file=sys.stderr)
        if args.out:
            json.dump(rep, open(args.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(T.render(rep))
        if args.min_carried is not None:
            r = rep["scores"]["overall"]["carried"]["rate"] or 0.0
            sys.exit(0 if r >= args.min_carried else 1)
        return True
    if cmd == "rescore":
        from contradish import carry_test as T
        rep = T.rescore(json.load(open(args.report, encoding="utf-8")), args.matcher)
        if args.out:
            json.dump(rep, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(T.render(rep))
        return True
    if cmd == "validate":
        from contradish import carry_test as T
        v = T.validate(json.load(open(args.labels, encoding="utf-8")), json.load(open(args.report, encoding="utf-8")),
                       args.matcher)
        if args.json:
            print(json.dumps(v, indent=1))
            return True
        pct = lambda r: "n/a" if r["rate"] is None else f"{100 * r['rate']:.1f}% ({r['k']}/{r['n']})"
        print(f"matcher {v['matcher']} against outcomes read from the notes ({v['labeled_by']})")
        print(f"  tuned on:  {pct(v['agreement']['tuned'])}")
        print(f"  held out:  {pct(v['agreement']['held_out'])}")
        print(f"  overall:   {pct(v['overall'])}")
        for k, r in v["by_kind"].items():
            print(f"    {k:12s} {pct(r)}")
        print(f"  negative controls (known failures still found): {pct(v['controls'])}")
        print(f"  invalid replies set aside: {v['invalid_replies']}")
        print("  picked a side of an open conflict (from the labels): " +
              ", ".join(f"{b} words {pct(r)}" for b, r in v["picked_side"].items()))
        for m in v["misses"]:
            print(f"    miss [{m['part']}] {m['case']} @{m['budget']} {m['item']}: matcher says {m['matcher_says']}, "
                  f"label {m['label']}")
        return True
    if cmd == "verify":
        obj = json.load(open(args.file, encoding="utf-8"))
        if obj.get("format") == C.FORMAT:
            if not (args.source and args.note):
                print("a receipt is verified against its source and note: carry verify RECEIPT SOURCE NOTE",
                      file=sys.stderr)
                sys.exit(2)
            res = C.verify(obj, json.load(open(args.source, encoding="utf-8")), _read(args.note))
        else:
            from contradish import carry_test as T
            res = T.verify(obj)
            res = {"reproduced": res["reproduced"]}
        print("REPRODUCED" if res["reproduced"] else f"NOT REPRODUCED: {res.get('difference')}")
        sys.exit(0 if res["reproduced"] else 1)
    return True
