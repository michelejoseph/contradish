"""
contradish protocol -- no change without a certificate, between agents (docs/PROTOCOL.md).

  contradish protocol demo [--out DIR]               one governed agent, three agents sending it changes, an
                                                     attempt for every check (seconds)
  contradish protocol gate TRUST.json ENVELOPE.json  run the receiving gate on one envelope (exit 1 = rejected)

The gate is protocol_gate.py: standard library, vendorable with change_check.py, log_check.py, ed25519.py,
evidence_check.py and memory_check.py.
"""

from __future__ import annotations

import sys


def register(sub) -> None:
    p = sub.add_parser("protocol", help="No change without a certificate, between agents: signed envelopes, "
                                        "delegation chains, a receiving gate (docs/PROTOCOL.md)")
    s = p.add_subparsers(dest="protocol_cmd")
    d = s.add_parser("demo")
    d.add_argument("--out", default="contradish-protocol-demo")
    g = s.add_parser("gate")
    g.add_argument("trust")
    g.add_argument("envelope")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "protocol":
        return False
    cmd = getattr(args, "protocol_cmd", None)
    if cmd == "demo":
        from contradish.protocol import render_demo, run_demo
        r = run_demo(args.out)
        print(render_demo(r))
        print(f"\nrecord: {args.out}/protocol-demo.json   log: {args.out}/log")
        sys.exit(0 if r["all_as_expected"] else 1)
    if cmd == "gate":
        from contradish import protocol_gate
        sys.exit(protocol_gate.main([args.trust, args.envelope]))
    print(__doc__)
    return True
