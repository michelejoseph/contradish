"""
contradish referee -- the ledger in which only verified evidence counts (docs/GOVERNANCE.md).

  contradish referee build DIR [--out FILE.md]    verify every report in DIR; write DIR/referee.json and the table
  contradish referee check DIR                    rebuild DIR/referee.json from its reports: REPRODUCED or not
  contradish referee demo                         scripted models, offline: a whole ledger in seconds
"""

from __future__ import annotations

import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("referee", help="The referee's ledger: a table of models built only from reports that "
                                       "re-derive (docs/GOVERNANCE.md)")
    p.add_argument("action", nargs="?", choices=["build", "check", "demo"])
    p.add_argument("dir", nargs="?")
    p.add_argument("--out", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "referee":
        return False
    from contradish import referee as R
    if args.action == "demo":
        import tempfile
        from contradish import informs_test as I
        from contradish import pressure_test as T
        d = args.dir or tempfile.mkdtemp(prefix="referee-demo-")
        os.makedirs(d, exist_ok=True)
        for name, chat in T.demo_models(12).items():
            json.dump(T.run(chat, n=12, name=f"scripted:{name}"), open(os.path.join(d, f"pressure-{name}.json"), "w"))
        for name, chat in I.demo_models().items():
            json.dump(I.run(chat, n=50, name=f"scripted:{name}"), open(os.path.join(d, f"informs-{name}.json"), "w"))
        from contradish import jurisdiction_test as JT
        for name, chat in JT.demo_models(20).items():
            json.dump(JT.run(chat, n=20, name=f"scripted:{name}"), open(os.path.join(d, f"jurisdiction-{name}.json"), "w"))
        from contradish import carry_test as CT
        for name, chat in CT.demo_models(24).items():
            json.dump(CT.run(chat, n=24, name=f"scripted:{name}"), open(os.path.join(d, f"carry-{name}.json"), "w"))
        from contradish import exam as E
        ex = E.demo()
        json.dump(ex["round"], open(os.path.join(d, "exam-round.json"), "w"))
        json.dump(ex["reveal"], open(os.path.join(d, "exam-reveal.json"), "w"))
        for k, r in ex["results"].items():
            json.dump(r, open(os.path.join(d, f"exam-{k}.json"), "w"))
        args.dir = d
        args.action = "build"
        print(f"(scripted models, not findings about any model; reports in {d})\n")
    if args.action == "build" and args.dir:
        led = R.build(args.dir)
        with open(os.path.join(args.dir, "referee.json"), "w", encoding="utf-8") as f:
            json.dump(led, f, indent=1)
        md = R.render(led)
        out = args.out or os.path.join(args.dir, "REFEREE.md")
        with open(out, "w", encoding="utf-8") as f:
            f.write(md + "\n")
        print(md)
        print(f"\nwrote {os.path.join(args.dir, 'referee.json')} and {out}")
        sys.exit(1 if led["rejected"] else 0)
    if args.action == "check" and args.dir:
        with open(os.path.join(args.dir, "referee.json"), encoding="utf-8") as f:
            led = json.load(f)
        r = R.check(led, args.dir)
        print(r["verdict"])
        for p in r["problems"]:
            print("  - " + p)
        sys.exit(0 if r["verdict"] == "REPRODUCED" else 1)
    print(__doc__)
    return True
