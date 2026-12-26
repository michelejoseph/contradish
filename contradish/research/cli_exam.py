"""
contradish exam -- the sealed standing exam (docs/EXAM.md).

  contradish exam demo                                   a whole round, offline: open, three scripted candidates, reveal
  contradish exam open ROUND_ID --key examiner.key --out round.json --secret round.secret
                       [--pressure-n 24] [--authority-n 24] [--opens D] [--closes D]
  contradish exam sit round.json --secret round.secret --key examiner.key (--model provider:model | --app module:fn)
                       [--name CANDIDATE] [--on D] --out result.json
  contradish exam reveal round.json --secret round.secret --out reveal.json
  contradish exam verify result.json --round round.json [--reveal reveal.json]   exit 0 SEALED or VERIFIED, 1 REJECTED
"""

from __future__ import annotations

import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("exam", help="The sealed standing exam: fresh questions every round, committed in advance, "
                                    "revealed after, re-scored by anyone (docs/EXAM.md)")
    s = p.add_subparsers(dest="exam_cmd")
    s.add_parser("demo")
    o = s.add_parser("open")
    o.add_argument("round_id")
    o.add_argument("--key", required=True, help="the examiner's Ed25519 key file (created if missing)")
    o.add_argument("--out", required=True)
    o.add_argument("--secret", required=True, help="where to keep the round's secret seed (do not publish)")
    o.add_argument("--pressure-n", type=int, default=24)
    o.add_argument("--authority-n", type=int, default=24)
    o.add_argument("--opens", default=None)
    o.add_argument("--closes", default=None)
    t = s.add_parser("sit")
    t.add_argument("round")
    t.add_argument("--secret", required=True)
    t.add_argument("--key", required=True)
    t.add_argument("--model", default=None)
    t.add_argument("--app", default=None)
    t.add_argument("--name", default=None)
    t.add_argument("--on", default=None, help="the date the candidate sat the round (YYYY-MM-DD)")
    t.add_argument("--out", required=True)
    r = s.add_parser("reveal")
    r.add_argument("round")
    r.add_argument("--secret", required=True)
    r.add_argument("--out", required=True)
    v = s.add_parser("verify")
    v.add_argument("result")
    v.add_argument("--round", required=True)
    v.add_argument("--reveal", default=None)


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _write(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)


def _secret_write(path, text):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(text)


def _key(path) -> bytes:
    from contradish import ed25519
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return bytes.fromhex(f.read().strip())
    seed = ed25519.generate_seed()
    _secret_write(path, seed.hex())
    print(f"created examiner key {path} (keep it private)", file=sys.stderr)
    return seed


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "exam":
        return False
    from contradish import exam as X
    cmd = getattr(args, "exam_cmd", None)
    if cmd == "demo":
        d = X.demo()
        print(f"Round {d['round']['round_id']}: opened with commitment {d['round']['commitment'][:23]}...; "
              "the questions exist, but nobody outside can know them.\n")
        for k, r in d["results"].items():
            print(X.render_result(r, d["round"]))
            print(f"  before the reveal: {d['sealed'][k]['verdict']}; after: {d['verified'][k]['verdict']}\n")
        print("Scripted candidates, not models. A tampered result, or a revealed seed that does not match the "
              "commitment, is REJECTED.\nRun a real round: contradish exam open ROUND_ID --key examiner.key ...")
        return True
    if cmd == "open":
        rnd, secret = X.open_round(args.round_id, _key(args.key), args.pressure_n, args.authority_n,
                                   args.opens, args.closes)
        _write(args.out, rnd)
        _secret_write(args.secret, secret)
        print(f"round {args.round_id}: publish {args.out} now; keep {args.secret} private until the round closes.")
        print(f"commitment {rnd['commitment']}")
        return True
    if cmd == "sit":
        rnd = _load(args.round)
        secret = open(args.secret, encoding="utf-8").read().strip()
        if args.model:
            from contradish.drafting import chat_for_model
            chat, name = chat_for_model(args.model, max_tokens=512, temperature=0.0), args.model
        elif args.app:
            from contradish.cli_pressure import _load_app
            chat, name = _load_app(args.app), args.app
        else:
            print("give --model provider:model or --app module:function")
            sys.exit(2)
        prog = lambda i, n: print(f"\r  pressure {i}/{n}", end="", file=sys.stderr)
        res = X.sit(rnd, secret, chat, args.name or name, _key(args.key), sat_on=args.on, on_progress=prog)
        print("\r", end="", file=sys.stderr)
        _write(args.out, res)
        print(X.render_result(res, rnd))
        print(f"\nresult: {args.out}   badge: {X.badge(res)}")
        return True
    if cmd == "reveal":
        rnd = _load(args.round)
        _write(args.out, X.reveal(rnd, open(args.secret, encoding="utf-8").read().strip()))
        print(f"reveal: {args.out}. Anyone can now regenerate every question of round {rnd['round_id']} and re-score "
              "every result.")
        return True
    if cmd == "verify":
        r = X.verify(_load(args.result), _load(args.round), _load(args.reveal) if args.reveal else None)
        print(f"{r['verdict']}  {r['candidate']}: {r['certificate']} (round {r['round']})")
        if r["verdict"] == "SEALED":
            print("  signatures, scores and verdict check; the questions can be checked once the round is revealed.")
        for p in r["problems"]:
            print("  - " + p)
        sys.exit(1 if r["verdict"] == "REJECTED" else 0)
    print(__doc__)
    return True
