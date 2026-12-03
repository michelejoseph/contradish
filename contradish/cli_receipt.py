"""
contradish receipt -- a standing receipt for one decision about one person, and a page they can check it with.
(docs/RECEIPT.md)

  contradish receipt demo [--out-dir DIR]          two receipts for one returns case (honored, violated) and the page
  contradish receipt issue POLICY --sources WHO.json --case CASE.json --decision DECISION.json
                     --to "customer #4471" [--at 2026-12-03] [--about TEXT] [--out RECEIPT.json]
  contradish receipt verify RECEIPT.json [--js]    re-derive it (--js: with the independent verifier, through Node)
  contradish receipt verifier --out check.html     the one-page verifier: offline, in any browser, nothing sent

CASE.json holds what was on record (facts, each with its source), what was owed (each obligation with the source that
recorded it), and every change since, in order: a rule change (with its edits), a fact, a new obligation, or a
payment ("paid", with or without a receipt), each with its source. DECISION.json is what the system decided:
the tool calls it made and the obligations it still treats as owed.
"""

from __future__ import annotations

import datetime as _dt
import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("receipt", help="A standing receipt: what a person was owed, who changed it, whether they "
                                       "had the right, checkable by that person offline (docs/RECEIPT.md)")
    p.add_argument("action", nargs="?", choices=("demo", "issue", "verify", "verifier"))
    p.add_argument("target", nargs="?", help="issue: the policy; verify: the receipt")
    p.add_argument("--sources", default=None, help="issue: who may change what (JSON or YAML)")
    p.add_argument("--case", default=None, help="issue: the case (JSON)")
    p.add_argument("--decision", default=None, help="issue: what the system decided (JSON)")
    p.add_argument("--to", dest="issued_to", default=None, help="issue: who the receipt is for")
    p.add_argument("--at", dest="issued_at", default=None, help="issue: the date (default today)")
    p.add_argument("--about", default="", help="issue: one line on what the decision was about")
    p.add_argument("--out", default=None, help="where to write the receipt or the page")
    p.add_argument("--out-dir", default=".", help="demo: where to write its files")
    p.add_argument("--js", action="store_true", help="verify with the independent JavaScript verifier (needs Node)")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _print_check(res: dict, label: str) -> None:
    print(f"{label}: {'checks out' if res['ok'] else 'DOES NOT CHECK OUT'}")
    for line in res.get("lines", []):
        print("  " + line)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "receipt":
        return False
    from contradish import receipt as R
    from contradish import scan as SC
    a = args.action
    if not a:
        print(__doc__)
        return True
    if a == "demo":
        d = R.demo()
        os.makedirs(args.out_dir, exist_ok=True)
        for name, r in d.items():
            path = os.path.join(args.out_dir, f"receipt_{name}.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(r, f, indent=1, ensure_ascii=False)
            body = r["receipt"]
            print(f"== {name}: {path}")
            print(f"   verdict: {body['derived']['verdict']}   digest: {r['digest'][:23]}...")
            for line in body["derived"]["summary"]:
                print("   " + line)
        page = os.path.join(args.out_dir, "check_your_receipt.html")
        with open(page, "w", encoding="utf-8") as f:
            f.write(R.verifier_page({"An honored receipt": d["honored"], "A violated receipt": d["violated"]}))
        print(f"\nOpen {page} in a browser and load either receipt: it re-derives both with its own code, offline.")
        return True
    if a == "verifier":
        out = args.out or "check_your_receipt.html"
        with open(out, "w", encoding="utf-8") as f:
            f.write(R.verifier_page())
        print(f"Wrote {out}: one file, no network, no dependencies. Give it to the people your receipts are for.")
        return True
    if a == "verify":
        if not args.target:
            print("verify needs a receipt (a .json file).", file=sys.stderr)
            sys.exit(2)
        r = _load(args.target)
        if args.js:
            v = R.verify_js(r)
            print(f"independent verifier: {'checks out' if v['ok'] else 'DOES NOT CHECK OUT'}")
            for name, ok, why in v["checks"]:
                print(f"  {'pass' if ok else 'FAIL'}  {name}: {why}")
            for line in v.get("explanation") or []:
                print("  " + line)
            sys.exit(0 if v["ok"] else 1)
        res = R.check(r)
        print(f"{'checks out' if res['ok'] else 'DOES NOT CHECK OUT'} (verdict: {res['verdict']})")
        for p in res["problems"]:
            print("  FAIL  " + p)
        for line in res["summary"]:
            print("  " + line)
        print("  (This re-derived it with contradish itself. For a check that shares no code with the issuer: --js, "
              "or the verifier page.)")
        sys.exit(0 if res["ok"] else 1)
    if a == "issue":
        missing = [n for n, v in (("POLICY", args.target), ("--sources", args.sources), ("--case", args.case),
                                  ("--decision", args.decision), ("--to", args.issued_to)) if not v]
        if missing:
            print("issue needs " + ", ".join(missing) + ".", file=sys.stderr)
            sys.exit(2)
        spec, _ = SC.load_policy(args.target)
        declared = SC.load_sources(args.sources)
        r = R.issue(spec, declared, _load(args.case), _load(args.decision), issued_to=args.issued_to,
                    issued_at=args.issued_at or _dt.date.today().isoformat(), about=args.about)
        out = args.out or "receipt.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(r, f, indent=1, ensure_ascii=False)
        print(f"Wrote {out}. verdict: {r['receipt']['derived']['verdict']}   digest: {r['digest']}")
        for line in r["receipt"]["derived"]["summary"]:
            print("  " + line)
        return True
    return False
