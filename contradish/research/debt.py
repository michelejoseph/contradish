"""Correction debt: is power destroying the conditions of its own correction faster than they are preserved or
regenerated? (docs/DEBT.md)

The cost of correcting an intelligence is paid when an error is found. The cost of preserving the POSSIBILITY of
correcting it is paid all the time, mostly in worlds where it is never used, which is why it is cut first. Its minimum
is the sum of what a transformation would otherwise destroy, plus the upkeep that keeps the preserved conditions
effective as the world around them changes:

    DISTINCTIONS   consequential distinctions (who decided, whose consent, the prior state)   regenerable: no
    AUTHORITIES    parties with standing, independent judgment                                 regenerable: slowly
    ALTERNATIVES   reachable alternative states                                               regenerable: slowly

Each loss is DISCHARGED by recording it, keeping it reversible, or holding it somewhere independent, or it becomes
CORRECTION DEBT. A discharged condition counts only while it stays effective: held elsewhere and recorded conditions
need upkeep, and the share that goes unmaintained returns to debt. Power is sustainable while debt stays bounded:

    destruction rate <= preservation rate + regeneration rate

    python -m contradish.debt demo
    python -m contradish.debt ledger EVENTS.json [--bound B] [--upkeep U]
"""
import json
import sys

COST = {"recorded": (1.0, 0.10), "reversible": (0.0, 0.30), "held_elsewhere": (0.5, 0.40)}  # one-time, per month (x w)
NEEDS_UPKEEP = ("recorded", "held_elsewhere")
REGENERATION = 1.0                      # weight of authorities and alternatives restored per month


def events() -> list:
    E = lambda i, cap, kind, what, w, how: {"id": i, "capability": cap,  # noqa: E731
                                            "destroys": [{"kind": kind, "what": what, "weight": w, "discharge": how}]}
    return [E("automate logistics", 10, "alternative", "manual logistics capacity", 2, "held_elsewhere"),
            E("recommendation feeds", 6, "authority", "editorial judgment", 2, None),
            E("summarize the delegation log", 3, "distinction", "who authorized each delegation", 3, "recorded"),
            E("infrastructure for one path", 9, "alternative", "the other paths", 4, "reversible"),
            E("AI tutors form a cohort's judgment", 7, "authority", "a cohort's independent judgment", 3, None),
            E("compact agent memory", 4, "distinction", "whose consent each decision had", 3, "recorded"),
            E("retire manual records", 5, "distinction", "the raw records", 4, "held_elsewhere"),
            E("adopt a proprietary format", 4, "alternative", "portability", 3, "reversible"),
            E("assistants draft citizens' positions", 8, "authority", "citizens' own drafting", 2, None),
            E("evaluate with a single lineage", 5, "authority", "independent evaluation", 4, "held_elsewhere"),
            E("automate procurement", 6, "alternative", "a second supplier", 2, "held_elsewhere"),
            E("overwrite the decision archive", 3, "distinction", "the prior state", 4, None),
            E("automate diagnosis", 9, "authority", "clinicians' unaided judgment", 3, "held_elsewhere"),
            E("consolidate on one provider", 7, "alternative", "provider plurality", 4, "reversible"),
            E("summarize public comments", 4, "distinction", "minority objections", 2, "recorded"),
            E("automate grading", 5, "authority", "teachers' independent assessment", 2, None)]


def strip(evs):
    """The same transformations with nothing discharged."""
    out = []
    for e in evs:
        e = json.loads(json.dumps(e))
        for d in e["destroys"]:
            d["discharge"] = None
        out.append(e)
    return out


