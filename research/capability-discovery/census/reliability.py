"""Inter-coder reliability: coder 1 (census.json + census_addendum1.json) against the blinded coder 2 (coder2.json).

    python3 reliability.py      # prints the tables and writes reliability_results.json

Reports percent agreement and Cohen's kappa per field, lists every disagreement, and re-applies
the frozen Q1, Q2 and Q3 decision rules (with the same sensitivity scenarios) to coder 2's codes.
Neither coding is changed.
"""
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from census_analysis import ATTRIBUTION, LEVELS, q1, q2, recode, wilson  # noqa: E402

FIELDS = ["level", "borderline", "objective", "representation", "transformation", "generalization",
          "verification", "reuse", "rounds", "cost_discovery", "cost_verification", "cost_storage",
          "cost_execution", "net_reported"]
COSTS = ["cost_discovery", "cost_verification", "cost_storage", "cost_execution"]


def load():
    a = json.load(open(os.path.join(HERE, "census.json")))
    b = json.load(open(os.path.join(HERE, "census_addendum1.json")))
    c = json.load(open(os.path.join(HERE, "coder2.json")))
    c1 = {u["id"]: dict(u) for u in a["units"] + b["new_units"]}
    for k, v in b["q3"].items():
        c1[k].update({f: v[f] for f in ["rounds"] + COSTS + ["net_reported"]})
    c2 = {u["id"]: u for u in c["units"]}
    assert set(c1) == set(c2), (set(c1) ^ set(c2))
    return c1, c2, c


def kappa(x, y):
    n = len(x)
    po = sum(a == b for a, b in zip(x, y)) / n
    cx, cy = Counter(x), Counter(y)
    pe = sum(cx[k] * cy[k] for k in set(cx) | set(cy)) / (n * n)
    k = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    return po, k


def verdict_q1(units):
    """Frozen Q1 rule (PROTOCOL.md): rejected if n1 >= 1; else meaningful gap only if the share of L3/L4
    units with representation S under U,J->S is at most 0.25; otherwise indeterminate (documentation).
    Corrected 2026-12-27: the first version reported 'stands' whenever n1 = 0, which the rule does not allow."""
    hi, n1 = q1(units)
    hi_f, n1_f = q1([recode(u, {"U": "S", "J": "S"}, None) for u in units])
    share = len(n1_f) / len(hi_f) if hi_f else float("nan")
    if n1:
        v = "rejected"
    elif share <= 0.25:
        v = "meaningful gap"
    else:
        v = "indeterminate (documentation)"
    return [u["id"] for u in hi], n1, share, v


def verdict_q2(units):
    """Frozen Q2 rule: rejected if n2 >= 1; stands as a gap only if also zero with claimed/U counted as
    measured; otherwise indeterminate (reuse evidence)."""
    n2 = q2(units)
    loose = q2(units, ("measured", "claimed", "U"))
    v = "rejected" if n2 else ("stands as a gap" if not loose else "indeterminate (reuse evidence)")
    return n2, loose, v


def q3(units):
    multi = [u["id"] for u in units if u["rounds"] == "multi-round measured"]
    out = {}
    for label, ok in (("strict", {"reported"}), ("partial counts", {"reported", "partial"})):
        n3 = [u["id"] for u in units if u["id"] in multi and all(u[c] in ok for c in COSTS)
              and u["net_reported"] == "yes"]
        verdict = "rejected" if n3 else ("indeterminate (accounting)" if multi else "stands (no demonstrated evidence)")
        out[label] = dict(multi=multi, n3=n3, verdict=verdict)
    return out


def main():
    c1, c2, meta = load()
    ids = sorted(c1)
    print(f"units: {len(ids)}; coder 2 reports blinding complied: {meta.get('complied_with_blinding')}")
    out = {"n_units": len(ids), "fields": {}, "disagreements": {}}
    print(f"\n{'field':18s} {'agree':>7s} {'kappa':>7s}")
    for f in FIELDS:
        x = [str(c1[i][f]) for i in ids]
        y = [str(c2[i][f]) for i in ids]
        po, k = kappa(x, y)
        dis = [(i, c1[i][f], c2[i][f]) for i in ids if str(c1[i][f]) != str(c2[i][f])]
        out["fields"][f] = {"agreement": round(po, 3), "kappa": None if k != k else round(k, 3),
                            "coder1": dict(Counter(x)), "coder2": dict(Counter(y))}
        out["disagreements"][f] = dis
        print(f"{f:18s} {po:7.3f} {k:7.3f}   c1 {dict(Counter(x))}   c2 {dict(Counter(y))}")

    print("\ndisagreements (id: coder1 -> coder2):")
    for f in FIELDS:
        if out["disagreements"][f]:
            print(f"  {f}: " + "; ".join(f"{i}: {a} -> {b}" for i, a, b in out["disagreements"][f]))

    units2 = [c2[i] for i in ids]
    print("\nfrozen rules on coder 2's codes:")
    grid = []
    for lname, lmode in LEVELS.items():
        for aname, amap in ATTRIBUTION.items():
            v = [recode(u, amap, lmode) for u in units2]
            h, s = q1(v)
            r2 = q2(v)
            grid.append(dict(levels=lname, attribution=aname, L3_L4=len(h), rep_S=len(s),
                             wilson=wilson(len(s), len(h)), q1_ids=s, q2_ids=r2))
            print(f"  {lname:30s} {aname:6s} Q1 {len(s)}/{len(h)} {wilson(len(s), len(h))} {s} | Q2 {len(r2)} {r2}")
    out["coder2_q1_q2"] = grid
    h, s = q1(units2)
    r2 = q2(units2)
    out["coder2_primary"] = {
        "Q1": dict(zip(("L3_L4", "n1", "favourable_share", "verdict"), verdict_q1(units2))),
        "Q2": dict(zip(("n2", "n2_loose", "verdict"), verdict_q2(units2))),
        "Q3": q3(units2),
    }
    print("\ncoder 2 primary:", json.dumps(out["coder2_primary"], indent=1))
    json.dump(out, open(os.path.join(HERE, "reliability_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
