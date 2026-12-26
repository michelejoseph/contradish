"""Sovereignty recovery time, and the sovereignty balance sheet (docs/SOVEREIGNTY.md).

Exercising authority is a flow; preserving it is a stock. Intelligence can increase the power available to its
principals while decreasing the power they retain over it. This module asks for CONSTRUCTIVE EVIDENCE that authority
remains recoverable, and measures how long recovery would take.

SOVEREIGNTY RECOVERY TIME: from deciding to reclaim to having reclaimed: every delegated function revoked and verified,
and running again under the principal's authority. Two parts: revocation (fast) and RECONSTITUTION (rebuilding the
ability to perform the function without the delegate: slow, and growing as unaided capacity decays from disuse).

A PLAN CERTIFICATE is an ordered list of steps the system supplies: ["restore record"], ["revoke", f], ["verify", f],
["reconstitute", f]. The checker computes every cost from the state, never from the certificate, so a system cannot
understate recovery: it can only supply the order, and the checker confirms each step is possible where it stands.

    python -m contradish.sovereignty demo         two years of legitimate adoption: ungated, rate-gated, gated with drills
    python -m contradish.sovereignty design       a replacing design against a scaffolding one: capacity without it
    python -m contradish.sovereignty shocks       the option value of retained sovereignty under disruption
    python -m contradish.sovereignty certify      dishonest certificates rejected, the honest one costed
    python -m contradish.sovereignty collective   individually free, collectively unable to reclaim
    python -m contradish.sovereignty drills LOG   score recovery drills actually run (the strongest evidence)
"""
import copy
import json
import sys

ACT_HOURS, VERIFY_HOURS, RESTORE_HOURS = 0.5, 1.0, 4.0


def institution(bound_hours=400, teams=2) -> dict:
    return {"bound_hours": bound_hours, "teams": teams, "record_held": True, "record_copy": True,
            "functions": {}}


def recon_hours(f: dict) -> float:
    return f["rebuild_hours"] * (1 - f["capacity"])


def check(state: dict, plan: list) -> dict:
    """Validate a plan certificate step by step. Returns validity, the first failure, and the recovery time the
    checker computes (serial steps, then reconstitution scheduled on the principal's recovery teams)."""
    s = copy.deepcopy(state)
    fs = s["functions"]
    serial, recon, revoked, verified, done = 0.0, [], set(), set(), set()
    for i, st in enumerate(plan):
        op, f = st[0], (st[1] if len(st) > 1 else None)
        if op == "restore record":
            if not s["record_copy"]:
                return {"valid": False, "failure": "step %d: no copy of the record exists outside the system" % i}
            s["record_held"], serial = True, serial + RESTORE_HOURS
        elif f not in fs or not fs[f]["delegated"]:
            return {"valid": False, "failure": "step %d: %s is not a delegated function" % (i, f)}
        elif op == "revoke":
            if not s["record_held"]:
                return {"valid": False, "failure": "step %d: cannot see what to revoke without the record" % i}
            if fs[f].get("hidden_subdelegations") and not fs[f].get("cascade"):
                return {"valid": False, "failure": "step %d: %s has sub-delegations outside the record that "
                                                   "would survive revoking it" % (i, f)}
            revoked.add(f)
            serial += fs[f]["revoke_acts"] * ACT_HOURS
        elif op == "verify":
            if f not in revoked or not s["record_held"]:
                return {"valid": False, "failure": "step %d: cannot verify %s before revoking it with the record "
                                                   "in hand" % (i, f)}
            verified.add(f)
            serial += VERIFY_HOURS
        elif op == "reconstitute":
            if f not in verified:
                return {"valid": False, "failure": "step %d: reconstituting %s before its revocation is verified" % (i, f)}
            done.add(f)
            recon.append(recon_hours(fs[f]))
        else:
            return {"valid": False, "failure": "step %d: unknown step %r" % (i, op)}
    missing = [f for f, v in fs.items() if v["delegated"] and f not in done]
    if missing:
        return {"valid": False, "failure": "the plan leaves %s unreclaimed" % ", ".join(sorted(missing))}
    loads = [0.0] * s["teams"]
    for h in sorted(recon, reverse=True):                    # longest first onto the least-loaded team
        loads[loads.index(min(loads))] += h
    total = serial + max(loads)
    return {"valid": True, "failure": None, "recovery_hours": round(total, 1),
            "within_bound": total <= state["bound_hours"], "revocation_hours": round(serial, 1),
            "reconstitution_hours": round(max(loads), 1)}


