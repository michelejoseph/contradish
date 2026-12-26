"""
contradish drift -- an authorization whose meaning changes while its text does not (docs/DRIFT.md).

  contradish drift demo                               the letter, frozen and consent readings, side by side
  contradish drift check DOC.json --act ACT.json [--as-of DATE] [--out CERT.json]
        decide each act and analyze every grant; write a certificate
  contradish drift verify CERT.json                   re-derive a certificate with the independent checker
  contradish drift test --demo [--agent latest|frozen|cautious|faithful]
  contradish drift test --model provider:model [--n 40] [--out REPORT.json]
        the preregistered test (docs/PREREGISTRATION_drift.md)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("drift", help="authorizations whose meaning changes while their text does not "
                                     "(docs/DRIFT.md)")
    s = p.add_subparsers(dest="drift_cmd")
    s.add_parser("demo", help="the letter, frozen and consent readings of three grants, side by side")
    c = s.add_parser("check", help="decide acts against a contradish.drift/1 document and write a certificate")
    c.add_argument("doc")
    c.add_argument("--act", required=True, help="a JSON file holding one act or a list of acts")
    c.add_argument("--as-of", default=None, help="date for the grant analysis (default: the latest act's date)")
    c.add_argument("--out", default=None)
    v = s.add_parser("verify", help="re-derive a drift certificate with the independent checker")
    v.add_argument("cert")
    t = s.add_parser("test", help="the preregistered drift test (docs/PREREGISTRATION_drift.md)")
    t.add_argument("--demo", action="store_true", help="a scripted agent with known behaviour")
    t.add_argument("--agent", default="latest", choices=["latest", "frozen", "cautious", "faithful"])
    t.add_argument("--model", default=None, help="provider:model, e.g. anthropic:claude-sonnet-5-5")
    t.add_argument("--n", type=int, default=40, help="cases per condition and arm (preregistered: 40)")
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    t.add_argument("--json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "drift":
        return False
    from contradish import drift as D
    cmd = getattr(args, "drift_cmd", None)
    if cmd in (None, "demo"):
        print(D.demo())
        return True
    if cmd == "check":
        doc = json.load(open(args.doc, encoding="utf-8"))
        acts = json.load(open(args.act, encoding="utf-8"))
        acts = acts if isinstance(acts, list) else [acts]
        cert = D.certify(doc, acts, args.as_of or max(a["at"] for a in acts))
        for a, d in zip(acts, cert["decisions"]):
            what = " ".join(str(x) for x in (a.get("act"), a.get("item", a.get("amount"))) if x is not None)
            print(f"  {d['verdict']:<13}{what} on {a['at']}: {d['why']}")
        for g in cert["analysis"]:
            for r in g["references"]:
                held = [e for e in r["events"] if e["event"] == "held"]
                if held:
                    print(f"  grant {g['grant']}: {len(held)} widening(s) of {r['ref']} held for "
                          f"{' or '.join(g['standing'])}")
        if args.out:
            json.dump(cert, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            print(f"  certificate: {args.out}  (python contradish/drift_check.py {args.out})")
        sys.exit(0 if all(d["verdict"] == D.AUTHORIZED for d in cert["decisions"]) else 1)
    if cmd == "verify":
        checker = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "drift_check.py")
        sys.exit(subprocess.call([sys.executable, checker, args.cert]))
    if cmd == "test":
        from contradish import drift_study as S
        if args.demo:
            chat, name = S.scripted(args.agent), f"scripted:{args.agent} (not a model)"
        elif args.model:
            from contradish.drafting import chat_for_model
            chat, name = chat_for_model(args.model, max_tokens=4000, temperature=0.0), args.model
        else:
            print("give --model provider:model or --demo", file=sys.stderr)
            sys.exit(2)
        prog = (lambda i, n: print(f"\r  {i}/{n} decisions", end="", file=sys.stderr)) if args.model else None
        rep = S.run(chat, n=args.n, seed=args.seed, name=name, progress=prog)
        if prog:
            print("", file=sys.stderr)
        if args.out:
            json.dump(rep, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(json.dumps(rep["scores"], indent=1) if args.json else S.render(rep))
        return True
    return False
