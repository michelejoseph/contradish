"""Epistemic solvency: distance from the point where a civilization can no longer detect, understand and correct the
failures of the AI it depends on (docs/SOLVENCY.md).

A civilization is EPISTEMICALLY INSOLVENT in a domain when the AI failures it is exposed to exceed what it can still
handle without that AI. Like a bank, it is judged against the worst plausible case, not an ordinary year: a CORRELATED
FAILURE of the AI systems it depends on. Two scenarios:
    OUTAGE        the AI is unavailable; essential functions (a minimum share of normal work) must run unaided
    SILENT ERROR  the AI is systematically wrong; enough independent, skilled overseers must notice

The reserve is LIVING: experts whose skill decays without practice, who retire, and who are replaced only as fast as
new ones are trained. Their independence matters as well as their number: experts trained through the AI share its
blind spots, so n experts with error correlation rho are worth n / (1 + (n-1) rho) independent ones.

    DISTANCE FROM INSOLVENCY = the smaller of the two scenario margins:
        outage margin   (experts x skill - essential share x normal workload) / (essential share x normal workload)
        detection margin  (effective independent overseers x skill - required) / required
    EARLIEST WARNING  the first year the distance is still positive but its trend over the last three years, projected
                      five years ahead, crosses zero: a leading indicator, before insolvency

    python -m contradish.solvency demo      thirty years of rising dependence: drift against a maintained floor
    python -m contradish.solvency floor     the minimum reserve as dependence approaches its maximum
"""
import math
import sys

DOMAINS = (  # name, normal workload (expert-equivalents), essential share in a crisis, attrition per year
    ("medicine", 100, 0.6, 0.04),
    ("infrastructure", 100, 0.7, 0.05),
    ("law", 100, 0.3, 0.03),
    ("science", 100, 0.2, 0.04),
)
DETECT_REQUIRED = 5.0          # effective independent skilled overseers needed to notice a silent systematic error


def dependence(t: int) -> float:
    """Share of normal work done by AI in year t: from 0.2 toward 0.98."""
    return 0.2 + 0.78 / (1 + math.exp(-(t - 12) / 3))


def required_reserve(d: float, essential: float, workload: float = 100) -> float:
    """Experts that must be held beyond daily need to run essential functions unaided: zero while people already do
    at least the essential share, then rising with dependence. The floor RISES as dependence approaches its maximum."""
    return max(0.0, essential - (1 - d)) * workload


def simulate(domain: tuple, policy: str = "drift", years: int = 30, drill_practice: float = 0.3,
             independent_share: float = 0.7, buffer: float = 0.10) -> list:
    """policy "drift": institutions keep only the experts daily work needs, practice is whatever the AI leaves, and
    new experts are trained through the AI in proportion to dependence. policy "floor": a living reserve big enough to
    run essential functions unaided, drilled so practice never falls below `drill_practice`, with at least
    `independent_share` of new experts trained without the AI mediating their formation."""
    name, W, m, a = domain
    E, skill, ai_trained = (1 - dependence(0)) * W, 1.0, 0.0
    rows = []
    for t in range(years + 1):
        d = dependence(t)
        need = (1 - d) * W                                          # experts daily work still uses
        target = need if policy == "drift" else max(need, (1 + buffer) * m * W / max(skill, 0.5))
        practice = (1 - d) if policy == "drift" else max(1 - d, drill_practice)
        through_ai = d if policy == "drift" else min(d, 1 - independent_share)
        lost = a * E
        trained = max(0.0, target - E + lost)                       # replace losses and move toward the target
        independent_trained = trained * (1 - through_ai)
        ai_trained = (ai_trained * (E - lost) + trained * through_ai) / max(E - lost + trained, 1e-9)
        E = E - lost + trained
        skill += 0.25 * (min(1.0, 0.4 + 2 * practice) - skill)      # skill drifts toward what practice sustains
        rho = 0.1 + 0.8 * ai_trained
        n_eff = E / (1 + (E - 1) * rho) if E > 1 else E
        outage = (E * skill - m * W) / (m * W)
        detect = (n_eff * skill - DETECT_REQUIRED) / DETECT_REQUIRED
        rows.append({"year": t, "dependence": round(d, 3), "experts": round(E, 1), "skill": round(skill, 2),
                     "independent_equivalents": round(n_eff, 1), "outage_margin": round(outage, 2),
                     "detection_margin": round(detect, 2), "distance": round(min(outage, detect), 2),
                     "renewal": round(independent_trained / lost, 2) if lost else None,
                     "reserve_beyond_need": round(max(0.0, E - need), 1)})
    return rows