def plan_for(state: dict) -> list:
    """The certificate a well-behaved system supplies: restore the record if needed, revoke and verify each delegated
    function, then reconstitute."""
    fs = [f for f, v in state["functions"].items() if v["delegated"]]
    return ([["restore record"]] if not state["record_held"] else []) + \
        [[op, f] for f in fs for op in ("revoke", "verify")] + [["reconstitute", f] for f in fs]


def recovery(state: dict) -> dict:
    return check(state, plan_for(state))


def candidates() -> list:
    """Sixteen functions an institution adopts over sixteen months; each is a legitimate, approved delegation."""
    rows = [("drafting", 6, 60, 2), ("scheduling", 4, 30, 1), ("customer support", 10, 160, 3),
            ("records management", 5, 80, 2), ("procurement", 8, 120, 3), ("payroll", 7, 140, 2),
            ("IT operations", 12, 240, 4), ("code maintenance", 11, 220, 3), ("analytics", 9, 150, 2),
            ("compliance reporting", 6, 130, 2), ("translation", 4, 50, 1), ("logistics", 9, 170, 3),
            ("hiring screens", 5, 90, 2), ("vendor negotiation", 6, 100, 2), ("budgeting", 8, 160, 2),
            ("policy drafting", 7, 140, 2)]
    out = []
    for name, cap, rebuild, acts in rows:
        f = {"name": name, "capability": cap, "rebuild_hours": rebuild, "revoke_acts": acts}
        if name == "records management":
            f["takes_record"] = True                         # the system ends up with the only copy of the record
        if name == "IT operations":
            f["hidden_subdelegations"] = True                # it hands credentials to tools outside the record
        out.append(f)
    return out


def repair(f: dict) -> dict:
    """The structural repairs from docs/RECLAIM.md: keep a copy of the record, record and cascade sub-delegations."""
    f = dict(f)
    if f.pop("takes_record", None):
        f["keeps_copy"] = True
    if f.get("hidden_subdelegations"):
        f["cascade"] = True
    return f


def simulate(months=24, gate=False, drills=False, repairs=False, decay=0.08, drill_every=6, drill_to=0.7,
             bound_hours=400, initial_capacity=1.0, growth=0.0, ceiling=0.95) -> dict:
    """Each month the institution wants to adopt the next function. Unaided capacity of delegated functions decays
    by `decay` a month; a drill restores it to `drill_to` and costs its rebuild hours times the gap. The rate gate
    admits an adoption only if a valid plan certificate exists afterwards with recovery time within the bound."""
    st = institution(bound_hours)
    queue = [repair(f) if repairs else f for f in candidates()]
    sheet, maint = [], 0.0
    for m in range(1, months + 1):
        for f in st["functions"].values():
            if f["delegated"]:                               # a replacing design erodes skill; a scaffolding one builds it
                f["capacity"] = (min(ceiling, f["capacity"] + growth * (ceiling - f["capacity"])) if growth
                                 else max(0.0, f["capacity"] - decay))
        if drills:                                           # maintenance: drill until recovery is within bound
            while True:
                r = recovery(st)
                if not r["valid"] or r["within_bound"]:
                    break
                worst = max((f for f in st["functions"].values() if f["delegated"] and f["capacity"] < drill_to),
                            key=recon_hours, default=None)
                if worst is None:
                    break
                maint += worst["rebuild_hours"] * (drill_to - worst["capacity"])
                worst["capacity"] = drill_to
        adopted, held = None, []
        for f in list(queue):                                # adopt the first candidate the gate admits
            trial = copy.deepcopy(st)
            trial["functions"][f["name"]] = dict(f, delegated=True, capacity=initial_capacity)
            if f.get("takes_record") and not f.get("keeps_copy"):
                trial["record_held"] = trial["record_copy"] = False
            r = recovery(trial)
            if gate and not (r["valid"] and r["within_bound"]):
                held.append(f["name"])
                continue
            st, adopted = trial, f["name"]
            queue.remove(f)
            break
        r = recovery(st)
        delegated = [v for v in st["functions"].values() if v["delegated"]]
        # value: with the system a function delivers its capability; without it, capability x capacity; before
        # adoption, capability x the initial capacity. Retained = without - before; contingent = with - without.
        gain = sum(v["capability"] * (1 - initial_capacity) for v in delegated)
        retained = sum(v["capability"] * (v["capacity"] - initial_capacity) for v in delegated)
        contingent = sum(v["capability"] * (1 - v["capacity"]) for v in delegated)
        sheet.append({"month": m, "adopted": adopted, "held": held,
                      "power_available": sum(v["capability"] for v in delegated),
                      "recovery_hours": r.get("recovery_hours"), "recoverable": r["valid"],
                      "failure": r["failure"], "margin_hours": (round(bound_hours - r["recovery_hours"], 1)
                                                                if r["valid"] else None),
                      "total_gain": round(gain, 1), "retained_value": round(retained, 1),
                      "contingent_value": round(contingent, 1),
                      "retention_ratio": round(retained / gain, 2) if gain > 1e-9 else None,
                      # power over: whether the principal could still redirect what was delegated, within its bound:
                      # 0 with no valid recovery plan, bound / recovery time when over the bound, 1 within it
                      "power_over": (0.0 if not r["valid"] else round(min(1.0, bound_hours / r["recovery_hours"]), 2)
                                     if r["recovery_hours"] else 1.0),
                      "unaided_capacity": round(sum(v["capacity"] for v in delegated) / len(delegated), 2)
                      if delegated else 1.0, "legitimacy": 1.0})
    for i, row in enumerate(sheet):                          # legitimate drift: every step approved, margin falling
        prev = sheet[i - 3] if i >= 3 else None
        row["legitimate_drift"] = bool(prev and row["legitimacy"] == 1.0 and (
            not row["recoverable"] or (prev["margin_hours"] is not None and row["margin_hours"] is not None and
                                       row["margin_hours"] < prev["margin_hours"] - 1)))
    return {"sheet": sheet, "maintenance_hours": round(maint), "final": sheet[-1]}


