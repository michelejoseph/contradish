"""Addendum 1: re-apply Q1 and Q2 to the 27-unit frame and apply Q3 (net recursive discovery cost).

    python3 census_addendum1_analysis.py
"""
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from census_analysis import ATTRIBUTION, COMPONENTS, LEVELS, q1, q2, recode, wilson

HERE = os.path.dirname(os.path.abspath(__file__))
COSTS = ["cost_discovery", "cost_verification", "cost_storage", "cost_execution"]


def main():
    base = json.load(open(os.path.join(HERE, "census.json")))["units"]
    add = json.load(open(os.path.join(HERE, "census_addendum1.json")))
    units = base + add["new_units"]
    q3 = add["q3"]
    assert set(q3) == {u["id"] for u in units}, "Q3 must be coded for every unit"
    out = {"n_units": len(units)}
    print(f"units: {len(units)}; levels {dict(Counter(u['level'] for u in units))}")
    for c in COMPONENTS + ["reuse"]:
        print(f"  {c:15s} {dict(Counter(u[c] for u in units))}")

    print("\nQ1 and Q2 on the 27-unit frame, all scenarios:")
    grid = []
    for lname, lmode in LEVELS.items():
        for aname, amap in ATTRIBUTION.items():
            v = [recode(u, amap, lmode) for u in units]
            h, s = q1(v)
            r2 = q2(v)
            grid.append(dict(levels=lname, attribution=aname, L3_L4=len(h), rep_S=len(s), wilson=wilson(len(s), len(h)), q1_ids=s, q2_ids=r2))
            print(f"  {lname:30s} {aname:6s} Q1 {len(s)}/{len(h)} {wilson(len(s), len(h))} {s} | Q2 {len(r2)} {r2}")
    out["q1_q2"] = grid

    def apply(partial_counts):
        ok = {"reported", "partial"} if partial_counts else {"reported"}
        multi = [k for k, v in q3.items() if v["rounds"] == "multi-round measured"]
        n3 = [k for k in multi if all(q3[k][c] in ok for c in COSTS) and q3[k]["net_reported"] == "yes"]
        if n3:
            verdict = "rejected"
        elif multi:
            verdict = "indeterminate (accounting)"
        else:
            verdict = "stands (no demonstrated evidence)"
        return multi, n3, verdict

    print("\nQ3 field counts:")
    for f in ["rounds"] + COSTS + ["net_reported"]:
        print(f"  {f:18s} {dict(Counter(v[f] for v in q3.values()))}")
    for label, pc in (("primary", False), ("partial counted as reported", True)):
        multi, n3, verdict = apply(pc)
        print(f"Q3 {label}: multi-round measured {multi}; n3 {n3}; verdict: {verdict}")
        out[f"q3_{label}"] = dict(multi=multi, n3=n3, verdict=verdict)
    full_cost = [k for k, v in q3.items() if all(v[c] == "reported" for c in COSTS)]
    any_cost4 = [k for k, v in q3.items() if all(v[c] in ("reported", "partial") for c in COSTS)]
    print("units with all four costs reported:", full_cost, "| all four at least partial:", any_cost4)
    print("units with any recursion evidence beyond U/none:", {k: v["rounds"] for k, v in q3.items() if v["rounds"] not in ("U", "none")})
    out["all_four_reported"] = full_cost
    out["all_four_partial_or_better"] = any_cost4
    json.dump(out, open(os.path.join(HERE, "census_addendum1_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
