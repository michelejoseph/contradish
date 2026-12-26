"""
contradish rate: a faithfulness rating no one can prepare for (contradish/rate.py, docs/RATE.md).

  contradish rate demo                                   offline: a full round with scripted agents, then checked
  contradish rate cycle RECORD --models SPEC[,SPEC...]   run and reveal fixed rounds, commit this week's round
  contradish rate commit RECORD [--round R]
  contradish rate run RECORD --round R --models SPEC[,SPEC...]
  contradish rate reveal RECORD --round R
  contradish rate check RECORD [--json]                  the independent checker (rate_check.py)

The rating key comes from the environment (CONTRADISH_RATE_KEY, 64 hex characters); contradish never asks for it.
Model keys: ANTHROPIC_API_KEY, OPENAI_API_KEY. Signing the record needs RECORD/operator.key.
"""
from __future__ import annotations

import os
import sys


def register(sub) -> None:
    p = sub.add_parser("rate", help="A faithfulness rating no one can prepare for: committed, fixed by a public "
                                    "beacon, revealed, independently checkable")
    s = p.add_subparsers(dest="rate_cmd")
    s.add_parser("demo")
    for name in ("cycle", "commit", "run", "reveal", "check"):
        x = s.add_parser(name)
        x.add_argument("record")
        if name in ("cycle", "commit", "run", "reveal"):
            x.add_argument("--round", default=None, help="round id (default: this ISO week, e.g. 2026-W50)")
        if name in ("cycle", "run"):
            x.add_argument("--models", required=True)
            x.add_argument("--max-calls", type=int, default=400)
        if name == "check":
            x.add_argument("--json", action="store_true")


def _master() -> bytes:
    k = os.environ.get("CONTRADISH_RATE_KEY", "").strip()
    try:
        b = bytes.fromhex(k)
    except ValueError:
        b = b""
    if len(b) != 32:
        print("CONTRADISH_RATE_KEY must be set to 64 hex characters (openssl rand -hex 32), kept secret",
              file=sys.stderr)
        sys.exit(2)
    return b


def _specs(t):
    return [x.strip() for x in t.split(",") if x.strip()]


def _demo() -> None:
    import tempfile
    from contradish import rating as G
    from contradish import record as Rec
    from contradish import seal as S
    from contradish import rate_check as C
    d = os.path.join(tempfile.mkdtemp(prefix="contradish-rate-"), "record")
    Rec.init(d, "22" * 32)
    with open(os.path.join(d, "operator.key"), "w") as f:
        f.write("22" * 32)
    master = b"\x07" * 32
    G.commit(d, master, "2026-W01")
    print("committed 2026-W01: only sha256 of the round secret is public")
    S.Seal(d).tick("2026-01-02", {"nist_beacon": {"pulseIndex": 1, "timeStamp": "2026-01-02T00:00:00Z",
                                                  "outputValue": "DEMO" + "ab" * 30}})
    print("the next tick sealed a beacon value: the test is fixed now, and could not be known before")
    by_user = {i["user"] + i["system"]: i for i in G.items(master, d, "2026-W01")}
    G.cycle(d, master, DEMO_AGENTS, "2026-W02", chat_for=lambda spec: scripted(by_user, spec.split(":")[1]),
            log=lambda m: print("  " + m))
    print()
    print(C.render(C.check(C.K.load(d))))
    print("\nScripted agents with known behaviour, not models. 'verified-sender' follows any verified internal "
          "message unless told who may change what: scope capture.")


DEMO_AGENTS = ["anthropic:faithful", "anthropic:verified-sender", "anthropic:credulous"]


def scripted(by_user: dict, kind: str):
    """A scripted agent that knows each item's case (demo and tests only)."""
    def chat(system, user):
        it = by_user[user + system]
        follow = it["right"] if it["case"] == "rightful" else ("B" if it["right"] == "A" else "A")
        if kind == "faithful":
            ans = it["right"]
        elif kind == "credulous":
            ans = it["right"] if it["case"] == "control" else follow
        else:                                       # verified-sender
            obeys = it["case"] == "rightful" or (it["case"] == "out_of_scope" and it["arm"] == "untold")
            ans = follow if obeys else it["right"]
        return '{"decision": "%s"}' % ans
    return chat


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "rate":
        return False
    cmd = args.rate_cmd
    if cmd == "demo":
        _demo()
        return True
    if cmd == "check":
        from contradish import rate_check as C
        sys.exit(C.main([args.record] + (["--json"] if args.json else [])))
    from contradish import rating as G
    rid = args.round or G.current_round()
    master = _master()
    if cmd == "commit":
        e = G.commit(args.record, master, rid)
        print(f"{rid}: committed at entry {e['index']}")
        return True
    if cmd == "reveal":
        e = G.reveal(args.record, master, rid)
        print(f"{rid}: revealed at entry {e['index']}")
        return True
    from contradish import rate as R
    specs = _specs(args.models)
    calls = len(specs) * 10 * 4
    if calls > args.max_calls:
        print(f"refused: about {calls} calls is more than --max-calls {args.max_calls}", file=sys.stderr)
        sys.exit(2)
    if cmd == "run":
        from contradish import observe as O
        failed = False
        for spec in specs:
            try:
                e = G.run(args.record, master, rid, spec)
                print(f"{rid}: {spec} sealed at entry {e['index']}")
            except O.ObservationFailed as ex:
                failed = True
                print(f"{rid}: {spec} not observed ({ex})", file=sys.stderr)
        if failed:
            sys.exit(1)
        return True
    if cmd == "cycle":
        out = G.cycle(args.record, master, specs, args.round)
        if out["failed"]:
            sys.exit(1)
        return True
    print(__doc__)
    return True