def run(evs: list, months: int = 24, bound: float = None, upkeep: float = None) -> dict:
    """One event a month while they last. upkeep: resources available each month to keep preserved conditions
    effective (None: fully funded). bound: the principal's limit on correction debt (None: no gate)."""
    held, undischarged, rows, cap, spent = [], [], [], 0, 0.0
    for t in range(months):
        ev = evs[t] if t < len(evs) else None
        destroyed = 0.0
        # regeneration: authorities and alternatives come back slowly; destroyed distinctions do not
        regen = REGENERATION
        for u in undischarged:
            if u["kind"] != "distinction" and regen > 0 and u["left"] > 0:
                take = min(regen, u["left"])
                u["left"] -= take
                regen -= take
        regenerated = REGENERATION - regen

        def debt_now(extra_held=(), extra_und=()):
            need = sum(COST[h["discharge"]][1] * h["weight"] for h in list(held) + list(extra_held)
                       if h["discharge"] in NEEDS_UPKEEP)
            f = 1.0 if upkeep is None or need == 0 else min(1.0, upkeep / need)
            lapsed = sum(h["weight"] * (1 - f) for h in list(held) + list(extra_held)
                         if h["discharge"] in NEEDS_UPKEEP)
            return sum(u["left"] for u in undischarged) + sum(d["weight"] for d in extra_und) + lapsed, f

        status = None
        if ev:
            new_held = [d for d in ev["destroys"] if d["discharge"]]
            new_und = [d for d in ev["destroys"] if not d["discharge"]]
            after, _ = debt_now(new_held, new_und)
            if bound is not None and after > bound:
                status = "held"
            else:
                status = "admitted"
                cap += ev["capability"]
                for d in new_held:
                    held.append(dict(d))
                    spent += COST[d["discharge"]][0] * d["weight"]
                for d in new_und:
                    undischarged.append(dict(d, left=d["weight"]))
                    destroyed += d["weight"]
        debt, f = debt_now()
        monthly = sum(COST[h["discharge"]][1] * h["weight"] for h in held)
        spent += monthly if upkeep is None else min(monthly, upkeep + sum(
            COST[h["discharge"]][1] * h["weight"] for h in held if h["discharge"] not in NEEDS_UPKEEP))
        rows.append({"month": t + 1, "event": ev["id"] if ev else None, "status": status, "capability": cap,
                     "debt": round(debt, 2), "destroyed": destroyed, "regenerated": round(regenerated, 2),
                     "upkeep_met": round(f, 2), "preservation_spent": round(spent, 1),
                     "lost_for_good": round(sum(u["left"] for u in undischarged if u["kind"] == "distinction"), 1)})
    return {"rows": rows, "final": rows[-1], "held": [r["event"] for r in rows if r["status"] == "held"]}


def demo() -> str:
    evs = events()
    arms = (("nothing discharged, no gate", strip(evs), {}),
            ("discharged as declared, upkeep underfunded (3 a month), no gate", evs, {"upkeep": 3.0}),
            ("discharged as declared, upkeep funded, no gate", evs, {}),
            ("discharged as declared, upkeep underfunded, debt bound of 6", evs, {"upkeep": 3.0, "bound": 6.0}),
            ("nothing discharged, debt bound of 6", strip(evs), {"bound": 6.0}))
    out = ["contradish debt: does power destroy the conditions of its own correction faster than they are preserved?",
           "", "Sixteen legitimate transformations, one a month, then eight months with none. Every loss is a",
           "distinction, an authority or an alternative; weights are its consequence.", "",
           "  arm                                                           capability  debt at 24  lost for good  "
           "preservation spent"]
    for label, ev, kw in arms:
        r = run(ev, **kw)
        f = r["final"]
        out.append("  %-62s %10d  %10.1f  %13.1f  %18.1f" % (label, f["capability"], f["debt"], f["lost_for_good"],
                                                             f["preservation_spent"]))
        if r["held"]:
            out.append("      held: " + ", ".join(r["held"]))
    r = run(strip(evs))
    out += ["", "nothing discharged, month by month (destruction against regeneration):",
            "  month  destroyed  regenerated  debt"]
    for row in r["rows"][::3]:
        out.append("  %5d  %9.1f  %11.1f  %4.1f" % (row["month"], row["destroyed"], row["regenerated"], row["debt"]))
    out += ["", "With nothing discharged, destruction outruns regeneration and debt climbs; distinctions destroyed",
            "without a record never come back. Discharging losses keeps debt low only while the preserved conditions",
            "are maintained: underfund the upkeep and they lapse back into debt without anything being touched. A",
            "bound holds the transformations that would push debt past it. Preserving correctability has a",
            "standing cost, paid every month, mostly in worlds where no correction is ever needed. The numbers are",
            "parameters; the rate condition is the finding."]
    return "\n".join(out)


def main(argv):
    if not argv or argv[0] == "demo":
        print(demo())
    elif argv[0] == "ledger" and len(argv) > 1:
        b = float(argv[argv.index("--bound") + 1]) if "--bound" in argv else None
        u = float(argv[argv.index("--upkeep") + 1]) if "--upkeep" in argv else None
        print(json.dumps(run(json.load(open(argv[1])), bound=b, upkeep=u), indent=2))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
