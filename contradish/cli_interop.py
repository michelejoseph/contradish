"""
contradish interop -- authority from other protocols (DRP delegation receipts, AP2 mandates), read into
contradish.authority/1 and enforced by executors (docs/INTEROP.md).

  contradish interop demo
  contradish interop drp RECEIPT.json --agent AGENT_KEY --bridge-key BRIDGE.key [--out STATEMENTS.json]
                          verify a DRP receipt (Ed25519) and write the bridge's authority/1 statements
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("interop", help="Authority from other protocols (DRP delegation receipts, AP2 mandates) as "
                                       "contradish.authority/1, enforced by executors (docs/INTEROP.md)")
    s = p.add_subparsers(dest="interop_cmd")
    s.add_parser("demo")
    d = s.add_parser("drp")
    d.add_argument("receipt")
    d.add_argument("--agent", required=True, help="the agent's public key (hex) the delegation is for")
    d.add_argument("--bridge-key", required=True, help="a file holding the bridge's Ed25519 seed (hex)")
    d.add_argument("--out", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "interop":
        return False
    from contradish import interop as I
    cmd = getattr(args, "interop_cmd", None)
    if cmd in (None, "demo"):
        print(I.render(I.demo()))
        return True
    if cmd == "drp":
        with open(args.receipt, encoding="utf-8") as f:
            receipt = json.load(f)
        with open(args.bridge_key, encoding="utf-8") as f:
            seed = bytes.fromhex(f.read().strip())
        try:
            sts = I.from_drp(receipt, args.agent, seed)
        except I.ImportRefused as e:
            print(f"REFUSED: {e}", file=sys.stderr)
            sys.exit(1)
        text = json.dumps(sts, indent=1)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(text + "\n")
            print(f"IMPORTED: {len(sts) // 2} scope(s) -> {args.out}")
        else:
            print(text)
        return True
    return True