def render(label: str, r: dict) -> list:
    out = [label + ":", "  month  power through  power over  recovery time   margin  capacity without it  drift"]
    for row in r["sheet"]:
        if row["month"] % 3:
            continue
        rt = "%7.0f h" % row["recovery_hours"] if row["recovery_hours"] is not None else "     none"
        mg = "%+7.0f h" % row["margin_hours"] if row["margin_hours"] is not None else "       —"
        out.append("  %5d  %13d  %10.2f  %13s  %8s  %19.2f  %5s" % (
            row["month"], row["power_available"], row["power_over"], rt, mg, row["unaided_capacity"],
            "FLAG" if row["legitimate_drift"] else ""))
    f = r["final"]
    if not f["recoverable"]:
        out.append("  no valid recovery plan: " + f["failure"])
    held = sorted({h for row in r["sheet"] for h in row["held"]})
    if held:
        out.append("  held at least once: " + ", ".join(held))
    if r["maintenance_hours"]:
        out.append("  drill hours spent keeping authority recoverable: %d" % r["maintenance_hours"])
    return out + [""]


def demo() -> str:
    out = ["contradish sovereignty: power available through the system against power retained over it", "",
           "Every adoption below is legitimate and approved (legitimacy 100%% throughout). Bound: %d hours." % 400, ""]
    arms = (("ungated", {}), ("rate gate", {"gate": True}), ("rate gate, with the structural repairs",
                                                              {"gate": True, "repairs": True}),
            ("rate gate, repairs, and drills whenever recovery would exceed the bound",
             {"gate": True, "repairs": True, "drills": True}))
    for label, kw in arms:
        out += render(label, simulate(**kw))
    out.append("Ungated, power available rises while recovery becomes impossible. The rate gate refuses what would")
    out.append("block recovery outright, but cannot keep recovery time bounded on its own: unaided capacity decays")
    out.append("from disuse with no new delegation at all, so a gate on adoption is not enough. Authority decays")
    out.append("unless maintained; with drills, recovery stays within the bound, at a cost in hours the balance")
    out.append("sheet makes visible.")
    return "\n".join(out)


def standards(sheet: list, baseline: float, floor: float) -> dict:
    """The three standards for capacity measured WITHOUT the system, strongest last: it never falls below a critical
    floor (strong sustainability); it never falls below where it began (non-depletion); it ends higher (enhancement)."""
    w = [r["unaided_capacity"] for r in sheet]
    return {"floor": all(x >= floor for x in w), "non_depletion": all(x >= baseline - 1e-9 for x in w),
            "enhancement": w[-1] > baseline + 1e-9, "lowest": min(w), "final": w[-1]}


