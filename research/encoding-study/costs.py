"""Cost estimate for the pilot and each main-study sample size. Standard library only.

    python3 -I costs.py > results/costs.txt

Inputs (change them here; every figure is computed from them):
  - Platform fee on participant rewards: 33.3% academic/non-profit, 42.8% corporate (Prolific pricing page and
    researcher help centre, checked 2026-12-28). VAT may apply to the fee only (shown at 20%).
  - Rewards: session 1 GBP 5.50 (about 32 min), session 2 GBP 4.75 (about 28 min) + GBP 1.00 completion bonus: about
    GBP 10.30/hour, above Prolific's recommended GBP 9/hour (minimum GBP 6/hour). Durations are estimates until the
    pilot measures them; payment then follows the measured median.
  - Day-7 return 0.85, the same figure GO_NOGO.md uses to turn completers into allocations (3 * ceil(n / 0.85)).
  - Starters who stop before allocation: 5% of starters, paid half of session 1 pro rata.
  - Sample sizes: planned values, G7 limits, and the median G7 requirement in the null and effect scenarios read from
    results/oc_pilot.json when it exists.
  - Fixed costs (ranges, stated as assumptions): ethics review GBP 0 at most universities' own boards, or about
    USD 1,800-2,000 at an independent board (two published fee schedules: IPA 2022; Washington State IRB), not
    converted; hosting GBP 0 on institutional servers or GBP 10-20 a month for a small server over about 3 months;
    researcher time 35-60 hours (deployment and dry run 15-25, pilot 5-10, main study 15-25), shown at an illustrative
    GBP 25/hour, which the author should replace with the real rate.
"""
import json
import math
import os

FEE = {"academic": 0.333, "corporate": 0.428}
VAT = 0.20
S1, S2, BONUS = 5.50, 4.75, 1.00
RETURN = 0.85
PRE_STOP, PRE_STOP_PAY = 0.05, 0.5
HOSTING = (0, 60)
STAFF_HOURS, STAFF_RATE = (35, 60), 25
CONTINGENCY = 0.10


def cost(allocated):
    starters = allocated / (1 - PRE_STOP)
    rewards = allocated * S1 + allocated * RETURN * (S2 + BONUS) + (starters - allocated) * S1 * PRE_STOP_PAY
    out = {"allocated": allocated, "rewards": rewards}
    for k, f in FEE.items():
        out[k] = rewards * (1 + f)
        out[k + "_with_vat"] = rewards * (1 + f * (1 + VAT))
    return out


def gbp(x):
    return "£{:,.0f}".format(x)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    sizes = [(92, "σ_UCL = 0.125"), (100, "planned"), (120, "G7 GO cap"), (160, "G7 ceiling")]
    p = os.path.join(here, "results", "oc_pilot.json")
    if os.path.exists(p):
        d = json.load(open(p))["scenarios"]
        sizes.append((int(d["null"]["n_required_from_variance"]["median"]), "median G7 need, simulated null"))
        sizes.append((int(d["impaired_learning"]["n_required_from_variance"]["median"]),
                      "median G7 need, simulated effect"))
    sizes.sort()
    rows = [("Pilot, 30 per arm allocated", 90)] + [("Main, %d completers per arm (%s)" % (n, w),
                                                     3 * math.ceil(n / 0.85)) for n, w in sizes]
    print("| Stage | Allocated | Participant rewards | Total, academic fee | Academic fee + VAT on fee | "
          "Corporate fee + VAT on fee |")
    print("|---|---|---|---|---|---|")
    pilot = cost(90)
    totals = []
    for label, alloc in rows:
        c = cost(alloc)
        print("| %s | %d | %s | %s | %s | %s |" % (label, alloc, gbp(c["rewards"]), gbp(c["academic"]),
                                                 gbp(c["academic_with_vat"]), gbp(c["corporate_with_vat"])))
        if label.startswith("Main"):
            totals.append((label, c))
    c1 = cost(1)
    print("\nPer allocated participant: rewards £%.2f; with academic fee £%.2f.\n" % (c1["rewards"], c1["academic"]))
    print("Totals: pilot plus main, academic fee + VAT on fee, +%d%% contingency on participant costs, plus hosting "
          "(£%d-%d) and researcher time (%d-%d h at an illustrative £%d/h); ethics review excluded:\n" %
          (CONTINGENCY * 100, HOSTING[0], HOSTING[1], STAFF_HOURS[0], STAFF_HOURS[1], STAFF_RATE))
    print("| Path | Participants + contingency | With hosting and researcher time |")
    print("|---|---|---|")
    base = pilot["academic_with_vat"] * (1 + CONTINGENCY)
    lo_extra = HOSTING[0] + STAFF_HOURS[0] * STAFF_RATE
    hi_extra = HOSTING[1] + STAFF_HOURS[1] * STAFF_RATE
    print("| Pilot only | %s | %s–%s |" % (gbp(base), gbp(base + HOSTING[0] + 20 * STAFF_RATE),
                                         gbp(base + HOSTING[1] + 35 * STAFF_RATE)))
    for label, c in totals:
        t = (pilot["academic_with_vat"] + c["academic_with_vat"]) * (1 + CONTINGENCY)
        print("| Pilot + %s | %s | %s–%s |" % (label[6:], gbp(t), gbp(t + lo_extra), gbp(t + hi_extra)))


if __name__ == "__main__":
    main()
