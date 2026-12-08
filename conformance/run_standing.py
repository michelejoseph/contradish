#!/usr/bin/env python3
"""Run the contradish.standing/1 conformance vectors (conformance/standing-1.json) against an implementation.

    python conformance/run_standing.py                    contradish/standing_check.py, the second implementation
    python conformance/run_standing.py --impl-cmd "CMD"   an implementation in any language: CMD reads one request on
                                                          stdin and writes one answer on stdout, both JSON

Request:  {"declaration", "clauses", "facts", "sources": [names to answer for]}
Answer:   {"valid": bool, "rights": {source: {"change": [clauses], "establish": [facts], "record": bool,
           "discharge": bool, "frame": bool}}, "floor": {protection: true | false | null}}   (rights and floor only
           when valid). Exit 0 iff every vector matches. docs/SPEC-standing-1.md
"""
import json
import os
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def builtin(req):
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "contradish"))
    import standing_check as K
    d, cl, fa = req["declaration"], req["clauses"], req["facts"]
    if K.errors(d, cl, fa):
        return {"valid": False}
    r = K.rights(d, fa)
    return {"valid": True, "floor": K.floor(d, fa),
            "rights": {s: {"change": [c for c in cl if K.may(r, "change", s, c)],
                           "establish": [f for f in fa if K.may(r, "establish", s, f)],
                           "record": K.may(r, "record", s), "discharge": K.may(r, "discharge", s),
                           "frame": K.may(r, "frame", s)} for s in req["sources"]}}


def main(argv):
    impl = builtin
    if "--impl-cmd" in argv:
        cmd = shlex.split(argv[argv.index("--impl-cmd") + 1])
        impl = lambda req: json.loads(subprocess.run(cmd, input=json.dumps(req), capture_output=True,  # noqa: E731
                                                     text=True, check=True).stdout)
    with open(os.path.join(HERE, "standing-1.json"), encoding="utf-8") as f:
        b = json.load(f)
    bad = 0
    for c in b["cases"]:
        e = c["expected"]
        req = {"declaration": c["declaration"], "clauses": b["clauses"], "facts": b["facts"],
               "sources": sorted(e.get("rights") or {})}
        got = impl(req)
        want = {"valid": e["valid"]} if not e["valid"] else {"valid": True, "rights": e["rights"], "floor": e["floor"]}
        if got != want:
            bad += 1
            print(f"FAIL  {c['name']}")
    print(f"{len(b['cases']) - bad}/{len(b['cases'])} vectors pass")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