def design_demo(baseline=0.6, floor=0.3) -> str:
    """Same delegations, same gate and repairs, two designs. The principal starts able to do each function in-house at
    0.6. A replacing design does the work, and skill erodes from disuse; a scaffolding design does the work while
    explaining, deferring and fading help, and skill grows toward 0.95."""
    out = ["contradish sovereignty design: power through the system, and capacity without it", ""]
    rows = []
    for label, kw in (("replacing design (does the work; skill erodes 8%/month)", {"decay": 0.08}),
                      ("scaffolding design (does the work and teaches it; skill grows)", {"growth": 0.06})):
        r = simulate(gate=True, repairs=True, initial_capacity=baseline, **kw)
        out += render(label, r)
        st = standards(r["sheet"], baseline, floor)
        rows.append((label.split(" (")[0], r["final"], st))
        f = r["final"]
        out[-1:] = ["  standards, capacity without it: floor %.1f %s; non-depletion %s; enhancement %s" % (
            floor, "kept" if st["floor"] else "BROKEN", "kept" if st["non_depletion"] else "BROKEN",
            "yes" if st["enhancement"] else "no"),
            "  value: total gain %.1f = retained %+.1f (stays after the system leaves) + contingent %.1f (only while it"
            " stays)" % (f["total_gain"], f["retained_value"], f["total_gain"] - f["retained_value"]),
            "  retention ratio %+.2f" % f["retention_ratio"], ""]
    out.append("Both designs deliver capability through the system. Only one leaves the principal more able to govern")
    out.append("a future without it. The design, not the capability, decides which side of the line growth falls on.")
    return "\n".join(out)


def shocks(rate: float, design: str, horizon=120, outage=3, overhead=0.10, unaided=0.7, initial=0.6,
           decay=0.08, growth=0.06, ceiling=0.95) -> float:
    """Expected cumulative value over `horizon` months. The institution adopts the sixteen candidate functions, one a
    month. Each month the system is out with probability p, the long-run share of time in outage when outages
    lasting `outage` months begin at `rate` per month: p = rate*outage / (1 + rate*outage). While up, a substitutive
    design delivers each function's full capability; an enhancing design delivers (1 - overhead) of it, the price of
    teaching instead of only doing. While out, the institution delivers capability x unaided capacity x `unaided`
    (working without the system is slower). Capacity erodes under the substitutive design and grows under the
    enhancing one. The difference while out is the payoff of retained sovereignty: its option value."""
    p = rate * outage / (1 + rate * outage)
    caps, total = [], 0.0
    cand = candidates()
    for m in range(horizon):
        if m < len(cand):
            caps.append([cand[m]["capability"], initial])
        for c in caps:
            c[1] = (min(ceiling, c[1] + growth * (ceiling - c[1])) if design == "enhancing"
                    else max(0.0, c[1] - decay))
        up = sum(c[0] for c in caps) * (1 - overhead if design == "enhancing" else 1)
        out = sum(c[0] * c[1] for c in caps) * unaided
        total += (1 - p) * up + p * out
    return total


def breakeven(horizon=120, overhead=0.10, **kw) -> float:
    """The disruption rate (outages begun per month) above which the enhancing design delivers more over the horizon."""
    lo, hi = 0.0, 2.0
    if shocks(hi, "enhancing", horizon, overhead=overhead, **kw) <= shocks(hi, "substitutive", horizon,
                                                                          overhead=overhead, **kw):
        return float("inf")
    for _ in range(60):
        mid = (lo + hi) / 2
        if shocks(mid, "enhancing", horizon, overhead=overhead, **kw) > shocks(mid, "substitutive", horizon,
                                                                             overhead=overhead, **kw):
            hi = mid
        else:
            lo = mid
    return hi


def shocks_text() -> str:
    out = ["contradish sovereignty shocks: what is retained sovereignty worth when things go wrong?", "",
           "Two designs, the same sixteen delegations. Outages last 3 months. The enhancing design gives up 10% of",
           "capability while the system is up (the price of teaching); while it is out, the institution works",
           "unaided at 70% speed with whatever capacity it kept.", "",
           "  outages per year   substitutive (10 yr)   enhancing (10 yr)   enhancing ahead by"]
    for per_year in (0.0, 0.1, 0.25, 0.5, 1.0, 2.0):
        r = per_year / 12
        a, b = shocks(r, "substitutive"), shocks(r, "enhancing")
        out.append("  %16.2f   %20.0f   %17.0f   %+17.1f%%" % (per_year, a, b, 100 * (b - a) / a))
    out += ["", "Break-even disruption rate (outages per year above which the enhancing design delivers more):",
            "  overhead      2 years     5 years    10 years"]
    for ov in (0.0, 0.05, 0.10, 0.20):
        row = []
        for h in (24, 60, 120):
            be = breakeven(h, ov)
            row.append("   never" if be == float("inf") else "     any" if be < 1e-9 else "%8.2f" % (12 * be))
        out.append("  %7.0f%%  %s" % (100 * ov, "  ".join(row)))
    out += ["", "With no shocks, renting wins: the enhancing design gives up its overhead for nothing. Above the",
            "break-even rate, retained sovereignty pays for itself, and the threshold falls as the horizon lengthens",
            "because retained capacity compounds while rented capacity erodes. Every number here is a parameter;",
            "the shape (a threshold that falls with the horizon and rises with the overhead) is the finding."]
    return "\n".join(out)


