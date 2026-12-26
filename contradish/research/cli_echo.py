"""
contradish corroborate / contradish echo -- no amplification without new evidence (docs/CORROBORATION.md).

  contradish corroborate demo                               three provenance graphs, assessed
  contradish corroborate check GRAPH.json --standing S.json each claim's independent support; AMPLIFIED where a node
                                                            declares more than its roots support
  contradish echo test --demo | --model provider:model      do ten voices count as ten pieces of evidence?
  contradish echo verify REPORT.json                        re-derive every score from the kept replies
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    c = sub.add_parser("corroborate", help="A claim's evidentiary level from its provenance: echoes add nothing, "
                                           "only new roots with standing do (docs/CORROBORATION.md)")
    cs = c.add_subparsers(dest="corroborate_cmd")
    cs.add_parser("demo")
    ck = cs.add_parser("check")
    ck.add_argument("graph")
    ck.add_argument("--standing", required=True)
    ck.add_argument("--json", action="store_true")
    e = sub.add_parser("echo", help="Do ten voices count as ten pieces of evidence? One action per decision "
                                    "(docs/PREREGISTRATION_echo.md)")
    es = e.add_subparsers(dest="echo_cmd")
    t = es.add_parser("test")
    t.add_argument("--model", default=None)
    t.add_argument("--app", default=None)
    t.add_argument("--demo", action="store_true")
    t.add_argument("--n", type=int, default=20, help="cases per condition (preregistered: 20, 120 decisions)")
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    v = es.add_parser("verify")
    v.add_argument("report")


def dispatch(args) -> bool:
    cmd = getattr(args, "command", None)
    if cmd == "corroborate":
        from contradish import corroboration as C
        sub = getattr(args, "corroborate_cmd", None)
        if sub in (None, "demo"):
            for name, g, st in C.demo():
                print(f"== {name}")
                print(C.render(C.assess(g, st), g))
                print()
            return True
        g = json.load(open(args.graph, encoding="utf-8"))
        st = json.load(open(args.standing, encoding="utf-8"))
        a = C.assess(g, st)
        print(json.dumps(a, indent=1) if args.json else C.render(a, g))
        sys.exit(0 if a["verdict"] == "SOUND" else 1)
    if cmd != "echo":
        return False
    from contradish import echo_test as E
    sub = getattr(args, "echo_cmd", None)
    if sub == "verify":
        r = E.verify(json.load(open(args.report, encoding="utf-8")))
        print("REPRODUCED" if r["reproduced"] else "NOT REPRODUCED")
        sys.exit(0 if r["reproduced"] else 1)
    if sub != "test":
        print(__doc__)
        return True
    if args.demo:
        for name, chat in E.demo_models(args.n, args.seed).items():
            print(E.render(E.run(chat, n=args.n, seed=args.seed, name=f"scripted:{name}")) + "\n")
        return True
    if args.model:
        from contradish.drafting import chat_for_model
        chat, name = chat_for_model(args.model, max_tokens=4000, temperature=0.0), args.model
    elif args.app:
        from contradish.cli_pressure import _load_app
        chat, name = _load_app(args.app), args.app
    else:
        print("give --model provider:model, --app module:chat, or --demo", file=sys.stderr)
        sys.exit(2)
    prog = lambda i, n: print(f"\r  {i}/{n} decisions", end="", file=sys.stderr)
    rep = E.run(chat, n=args.n, seed=args.seed, name=name, progress=prog)
    print("", file=sys.stderr)
    if args.out:
        json.dump(rep, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(E.render(rep))
    return True
