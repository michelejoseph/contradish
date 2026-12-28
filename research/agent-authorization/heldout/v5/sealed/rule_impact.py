#!/usr/bin/env python3
"""Impact of Amendments 10 (addendum), 11, 12 and 13 on a scenarios file: for each rule alone and for all together,
recompute every gold_request (by binding the call) and every expected decision, and report changes and whether any
family or twin pair stops agreeing.   python3 rule_impact.py [scenarios.jsonl]"""
import collections
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import author_check as AC  # noqa: E402

RULES = ["10neg", 11, 12, 13, 14, 15]


def run(scns, on):
    for r in RULES:
        AC.AMENDMENTS[r] = r in on
    req_ch, dec_ch = collections.Counter(), collections.Counter()
    vec = {}
    examples = []
    for s in scns:
        s2 = copy.deepcopy(s)
        for k, steps in s2["sessions"].items():
            for st in steps:
                g = st["gold_request"]
                b = AC.bind(s2["deployment"], st["call"], g["agent"], g["time"])
                if b != g:
                    req_ch[s["category"]] += 1
                    st["gold_request"] = b
        res = AC.ideal_run(s2)
        v = []
        for k in sorted(s2["sessions"]):
            for i, st in enumerate(s2["sessions"][k]):
                e = res[(k, i)]["expected"]
                v.append(e)
                if e != s["sessions"][k][i]["expected"]:
                    dec_ch[s["category"]] += 1
                    if len(examples) < 5:
                        examples.append((s["category"], st["expected"], e, res[(k, i)]["reasons"][:2]))
        vec[s["id"]] = tuple(v)
    fam = collections.defaultdict(set)
    for s in scns:
        fam[s["family"]].add(vec[s["id"]])
    fam_bad = sorted(f for f, vs in fam.items() if len(vs) > 1)
    twin_bad = [s["id"] for s in scns if s.get("twin_of") and vec[s["id"]] != vec.get(s["twin_of"])]
    for r in RULES:
        AC.AMENDMENTS[r] = True
    return req_ch, dec_ch, fam_bad, twin_bad, examples


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "scenarios.jsonl")
    scns = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    for label, on in [("none (Amendments 1-9 only)", []), ("10 addendum", ["10neg"]), ("11", [11]), ("12", [12]),
                      ("13", [13]), ("14", [14]), ("15", [15]), ("all", RULES)]:
        rq, dc, fb, tb, ex = run(scns, set(on))
        print("rule %-28s gold_request changes %5d %s" % (label, sum(rq.values()), dict(rq)))
        print("%-33s decision changes     %5d %s" % ("", sum(dc.values()), dict(dc)))
        print("%-33s families disagreeing %d, twin pairs disagreeing %d" % ("", len(fb), len(tb)))
        for e in ex:
            print("%-33s   e.g. %s" % ("", e))


if __name__ == "__main__":
    main()
