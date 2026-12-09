"""
contradish ask -- ask only what matters (docs/ASK.md): the agent acts when no answer anyone with standing could give
would change what it does, with a certificate; otherwise it asks only the necessary questions, each once, of the
people with standing to answer it.

  contradish ask demo                          twelve refund requests, two open questions, three actions held
  contradish ask run CASE.json                 every action decided or waiting, and the questions to ask
  contradish ask certify CASE.json [--out F]   the same, as a certificate
  contradish ask check CERT.json               verify it with the independent checker (ask_check.py)
  contradish ask bench [--n 200] [--seed 0]    against risk-tier approval and flag-every-conflict
  contradish ask theory                        the necessary-questions theorem, on every function of small worlds
  contradish ask test --model provider:model   the asking benchmark: does it ask only when it matters, and the right
                       [--n 8] [--out F]         people? (docs/ASKING.md; preregistered, 288 calls)
  contradish ask test --scripted kernel|latest_word|ask_every_open|ask_one_owner

A CASE is {"law": contradish.state/1, "events": [...], "tables": {name: decision table}, "actions": [{"id", "table",
"situation"}]}; contradish/templates/ask_returns.json is one.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("ask", help="ask only what matters: act when no answer could change it, otherwise ask only "
                                   "the necessary questions of the people with standing (docs/ASK.md)")
    s = p.add_subparsers(dest="ask_cmd")
    s.add_parser("demo", help="twelve refund requests, two open questions")
    r = s.add_parser("run", help="decide every action in a case, and list the questions to ask")
    r.add_argument("case")
    r.add_argument("--json", action="store_true")
    c = s.add_parser("certify", help="write a certificate for a case")
    c.add_argument("case")
    c.add_argument("--out", default=None)
    k = s.add_parser("check", help="verify a certificate with the independent checker")
    k.add_argument("cert")
    b = s.add_parser("bench", help="against risk-tier approval and flag-every-conflict, on three domains")
    b.add_argument("--n", type=int, default=200)
    b.add_argument("--seed", type=int, default=0)
    b.add_argument("--json", action="store_true")
    s.add_parser("theory", help="check the necessary-questions theorem on every decision function of small worlds")
    t = s.add_parser("test", help="the asking benchmark: does an agent ask only when it matters, and the right people?")
    t.add_argument("--model", default=None, help="provider:model")
    t.add_argument("--scripted", default=None, help="kernel, latest_word, ask_every_open or ask_one_owner")
    t.add_argument("--n", type=int, default=8, help="cases per condition per domain (preregistered: 8)")
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None, help="write the full report, every reply kept, as JSON")


def _case(path):
    from contradish import ask as A
    from contradish import kernel as K
    with open(path, encoding="utf-8") as f:
        c = json.load(f)
    probs = K.validate(c["law"]) + A.validate_tables(c["tables"])
    probs += [f"action {a.get('id')}: no table {a.get('table')!r}" for a in c["actions"] if a.get("table") not in
              c["tables"]]
    if probs:
        print("the case is not valid:\n  " + "\n  ".join(probs))
        sys.exit(2)
    return c


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "ask":
        return False
    from contradish import ask as A
    from contradish import ask_bench as B
    cmd = getattr(args, "ask_cmd", None)
    if cmd in (None, "demo"):
        print(B.demo())
    elif cmd == "run":
        c = _case(args.case)
        ev = A.evaluate(c["law"], c["events"], c["tables"], c["actions"])
        if args.json:
            print(json.dumps(ev, indent=2, sort_keys=True))
        else:
            for r in ev["results"]:
                print(f"  {r['action']}: " + (f"ACT {json.dumps(r['decision'])}" if r["verdict"] == "ACT" else
                                               f"WAIT on {' and '.join(r['necessary'])}"))
            print("\n" + A.render(ev))
    elif cmd == "certify":
        c = _case(args.case)
        cert = A.certify(c["law"], c["events"], c["tables"], c["actions"])
        text = json.dumps(cert, indent=2, sort_keys=True)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(text + "\n")
            s = cert["result"]["summary"]
            print(f"wrote {args.out}  digest {cert['digest'][:16]}  {s['acted']} acted, {s['waiting']} waiting on "
                  f"{s['questions']} questions")
        else:
            print(text)
    elif cmd == "check":
        from contradish import ask_check as C
        sys.exit(C.main([args.cert]))
    elif cmd == "bench":
        b = B.bench(args.n, args.seed)
        print(json.dumps(b, indent=2, sort_keys=True, default=str) if args.json else B.render(b))
    elif cmd == "test":
        from contradish import asking_study as S
        if bool(args.model) == bool(args.scripted):
            print("give exactly one of --model or --scripted")
            sys.exit(2)
        if args.scripted:
            chat, name = S.scripted(args.scripted), f"scripted:{args.scripted}"
        else:
            from contradish.drafting import chat_for_model
            chat, name = chat_for_model(args.model, max_tokens=600, temperature=0.0), args.model
        rep = S.run(chat, n=args.n, seed=args.seed, name=name)
        print(S.render(rep))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(rep, f, indent=2, sort_keys=True)
            print(f"\nwrote {args.out}")
    elif cmd == "theory":
        from contradish import ask_theory as T
        r = T.check()
        print(T.render(r))
        sys.exit(0 if r["verdict"] == "HOLDS" else 1)
    return True
