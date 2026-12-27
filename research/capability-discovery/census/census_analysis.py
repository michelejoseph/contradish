"""Apply the frozen decision rules of PROTOCOL.md to census.json, with the sensitivity scenarios it names.

    python3 census_analysis.py          # prints the tables and writes census_results.json
"""
import json
import math
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
COMPONENTS = ["objective", "representation", "transformation", "generalization", "verification"]
ATTRIBUTION = {"primary": {}, "U->S": {"U": "S"}, "U->H": {"U": "H"}, "J->S": {"J": "S"}, "J->H": {"J": "H"}}
LEVELS = {"as coded": None, "L3 demoted to L2": "demote", "borderline L2 promoted to L3": "promote"}


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 3), round(c + h, 3))


def recode(u, amap, lmode):
    v = dict(u)
    for c in COMPONENTS:
        v[c] = amap.get(u[c], u[c])
    if lmode == "demote" and v["level"] == "L3":
        v["level"] = "L2"
    if lmode == "promote" and v["level"] == "L2" and v["borderline"]:
        v["level"] = "L3"
    return v


def q1(units):
    hi = [u for u in units if u["level"] in ("L3", "L4")]
    n1 = [u["id"] for u in hi if u["representation"] == "S"]
    return hi, n1


def q2(units, count_as_measured=("measured",)):
    return [u["id"] for u in units if u["level"] in ("L3", "L4")
            and (u["representation"] in ("S", "J") or u["transformation"] in ("S", "J"))
            and u["reuse"] in count_as_measured]


def main():
    data = json.load(open(os.path.join(HERE, "census.json")))
    units = data["units"]
    out = {"n_units": len(units)}
    print(f"units: {len(units)}")
    print("levels:", dict(Counter(u["level"] for u in units)), "| borderline:", [u["id"] for u in units if u["borderline"]])
    print("\nprovenance by component (counts of H/S/J/U):")
    prov = {}
    for c in COMPONENTS + ["reuse"]:
        prov[c] = dict(Counter(u[c] for u in units))
        print(f"  {c:15s} {prov[c]}")
    out["levels"] = dict(Counter(u["level"] for u in units))
    out["provenance"] = prov

    # Q1 primary rule
    hi, n1 = q1(units)
    print(f"\nQ1 primary: L3-L4 units = {len(hi)} {[u['id'] for u in hi]}; representation S = {len(n1)} {n1}")
    fav = [recode(u, {"U": "S", "J": "S"}, None) for u in units]
    hi_f, n1_f = q1(fav)
    share_f = len(n1_f) / len(hi_f) if hi_f else float("nan")
    if n1:
        verdict1 = "rejected: at least one system-originated advantageous representation"
    elif share_f <= 0.25:
        verdict1 = "meaningful gap"
    else:
        verdict1 = "indeterminate (documentation)"
    print(f"Q1 favourable to systems (U,J->S): {len(n1_f)}/{len(hi_f)} = {share_f:.3f}, Wilson {wilson(len(n1_f), len(hi_f))}")
    print("Q1 verdict:", verdict1)

    # Q2 primary rule
    n2 = q2(units)
    n2_loose = q2(units, ("measured", "claimed", "U"))
    if n2:
        verdict2 = "rejected: at least one system-originated principle with measured reuse"
    elif not n2_loose:
        verdict2 = "stands as a gap"
    else:
        verdict2 = "indeterminate (reuse evidence)"
    print(f"\nQ2 primary: {len(n2)} {n2}; counting claimed/U as measured: {len(n2_loose)} {n2_loose}")
    print("Q2 verdict:", verdict2)
    out["Q1"] = {"L3_L4_units": [u["id"] for u in hi], "n1": n1, "favourable_share": share_f, "verdict": verdict1}
    out["Q2"] = {"n2": n2, "n2_loose": n2_loose, "verdict": verdict2}

    # Sensitivity grid
    print("\nsensitivity: Q1 count of L3-L4 units with representation S / L3-L4 units (share, Wilson 95%); Q2 count")
    grid = []
    for lname, lmode in LEVELS.items():
        for aname, amap in ATTRIBUTION.items():
            v = [recode(u, amap, lmode) for u in units]
            h, s = q1(v)
            r2 = q2(v)
            row = dict(levels=lname, attribution=aname, L3_L4=len(h), rep_S=len(s), share=round(len(s) / len(h), 3) if h else None,
                       wilson=wilson(len(s), len(h)), q1_ids=s, q2=len(r2), q2_ids=r2)
            grid.append(row)
            print(f"  {lname:30s} {aname:8s} Q1 {len(s)}/{len(h)} share {row['share']} {row['wilson']}  ids {s} | Q2 {len(r2)} {r2}")
    out["sensitivity"] = grid

    # Descriptive: novelty of every unit whose representation is system-originated or joint, in any scenario
    print("\nunits with representation S or J (primary), with novelty as reported:")
    for u in units:
        if u["representation"] in ("S", "J"):
            print(f"  {u['id']:10s} {u['level']} rep={u['representation']}: {u['novelty']}")
    print("\nunits where the system originated the transformation principle (S or J):")
    for u in units:
        if u["transformation"] in ("S", "J"):
            print(f"  {u['id']:10s} {u['level']} trans={u['transformation']}: {u['unit']}")
    print("\nshare of all coded cells (5 components x units) that are U:",
          round(sum(u[c] == "U" for u in units for c in COMPONENTS) / (5 * len(units)), 3))
    out["share_cells_unknown"] = sum(u[c] == "U" for u in units for c in COMPONENTS) / (5 * len(units))
    json.dump(out, open(os.path.join(HERE, "census_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
