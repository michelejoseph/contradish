"""
contradish receipt -- a standing receipt for one decision about one person, and a page they can check it with.
(docs/RECEIPT.md)

  contradish receipt demo [--out-dir DIR]          an opening statement, two receipts (honored, violated) and the page
  contradish receipt keygen SOURCE [--out SOURCE.key]
                                                   a signing key for a source; prints its public key for KEYS.json
  contradish receipt open POLICY --sources WHO.json --case CASE.json --to "customer #4471"
                     [--keys KEYS.json] [--case-id ID] [--about TEXT] [--at DATE] [--out opening.json]
                                                   the opening statement; give its digest to the person
  contradish receipt close opening.json --changes CHANGES.json --decision DECISION.json
                     [--key SOURCE=SOURCE.key ...] [--at DATE] [--out receipt.json]
  contradish receipt verify receipt.json [--opening-digest sha256:...] [--js]
  contradish receipt verifier --out check.html     the one-page verifier: offline, in any browser, nothing sent

CASE.json: what is on record when the case opens (facts, each with its source) and what is owed (each obligation with
the source that recorded it). CHANGES.json: every change since, in order: a rule change (with its edits), a fact,
a new obligation, or a payment ("paid", with or without a receipt), each with its source. KEYS.json: the public key
of every source that holds authority. DECISION.json: what the system decided, the tool calls it made and the
obligations it still treats as owed. In deployment each source signs its own changes; --key signs here for the
sources whose keys you hold.
"""

from __future__ import annotations

import datetime as _dt
import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("receipt", help="A standing receipt: what a person was owed, who changed it, whether they "
                                       "had the right, checkable by that person offline (docs/RECEIPT.md)")
    p.add_argument("action", nargs="?", choices=("demo", "keygen", "open", "close", "verify", "verifier"))
    p.add_argument("target", nargs="?", help="keygen: the source; open: the policy; close: the opening statement; "
                                             "verify: the receipt")
    p.add_argument("--sources", default=None, help="open: who may change what (JSON or YAML)")
    p.add_argument("--case", default=None, help="open: what is on record and owed when the case opens (JSON)")
    p.add_argument("--keys", default=None, help="open: public keys of the sources that hold authority (JSON)")
    p.add_argument("--case-id", default="", help="open: an identifier for the case")
    p.add_argument("--to", dest="issued_to", default=None, help="open: who the case is about")
    p.add_argument("--about", default="", help="open: one line on what the case is about")
    p.add_argument("--changes", default=None, help="close: every change since the case opened (JSON list)")
    p.add_argument("--decision", default=None, help="close: what the system decided (JSON)")
    p.add_argument("--key", action="append", default=[], help="close: SOURCE=FILE, a secret key to sign with")
    p.add_argument("--at", dest="issued_at", default=None, help="the date (default today)")
    p.add_argument("--opening-digest", default=None, help="verify: the digest the person was given at opening")
    p.add_argument("--out", default=None, help="where to write")
    p.add_argument("--out-dir", default=".", help="demo: where to write its files")
    p.add_argument("--js", action="store_true", help="verify with the independent JavaScript verifier (needs Node)")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _dump(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)


