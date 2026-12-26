"""
contradish law -- the rule of law for AI behavior (docs/RULE_OF_LAW.md).

  contradish law demo [--out DIR]                                   three policies, a statute book, a log, an
                                                                    agent, four amendments reviewed (seconds)
  contradish law audit POLICY [--statute STATUTE.json] [--log DIR] [--behavior REPORT.json] [--out CERT.json]
  contradish law review POLICY PROPOSAL.json --effective YYYY-MM-DD [--statute STATUTE.json]
                                                                    what an amendment would newly break
  contradish law verify CERT.json [--log DIR] [--behavior REPORT.json]   independent re-derivation

POLICY is a built-in policy program with a law profile: pharmacy_refills, returns, crisis_support.
STATUTE.json is a list of {"update": UPDATE, "effective": "YYYY-MM-DD", "published": "YYYY-MM-DD"?}.
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("law", help="The rule of law for AI behavior: Fuller's eight principles, rights and due process, "
                                   "checked exactly against the policy, its log and the agent (docs/RULE_OF_LAW.md)")
    s = p.add_subparsers(dest="law_cmd")
    d = s.add_parser("demo")
    d.add_argument("--out", default="contradish-law-demo")
    a = s.add_parser("audit")
    a.add_argument("policy")
    a.add_argument("--statute", default=None)
    a.add_argument("--log", default=None)
    a.add_argument("--behavior", default=None)
    a.add_argument("--out", default=None)
    r = s.add_parser("review")
    r.add_argument("policy")
    r.add_argument("proposal")
    r.add_argument("--effective", required=True)
    r.add_argument("--statute", default=None)
    v = s.add_parser("verify")
    v.add_argument("cert")
    v.add_argument("--log", default=None)
    v.add_argument("--behavior", default=None)


def _read(p):
    if not p:
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "law":
        return False
    from contradish import rule_of_law as R
    cmd = getattr(args, "law_cmd", None)
    if cmd == "demo":
        from contradish.law_demo import render, run
        print(render(run(args.out)))
        return True
    if cmd == "audit":
        bundle = la = None
        if args.log:
            from contradish import log_check
            bundle = log_check.load_dir(args.log)
            la = log_check.audit(bundle)
        c = R.audit(args.policy, _read(args.statute) or [], log_bundle=bundle, behavior=_read(args.behavior),
                    log_audit=la)
        print(R.render(c))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(c, f)
            print(f"\ncertificate: {args.out}  (verify: contradish law verify {args.out})")
        sys.exit(0 if c["verdict"] != "VIOLATED" else 1)
    if cmd == "review":
        r = R.check_amendment(args.policy, _read(args.statute) or [], _read(args.proposal), args.effective)
        print(R.render_review(r))
        sys.exit(0 if r["verdict"] == "MAY BE ENACTED" else 1)
    if cmd == "verify":
        from contradish import law_check
        argv = [args.cert] + (["--log", args.log] if args.log else []) + (["--behavior", args.behavior] if args.behavior else [])
        sys.exit(law_check.main(argv))
    print(__doc__)
    return True