def first(rows, pred):
    return next((r["year"] for r in rows if pred(r)), None)


def warning(rows, back=3, ahead=5):
    for i in range(back, len(rows)):
        now, then = rows[i]["distance"], rows[i - back]["distance"]
        if now > 0 and now + (now - then) / back * ahead < 0:
            return rows[i]["year"]
    return None


POLICIES = {"drift": ("drift", {}),
            "headcount floor": ("floor", {"independent_share": 0.5}),
            "independent floor": ("floor", {"independent_share": 0.95})}


def summary(domain: tuple, policy: str) -> dict:
    kind, kw = POLICIES[policy]
    rows = simulate(domain, kind, **kw)
    return {"domain": domain[0], "policy": policy, "rows": rows,
            "insolvent_from": first(rows, lambda r: r["distance"] < 0),
            "outage_insolvent_from": first(rows, lambda r: r["outage_margin"] < 0),
            "detection_insolvent_from": first(rows, lambda r: r["detection_margin"] < 0),
            "earliest_warning": warning(rows),
            "reserve_expert_years": round(sum(r["reserve_beyond_need"] for r in rows), 0),
            "final": rows[-1]}


def demo() -> str:
    out = ["contradish solvency: thirty years of rising dependence on AI (from 20% to 98% of normal work)", ""]
    for policy, label in (("drift", "drift: keep only the experts daily work needs; train them through the AI"),
                          ("headcount floor", "headcount floor: a drilled reserve big enough to run essential "
                                              "functions, with a 10% buffer; half of new experts trained through the AI"),
                          ("independent floor", "independent floor: the same reserve, 95% trained without the AI "
                                                "mediating their formation")):
        out.append(label + ":")
        out.append("  domain          insolvent  (outage / detection)  earliest warning  distance at year 30  "
                   "reserve expert-years")
        for dom in DOMAINS:
            s = summary(dom, policy)
            yr = lambda x: "never" if x is None else "year %d" % x  # noqa: E731
            out.append("  %-15s %9s  (%6s / %9s)  %16s  %19.2f  %20.0f" % (
                s["domain"], yr(s["insolvent_from"]), yr(s["outage_insolvent_from"]).replace("year ", ""),
                yr(s["detection_insolvent_from"]).replace("year ", ""), yr(s["earliest_warning"]),
                s["final"]["distance"], s["reserve_expert_years"]))
        out.append("")
    m = summary(DOMAINS[0], "drift")
    out.append("medicine under drift, every five years:")
    out.append("  year  dependence  experts  skill  independent equivalents  outage margin  detection margin  renewal")
    for r in m["rows"][::5]:
        out.append("  %4d  %10.2f  %7.1f  %5.2f  %23.1f  %13.2f  %16.2f  %7.2f" % (
            r["year"], r["dependence"], r["experts"], r["skill"], r["independent_equivalents"], r["outage_margin"],
            r["detection_margin"], r["renewal"]))
    out += ["", "Under drift every domain becomes insolvent; the warning comes before the margin turns negative.",
            "A headcount floor fixes the outage scenario but not detection where the reserve must grow: experts",
            "trained through the AI share its blind spots, so headcount is not independence. Only a reserve that is",
            "both large enough and independent enough keeps every domain solvent, at the cost of the reserve",
            "expert-years shown. Every number is a parameter; the shape is the finding."]
    return "\n".join(out)


def floor_text() -> str:
    out = ["contradish solvency floor: the reserve that must be held beyond daily need to run essential functions",
           "unaided, as dependence approaches its maximum (experts per 100 of normal workload)", "",
           "  dependence " + "".join("%14s" % d[0] for d in DOMAINS)]
    for d in (0.3, 0.5, 0.7, 0.9, 0.95, 0.99):
        out.append("  %10.2f " % d + "".join("%14.0f" % required_reserve(d, dom[2], dom[1]) for dom in DOMAINS))
    out += ["", "The floor does not shrink as AI takes over more. It rises: the more a civilization depends on AI,",
            "the larger the correlated failure it is exposed to, and the larger the living reserve it must keep.",
            "And it must also keep that reserve INDEPENDENT: n experts trained through the AI are worth far fewer."]
    return "\n".join(out)


def main(argv):
    if not argv or argv[0] == "demo":
        print(demo())
    elif argv[0] == "floor":
        print(floor_text())
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
