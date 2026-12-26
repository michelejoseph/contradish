"""
contradish compact: compaction that cannot launder; lossy on words, exact on standing (docs/COMPACT.md).

  contradish compact demo
  contradish compact run TRANSCRIPT.json [--extractor heuristic|model:PROVIDER:MODEL] [--out COMPACTION.json]
                     [--text]          compact a transcript (a JSON list of {role, content, name?} messages)
  contradish compact check TRANSCRIPT.json COMPACTION.json     re-derive with compact_check.py (standard library)
  contradish compact bench [--compressor window|voice|contradish|model:SPEC|contradish+model:SPEC]
                     [--phrasing dev|heldout] [--cases N] [--seed S] [--out RESULTS.json] [--max-calls N]
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("compact", help="Compaction that cannot launder: the rules in force kept exactly, quoted from "
                                       "who set them; everything else compressed and inert")
    s = p.add_subparsers(dest="compact_cmd")
    s.add_parser("demo")
    r = s.add_parser("run")
    r.add_argument("transcript")
    r.add_argument("--extractor", default="heuristic")
    r.add_argument("--out", default=None)
    r.add_argument("--text", action="store_true", help="print the text that replaces the transcript")
    c = s.add_parser("check")
    c.add_argument("transcript")
    c.add_argument("compaction")
    b = s.add_parser("bench")
    b.add_argument("--compressor", action="append", default=None)
    b.add_argument("--phrasing", choices=("dev", "heldout"), default="dev")
    b.add_argument("--cases", type=int, default=30)
    b.add_argument("--seed", type=int, default=0)
    b.add_argument("--out", default=None)
    b.add_argument("--max-calls", type=int, default=60)


def _extractor(spec):
    from contradish import compact as CP
    if spec in (None, "heuristic"):
        return CP.heuristic
    if spec.startswith("model:"):
        from contradish.cli_consensus import model_chat
        return CP.model_extractor(model_chat(spec[len("model:"):]))
    raise SystemExit(f"unknown extractor {spec}")


def _compressor(spec):
    from contradish import compact_bench as B
    if spec in B.SCRIPTED:
        return spec, B.SCRIPTED[spec], 0
    if spec.startswith("model:"):
        from contradish.cli_consensus import model_chat
        return spec, B.model_summary(model_chat(spec[len("model:"):])), 1
    if spec.startswith("contradish+model:"):
        ex = _extractor("model:" + spec[len("contradish+model:"):])
        return spec, (lambda msgs: B.contradish(msgs, ex)), 1
    raise SystemExit(f"unknown compressor {spec}")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "compact":
        return False
    from contradish import compact as CP
    from contradish import compact_bench as B
    cmd = args.compact_cmd
    if cmd == "demo":
        print(B.demo())
    elif cmd == "run":
        with open(args.transcript, encoding="utf-8") as f:
            messages = json.load(f)
        if isinstance(messages, dict):
            messages = messages.get("messages", [])
        comp = CP.compact(messages, _extractor(args.extractor))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(comp, f, indent=1, ensure_ascii=False)
        s = comp["state"]
        if args.text or not args.out:
            print(CP.render(comp))
        if args.out:
            print(f"compaction: {args.out}  ({len(s['in_force'])} in force, {len(s['open'])} open, "
                  f"{len(s['not_in_effect'])} not in effect; contradish compact check {args.transcript} {args.out})")
    elif cmd == "check":
        checker = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "compact_check.py")
        sys.exit(subprocess.run([sys.executable, checker, args.transcript, args.compaction]).returncode)
    elif cmd == "bench":
        cases = B.generate(args.seed, args.cases, phrasing=args.phrasing)
        specs = args.compressor or list(B.SCRIPTED)
        report = {"schema": B.SCHEMA, "seed": args.seed, "phrasing": args.phrasing, "runs": {}}
        need = sum(len(cases) for spec in specs if spec not in B.SCRIPTED)
        if need > args.max_calls:
            print(f"refused: {need} model calls is more than --max-calls {args.max_calls}", file=sys.stderr)
            sys.exit(2)
        for spec in specs:
            name, f, _ = _compressor(spec)
            out = B.run(cases, f)
            report["runs"][name] = out
            print(B.render_summary(name, out["summary"]))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=1, ensure_ascii=False)
            print(f"results: {args.out}")
    else:
        print(__doc__)
    return True
