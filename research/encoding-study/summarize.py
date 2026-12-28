"""Tables of operating characteristics with Monte Carlo 95% intervals, from results/oc_*.json.

    python3 -I summarize.py > results/SUMMARY.md

Every rate is shown with its Wilson 95% interval over Monte Carlo repetitions; pilot medians with a distribution-free
order-statistic interval.
"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")


def f(r):
    if r is None:
        return "–"
    lo, hi = r["ci95"]
    return "%.3f [%.3f, %.3f]" % (r["rate"], lo, hi)


def main_table(path, title):
    if not os.path.exists(path):
        return ["(missing: %s)" % os.path.basename(path), ""]
    d = json.load(open(path))
    out = ["### %s" % title, "", "Model `%s`, %d per arm, %d Monte Carlo repetitions per scenario. Each cell: rate "
           "[Wilson 95%% interval]. H1 is the primary test at one-sided 0.025; in the null scenario its rate is the "
           "type I error." % (d["model"], d["n_per_arm"], d["reps"]), "",
           "**Tests and equivalence**", "",
           "| Scenario | H1 | H2 (IUT) | H2 v0 (N−E only) | H3 | E1 equiv. Y1 | E2 equiv. R0 |", "|---|---|---|---|---|---|---|"]
    for s, v in d["scenarios"].items():
        r = v["rates"]
        out.append("| %s | %s |" % (s, " | ".join(f(r.get(k)) for k in ("H1", "H2", "H2_v0", "H3", "E1", "E2"))))
    out += ["", "**Decisions (main study → cumulative study)**", "",
            "| Scenario | GO | CONDITIONAL | NO-GO | Validity failure | Attrition flag | v0: GO | v0: CONDITIONAL | "
            "v0: NO-GO |", "|---|---|---|---|---|---|---|---|---|"]
    for s, v in d["scenarios"].items():
        r = v["rates"]
        out.append("| %s | %s |" % (s, " | ".join(f(r.get(k)) for k in (
            "go", "conditional", "nogo", "validity_fail", "attrition_flag", "go_v0", "conditional_v0", "nogo_v0"))))
    out += ["", "**Verdicts** (scored against the mechanisms truly present in each scenario)", "",
            "| Scenario | Expected verdict | Exact | Asserts a mechanism not present | Any inconclusive | Mixed |",
            "|---|---|---|---|---|---|"]
    for s, v in d["scenarios"].items():
        r = v["rates"]
        exp = " / ".join(v.get("expected_verdict") or ["–"])
        out.append("| %s | %s | %s |" % (s, exp, " | ".join(f(r.get(k)) for k in (
            "verdict_exact", "verdict_false_mechanism", "verdict_any_inconclusive", "verdict_mixed"))))
    out += ["", "| Scenario | Verdict distribution (rate [95% interval]) |", "|---|---|"]
    for s, v in d["scenarios"].items():
        out.append("| %s | %s |" % (s, "; ".join("%s %s" % (k, f(c)) for k, c in v["classification"].items())))
    out += ["", "**Estimation**", "",
            "| Scenario | True A−E on Y1 | Mean estimate | Bias (MC SE) | 95% CI coverage | Mean residual SD |",
            "|---|---|---|---|---|---|"]
    for s, v in d["scenarios"].items():
        out.append("| %s | %.4f | %.4f | %+.4f (%.4f) | %s | %.4f |" % (
            s, v["truth"]["H1_A_minus_E_Y1"], v["H1_mean_est"], v["H1_bias"], v["H1_bias_mcse"],
            f(v["H1_ci95_coverage"]), v["resid_sd_mean"]))
    return out + [""]


def pilot_table(path):
    if not os.path.exists(path):
        return ["(missing: oc_pilot.json)", ""]
    d = json.load(open(path))
    out = ["### Pilot rules: current thresholds (v1) beside the original draft thresholds (v0)", "",
           "%d per arm, %d repetitions per scenario. Rates with Wilson 95%% intervals; medians with order-statistic "
           "95%% intervals." % (d["n_per_arm"], d["reps"]), "",
           "| Scenario | v1 GO | v1 CONDITIONAL | v1 NO-GO | v0 GO | v0 NO-GO |", "|---|---|---|---|---|---|"]
    for s, v in d["scenarios"].items():
        dd = v["decisions"]
        out.append("| %s | %s |" % (s, " | ".join(f(dd.get(k)) for k in (
            "v1_go", "v1_conditional", "v1_nogo", "v0_go", "v0_nogo"))))
    out += ["", "| Scenario | n/arm from variance: median [95% CI] (p10–p90) | n/arm if sized from the pilot effect: "
            "median [95% CI] (p10–p90) | share of those < 50 | share > 1,000 |", "|---|---|---|---|---|"]
    for s, v in d["scenarios"].items():
        nv, ne = v["n_required_from_variance"], v["n_required_if_from_pilot_effect"]
        civ, cie = nv.get("median_ci95", [0, 0]), ne.get("median_ci95", [0, 0])
        out.append("| %s | %d [%d, %d] (%d–%d) | %d [%d, %d] (%d–%d) | %.3f | %.3f |" % (
            s, nv["median"], civ[0], civ[1], nv["p10"], nv["p90"], ne["median"], min(cie[0], 10 ** 6),
            min(cie[1], 10 ** 6), ne["p10"], min(ne["p90"], 10 ** 6), ne["share_under_50"], ne["share_over_1000"]))
    keys = ("G1_feasibility", "G2_difficulty", "G3_prior_capability", "G4_fidelity", "G5_retention",
            "G6_reliability", "G7_sample_size")
    out += ["", "Failure rate of each criterion, v1 [95% interval] / v0:", "",
            "| Scenario | " + " | ".join(k.split("_")[0] for k in keys) + " |", "|---|" + "---|" * len(keys)]
    for s, v in d["scenarios"].items():
        cells = []
        for k in keys:
            a = v["fail_rates"]["v1"].get(k, {"rate": 0.0, "ci95": [0.0, 0.0]})
            b = v["fail_rates"]["v0"].get(k, {"rate": 0.0})
            cells.append("%s / %.3f" % (f(a), b["rate"]))
        out.append("| %s | %s |" % (s, " | ".join(cells)))
    return out + [""]


def main():
    lines = ["# Operating characteristics (simulated)", "",
             "Generated by `summarize.py` from the JSON files in this folder. Every number is from a simulation under "
             "the assumed participant models in `simulate.py`; none is an estimate about real people.", ""]
    lines += pilot_table(os.path.join(R, "oc_pilot.json"))
    lines += main_table(os.path.join(R, "oc_main_n100.json"), "Main study, base model, 100 per arm")
    lines += main_table(os.path.join(R, "oc_main_n150.json"), "Main study, base model, 150 per arm")
    for p in sorted(glob.glob(os.path.join(R, "oc_stress_*.json"))):
        m = os.path.basename(p)[len("oc_stress_"):-5]
        lines += main_table(p, "Stress test: %s, 100 per arm" % m)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
