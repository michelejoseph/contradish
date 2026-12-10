"""
contradish responsibility -- who answers for what an agent did (docs/RESPONSIBILITY.md).

  contradish responsibility demo                    claims agents at an insurer: who answers for each decision
  contradish responsibility trace FILE [--json]     every decision in FILE: accountable, outside, orphaned
  contradish responsibility certify FILE --out C.json
  contradish responsibility verify C.json           the independent checker (responsibility_check.py)
  contradish responsibility keygen NAME --out FILE  a new signing key for NAME; prints the public key
  contradish responsibility theory [--n 300]        six properties on random organizations

FILE is {"root": PUBLIC KEY, "records": [...]}; contradish/templates/responsibility_example.json is one.
"""
from __future__ import annotations

import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("responsibility", help="who answers for what an agent did: responsibility that is "
                                              "transferred only by acceptance and never dropped (docs/RESPONSIBILITY.md)")
    s = p.add_subparsers(dest="resp_cmd")
    s.add_parser("demo", help="claims agents at an insurer")
    t = s.add_parser("trace", help="who answers for every decision in a file")
    t.add_argument("file")
    t.add_argument("--json", action="store_true")
    c = s.add_parser("certify", help="the same, as a certificate")
    c.add_argument("file")
    c.add_argument("--out", required=True)
    v = s.add_parser("verify", help="check a certificate independently")
    v.add_argument("cert")
    k = s.add_parser("keygen", help="a new signing key")
    k.add_argument("name")
    k.add_argument("--out", required=True)
    th = s.add_parser("theory", help="six properties on random organizations")
    th.add_argument("--n", type=int, default=300)
    th.add_argument("--seed", type=int, default=0)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "responsibility":
        return False
    from contradish import responsibility as R
    cmd = getattr(args, "resp_cmd", None) or "demo"
    try:
        if cmd == "demo":
            print(R.demo())
        elif cmd in ("trace", "certify"):
            with open(args.file, encoding="utf-8") as f:
                w = json.load(f)
            if cmd == "trace":
                res = R.trace(w["root"], w["records"])
                print(json.dumps(res, indent=2) if args.json else R.render(res))
            else:
                cert = R.certify(w["root"], w["records"])
                with open(args.out, "w", encoding="utf-8") as f:
                    json.dump(cert, f, indent=1, sort_keys=True)
                print(f"wrote {args.out}: " + ", ".join(f"{n} {k.lower()}" for k, n in cert["result"]["counts"].items() if n))
        elif cmd == "verify":
            from contradish import responsibility_check as RC
            sys.exit(RC.main([args.cert]))
        elif cmd == "keygen":
            from contradish import ed25519
            if os.path.exists(args.out):
                print(f"contradish responsibility: {args.out} exists; not overwriting a key")
                sys.exit(2)
            seed = ed25519.generate_seed()
            fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as f:
                json.dump({"name": args.name, "seed": seed.hex(), "public": R.pub(seed)}, f)
            print(f"{args.name}: public key {R.pub(seed)}\nThe private key is in {args.out} (readable only by you). "
                  "Keep it secret; give out only the public key.")
        elif cmd == "theory":
            r = R.theory(args.n, args.seed)
            print(f"contradish responsibility theory: {r['verdict']} on {args.n} random organizations "
                  f"({', '.join(f'{k} {v:,}' for k, v in r['checks'].items())} checks); verdicts seen: "
                  + ", ".join(f"{k.lower()} {v:,}" for k, v in sorted(r["verdicts"].items())))
            for f in r["failures"]:
                print("  failure:", f)
            sys.exit(0 if r["verdict"] == "HOLDS" else 1)
    except (ValueError, KeyError, OSError) as e:
        print(f"contradish responsibility: {e}")
        sys.exit(2)
    return True
