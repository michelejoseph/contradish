"""Automated consistency checks on the census decision rules, run on every coding.

    python3 consistency_checks.py     # exit status 0 iff every check passes; prints each relation

Each check is a relation that the frozen rules imply. A failure means either the implementation or the
data violates the protocol. The checks do not change any code or verdict.

Implied relations (PROTOCOL.md, PROTOCOL_ADDENDUM_1.md):
  R1  Q1 units and Q2 units are L3/L4 units.
  R2  Q1 units with reuse coded `measured` are Q2 units  (rep S implies rep in {S,J}).
  R3  Q2 is NOT required to be a subset of Q1: Q2 accepts rep J and transformation S/J. Reported, not asserted.
  R4  Q2 (reuse `measured`) is a subset of Q2 counting `claimed` and U as measured.
  R5  Attribution sensitivity is monotone: U->S and J->S can only add Q1 and Q2 units; U->H and J->H can only remove.
  R6  Level sensitivity: demoting L3 removes every L3 unit; promoting borderline L2 only adds units.
  R7  Q3: n3 units are multi-round-measured units; the strict n3 set is a subset of the partial-counts n3 set.
  R8  Every coded value is in the set the protocol allows.
  R9  (added after verification) The combined U,J->S scenario that decides Q1's gap test only adds units;
      demotion of L3 only removes units.
  R10 (added after verification) Each verdict follows from its counts under the frozen rule, and the verdict
      function agrees with census_analysis.py on coder 1's original 23 units (census_results.json).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from census_analysis import ATTRIBUTION, q1, q2, recode  # noqa: E402
from reliability import verdict_q1, verdict_q2  # noqa: E402

ALLOWED = {
    "level": {"L1", "L2", "L3", "L4"},
    "objective": {"H", "S", "J", "U"}, "representation": {"H", "S", "J", "U"},
    "transformation": {"H", "S", "J", "U"}, "generalization": {"H", "S", "J", "U"},
    "verification": {"H", "S", "J", "U"},
    "reuse": {"measured", "claimed", "none", "U"},
    "rounds": {"multi-round measured", "single transfer measured", "claimed", "none", "U"},
    "cost_discovery": {"reported", "partial", "not reported"},
    "cost_verification": {"reported", "partial", "not reported"},
    "cost_storage": {"reported", "partial", "not reported"},
    "cost_execution": {"reported", "partial", "not reported"},
    "net_reported": {"yes", "no", "U"},
}
COSTS = ["cost_discovery", "cost_verification", "cost_storage", "cost_execution"]


def codings():
    a = json.load(open(os.path.join(HERE, "census.json")))
    b = json.load(open(os.path.join(HERE, "census_addendum1.json")))
    c1 = {u["id"]: dict(u) for u in a["units"] + b["new_units"]}
    for k, v in b["q3"].items():
        c1[k].update({f: v[f] for f in ["rounds"] + COSTS + ["net_reported"]})
    c2 = {u["id"]: dict(u) for u in json.load(open(os.path.join(HERE, "coder2.json")))["units"]}
    return {"coder1": list(c1.values()), "coder2": list(c2.values())}


def q3(units, ok):
    multi = {u["id"] for u in units if u["rounds"] == "multi-round measured"}
    n3 = {u["id"] for u in units if u["id"] in multi and all(u[c] in ok for c in COSTS) and u["net_reported"] == "yes"}
    return multi, n3


def check(units, name):
    fails, notes = [], []

    def need(cond, msg):
        (notes if cond else fails).append(("ok   " if cond else "FAIL ") + msg)

    bad_values = [(u["id"], f, u[f]) for u in units for f, allowed in ALLOWED.items() if f in u and u[f] not in allowed]
    need(not bad_values, f"R8 every coded value allowed {bad_values if bad_values else ''}")
    hi = {u["id"] for u in units if u["level"] in ("L3", "L4")}
    _, n1 = q1(units)
    n1 = set(n1)
    n2 = set(q2(units))
    n2_loose = set(q2(units, ("measured", "claimed", "U")))
    reuse_m = {u["id"] for u in units if u["reuse"] == "measured"}
    need(n1 <= hi and n2 <= hi, "R1 Q1 and Q2 units are L3/L4")
    need((n1 & reuse_m) <= n2, f"R2 Q1 & measured reuse {sorted(n1 & reuse_m)} within Q2 {sorted(n2)}")
    extra = n2 - n1
    why = {}
    byid = {u["id"]: u for u in units}
    for i in sorted(extra):
        u = byid[i]
        why[i] = f"rep={u['representation']}, transformation={u['transformation']}"
    notes.append(f"info R3 Q2 minus Q1: {sorted(extra)} {why}")
    need(n2 <= n2_loose, "R4 Q2 strict within Q2 loose")
    base1, base2 = n1, n2
    for scen, amap in ATTRIBUTION.items():
        v = [recode(u, amap, None) for u in units]
        s1, s2 = set(q1(v)[1]), set(q2(v))
        if scen in ("U->S", "J->S"):
            need(base1 <= s1 and base2 <= s2, f"R5 {scen} only adds (Q1 {len(base1)}->{len(s1)}, Q2 {len(base2)}->{len(s2)})")
        if scen in ("U->H", "J->H"):
            need(s1 <= base1 and s2 <= base2, f"R5 {scen} only removes (Q1 {len(base1)}->{len(s1)}, Q2 {len(base2)}->{len(s2)})")
    dem = [recode(u, {}, "demote") for u in units]
    need(not any(u["level"] == "L3" for u in dem), "R6 demotion leaves no L3")
    pro = [recode(u, {}, "promote") for u in units]
    need(base1 <= set(q1(pro)[1]) and base2 <= set(q2(pro)), "R6 promotion only adds")
    fav = [recode(u, {"U": "S", "J": "S"}, None) for u in units]
    need(base1 <= set(q1(fav)[1]) and base2 <= set(q2(fav)), "R9 U,J->S only adds")
    need(set(q1(dem)[1]) <= base1 and set(q2(dem)) <= base2, "R9 demotion only removes")
    hi_ids, n1v, share, v1 = verdict_q1(units)
    ok1 = (v1 == "rejected") == bool(n1v) and (v1 != "meaningful gap" or share <= 0.25) and \
          (v1 != "indeterminate (documentation)" or (not n1v and share > 0.25))
    need(ok1, f"R10 Q1 verdict '{v1}' follows from n1={len(n1v)}, favourable share={share:.2f}")
    n2v, loose, v2 = verdict_q2(units)
    ok2 = (v2 == "rejected") == bool(n2v) and (v2 != "stands as a gap" or not loose)
    need(ok2, f"R10 Q2 verdict '{v2}' follows from n2={len(n2v)}, loose={len(loose)}")
    if all("rounds" in u for u in units):
        m, s = q3(units, {"reported"})
        _, p = q3(units, {"reported", "partial"})
        need(s <= m and p <= m and s <= p, "R7 Q3 n3 within multi-round; strict within partial")
    return fails, notes


def cross_check_original():
    """R10 cross-implementation: the verdict functions must reproduce census_results.json on the 23 units."""
    a = json.load(open(os.path.join(HERE, "census.json")))["units"]
    res = json.load(open(os.path.join(HERE, "census_results.json")))
    v1 = verdict_q1(a)[3]
    v2 = verdict_q2(a)[2]
    ok = res["Q1"]["verdict"].startswith(v1) and res["Q2"]["verdict"].startswith(v2)
    return ok, f"R10 verdict functions reproduce census_results.json on 23 units (Q1 '{v1}', Q2 '{v2}')"


if __name__ == "__main__":
    bad = 0
    ok, msg = cross_check_original()
    print(("ok   " if ok else "FAIL ") + msg)
    bad += 0 if ok else 1
    for name, units in codings().items():
        fails, notes = check(units, name)
        print(f"== {name}")
        for n in notes + fails:
            print("  ", n)
        bad += len(fails)
    print("all consistency checks passed" if not bad else f"{bad} FAILED")
    sys.exit(1 if bad else 0)