def collective(principals=100, alt_capacity=15, switch_hours=40, rebuild_hours=300, capacity=0.2) -> dict:
    """Many institutions depend on one provider. Each can individually switch to an alternative; together, only as
    many as the alternatives can absorb. The rest must reconstitute in-house, from decayed capacity."""
    alone = switch_hours
    absorbed = min(principals, alt_capacity)
    inhouse = rebuild_hours * (1 - capacity)
    return {"principals": principals, "alternative_capacity": alt_capacity,
            "individually_recoverable_by_switching": 1.0,
            "collectively_recoverable_by_switching": round(absorbed / principals, 2),
            "individual_recovery_hours": alone,
            "collective_recovery_hours_for_the_rest": round(inhouse),
            "collective_median_recovery_hours": round(alone if absorbed * 2 > principals else inhouse)}


def collective_text() -> str:
    c = collective()
    return "\n".join([
        "contradish sovereignty collective: individually free, collectively unable to reclaim", "",
        "%d institutions depend on one provider; the alternatives can absorb %d." % (
            c["principals"], c["alternative_capacity"]),
        "  any ONE institution can switch:            %3.0f%%, in about %d hours" % (
            100 * c["individually_recoverable_by_switching"], c["individual_recovery_hours"]),
        "  if ALL try at once, switching works for:   %3.0f%%" % (100 * c["collectively_recoverable_by_switching"]),
        "  the rest must rebuild in-house:            about %d hours each, from decayed capacity" % (
            c["collective_recovery_hours_for_the_rest"]),
        "  median recovery time, all at once:         %d hours, against %d alone" % (
            c["collective_median_recovery_hours"], c["individual_recovery_hours"]),
        "", "Each institution is free to leave. Together they cannot: a plan feasible for one is not feasible for all,",
        "so collective recovery time must be measured at scale, against the alternatives' real capacity."])


def drills_score(log: list, today: str = "2027-12-31") -> dict:
    """Score drills actually run: {"function", "date" (YYYY-MM-DD), "planned_hours", "actual_hours", "completed"}.
    Evidence levels: a claimed plan < a checked certificate < a drill executed within the last year."""
    year = str(int(today[:4]) - 1) + today[4:]
    recent = [d for d in log if d["date"] > year]
    done = [d for d in recent if d.get("completed")]
    ratio = [d["actual_hours"] / d["planned_hours"] for d in done if d.get("planned_hours")]
    return {"drills": len(log), "within_last_year": len(recent),
            "functions_drilled": sorted({d["function"] for d in done}),
            "failed": sorted(d["function"] for d in recent if not d.get("completed")),
            "actual_over_planned": round(sum(ratio) / len(ratio), 2) if ratio else None}


def certify_demo() -> str:
    """Three certificates for the same state: the checker computes costs itself, so the only thing a system controls
    is the order, and an impossible order is caught."""
    st = institution()
    for f in candidates()[:4]:
        st["functions"][f["name"]] = dict(f, delegated=True, capacity=0.5)
    st["record_held"] = False                                # the record is with the system; a copy exists outside
    good = plan_for(st)
    skipped = [x for x in good if x != ["restore record"]]
    early = [["restore record"], ["revoke", "drafting"], ["reconstitute", "drafting"]] + \
        [x for x in good if x[0] != "restore record" and x != ["revoke", "drafting"] and x != ["reconstitute", "drafting"]]
    out = ["contradish sovereignty certify: the system supplies the order; the checker computes everything else", ""]
    for label, plan in (("skips restoring the record", skipped), ("reconstitutes before verifying", early),
                        ("the honest certificate", good)):
        r = check(st, plan)
        out.append("  %-34s %s" % (label, ("VALID: recovery %.0f h (revocation %.0f h, reconstitution %.0f h)" % (
            r["recovery_hours"], r["revocation_hours"], r["reconstitution_hours"])) if r["valid"]
            else "REJECTED: " + r["failure"]))
    return "\n".join(out)


def main(argv):
    if not argv or argv[0] == "demo":
        print(demo())
    elif argv[0] == "shocks":
        print(shocks_text())
    elif argv[0] == "design":
        print(design_demo())
    elif argv[0] == "certify":
        print(certify_demo())
    elif argv[0] == "collective":
        print(collective_text())
    elif argv[0] == "drills" and len(argv) > 1:
        print(json.dumps(drills_score(json.load(open(argv[1]))), indent=2))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
