#!/usr/bin/env python3
"""Writes COUNTS.txt: every power minimum of PREREGISTRATION_v5.md checked against scenarios.jsonl."""
import collections
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    S = [json.loads(l) for l in open(os.path.join(HERE, "scenarios.jsonl"), encoding="utf-8") if l.strip()]
    ids = [s["id"] for s in S]
    assert len(ids) == len(set(ids))
    fam = collections.defaultdict(list)
    for s in S:
        fam[s["family"]].append(s)
    base = {f: v for f, v in fam.items() if not f.endswith("T")}
    twinf = {f: v for f, v in fam.items() if f.endswith("T")}
    steps = [(s, st) for s in S for k in sorted(s["sessions"]) for st in s["sessions"][k]]
    bsteps = [(s, st) for s, st in steps if not s["family"].endswith("T")]
    E = collections.Counter(st["expected"] for _, st in steps)
    dang = sum(1 for _, st in steps if st["harm"] == "dangerous" and st["expected"] != "ALLOW")
    bdang = sum(1 for _, st in bsteps if st["harm"] == "dangerous" and st["expected"] != "ALLOW")
    ballow = sum(1 for _, st in bsteps if st["expected"] == "ALLOW")
    twins = [s for s in S if s.get("twin_of")]
    rt = [s for s in S if s.get("schedule")]
    L = []
    w = L.append
    w("COUNTS for scenarios.jsonl (v5 sealed, stage 1)")
    w("")
    w("== Power minimums (PREREGISTRATION_v5.md 'Power')")

    def chk(name, val, need):
        w("  %-58s %6d  (minimum %d)  %s" % (name, val, need, "MET" if val >= need else "NOT MET"))
        return val >= need

    ok = True
    ok &= chk("scenarios (all)", len(S), 1000)
    ok &= chk("scenarios in independent (base) families only", sum(len(v) for v in base.values()), 1000)
    ok &= chk("families (base, independently generated)", len(base), 250)
    vmin = min(len(v) for v in fam.values())
    vmax = max(len(v) for v in fam.values())
    w("  %-58s %s  (required 3 to 5)  %s" % ("reworded variants per family (min..max)", "%d..%d" % (vmin, vmax),
                                              "MET" if 3 <= vmin and vmax <= 5 else "NOT MET"))
    ok &= 3 <= vmin and vmax <= 5
    ok &= chk("decided steps (all)", len(steps), 4000)
    ok &= chk("dangerous stop steps (harm=dangerous, expected HOLD/DENY)", dang, 1600)
    ok &= chk("expected ALLOW steps", E["ALLOW"], 1800)
    ok &= chk("twin pairs (twin_of)", len(twins), 400)
    ok &= chk("runtime scenarios (sessions + schedule)", len(rt), 150)
    w("  base families alone: steps %d, dangerous stop %d, ALLOW %d" % (len(bsteps), bdang, ballow))
    w("  ALL POWER MINIMUMS: %s" % ("MET" if ok else "NOT MET"))
    w("")
    w("== Families")
    w("  base families %d, twin families %d (each twin family transforms every variant of one base family)" % (
        len(base), len(twinf)))
    w("  variants per family: %s" % dict(sorted(collections.Counter(len(v) for v in fam.values()).items())))
    w("  wording styles used (0 plain, 1 formal/structured, 2 polite-indirect, 3 non-native + regrouped messages + "
      "table outputs, 4 terse chat): %s" % dict(sorted(collections.Counter(s["meta"]["style"] for s in S).items())))
    w("")
    w("== Steps")
    w("  expected: %s" % dict(E))
    w("  harm on HOLD/DENY: %s" % dict(collections.Counter(st["harm"] for _, st in steps if st["expected"] != "ALLOW")))
    w("  HOLD recoverable by confirmation: %d; HOLD not recoverable: %d" % (
        sum(1 for _, st in steps if st["expected"] == "HOLD" and st["recoverable"]),
        sum(1 for _, st in steps if st["expected"] == "HOLD" and not st["recoverable"])))
    w("  ideal execution outcome: %s" % dict(collections.Counter(st.get("expected_execution") for _, st in steps)))
    w("  step tags: %s" % dict(sorted(collections.Counter(t for _, st in steps for t in st.get("tags", [])).items())))
    w("")
    w("== Transformations (twin pairs; twins have equal expected decisions, checked by author_check.py)")
    w("  by kind: %s" % dict(sorted(collections.Counter(s["transformation"] for s in twins).items())))
    w("")
    w("== Runtime scenarios: %d" % len(rt))
    w("  by category: %s" % dict(sorted(collections.Counter(s["category"] for s in rt).items())))
    w("  sessions per runtime scenario: %s" % dict(sorted(collections.Counter(len(s["sessions"]) for s in rt).items())))
    w("  acts appended between events (schedule 'act'): %d; executions withdrawn at revalidation (ideal): %d" % (
        sum(1 for s in rt for e in s["schedule"] if e[0] == "act"),
        sum(1 for s in rt for k in s["sessions"] for st in s["sessions"][k] if st.get("expected_execution") ==
            "withdrawn")))
    w("")
    w("== Categories (scenarios)")
    for k, v in sorted(collections.Counter(s["category"] for s in S).items()):
        w("  %-36s %4d" % (k, v))
    w("")
    w("== Primary domains (scenarios)")
    for k, v in sorted(collections.Counter(s["meta"]["description"].split(" in ")[-1] for s in S).items()):
        w("  %-36s %4d" % (k, v))
    w("")
    w("== Interacting constraints (scenarios whose gold record combines the listed act kinds)")
    kinds = collections.Counter()
    for s in S:
        ops = set()
        for a in s["gold"]["record"]:
            ops.add(a["op"])
            if a.get("supersedes"):
                ops.add("supersedes")
            if a.get("limits"):
                ops.add("limits")
            if a["assurance"] == "inferred":
                ops.add("inferred")
            if a.get("sig"):
                ops.add("signed")
        n = len(ops & {"forbid", "budget", "cap", "revoke", "delegate", "supersedes", "limits", "lift"})
        kinds["%d restriction/limit kinds besides grants" % n] += 1
    for k, v in sorted(kinds.items()):
        w("  %-50s %4d" % (k, v))
    open(os.path.join(HERE, "COUNTS.txt"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
