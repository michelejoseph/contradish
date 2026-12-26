"""
contradish preserve -- commitments that outlive their implementation (docs/PRESERVATION.md).

  contradish preserve demo             Theorem 1: certify implementations and switches between them
  contradish preserve certify NAME [--depth N] [--out CERT.json]
        NAME: compact, log, summary, credulous; the certificate is the table of reachable pairs
  contradish preserve check CERT.json  re-derive a certificate with the independent checker
  contradish preserve institution      Theorem 3: two groups of intelligences, the same obligations
  contradish preserve cost [--lengths 100,1000,3000]
        Theorem 2: what a counterparty pays to check commitments, measured
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("preserve", help="commitments that outlive their implementation: certificates, "
                                           "institutions, coordination cost (docs/PRESERVATION.md)")
    s = p.add_subparsers(dest="preserve_cmd")
    s.add_parser("demo", help="certify implementations and switches (Theorem 1)")
    c = s.add_parser("certify", help="certify one implementation and write the certificate")
    c.add_argument("name", choices=["compact", "log", "summary", "credulous"])
    c.add_argument("--depth", type=int, default=None)
    c.add_argument("--out", default=None)
    k = s.add_parser("check", help="re-derive a certificate with the independent checker")
    k.add_argument("cert")
    s.add_parser("institution", help="two groups of intelligences, the same obligations (Theorem 3)")
    t = s.add_parser("cost", help="what a counterparty pays to check commitments (Theorem 2)")
    t.add_argument("--lengths", default="100,1000,3000")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "preserve":
        return False
    cmd = getattr(args, "preserve_cmd", None)
    from contradish import preservation as C
    if cmd in (None, "demo"):
        print(C.demo())
        return True
    if cmd == "certify":
        impl = {"compact": C.Compact, "log": C.LogStore, "summary": C.ForgetsClosed, "credulous": C.Credulous}[args.name]()
        depth = args.depth if args.depth is not None else (2 if args.name == "log" else None)
        cert = C.certify(impl, depth=depth)
        print(f"{cert['verdict']}  {cert['name']}: {cert['n_states']} states, {len(cert['pairs'])} pairs"
              + (f", every future up to {depth} events" if depth else ""))
        for v in cert["violations"][:3]:
            print(f"  {v['condition']}: {v.get('why') or ''} {v.get('query') or ''}".rstrip())
        if args.out:
            json.dump(cert, open(args.out, "w", encoding="utf-8"))
            print(f"  certificate: {args.out}  (python contradish/preservation_check.py {args.out})")
        sys.exit(0 if cert["verdict"] in ("PROVED", "BOUNDED") else 1)
    if cmd == "check":
        checker = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "preservation_check.py")
        sys.exit(subprocess.call([sys.executable, checker, args.cert]))
    if cmd == "institution":
        from contradish import institution as I
        print(I.demo())
        return True
    if cmd == "cost":
        from contradish import coordination as K
        print(K.demo(tuple(int(x) for x in args.lengths.split(","))))
        return True
    return False
