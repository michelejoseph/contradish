"""
contradish foresee: protect, before a compaction runs, what it would otherwise lose silently (docs/FORESEE.md).

  contradish foresee demo
  contradish foresee scan RECORD.json                      the default-bearing qualifiers in a record, highest risk first
  contradish foresee check RECORD.json SUMMARY.txt [--json] which of them a summary keeps, flags, or drops silently
  contradish foresee protect RECORD.json SUMMARY.txt [--budget CHARS]
                                                           the summary with what it lacks appended verbatim
RECORD.json is a JSON list of {role, content, name?} messages. Exit status of check: 1 if anything is silent.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("foresee", help="protect what a compaction would lose silently, chosen before it runs "
                                       "(docs/FORESEE.md)")
    s = p.add_subparsers(dest="foresee_cmd")
    s.add_parser("demo")
    a = s.add_parser("scan")
    a.add_argument("record")
    c = s.add_parser("check")
    c.add_argument("record")
    c.add_argument("summary")
    c.add_argument("--json", action="store_true")
    r = s.add_parser("protect")
    r.add_argument("record")
    r.add_argument("summary")
    r.add_argument("--budget", type=int, default=None)


def _load(rec, summ=None):
    msgs = json.load(open(rec, encoding="utf-8"))
    return msgs, (open(summ, encoding="utf-8").read() if summ else None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "foresee":
        return False
    from contradish import foresee as F
    cmd = getattr(args, "foresee_cmd", None)
    if cmd == "demo":
        d = F.demo()
        print("A plain summary of the demo record:  %s" % d["before"])
        print("The same summary, protected:         %s\n" % d["after"])
        print(d["protected_text"])
    elif cmd == "scan":
        msgs, _ = _load(args.record)
        for it in F.at_risk(msgs):
            print("%-9s %-14s %s%s" % (it["kind"], it["source"], it["qualifier"], "" if it["tested"] else
                                      "   (kind not yet tested)"))
    elif cmd == "check":
        msgs, summ = _load(args.record, args.summary)
        rep = F.check(msgs, summ)
        if args.json:
            print(json.dumps(rep, indent=2, ensure_ascii=False))
        else:
            for r in rep["items"]:
                print("%-8s %-9s %s" % (r["status"], r["kind"], r["qualifier"]))
            print(rep["count"])
        if rep["count"]["silent"]:
            sys.exit(1)
    elif cmd == "protect":
        msgs, summ = _load(args.record, args.summary)
        print(F.protect(summ, F.at_risk(msgs), args.budget))
    else:
        print(__doc__)
    return True
