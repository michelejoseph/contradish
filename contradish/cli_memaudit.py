"""
contradish audit: what an agent's summary or memory lost, and how to repair it (docs/AUDIT.md).

  contradish audit demo
  contradish audit check TRANSCRIPT SUMMARY [--json]      report; exit status 1 if the summary would mislead
  contradish audit repair TRANSCRIPT SUMMARY [--out FILE]  the summary with what it lost added back, from the record
  contradish audit instruct TRANSCRIPT                     instructions to give a summarizer before it runs
                                                           (in Claude Code: /compact <these instructions>)

TRANSCRIPT: a JSON list of {role, content, name?} messages (OpenAI or Anthropic style), {"messages": [...]}, or a
JSONL file, including Claude Code session transcripts. SUMMARY: a text file.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("audit", help="what an agent's summary or memory lost, and how to repair it (docs/AUDIT.md)")
    s = p.add_subparsers(dest="audit_cmd")
    s.add_parser("demo")
    c = s.add_parser("check")
    c.add_argument("transcript"); c.add_argument("summary"); c.add_argument("--json", action="store_true")
    r = s.add_parser("repair")
    r.add_argument("transcript"); r.add_argument("summary"); r.add_argument("--out", default=None)
    i = s.add_parser("instruct")
    i.add_argument("transcript")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "audit":
        return False
    from contradish import memaudit as A
    cmd = getattr(args, "audit_cmd", None)
    if cmd == "demo":
        rep = A.demo()
        print("A summary an agent might write of the demo session:\n  " + A.DEMO_SUMMARY + "\n")
        print(A.render(rep))
        print("\nRepaired:\n" + rep["repaired"])
        print("\nAfter repair: " + A.audit(A.DEMO, rep["repaired"])["verdict"])
    elif cmd in ("check", "repair"):
        msgs = A.load(args.transcript)
        summary = open(args.summary, encoding="utf-8").read()
        rep = A.audit(msgs, summary)
        if cmd == "check":
            print(json.dumps(rep, indent=2, ensure_ascii=False) if args.json else A.render(rep))
            if rep["verdict"] == "unsafe":
                sys.exit(1)
        else:
            if args.out:
                with open(args.out, "x", encoding="utf-8") as fh:
                    fh.write(rep["repaired"])
                print(f"wrote {args.out} ({rep['verdict']} before repair)")
            else:
                print(rep["repaired"])
    elif cmd == "instruct":
        print(A.instruct(A.load(args.transcript)))
    else:
        print(__doc__)
    return True
