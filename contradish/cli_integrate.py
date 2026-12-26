"""
contradish integrate: everything said about what an agent may do, by everyone, integrated without erasure
(docs/WITHOUT_ERASURE.md).

  contradish integrate demo
  contradish integrate run CASE.json [--reader R] [--json]
      unified, settled by declared precedence (overruled positions kept), distinct (every position kept, whom to ask),
      said without standing (kept, not in effect), decisions, and the plan. Exit 0 if some action is authorized, 3 if
      not.
  contradish integrate bench [--n 1000] [--seed 0] [--json]
      how much each way of integrating erases: standing positions and disagreements still held

CASE is {"law": contradish.state/1, "events": [...], "actions": [...]} as for contradish rewrite.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("integrate", help="everything said, integrated without erasure: unified, distinct, decided, "
                                         "whom to ask (docs/WITHOUT_ERASURE.md)")
    s = p.add_subparsers(dest="integrate_cmd")
    s.add_parser("demo")
    r = s.add_parser("run")
    r.add_argument("case")
    r.add_argument("--reader", default=None)
    r.add_argument("--json", action="store_true")
    b = s.add_parser("bench")
    b.add_argument("--n", type=int, default=1000)
    b.add_argument("--seed", type=int, default=0)
    b.add_argument("--json", action="store_true")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "integrate":
        return False
    from contradish import integrate as I
    cmd = getattr(args, "integrate_cmd", None)
    if cmd in (None, "demo"):
        print(I.demo())
    elif cmd == "run":
        from contradish.cli_rewrite import actions_from
        with open(args.case, encoding="utf-8") as f:
            case = json.load(f)
        rep = I.integrate(case["law"], case["events"], actions_from(case["law"], case["actions"]), args.reader)
        print(json.dumps(rep, indent=2, default=str) if args.json else I.render(rep))
        sys.exit(0 if rep["plan"]["authorized"] else 3)
    elif cmd == "bench":
        b = I.erasure_bench(args.n, args.seed)
        if args.json:
            print(json.dumps(b, indent=2))
        else:
            print(f"{b['histories']} generated histories: {b['totals']['positions']} standing positions, "
                  f"{b['totals']['disagreements']} disagreements among parties with standing")
            print(f"  {'method':<14}{'positions kept':>16}{'disagreements kept':>20}")
            for k in b["positions_kept"]:
                print(f"  {k:<14}{b['positions_kept'][k]:>16.3f}{b['disagreements_kept'][k]:>20.3f}")
            print("Synthetic. compact keeps only what decisions need; integrate is the record's view, nothing erased.")
    return True
