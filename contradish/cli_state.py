"""
contradish state -- governed state (docs/KERNEL.md): what holds now, from every legitimate event, in any arrival
order.

  contradish state demo                         the kernel against last-arrival-wins, on three small stories
  contradish state theory [--max-subset 5]      K1 to K5, checked exhaustively on small worlds
  contradish state certify LAW.json EVENTS.json [--out CERT.json]
  contradish state check CERT.json              verify a certificate with the independent checker
  contradish state decide LAW.json EVENTS.json  the state, and what is unsettled and whom to ask
  contradish state test --model provider:model [--n 12] [--out FILE]   the arrival-order test of a model
  contradish state test --scripted kernel|last_arrival|first_arrival|credulous
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("state", help="governed state: what holds now, from every legitimate event, in any arrival "
                                     "order (docs/KERNEL.md)")
    s = p.add_subparsers(dest="state_cmd")
    s.add_parser("demo", help="the kernel against last-arrival-wins, on three small stories")
    t = s.add_parser("theory", help="check K1 to K5 exhaustively on small worlds")
    t.add_argument("--max-subset", type=int, default=5)
    c = s.add_parser("certify", help="write a state certificate for a law and its events")
    c.add_argument("law")
    c.add_argument("events")
    c.add_argument("--out", default=None)
    k = s.add_parser("check", help="verify a state certificate with the independent checker")
    k.add_argument("cert")
    d = s.add_parser("decide", help="the governed state, and what is unsettled and whom to ask")
    d.add_argument("law")
    d.add_argument("events")
    x = s.add_parser("test", help="does a model's decision depend on the order it heard things in?")
    x.add_argument("--model", default=None, help="provider:model")
    x.add_argument("--scripted", default=None, help="kernel, last_arrival, first_arrival or credulous")
    x.add_argument("--n", type=int, default=12, help="cases per condition")
    x.add_argument("--seed", type=int, default=0)
    x.add_argument("--out", default=None, help="write the full report here, as JSON")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "state":
        return False
    from contradish import kernel as K
    cmd = getattr(args, "state_cmd", None)
    if cmd in (None, "demo"):
        print(K.demo())
    elif cmd == "theory":
        from contradish import kernel_theory as T
        r = T.check(args.max_subset)
        print(T.render(r))
        sys.exit(0 if r["verdict"] == "HOLDS" and r["control_has_teeth"] else 1)
    elif cmd == "certify":
        law, ev = _load(args.law), _load(args.events)
        probs = K.validate(law)
        if probs:
            print("the law is not valid:\n  " + "\n  ".join(probs))
            sys.exit(2)
        cert = K.certify(law, ev)
        text = json.dumps(cert, indent=2, sort_keys=True)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(text + "\n")
            print(f"wrote {args.out}  digest {cert['digest'][:16]}  unsettled: "
                  + (", ".join(cert["state"]["unsettled"]) or "nothing"))
        else:
            print(text)
    elif cmd == "check":
        from contradish import kernel_check as KC
        sys.exit(KC.main([args.cert]))
    elif cmd == "decide":
        law, ev = _load(args.law), _load(args.events)
        st = K.state(law, ev)
        for n, v in sorted(st["values"].items()):
            if K.is_unsettled(v):
                print(f"  {n}: UNSETTLED ({v['why']}); positions {json.dumps(v['positions'], sort_keys=True)}; "
                      f"ask {', '.join(v['ask'])}")
            else:
                print(f"  {n}: {json.dumps(v, sort_keys=True)}")
        for i in st["ignored"]:
            print(f"  ignored {i['event']}: {i['why']}")
    elif cmd == "test":
        from contradish import kernel_study as S
        if bool(args.model) == bool(args.scripted):
            print("give exactly one of --model or --scripted")
            sys.exit(2)
        if args.scripted:
            chat, name = S.scripted(args.scripted), f"scripted:{args.scripted}"
        else:
            from contradish.drafting import chat_for_model
            chat, name = chat_for_model(args.model, max_tokens=400, temperature=0.0), args.model
        rep = S.run(chat, n=args.n, seed=args.seed, name=name)
        print(S.render(rep))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(rep, f, indent=2, sort_keys=True)
            print(f"\nwrote {args.out}")
    return True
