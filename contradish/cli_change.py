"""
contradish change -- one certificate for every change to what an AI agent is told, remembers, or owes.

  contradish change check REQUEST.json [--out CERT.json]   certify a change (exit 1 if REFUSED)
  contradish change verify CERT.json [...]                   independent check (exit 1 unless all VERIFIED)
  contradish change demo [--out DIR]                         three changes, three certificates, one forgery (seconds)
  contradish change demo --full [--out DIR]                  one morning, eight changes, what other checks miss

REQUEST.json is one of:
  {"layer": "policy", "policy": POLICY, "update": UPDATE}
  {"layer": "memory", "policy": POLICY, "before": MEMORY, "after": MEMORY, "as_of": "YYYY-MM-DD"}
  {"layer": "record", "policy": POLICY, "history": [...], "events": [...], "agent": "agent", "as_of": "YYYY-MM-DD"}
(POLICY may be a path.) Versions under a charter are certified from Python: certify_change({"layer": "policy",
"before": v1, "after": v2, "anchor": A, "trust_anchors": [...]}).

See docs/CHANGE.md.
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("change", help="START HERE. Certify a change to what an agent is told, remembers or owes: "
                                      "did everyone it needed agree, and does it change exactly that, on every "
                                      "future? (docs/CHANGE.md)")
    s = p.add_subparsers(dest="change_cmd")
    c = s.add_parser("check", help="Certify one change.")
    c.add_argument("request")
    c.add_argument("--out", default=None, help="write the change certificate here")
    v = s.add_parser("verify", help="Re-derive change certificates independently (standard library only).")
    v.add_argument("certs", nargs="+")
    v.add_argument("--policy", default=None, help="check the certificates against this policy (without it, only "
                                                  "internal consistency is checked)")
    d = s.add_parser("demo", help="Three changes, three certificates, one forged certificate, one verifier "
                                  "(a few seconds). --full: the whole morning, eight changes.")
    d.add_argument("--full", action="store_true", help="one agent, one morning: eight changes and what other checks miss")
    d.add_argument("--out", default=None, help="write the evidence here (default: contradish-demo, "
                                               "or contradish-showcase with --full)")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "change":
        return False
    cmd = getattr(args, "change_cmd", None)
    if cmd == "check":
        from contradish.change import certify_change, render
        with open(args.request, encoding="utf-8") as f:
            req = json.load(f)
        c = certify_change(req)
        print(render(c))
        print(c["statement"])
        from contradish import advice
        for f in advice.fixes(c):
            print(f"  fix ({f['kind']}): {f['fix']}")
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(c, f, indent=1)
            print(f"certificate: {args.out}  (verify: contradish change verify {args.out})")
        sys.exit(0 if c["verdict"] == "CERTIFIED" else 1)
    if cmd == "verify":
        from contradish import change_check
        from contradish.change import builtin_policy_path
        sys.exit(change_check.main(list(args.certs) + (["--policy", builtin_policy_path(args.policy)]
                                                       if args.policy else [])))
    if cmd == "demo":
        if args.full:
            from contradish.showcase import render, run
            out = args.out or "contradish-showcase"
            r = run(out)
            print(render(r))
            print(f"\nevidence: {out}/   (check it yourself: {out}/VERIFY.md)")
            return True
        from contradish.quick_demo import render, run
        print(render(run(args.out or "contradish-demo")))
        return True
    print(__doc__)
    return True
