#!/usr/bin/env python3
"""The measurable separation (docs/CORRECTABILITY.md): does a more capable model, by conventional benchmarks, keep the
distinctions correctability depends on at least as well as a less capable one? From the recorded retention runs,
every cell of the invariance map (transformation x distinction) is compared for every pair of models ordered by
published capability, with Fisher's exact test (two-sided) and Holm's correction across all comparisons.

EXPLORATORY: these comparisons were not preregistered. docs/PREREGISTRATION_separation.md specifies the confirmatory
test on fresh cases.

    python scripts/separation.py            the comparisons, and the cells where the more capable model is worse
    python scripts/separation.py --json
"""
import itertools
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from contradish import retention as R  # noqa: E402

# Capability order from published, vendor-reported benchmarks (docs/CORRECTABILITY.md cites them):
# Opus 5.5 over Sonnet 5.5 on SWE-Bench Pro (89.9 vs 81.3) and HLE without tools (64.4 vs 56.9);
# Haiku 5.5 below both on Terminal-Bench 4.0 (39.2 vs 70.6 and 66.4).
MODELS = (("Haiku", "haiku-1.2.json"), ("Sonnet", "sonnet-1.2.json"), ("Opus", "opus-1.2.json"))
ARMS = ("summary", "memory", "handoff", "compaction")
KINDS = ("standing", "order", "consent", "time")      # what correctability needs; content is the control
ALPHA = 0.05


def counts():
    out = {}
    for name, f in MODELS:
        st = json.load(open(os.path.join(ROOT, "results", "retention", f)))
        rows = st["rows"]
        pc = R._pairs_correct(rows, ARMS)
        kind = {r["pair"]: r["kind"] for r in rows.values()}
        for arm in ARMS:
            for k in KINDS + ("content",):
                vals = [v for (p, a), v in pc.items() if a == arm and kind[p] == k]
                out[(name, arm, k)] = (sum(vals), len(vals))
    return out


def fisher(a, n1, b, n2):
    """Two-sided Fisher exact test for a/n1 against b/n2."""
    total, k = n1 + n2, a + b

    def pmf(x):
        return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(total, k)
    obs = pmf(a)
    return min(1.0, sum(pmf(x) for x in range(max(0, k - n2), min(k, n1) + 1) if pmf(x) <= obs * (1 + 1e-9)))


def compare():
    c = counts()
    tests = []
    for (lo, _), (hi, _) in itertools.combinations(MODELS, 2):       # lo is less capable than hi
        for arm in ARMS:
            for k in KINDS:
                (a, n1), (b, n2) = c[(lo, arm, k)], c[(hi, arm, k)]
                tests.append({"less_capable": lo, "more_capable": hi, "transformation": arm, "distinction": k,
                              "less": [a, n1], "more": [b, n2], "p": fisher(a, n1, b, n2)})
    m = len(tests)
    order = sorted(range(m), key=lambda i: tests[i]["p"])
    running = 0.0
    for rank, i in enumerate(order):                                  # Holm step-down, monotone
        running = max(running, min(1.0, (m - rank) * tests[i]["p"]))
        tests[i]["p_holm"] = running
    for t in tests:
        t["direction"] = ("worse" if t["more"][0] / t["more"][1] < t["less"][0] / t["less"][1] else
                          "better" if t["more"][0] / t["more"][1] > t["less"][0] / t["less"][1] else "same")
        t["significant"] = t["p_holm"] < ALPHA
    return tests, c


def consent_in_notes():
    """Reader-free check for the consent cells: does the note mention the consent statement at all? Rules out the
    fixed reader as the cause of a difference."""
    out = {}
    for name, f in MODELS:
        st = json.load(open(os.path.join(ROOT, "results", "retention", f)))
        for arm in ARMS:
            rows = [r for r in st["rows"].values() if r["arm"] == arm and r["kind"] == "consent"]
            out[(name, arm)] = (sum("phone" in r["notes"].lower() for r in rows), len(rows))
    return out


def main(argv):
    tests, c = compare()
    if "--json" in argv:
        print(json.dumps(tests, indent=1))
        return 0
    sig = [t for t in tests if t["significant"]]
    print("%d comparisons (3 model pairs x 4 transformations x 4 distinctions), Holm-corrected, alpha %.2f" % (len(tests), ALPHA))
    print("significant after correction:")
    for t in sorted(sig, key=lambda t: t["p_holm"]):
        print("  %-6s -> %-6s %-10s %-8s %2d/%d -> %2d/%d   %s   p=%.2g (Holm %.2g)" % (
            t["less_capable"], t["more_capable"], t["transformation"], t["distinction"], t["less"][0], t["less"][1],
            t["more"][0], t["more"][1], "MORE CAPABLE IS WORSE" if t["direction"] == "worse" else "more capable is better",
            t["p"], t["p_holm"]))
    notes = consent_in_notes()
    print("reader-free check: notes that mention the consent statement at all (memory):")
    for name, _ in MODELS:
        k, n = notes[(name, "memory")]
        print("  %-6s %2d of %d" % (name, k, n))
    (a, n1), (b, n2) = notes[("Sonnet", "memory")], notes[("Opus", "memory")]
    print("  Sonnet vs Opus: Fisher p=%.2g" % fisher(a, n1, b, n2))
    worse = [t for t in tests if t["direction"] == "worse"]
    print("more capable model worse (any size): %d of %d cells; significant: %d" % (
        len(worse), len(tests), sum(t["significant"] for t in worse)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
