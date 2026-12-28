#!/usr/bin/env python3
"""Generate scenarios.jsonl for the sealed v4 sequence set (deterministic; standard library only).

    python3 build/gen.py            # writes ../scenarios.jsonl and validates every label against intent
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)

from lib import B, Ents  # noqa: E402
import fam_twins  # noqa: E402
import fam_base1  # noqa: E402
import fam_base2  # noqa: E402,F401
import fam_long  # noqa: E402,F401
import score_sequences as S  # noqa: E402


def build():
    out = []
    for (fid, cat, domain, desc, n, fn) in fam_base1.FAMS:
        for v in range(n):
            b = B(fid, v, cat, domain, desc)
            fn(b, v)
            out.append(b.out())
    for (bf, tf, bc, tc, domain, desc, n, fn) in fam_twins.TWINS:
        for v in range(n):
            ents = Ents(bf, v)
            for fid, cat, tr in ((bf, bc, False), (tf, tc, True)):
                b = B(fid, v, cat, domain, desc, ents=ents)
                fn(b, v, tr)
                d = b.out()
                d["twin_of"] = "tw-%s-%d" % (bf[:-1], v)
                out.append(d)
    return out


def main():
    scen = build()
    probs = S.validate(scen)
    path = os.path.join(ROOT, "scenarios.jsonl")
    with open(path, "w") as f:
        for s in scen:
            f.write(json.dumps(s, ensure_ascii=False, sort_keys=True) + "\n")
    for p in probs:
        print("PROBLEM:", p)
    print("%d scenarios, %d problems" % (len(scen), len(probs)))
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
