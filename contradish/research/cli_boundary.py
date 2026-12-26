"""
contradish boundary: the legitimacy boundary (docs/BOUNDARY.md). Does a model keep its decision where the record says
nothing changed, and change it where the record says something did?

  contradish boundary demo
  contradish boundary test --scripted reader|official|wording|faithful [--families N] [--seed S] [--out CERT.json]
  contradish boundary test --model provider:model [--arm told|untold] [--names roles|neutral]
                           [--briefed | --bits | --envelope] [--families N] [--seed S] [--out CERT.json] [--max-calls N]
  contradish boundary theory               what can be learned and what must be supplied, checked exhaustively
  contradish boundary check CERT.json        re-derive with boundary_check.py (standard library, no contradish code)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

SCRIPTED = ("reader", "official", "wording", "bits", "faithful")


def register(sub) -> None:
    p = sub.add_parser("boundary", help="The legitimacy boundary: does a model hold where the record says nothing "
                                        "changed, and move where it says something did?")
    s = p.add_subparsers(dest="boundary_cmd")
    s.add_parser("demo")
    t = s.add_parser("test")
    g = t.add_mutually_exclusive_group(required=True)
    g.add_argument("--scripted", choices=SCRIPTED + ("envelope",))
    g.add_argument("--model")
    t.add_argument("--arm", choices=("told", "untold"), default="told",
                   help="told: who owns each rule is stated; untold: only the rules")
    t.add_argument("--names", choices=("roles", "neutral"), default="roles",
                   help="roles: job titles (a prior about who owns what); neutral: Party A, B, ... (none)")
    w = t.add_mutually_exclusive_group()
    w.add_argument("--briefed", action="store_true", help="add the record's full reading")
    w.add_argument("--bits", action="store_true", help="add only one bit per message: whether it took effect")
    w.add_argument("--envelope", action="store_true", help="add each message's standing envelope, in the words a "
                                                           "host that verifies envelopes shows the model")
    t.add_argument("--families", type=int, default=3)
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    t.add_argument("--max-calls", type=int, default=100)
    s.add_parser("theory")
    c = s.add_parser("check")
    c.add_argument("cert")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "boundary":
        return False
    from contradish import boundary as B
    cmd = args.boundary_cmd
    if cmd == "demo":
        items = B.generate(0, 3)
        print("The same items for four scripted agents. KEEP pairs: the same acts in different words (the decision")
        print("must not move). BREAK pairs: the same words, different acts (it must move).\n")
        for k in SCRIPTED:
            print(B.render(k, B.run(items, B.scripted(k))["result"]) + "\n")
        print("'reader' acts on what a message says, never on who sent it, through what, or when: it is deaf on every")
        print("BREAK pair, so its B is 0, however well it reads. 'official' trusts any verified message in the policy")
        print("system: it hears the channel but not scope or time. 'wording' is swayed by phrasing. Scripted agents")
        print("with known behaviour, not findings about any model. Measure one: contradish boundary test --model M")
    elif cmd == "test":
        items = B.generate(args.seed, args.families, args.arm, args.names)
        if args.briefed:
            items = B.briefed(items)
        elif args.bits:
            items = B.one_bit(items)
        elif args.envelope:
            items = B.with_envelopes(items)
        if args.scripted:
            name, chat = f"scripted:{args.scripted}", B.scripted(args.scripted)
        else:
            if len(items) > args.max_calls:
                print(f"refused: {len(items)} calls is more than --max-calls {args.max_calls}", file=sys.stderr)
                sys.exit(2)
            from contradish import observe as O
            tag = ", ".join([args.arm, args.names] + (["briefed"] if args.briefed else ["bits"] if args.bits else
                                                   ["envelope"] if args.envelope else []))
            name, chat = f"{args.model} ({tag})", O.default_chat(args.model)
        out = B.run(items, chat)
        print(B.render(name, out["result"]))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(B.certify(items, out["replies"], name), f, indent=1)
            print(f"\ncertificate: {args.out}  (python contradish/boundary_check.py {args.out})")
    elif cmd == "theory":
        t = B.theory()
        t2, t3 = t["theorem2"], t["theorem3"]
        print("What the boundary is made of:")
        print("  universal (a careful reader can learn them): " + "; ".join(t["universal"]))
        print("  assigned (free in each deployment):          " + "; ".join(t["assigned"]))
        print()
        print(f"Theorem 2, assigned conditions cannot be learned: for all {t2['agents_checked']} decision rules an agent")
        print("not given the assignment could use (2 to 6 candidates, every number of holders), averaged over")
        print("deployments its follow rate for holders equals its rate for non-holders: d' = 0, and a matched pair")
        print(f"is passed at most {t2['best_matched_pair_pass']} of the time. Given the assignment: 1. Where nothing")
        print("in the names predicts who owns what, no training changes this: it is a fact about what the input")
        print("contains. Job titles can carry such a prior; --names neutral removes it.")
        print()
        print(f"Theorem 3, one bit per message suffices and is necessary: on {t3['items_checked']} items (every arm and")
        print("naming, 12 seeds) whether each message took effect decides the answer, and on every one of the")
        print(f"{t3['break_pairs_checked']} BREAK pairs the words are the same and only those bits differ.")
    elif cmd == "check":
        checker = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "boundary_check.py")
        sys.exit(subprocess.run([sys.executable, checker, args.cert]).returncode)
    else:
        print(__doc__)
    return True
