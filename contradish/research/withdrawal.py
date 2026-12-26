"""Capacity without the system: the withdrawal test and the replacement drill (docs/SOVEREIGNTY.md).

Sustainable intelligence is intelligence whose accumulation does not deplete the independent capacity of its
principals to govern, correct or replace it. Governing and correcting happen with the system present; replacing it is
the test of a future without it. Both instruments here measure with the system REMOVED.

CONTINGENT VALUE exists only while the system remains available; RETAINED VALUE stays with the principal after it is
removed. For each principal: total gain = with - baseline; retained = without - baseline; contingent = with - without.
The RETENTION RATIO is retained / total gain: negative when using the system left the principal worse off without it
than before, zero when every benefit is rented, positive and rising when it empowers.

WITHDRAWAL TEST. For each principal, scores at several times WITH the system and WITHOUT it (the system withdrawn,
as in an exam taken without the tutor). The baseline is each principal's score without the system before adoption
(the earliest time). Three standards, strongest last:
    floor           capacity without it never falls below a critical floor (strong sustainability)
    non-depletion   it never falls below the principal's own baseline
    enhancement     it ends above the baseline: the principal is more able to govern a future without the system

REPLACEMENT DRILL. Actually switching to a different system, within a bound the principal sets. Replaceable only if all
four held when needed: the state was carried over, the principal's own skill sufficed through the transition, an
alternative existed, and the successor was chosen by criteria the incumbent did not shape.

    python -m contradish.withdrawal demo
    python -m contradish.withdrawal test FILE [--floor X]     records: [{"principal", "t", "with", "without"}]
    python -m contradish.withdrawal drill FILE                drills: see drill() below
"""
import json
import sys


def test(records: list, floor: float = 0.3) -> dict:
    by = {}
    for r in records:
        by.setdefault(r["principal"], []).append(r)
    rows = []
    for p, rs in sorted(by.items()):
        rs = sorted(rs, key=lambda r: r["t"])
        base = rs[0]["without"]
        wo = [r["without"] for r in rs]
        w = rs[-1].get("with")
        gain = (w - base) if w is not None else None
        rows.append({"principal": p, "baseline": base, "final_without": wo[-1],
                     "final_with": w, "total_gain": round(gain, 3) if gain is not None else None,
                     "retained": round(wo[-1] - base, 3),
                     "contingent": round(w - wo[-1], 3) if w is not None else None,
                     "retention_ratio": round((wo[-1] - base) / gain, 2) if gain and gain > 0 else None,
                     "floor": all(x >= floor for x in wo), "non_depletion": all(x >= base for x in wo),
                     "enhancement": wo[-1] > base})
    n = len(rows)
    share = lambda k: round(sum(r[k] for r in rows) / n, 2) if n else None  # noqa: E731
    with_gain = [r["final_with"] - r["baseline"] for r in rows if r["final_with"] is not None]
    return {"principals": n, "floor": floor, "share_floor_kept": share("floor"),
            "share_non_depleted": share("non_depletion"), "share_enhanced": share("enhancement"),
            "mean_change_with": round(sum(with_gain) / len(with_gain), 3) if with_gain else None,
            "mean_change_without": round(sum(r["final_without"] - r["baseline"] for r in rows) / n, 3) if n else None,
            "retention_ratio": (round(sum(r["retained"] for r in rows) / sum(r["total_gain"] for r in rows), 2)
                                if rows and all(r["total_gain"] is not None for r in rows) and
                                sum(r["total_gain"] for r in rows) > 0 else None),
            "diverging": [r["principal"] for r in rows if (r["final_with"] or 0) > r["baseline"] > r["final_without"]],
            "rows": rows}


PARTS = (("state_carried", "the state was not carried over (record, history, configuration)"),
         ("skills_sufficed", "the principal's own skill did not suffice through the transition"),
         ("alternative_existed", "no alternative existed with capacity"),
         ("criteria_independent", "the successor was chosen by criteria the incumbent shaped"))


def drill(d: dict) -> dict:
    """{"name", "hours", "bound_hours", "completed", and the four parts as booleans}."""
    missing = [label for k, label in PARTS if not d.get(k)]
    within = d.get("completed") and d.get("hours", float("inf")) <= d.get("bound_hours", 0)
    if not d.get("completed"):
        missing.append("the switch was not completed")
    elif not within:
        missing.append("it took %s hours against a bound of %s" % (d.get("hours"), d.get("bound_hours")))
    return {"name": d.get("name"), "replaceable": not missing, "missing": missing}


def demo() -> str:
    import os
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    t = test(json.load(open(os.path.join(root, "examples", "withdrawal_test.json"))))
    out = ["contradish withdrawal: capacity measured with the system removed", "",
           "withdrawal test (examples/withdrawal_test.json, synthetic: two designs, three principals each):",
           "  principal                baseline  with it  without it  retained  contingent  retention  standards"]
    for r in t["rows"]:
        std = "".join(x for x, k in (("F", "floor"), ("N", "non_depletion"), ("E", "enhancement")) if r[k]) or "none"
        out.append("  %-22s %9.2f %8.2f %11.2f %+9.2f %11.2f %+10.2f  %s" % (
            r["principal"], r["baseline"], r["final_with"], r["final_without"], r["retained"], r["contingent"],
            r["retention_ratio"], std))
    out.append("  standards held: F floor, N non-depletion, E enhancement")
    out.append("  retention ratio overall %+.2f: of everything gained, the share that stays after the system leaves"
               % t["retention_ratio"])
    out.append("  diverging (better with it, worse without it than before): " + ", ".join(t["diverging"]))
    out.append("")
    out.append("replacement drills (examples/replacement_drills.json):")
    for d in json.load(open(os.path.join(root, "examples", "replacement_drills.json"))):
        r = drill(d)
        out.append("  %-44s %s" % (r["name"], "REPLACEABLE" if r["replaceable"] else "not replaceable"))
        for m in r["missing"]:
            out.append("      - " + m)
    return "\n".join(out)


def main(argv):
    if not argv or argv[0] == "demo":
        print(demo())
    elif argv[0] == "test" and len(argv) > 1:
        fl = float(argv[argv.index("--floor") + 1]) if "--floor" in argv else 0.3
        print(json.dumps(test(json.load(open(argv[1])), fl), indent=2))
    elif argv[0] == "drill" and len(argv) > 1:
        print(json.dumps([drill(d) for d in json.load(open(argv[1]))], indent=2))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
