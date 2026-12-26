"""
contradish org -- commitments between organizations, verified from the sender's domain alone (docs/ORG.md).

  contradish org demo                                two organizations; a real commitment and every way to fake one
  contradish org verify RECEIPT.json [--resolve DOMAIN=PATH_OR_URL] [--to DOMAIN] [--require-log]
                                                     org_check.py: from the sender's public document alone
  contradish org show DOMAIN [--resolve DOMAIN=PATH_OR_URL]
                                                     who may commit to what at DOMAIN, checked against its own signature
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("org", help="Commitments between organizations: domain-anchored authority, signed grants, "
                                   "receipts verified without access to the sender (docs/ORG.md)")
    s = p.add_subparsers(dest="org_cmd")
    d = s.add_parser("demo")
    d.add_argument("--keep", action="store_true")
    v = s.add_parser("verify")
    v.add_argument("receipt")
    v.add_argument("--resolve", action="append", default=[])
    v.add_argument("--to", default=None)
    v.add_argument("--require-log", action="store_true")
    v.add_argument("--json", action="store_true")
    v.add_argument("--pin", default=None, help="the sender's root key as recorded earlier")
    v.add_argument("--at", default=None, help="time to check expiry against (default: now)")
    sh = s.add_parser("show")
    sh.add_argument("domain")
    sh.add_argument("--resolve", action="append", default=[])


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "org":
        return False
    cmd = getattr(args, "org_cmd", None)
    if cmd in (None, "demo"):
        from contradish import org_demo as D
        res = D.run(keep=getattr(args, "keep", False))
        print(D.render(res))
        if getattr(args, "keep", False):
            print(f"\nfiles kept in {res['dir']}; Acme's document: {res['document']}")
        return True
    from contradish import org_check as K
    resolve = dict(x.split("=", 1) for x in getattr(args, "resolve", []))
    if cmd == "verify":
        r = K.verify(json.load(open(args.receipt, encoding="utf-8")), resolve=resolve, to=args.to,
                     require_log=args.require_log, pin=args.pin, at=args.at)
        print(json.dumps(r, indent=1) if args.json else K.render(r))
        sys.exit(0 if r["verdict"] == "ACCEPTED" else 1)
    if cmd == "show":
        doc = K.fetch_document(args.domain, resolve)
        ok = K.signed(doc, doc.get("root_key", ""), K.P["doc"]) and doc.get("domain") == args.domain
        print(f"{doc.get('organization')} ({doc.get('domain')}): document {'signed by its root key' if ok else 'NOT VALID'}")
        for scope, a in (doc.get("authority") or {}).items():
            who = ", ".join(f"{doc['people'][h]['title']} {h}" for h in a.get("holders", []) if h in doc.get("people", {}))
            print(f"  {scope}: up to {a.get('max')} {a.get('currency')}, granted by {who}")
        print(f"  agents: {', '.join(doc.get('agents') or {}) or 'none'}")
        print(f"  commitment log: {'yes' if doc.get('log') else 'none'}")
        print(f"  root key: {doc.get('root_key')}  (record it; pass it as --pin to refuse a replaced document)")
        sys.exit(0 if ok else 1)
    return True
