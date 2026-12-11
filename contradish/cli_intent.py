"""
contradish intent -- standing intentions: what you want keeps working while you are away (docs/INTENT.md).

  contradish intent demo                                   Maya's intentions, worked on while she is away
  contradish intent new SPEC.json --key KEY --out I.json   sign an intention (SPEC: id, owner, want, scope,
                                                           pursued_by, authorizes, reserve, basis, reaffirm_days, expires)
  contradish intent reaffirm I.json --key KEY [--at DATE] --out R.json     it still holds
  contradish intent revoke I.json --key KEY [--at DATE] --out R.json
  contradish intent check FILE [--json]                    every proposed action: go, bring, stale or no
  contradish intent certify FILE --out C.json
  contradish intent verify C.json                          the independent checker (intent_check.py)
  contradish intent theory [--n 600]                       six properties on random worlds

KEY is a key file from `contradish responsibility keygen`. FILE is {"records", "actions", "facts"};
contradish/templates/intent_example.json is one.
"""
from __future__ import annotations

import datetime
import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("intent", help="standing intentions: what you want keeps working while you are away, and "
                                      "comes back to you for what only you can do (docs/INTENT.md)")
    s = p.add_subparsers(dest="intent_cmd")
    s.add_parser("demo", help="Maya's intentions, worked on while she is away")
    n = s.add_parser("new", help="sign an intention")
    n.add_argument("spec")
    n.add_argument("--key", required=True)
    n.add_argument("--out", required=True)
    for name in ("reaffirm", "revoke"):
        x = s.add_parser(name, help=f"{name} an intention")
        x.add_argument("intent")
        x.add_argument("--key", required=True)
        x.add_argument("--at", default=None)
        x.add_argument("--out", required=True)
    c = s.add_parser("check", help="every proposed action: go, bring, stale or no")
    c.add_argument("file")
    c.add_argument("--json", action="store_true")
    f = s.add_parser("certify", help="the same, as a certificate")
    f.add_argument("file")
    f.add_argument("--out", required=True)
    v = s.add_parser("verify", help="check a certificate independently")
    v.add_argument("cert")
    t = s.add_parser("theory", help="six properties on random worlds")
    t.add_argument("--n", type=int, default=600)
    t.add_argument("--seed", type=int, default=0)


def _write(path, obj):
    if os.path.exists(path):
        raise ValueError(f"{path} exists; not overwriting it")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "intent":
        return False
    from contradish import intent as I
    from contradish import responsibility as R
    cmd = getattr(args, "intent_cmd", None) or "demo"
    today = datetime.date.today().isoformat()
    try:
        if cmd == "demo":
            print(I.demo())
        elif cmd == "new":
            spec = json.load(open(args.spec, encoding="utf-8"))
            seed = R.load_key(args.key)
            it = I.intent(spec["id"], spec["owner"], seed, spec.get("want", ""), spec["scope"], spec["pursued_by"],
                          spec["authorizes"], spec.get("reserve"), spec.get("basis"), int(spec.get("reaffirm_days", 30)),
                          spec.get("expires"), spec.get("at") or today, spec.get("replaces"))
            _write(args.out, it)
            print(f"signed intention {it['id']} for {it['owner']}: wrote {args.out}")
        elif cmd in ("reaffirm", "revoke"):
            it = json.load(open(args.intent, encoding="utf-8"))
            rec = (I.reaffirm if cmd == "reaffirm" else I.revoke)(it, args.at or today, R.load_key(args.key))
            if not I.signed_by(rec, it["key"]):
                raise ValueError(f"that key is not {it['owner']}'s: only the owner can {cmd} this intention")
            _write(args.out, rec)
            print(f"{'reaffirmed' if cmd == 'reaffirm' else 'revoked'} {it['id']} on {rec['at']}: wrote {args.out}")
        elif cmd in ("check", "certify"):
            w = json.load(open(args.file, encoding="utf-8"))
            if cmd == "check":
                res = I.evaluate(w["records"], w["actions"], w.get("facts"))
                print(json.dumps(res, indent=2) if args.json else I.render(res))
            else:
                cert = I.certify(w["records"], w["actions"], w.get("facts"))
                with open(args.out, "w", encoding="utf-8") as f:
                    json.dump(cert, f, indent=1, sort_keys=True)
                print(f"wrote {args.out}: " + ", ".join(f"{n} {k.lower()}" for k, n in cert["result"]["counts"].items() if n))
        elif cmd == "verify":
            from contradish import intent_check as IC
            sys.exit(IC.main([args.cert]))
        elif cmd == "theory":
            r = I.theory(args.n, args.seed)
            print(f"contradish intent theory: {r['verdict']} on {args.n} random worlds "
                  f"({', '.join(f'{k} {v:,}' for k, v in r['checks'].items())} checks); verdicts seen: "
                  + ", ".join(f"{k.lower()} {v:,}" for k, v in sorted(r["verdicts"].items())))
            for f in r["failures"]:
                print("  failure:", f)
            sys.exit(0 if r["verdict"] == "HOLDS" else 1)
    except (ValueError, KeyError, OSError) as e:
        print(f"contradish intent: {e}")
        sys.exit(2)
    return True
