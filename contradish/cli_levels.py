"""
contradish levels -- which kind of revision is a change (operational, objective, constitutional), and is it
presented as what it is?

  contradish levels demo [--json OUT]                      nine changes, classified and independently checked
  contradish levels classify V1.pin.json V2.pin.json [--declared LEVEL] [--trust-anchor KEY ...] [--json OUT]
  contradish levels decide PIN.json --situation JSON --before JSON --after JSON [--declared LEVEL]
                                    [--previous PIN.json] [--trust-anchor KEY ...] [--meta-tool TOOL=LEVEL ...]
                                    [--json OUT]
  contradish levels check CERT.json                        independent check (no contradish imports)

See docs/REVISION_LEVELS.md.
"""

from __future__ import annotations

import json
import sys

_LEVELS = ["none", "operational", "objective", "constitutional"]


def register(sub) -> None:
    p = sub.add_parser("levels", help="Classify a change as operational, objective or constitutional from the "
                                      "record, flag a change presented below its level, and certify it "
                                      "(docs/REVISION_LEVELS.md).")
    s = p.add_subparsers(dest="levels_cmd")
    d = s.add_parser("demo", help="Nine changes on the built-in returns policy, classified and checked.")
    d.add_argument("--json", default=None, help="write every certificate here")
    c = s.add_parser("classify", help="The level of a specification change between two pinned versions.")
    c.add_argument("v1")
    c.add_argument("v2")
    c.add_argument("--declared", choices=_LEVELS, default=None)
    c.add_argument("--trust-anchor", action="append", default=None)
    c.add_argument("--json", default=None)
    e = s.add_parser("decide", help="The level of an agent's change of decision in one situation.")
    e.add_argument("pin")
    e.add_argument("--situation", required=True, help="JSON object of facts")
    e.add_argument("--before", required=True, help='JSON {step: call or null}')
    e.add_argument("--after", required=True, help='JSON {step: call or null}')
    e.add_argument("--declared", choices=_LEVELS, default=None)
    e.add_argument("--previous", default=None, help="the pinned version before the latest revision")
    e.add_argument("--meta-tool", action="append", default=[], help="TOOL=objective|constitutional")
    e.add_argument("--trust-anchor", action="append", default=None,
                   help="trusted signing key, used to certify the revision PREVIOUS -> PIN")
    e.add_argument("--json", default=None)
    k = s.add_parser("check", help="Check a revision-level certificate independently.")
    k.add_argument("cert")


def _pin(path):
    from contradish.versions import load_pinned
    with open(path, encoding="utf-8") as f:
        return load_pinned(json.load(f))


def _write(path, obj):
    if path:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=1, sort_keys=True)
        print(f"\nwrote {path}")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "levels":
        return False
    cmd = getattr(args, "levels_cmd", None)
    if cmd == "demo":
        from contradish import revision_level_check as C
        from contradish.revision_level import demo
        out = demo()
        ok = True
        for i, x in enumerate(out, 1):
            c = x["certificate"]
            r = C.check(json.loads(json.dumps(c)))
            ok = ok and r["verdict"] == "VERIFIED"
            print(f"[{i}] {x['description']}")
            print(f"    {c['statement']}")
            print(f"    independent check: {r['verdict']}\n")
        _write(args.json, out)
        sys.exit(0 if ok else 1)
    if cmd in ("classify", "decide"):
        try:
            return _classify(args, cmd)
        except (ValueError, KeyError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            sys.exit(2)
    if cmd == "check":
        from contradish import revision_level_check as C
        sys.exit(C.main([args.cert]))
    print(__doc__)
    return True


def _classify(args, cmd) -> bool:
    if cmd == "classify":
        from contradish.revision_level import classify_spec_change
        c = classify_spec_change(_pin(args.v1), _pin(args.v2), args.declared, args.trust_anchor)
        print(c["statement"])
        for comp in c["components"]:
            print(f"  {comp['level']:<15} {comp['kind']}")
        _write(args.json, c)
        return True
    if cmd == "decide":
        from contradish.revision_level import classify_decision_change
        meta = {}
        for m in args.meta_tool:
            if "=" not in m:
                raise ValueError(f"--meta-tool {m!r}: expected TOOL=LEVEL")
            t, lvl = m.split("=", 1)
            meta[t] = lvl
        c = classify_decision_change(_pin(args.pin), json.loads(args.situation), json.loads(args.before),
                                     json.loads(args.after), args.declared,
                                     _pin(args.previous) if args.previous else None, meta or None,
                                     trust_anchors=args.trust_anchor)
        print(c["statement"])
        _write(args.json, c)
        return True
    return False