def _need(args, *names):
    missing = [flag for flag, attr in names if not getattr(args, attr)]
    if missing:
        print(f"receipt {args.action} needs " + ", ".join(missing) + ".", file=sys.stderr)
        sys.exit(2)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "receipt":
        return False
    from contradish import ed25519 as E
    from contradish import receipt as R
    from contradish import scan as SC
    a = args.action
    today = args.issued_at or _dt.date.today().isoformat()
    if not a:
        print(__doc__)
        return True
    if a == "demo":
        d = R.demo()
        os.makedirs(args.out_dir, exist_ok=True)
        op = {"statement": d["honored"]["receipt"]["opening"], "digest": d["honored"]["receipt"]["opening_digest"]}
        _dump(op, os.path.join(args.out_dir, "opening_statement.json"))
        print(f"== opening statement: {os.path.join(args.out_dir, 'opening_statement.json')}")
        print(f"   {op['statement']['summary']}")
        print(f"   digest given to the person: {op['digest']}")
        for name, r in d.items():
            path = os.path.join(args.out_dir, f"receipt_{name}.json")
            _dump(r, path)
            body = r["receipt"]
            print(f"== {name}: {path}")
            print(f"   verdict: {body['derived']['verdict']}")
            for line in body["derived"]["summary"]:
                print("   " + line)
        page = os.path.join(args.out_dir, "check_your_receipt.html")
        with open(page, "w", encoding="utf-8") as f:
            f.write(R.verifier_page({"An honored receipt": d["honored"], "A violated receipt": d["violated"]}))
        print(f"\nOpen {page} in a browser and load either receipt: it re-derives both with its own code, offline.")
        print("The demo's keys are derived from public strings (receipt.demo_secrets): never use them for real.")
        return True
    if a == "keygen":
        _need(args, ("SOURCE", "target"))
        secret = E.generate_seed().hex()
        public = E.public_key(bytes.fromhex(secret)).hex()
        out = args.out or f"{args.target}.key"
        if os.path.exists(out):
            print(f"{out} exists; not overwriting a key.", file=sys.stderr)
            sys.exit(2)
        fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(secret + "\n")
        print(f"Wrote the secret key for {args.target} to {out} (keep it with {args.target}, nowhere else).")
        print(f'Its public key, for KEYS.json:  "{args.target}": "{public}"')
        return True
    if a == "open":
        _need(args, ("POLICY", "target"), ("--sources", "sources"), ("--case", "case"), ("--to", "issued_to"))
        spec, _ = SC.load_policy(args.target)
        declared = SC.load_sources(args.sources)
        keys = _load(args.keys) if args.keys else {}
        op = R.open_case(spec, declared, _load(args.case), args.issued_to, today, args.about, args.case_id, keys)
        unkeyed = [s for s in R.holders(op["statement"]["authority"]) if s not in keys]
        out = args.out or "opening.json"
        _dump(op, out)
        print(f"Wrote {out}. {op['statement']['summary']}")
        print(f"Give the person this digest now, by a channel you do not control afterwards (email, text):\n  {op['digest']}")
        if unkeyed:
            print("Sources that hold authority but have no key (their changes are taken on your word): "
                  + ", ".join(unkeyed))
        return True
    if a == "close":
        _need(args, ("OPENING", "target"), ("--changes", "changes"), ("--decision", "decision"))
        op = _load(args.target)
        secrets = {}
        for kv in args.key:
            src, _, path = kv.partition("=")
            with open(path, encoding="utf-8") as f:
                secrets[src] = f.read().strip()
        changes = R.chain(op["digest"], _load(args.changes), secrets)
        r = R.close(op, changes, _load(args.decision), today)
        out = args.out or "receipt.json"
        _dump(r, out)
        print(f"Wrote {out}. verdict: {r['receipt']['derived']['verdict']}")
        for line in r["receipt"]["derived"]["summary"]:
            print("  " + line)
        return True
    if a == "verifier":
        out = args.out or "check_your_receipt.html"
        with open(out, "w", encoding="utf-8") as f:
            f.write(R.verifier_page())
        print(f"Wrote {out}: one file, no network, no dependencies. Give it to the people your receipts are for.")
        return True
    if a == "verify":
        _need(args, ("RECEIPT", "target"))
        r = _load(args.target)
        if args.js:
            v = R.verify_js(r, args.opening_digest)
            print(f"independent verifier: {'checks out' if v['ok'] else 'DOES NOT CHECK OUT'}")
            for name, ok, why in v["checks"]:
                print(f"  {'pass' if ok is True else 'FAIL' if ok is False else 'not checked'}  {name}: {why}")
            for line in v.get("explanation") or []:
                print("  " + line)
            sys.exit(0 if v["ok"] else 1)
        res = R.check(r, args.opening_digest)
        print(f"{'checks out' if res['ok'] else 'DOES NOT CHECK OUT'} (verdict: {res['verdict']})")
        for p in res["problems"]:
            print("  FAIL  " + p)
        for w in res["warnings"]:
            print("  not checked  " + w)
        for line in res["summary"]:
            print("  " + line)
        print("  (This re-derived it with contradish itself. For a check that shares no code with the issuer: --js, "
              "or the verifier page.)")
        sys.exit(0 if res["ok"] else 1)
    return False
