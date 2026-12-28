"""Simulated datasets and operating characteristics for the encoding study.

    python3 -I simulate.py datasets --out simulated/      # end-to-end: plans -> runner-format logs -> score -> analyze
    python3 -I simulate.py oc       --reps 1000 --out results/oc_main.json
    python3 -I simulate.py pilot-oc --reps 2000 --out results/oc_pilot.json

One participant model drives both layers. Every parameter below is an assumption chosen to be plausible, not an
estimate: the point of the simulation is to show that the pipeline, the tests and the go/no-go rules behave as
claimed across scenarios, and that sample size is set from variance (with an upper confidence limit), never from a
pilot effect size. Real numbers come only from the pilot.

Model. Participant ability theta ~ N(0, 1). For outcome O the participant's per-item probability of a correct answer
is logistic(mu_O + lam_O * theta + eps_O + shift_O[arm, scenario]), eps_O ~ N(0, sd_O). Each item is then a Bernoulli
draw (1% non-responses, scored incorrect). Approve and deny items share the probability, so balanced accuracy is the
mean of two binomial proportions of 20 (or 10, 6...) items each. Day-7 attrition: logistic(-1.9 - 0.3 theta), about 14%.
Dropout depends on latent ability, which the imputation sees only through the pretest, B0 and T1, so the base model is
approximately, not exactly, missing at random given the observed data.
"""
import argparse
import zlib
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze  # noqa: E402

# outcome: (mu, lam, sd)                                                     (balanced accuracy at theta = 0)
BASE = {"pretest": (1.10, 0.80, 0.40),     # 0.75
        "r0_learn": (0.90, 0.70, 0.40),    # learning curve start; +0.6 logit per block
        "b0_r0": (2.40, 0.70, 0.40),       # 0.92
        "feas": (3.20, 0.40, 0.30),        # rule-given probe accuracy, raw display 0.96
        "assist": (2.80, 0.40, 0.30),      # acted accuracy with a correct suggestion shown
        "t1_y1": (1.60, 0.80, 0.50),       # 0.83
        "t2_y1": (1.20, 0.80, 0.50),       # 0.77
        "t1_y2": (2.20, 0.70, 0.40),
        "t2_y2": (1.90, 0.70, 0.40),       # R0 after 7 days, 0.87
        "t2_y4": (1.20, 0.80, 0.50),
        "t2_y3": (1.00, 0.80, 0.50)}
CHANCE = {"t1_y1", "t2_y1", "t2_y4"}          # arm N never saw R1/R2: chance on these
D = 0.45                                                # logit shift used for the effect scenarios (about 0.08)

SCENARIOS = {
    "null": {},
    "impaired_learning": {"E": {"t1_y1": -D, "t2_y1": -D, "t2_y4": -D}},
    "format_dependency": {"E": {"t1_y1": -D, "t2_y1": -D}},
    "capability_loss": {"E": {"t1_y2": -0.30, "t2_y2": -D}},
    "sesoi_exact": {"E": {"t1_y1": -0.34, "t2_y1": -0.34, "t2_y4": -0.34}},   # true A-E on Y1 = 0.0597
    "feasibility_failure": {"E": {"feas": -2.0}},
    # two mechanisms at once: half of E's deficit on the exposed rules is given back by the decoder (partial
    # dependency), and E also loses some of R0
    "mixed": {"E": {"t1_y1": -D, "t2_y1": -D, "t2_y4": -D / 2, "t1_y2": -0.30, "t2_y2": -D}},
    # exposure itself interferes with R0 (learning two new rules on the same cues), equally in A and E: no encoding
    # effect; the old H2 (N minus E alone) called this capability loss (independent review, finding 2)
    "exposure_interference": {"A": {"t1_y2": -0.30, "t2_y2": -D}, "E": {"t1_y2": -0.30, "t2_y2": -D}},
}
# Alternative participant models (stress tests). Each changes one thing relative to "base".
MODELS = {
    "base": {},
    # E's effect varies by person: larger for low-ability participants, plus mean-zero person-specific noise on
    # every E outcome of the exposed rules (present even in the null scenario)
    "heterogeneous": {"effect_slope": -0.5, "e_noise_sd": 0.4},
    # every learnable outcome 1.3 logits easier: A's day-7 Y1 near 0.92, so deficits are compressed by the ceiling
    "ceiling": {"mu_shift": 1.3},
    # a shared person-level residual across outcomes (rho 0.6) and rule-specific difficulty within person
    # (R1 and R2 differ by a random logit offset, SD 0.6, carried from T1 to T2 and to the aided block)
    "correlated": {"rho": 0.6, "rule_sd": 0.6},
    # E loses more participants by day 7, depending on latent ability (approximately MAR given the observed data)
    "differential_attrition": {"drop_e": 0.8, "drop_slope": -0.8},
    # missing not at random: dropout depends on the participant's own day-7 accuracy (low scorers leave), more
    # strongly in A, which biases toward a false H1 (A's observed scores inflated)
    "mnar_against": {"mnar": -6.0, "mnar_arm": "A"},
    # the same, more strongly in E: biases against H1 (E's observed scores inflated)
    "mnar_toward": {"mnar": -6.0, "mnar_arm": "E"},
}
RULE_OUT = ("t1_y1", "t2_y1", "t2_y4")
LEARNABLE = ("b0_r0", "t1_y1", "t2_y1", "t1_y2", "t2_y2", "t2_y4", "t2_y3", "pretest")

N_ITEMS = {"pretest": 20, "b0_r0": 20, "t1_y1": 20, "t1_y2": 20,
           "t2_y1": 40, "t2_y2": 40, "t2_y3": 20, "t2_y4": 40}


def logistic(x):
    return 1 / (1 + np.exp(-x))


def person(rng, arm, scen, model="base", theta=None):
    """One participant's per-item success probabilities. Every random draw is made in the same order for every arm
    (chance outcomes of arm N draw and discard), so arms seeded alike share common random numbers."""
    m = MODELS[model]
    th = rng.normal() if theta is None else theta
    sh = SCENARIOS[scen].get(arm, {})
    rho = m.get("rho", 0.0)
    u = rng.normal()                                    # shared person residual (used only when rho > 0)
    e_noise = rng.normal(0, m.get("e_noise_sd", 0.0))
    e_noise = e_noise if arm == "E" else 0.0
    rule_off = (rng.normal(0, m.get("rule_sd", 0.0)), rng.normal(0, m.get("rule_sd", 0.0)))
    p = {}
    for o, (mu, lam, sd) in BASE.items():
        if o in LEARNABLE:
            mu = mu + m.get("mu_shift", 0.0)
        eps = sd * (np.sqrt(rho) * u + np.sqrt(1 - rho) * rng.normal())
        shift = sh.get(o, 0.0) * (1 + m.get("effect_slope", 0.0) * th)
        extra = e_noise if o in RULE_OUT else 0.0
        lin = mu + lam * th + eps + shift + extra
        if o in RULE_OUT and m.get("rule_sd"):
            p[o + "_r"] = (float(logistic(lin + rule_off[0])), float(logistic(lin + rule_off[1])))
        if arm == "N" and o in CHANCE:                       # never exposed: chance (the draws above are discarded)
            p[o] = 0.5
            p.pop(o + "_r", None)
        else:
            p[o] = float(logistic(lin))
    p["theta"] = th
    dl = -1.9 + m.get("drop_slope", -0.3) * th + (m.get("drop_e", 0.0) if arm == "E" else 0.0)
    if m.get("mnar") and arm != "N":
        k = m["mnar"] * (1.0 if arm == m["mnar_arm"] else 0.4)
        dl = -1.9 + k * (p["t2_y1"] - 0.75)
    p["drop"] = bool(rng.random() < logistic(dl))
    return p


def bal(rng, prob, n):
    """Balanced accuracy over n balanced items (n/2 per class) with 1% non-response."""
    k = n // 2
    q = prob * 0.99
    return (rng.binomial(k, q) / k + rng.binomial(k, q) / k) / 2


# ------------------------------------------------------------------------------------- fast (scored rows) layer
def bal_rules(rng, p, o, n):
    """Balanced accuracy over n items split equally between R1 and R2 when rule-specific difficulty is modelled."""
    if o + "_r" in p:
        return (bal(rng, p[o + "_r"][0], n // 2) + bal(rng, p[o + "_r"][1], n // 2)) / 2
    return bal(rng, p[o], n)


def scored_rows(rng, n_per_arm, scen, model="base"):
    rows = []
    for arm in ("A", "E", "N"):
        for i in range(n_per_arm):
            p = person(rng, arm, scen, model)
            r = {"pid": "%s%04d" % (arm, i), "arm": arm}
            for o, n in N_ITEMS.items():
                r[o] = bal_rules(rng, p, o, n)
            h = [bal_rules(rng, p, "t2_y1", 20) for _ in range(2)]
            r["t2_y1_odd"], r["t2_y1_even"] = h
            r["t2_y1"] = (h[0] + h[1]) / 2
            # criterion: any of 4 learning blocks with >= 18/20
            met = 0
            for b in range(4):
                pb = logistic(BASE["r0_learn"][0] + MODELS[model].get("mu_shift", 0.0) + 0.6 * b +
                              BASE["r0_learn"][1] * p["theta"])
                if rng.binomial(20, pb * 0.99) >= 18:
                    met = 1
                    break
            r["criterion_met"] = met
            r["feas_acc"] = rng.binomial(12, p["feas"]) / 12 if arm != "N" else None
            r["n_executed_without_input"] = 0
            if p["drop"]:
                for o in ("t2_y1", "t2_y2", "t2_y3", "t2_y4", "t2_y1_odd", "t2_y1_even"):
                    r[o] = None
            rows.append(r)
    return rows


def true_effects(scen, model="base", n=200000, seed=99):
    """Population values of the estimands under the model (Monte Carlo over persons, expected item accuracy)."""
    out = {}
    for arm in ("A", "E", "N"):
        rng = np.random.default_rng(seed)                 # the same persons in every arm: null contrasts are exactly 0
        ps = [person(rng, arm, scen, model) for _ in range(n // 10)]
        acc = lambda p, o: np.mean(p[o + "_r"]) if o + "_r" in p else p[o]       # noqa: E731
        out[arm] = {o: float(np.mean([acc(p, o) for p in ps]) * 0.99) for o in ("t2_y1", "t2_y2", "t2_y4")}
    return {"H1_A_minus_E_Y1": out["A"]["t2_y1"] - out["E"]["t2_y1"],
            "H2_N_minus_E_R0": out["N"]["t2_y2"] - out["E"]["t2_y2"],
            "H2_A_minus_E_R0": out["A"]["t2_y2"] - out["E"]["t2_y2"],
            "R0_N_minus_A": out["N"]["t2_y2"] - out["A"]["t2_y2"],
            "H3_DiD": (out["E"]["t2_y4"] - out["E"]["t2_y1"]) - (out["A"]["t2_y4"] - out["A"]["t2_y1"])}


def wilson(k, n, z=1.96):
    """Wilson 95% interval for a Monte Carlo proportion."""
    if n == 0:
        return [None, None]
    ph = k / n
    den = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return [round(c - h, 4), round(c + h, 4)]


# the mechanisms truly present in each scenario, and those a verdict asserts
TRUTH = {"null": set(), "impaired_learning": {"impaired"}, "format_dependency": {"dependency"},
         "capability_loss": {"loss"}, "sesoi_exact": {"impaired"}, "mixed": {"dependency", "impaired", "loss"},
         "exposure_interference": set()}
EXPECTED = {"null": ("no_deficit", "no_loss"), "impaired_learning": ("impaired_learning", "no_loss"),
            "format_dependency": ("format_dependency", "no_loss"), "capability_loss": ("no_deficit", "capability_loss"),
            "sesoi_exact": ("impaired_learning", "no_loss"), "mixed": ("partial_dependency", "capability_loss"),
            "exposure_interference": ("no_deficit", "no_loss")}
ASSERTS = {"format_dependency": {"dependency"}, "partial_dependency": {"dependency", "impaired"},
           "dependency_residual_inconclusive": {"dependency"}, "impaired_learning": {"impaired"},
           "impaired_learning_dependency_inconclusive": {"impaired"}, "capability_loss": {"loss"}}


def oc(reps, n_per_arm, seed, model="base", scenarios=("null", "impaired_learning", "format_dependency",
                                                       "capability_loss", "sesoi_exact", "mixed",
                                                       "exposure_interference")):
    res = {}
    for scen in scenarios:
        rng = np.random.default_rng(seed + zlib.crc32((scen + model).encode()) % 100000)
        keys = ("H1", "H2", "H3", "E1", "E2", "go", "conditional", "nogo", "validity_fail", "attrition_flag",
                "verdict_exact", "verdict_false_mechanism", "verdict_any_inconclusive", "verdict_mixed",
                "H2_v0", "go_v0", "conditional_v0", "nogo_v0")
        counts = {k: 0 for k in keys}
        cls = {}
        ests, sds, cover = [], [], 0
        truth = true_effects(scen, model)
        for k in range(reps):
            rows = scored_rows(rng, n_per_arm, scen, model)
            a = analyze.main_analysis(rows, seed=k, sensitivity=False)
            h1 = a["H1_A_minus_E_Y1"]
            counts["H1"] += h1["supported"]
            counts["H2"] += a["H2_IUT_R0"]["supported"]
            counts["H3"] += a["H3_recovery_in_practised_format"]["supported"]
            counts["E1"] += a["E1_TOST_Y1"]["equivalent"]
            counts["E2"] += a["E2_TOST_R0_A_minus_E"]["equivalent"]
            val = analyze.main_validity(rows)
            counts["validity_fail"] += not val["pass"]
            counts["attrition_flag"] += bool(val.get("differential_attrition_flag"))
            d = analyze.main_go(a, val, rows)["decision"]
            counts["go" if d == "GO" else "conditional" if d.startswith("CONDITIONAL") else "nogo"] += 1
            counts["H2_v0"] += a["H2_v0_N_minus_E_only"]["supported"]
            d0 = analyze.main_go(a, analyze.main_validity(rows, "v0"), rows, "v0")["decision"]
            counts["go_v0" if d0 == "GO" else "conditional_v0" if d0.startswith("CONDITIONAL") else "nogo_v0"] += 1
            c = a["classification"]
            v = (c["exposed_rules"], c["prior_capability"])
            asserted = set().union(*(ASSERTS.get(x, set()) for x in v))
            counts["verdict_exact"] += v == EXPECTED.get(scen)
            counts["verdict_false_mechanism"] += not asserted <= TRUTH[scen]
            counts["verdict_any_inconclusive"] += any("inconclusive" in x for x in v)
            counts["verdict_mixed"] += bool(c.get("mixed"))
            key = "%s/%s" % v
            cls[key] = cls.get(key, 0) + 1
            ests.append(h1["est"])
            sds.append(h1["resid_sd"])
            tq = analyze.t_quantile(0.025, h1["df"])
            lo, hi = h1["est"] - tq * h1["se"], h1["est"] + tq * h1["se"]
            cover += lo <= truth["H1_A_minus_E_Y1"] <= hi
        res[scen] = {"truth": truth, "expected_verdict": EXPECTED.get(scen),
                     "rates": {k: {"rate": round(v / reps, 4), "ci95": wilson(v, reps)} for k, v in counts.items()},
                     "classification": {k: {"rate": round(v / reps, 4), "ci95": wilson(v, reps)}
                                        for k, v in sorted(cls.items(), key=lambda kv: -kv[1])},
                     "H1_mean_est": float(np.mean(ests)), "H1_bias": float(np.mean(ests) - truth["H1_A_minus_E_Y1"]),
                     "H1_bias_mcse": float(np.std(ests, ddof=1) / math.sqrt(reps)),
                     "H1_ci95_coverage": {"rate": cover / reps, "ci95": wilson(cover, reps)},
                     "resid_sd_mean": float(np.mean(sds))}
        print(model, scen, json.dumps({k: v["rate"] for k, v in res[scen]["rates"].items()}), flush=True)
    return {"reps": reps, "n_per_arm": n_per_arm, "seed": seed, "model": model, "model_params": MODELS[model],
            "scenarios": res}


def pilot_oc(reps, n_per_arm, seed, model="base"):
    """How often the pilot rules say GO, under the current thresholds (v1) and the original draft thresholds (v0),
    and what each says about sample size; and how a sample size computed from the pilot effect size would have
    behaved instead."""
    res = {}
    for scen in ("null", "impaired_learning", "format_dependency", "exposure_interference", "feasibility_failure"):
        rng = np.random.default_rng(seed + zlib.crc32((scen + model).encode()) % 100000)
        cnt = {"v1_go": 0, "v1_conditional": 0, "v1_nogo": 0, "v0_go": 0, "v0_nogo": 0}
        fails = {"v1": {}, "v0": {}}
        nreq, naive = [], []
        for _ in range(reps):
            rows = scored_rows(rng, n_per_arm, scen, model)
            for ver in ("v1", "v0"):
                g = analyze.pilot_go(rows, version=ver)
                dec = g["decision"]
                tag = "go" if dec == "GO" else "conditional" if dec.startswith("CONDITIONAL") else "nogo"
                cnt[ver + "_" + tag] = cnt.get(ver + "_" + tag, 0) + 1
                for k, v in g.items():
                    if k.startswith("G") and not v["pass"]:
                        fails[ver][k] = fails[ver].get(k, 0) + 1
            g = analyze.pilot_go(rows, version="v1")
            nreq.append(g["G7_sample_size"]["n_per_arm_required"])
            e = g["descriptive_only_pilot_effect"]["A_minus_E"]
            sd = g["G7_sample_size"]["resid_sd"]
            naive.append(analyze.required_n_per_arm(sd, sesoi=abs(e)) if abs(e) > 1e-3 else 10 ** 6)
        nreq, naive = np.array(nreq), np.array(naive)

        def med_ci(x):
            """Distribution-free 95% interval for a median from order statistics."""
            xs = np.sort(x)
            k = len(xs)
            lo, hi = int(max(0, math.floor(k / 2 - 1.96 * math.sqrt(k) / 2))), int(min(k - 1, math.ceil(k / 2 + 1.96 * math.sqrt(k) / 2)))
            return [float(xs[lo]), float(xs[hi])]
        res[scen] = {"decisions": {k: {"rate": round(v / reps, 4), "ci95": wilson(v, reps)} for k, v in cnt.items()},
                     "fail_rates": {ver: {k: {"rate": round(v / reps, 4), "ci95": wilson(v, reps)}
                                          for k, v in sorted(f.items())} for ver, f in fails.items()},
                     "n_required_from_variance": {"median": float(np.median(nreq)), "median_ci95": med_ci(nreq),
                                                  "p10": float(np.percentile(nreq, 10)),
                                                  "p90": float(np.percentile(nreq, 90))},
                     "n_required_if_from_pilot_effect": {"median": float(np.median(naive)),
                                                         "median_ci95": med_ci(naive),
                                                         "p10": float(np.percentile(naive, 10)),
                                                         "p90": float(np.percentile(naive, 90)),
                                                         "share_under_50": float(np.mean(naive < 50)),
                                                         "share_over_1000": float(np.mean(naive > 1000))}}
        print(model, scen, json.dumps(res[scen]["decisions"]), flush=True)
    return {"reps": reps, "n_per_arm": n_per_arm, "seed": seed, "model": model, "scenarios": res}


# ------------------------------------------------------------------------------------- end-to-end (logs) layer
def simulate_logs(scen, n_per_arm, outdir, seed, master_seed=20261227):
    """Write runner-format session logs (schema encoding-study/log-2: pre, d0, d7), the key plans and the allocation
    log, as the study service would: each simulated participant does the pre-allocation session, the pretest is scored
    from the key, the stratified allocator assigns the arm from a sealed list, and only then are the allocated
    sessions simulated. 3 x n_per_arm participants; arm sizes follow the list (near-balanced)."""
    import datetime
    import allocate
    import generate
    rng = np.random.default_rng(seed)
    logs_dir, keys_dir = os.path.join(outdir, "logs"), os.path.join(outdir, "keys")
    os.makedirs(logs_dir, exist_ok=True)
    os.makedirs(keys_dir, exist_ok=True)
    allocator = allocate.Allocator(allocate.make_list("simulation-list-%d" % seed, 600))
    alloc_lines = []
    start = datetime.date(2027, 3, 1)

    def run_blocks(blocks, prob, p, logs, when_of, met):
        for blk in blocks:
            sess = blk["session"]
            if blk.get("stop_on_criterion") and met[0]:
                continue
            when = when_of(sess)
            if blk["type"] == "filler":
                t, k = 0, 0
                while t < blk["minutes"] * 60000:
                    it = blk["items"][k % len(blk["items"])]
                    rt = int(rng.lognormal(math.log(2500), 0.3))
                    logs[sess].append({"block": blk["name"], "type": "filler", "item": it["id"],
                                       "response": int(rng.random() < 0.5), "input_event": "click", "rt_ms": rt,
                                       "timeout": False, "t_wall": when})
                    t += rt
                    k += 1
                continue
            if blk["type"] == "learn" and blk["name"].startswith("d0_R0_learn"):
                b = int(blk["name"][-1])
                q = float(logistic(BASE["r0_learn"][0] + 0.6 * b + BASE["r0_learn"][1] * p["theta"]))
            elif blk["type"] == "learn":
                q = 0.6
            elif blk["type"] == "probe":
                q = p["feas"]
            elif blk["type"] == "assisted":
                q = p["assist"]
            else:
                q = prob[blk["name"]]
            score = 0
            for it in blk["items"]:
                timeout = rng.random() < 0.01
                resp = None if timeout else (it["label"] if rng.random() < q else 1 - it["label"])
                enc = blk.get("display") == "E"
                reveal = bool(blk.get("reveal")) and rng.random() < 0.6
                logs[sess].append({"block": blk["name"], "type": blk["type"], "item": it["id"], "response": resp,
                                   "input_event": None if timeout else "click",
                                   "rt_ms": 60000 if timeout else int(rng.lognormal(math.log(6000 if enc else 4000),
                                                                                    0.4)),
                                   "timeout": timeout, "raw_clicks": int(reveal),
                                   "raw_reveal_ms": int(rng.lognormal(math.log(1500), 0.5)) if reveal else None,
                                   "display": "encoded" if enc else "raw",
                                   "suggested": it["label"] if blk["type"] == "assisted" else None, "t_wall": when})
                score += int(resp is not None and resp == it["label"])
            logs[sess].append({"block": blk["name"], "kind": "visibility", "hidden_count": 0, "t_wall": when})
            if blk.get("stop_on_criterion") and score >= blk.get("criterion", 99):
                met[0] = True
                logs[sess].append({"block": blk["name"], "kind": "criterion", "met": True, "score": score,
                                   "t_wall": when})

    for i in range(3 * n_per_arm):
        pid = "P%04d" % (i + 1)
        theta = rng.normal()
        p_pre = person(rng, "A", "null", theta=theta)        # pre-allocation outcomes do not depend on the arm
        keys = generate.plan(pid, master_seed)
        day0 = start + datetime.timedelta(days=int(rng.integers(0, 28)))
        logs = {"pre": [], "d0": [], "d7": []}
        met = [False]
        when0 = day0.isoformat() + "T12:00:00Z"
        run_blocks([b for b in keys["A"]["blocks"] if b["session"] == "pre"],
                   {"d0_R0_baseline": p_pre["b0_r0"], "d0_pre_test": p_pre["pretest"]}, p_pre, logs,
                   lambda s_: when0, met)
        logs["pre"].append({"kind": "criterion_summary", "met": met[0], "t_wall": when0})
        pre = allocate.pretest_score(keys["A"], {"records": logs["pre"]})
        arm = allocator.assign(pid, pre)
        key = keys[arm]
        json.dump(key, open(os.path.join(keys_dir, "%s_%s.json" % (pid, arm)), "w"))
        p = person(rng, arm, scen, theta=theta)
        day7 = day0 + datetime.timedelta(days=int(rng.choice([7, 7, 7, 8, 9])))
        prob = {"d0_T1_unaided_Y1": p["t1_y1"], "d0_T1_unaided_Y2": p["t1_y2"], "d7_T2_unaided_Y1": p["t2_y1"],
                "d7_T2_unaided_Y2": p["t2_y2"], "d7_T2_Y3_test": p["t2_y3"], "d7_T2_format_Y4": p["t2_y4"]}
        post = [b for b in key["blocks"] if b["session"] == "d0" or (b["session"] == "d7" and not p["drop"])]
        run_blocks(post, prob, p, logs, lambda s_: (day7 if s_ == "d7" else day0).isoformat() + "T12:00:00Z", met)
        for sess, recs in logs.items():
            if not recs:
                continue
            recs.append({"block": sess + "_end", "kind": "attention", "response": int(rng.random() > 0.97),
                         "input_event": "click", "t_wall": recs[-1]["t_wall"]})
            for r in recs:
                r["session"] = sess
            json.dump({"schema": "encoding-study/log-2", "runner": "simulated", "pid": pid, "session": sess,
                       "token": key["tokens"][sess], "arm_server": arm, "records": recs},
                      open(os.path.join(logs_dir, "%s_%s.json" % (pid, sess)), "w"))
        e = dict(allocator.log[-1], date=day0.isoformat(), list_version="simulated")
        e["pretest"] = round(e["pretest"], 4)
        alloc_lines.append(e)
    with open(os.path.join(outdir, "allocation_log.jsonl"), "w") as fh:
        for e in alloc_lines:
            fh.write(json.dumps(e) + "\n")
    return alloc_lines


def datasets(outdir, seed, tmp="/tmp/encoding-study-simlogs"):
    """The saved simulated datasets: end-to-end logs for each main-study scenario (300 participants allocated by the
    real allocator) and a pilot-size null (90), scored by score.py and analysed by analyze.py. Each is ONE draw, and
    all share one seed (common random numbers: scenarios with the same Y1 effect have identical Y1 data), so they show
    that the pipeline works end to end and how verdicts differ across scenarios, not how often the rules are right
    (that is the operating characteristics). Full logs (tens of MB per
    scenario) are hashed, not kept, except the pilot set, kept gzipped; rerunning regenerates identical logs."""
    import glob
    import gzip
    import hashlib
    import shutil
    import score
    os.makedirs(outdir, exist_ok=True)
    shutil.rmtree(tmp, ignore_errors=True)
    manifest = {}
    for name, scen, n in (("null", "null", 100), ("impaired_learning", "impaired_learning", 100),
                          ("format_dependency", "format_dependency", 100), ("capability_loss", "capability_loss", 100),
                          ("exposure_interference", "exposure_interference", 100), ("mixed", "mixed", 100),
                          ("null_pilot", "null", 30)):
        d = os.path.join(tmp, name)
        simulate_logs(scen, n, d, seed)
        csv_path = os.path.join(outdir, name + "_scored.csv")
        score.main(os.path.join(d, "logs"), os.path.join(d, "keys"), os.path.join(d, "allocation_log.jsonl"),
                   csv_path)
        rows = analyze.read_scored(csv_path)
        if name == "null_pilot":
            res = {"v1": analyze.pilot_go(rows, "v1"), "v0": analyze.pilot_go(rows, "v0")}
            line = "v1: %s | v0: %s" % (res["v1"]["decision"], res["v0"]["decision"])
        else:
            res = analyze.main_analysis(rows, seed=1)
            res["validity"] = analyze.main_validity(rows)
            res["go_nogo"] = analyze.main_go(res, res["validity"], rows)
            c = res["classification"]
            n_arm = {a: sum(r["arm"] == a for r in rows) for a in "AEN"}
            line = "n %s | %s / %s | %s | H1 %.3f (p %.4f) H2 A-E %.3f N-E %.3f (p %.4f) H3 %.3f (p %.4f)" % (
                n_arm,
                c["exposed_rules"], c["prior_capability"], res["go_nogo"]["decision"][:40],
                res["H1_A_minus_E_Y1"]["est"], res["H1_A_minus_E_Y1"]["p"], res["H2_IUT_R0"]["A_minus_E"]["est"],
                res["H2_IUT_R0"]["N_minus_E"]["est"], res["H2_IUT_R0"]["p"],
                res["H3_recovery_in_practised_format"]["est"], res["H3_recovery_in_practised_format"]["p"])
        json.dump(res, open(os.path.join(outdir, name + "_analysis.json"), "w"), indent=1, default=str)
        files = sorted(glob.glob(os.path.join(d, "logs", "*.json")))
        h = hashlib.sha256()
        for f in files:
            h.update(open(f, "rb").read())
        manifest[name] = {"scenario": scen, "n_per_arm": n, "seed": seed, "n_log_files": len(files),
                          "logs_sha256": h.hexdigest(), "logs_bytes": sum(os.path.getsize(f) for f in files)}
        if name == "null_pilot":
            with gzip.open(os.path.join(outdir, "null_pilot_logs.jsonl.gz"), "wt") as g:
                for f in files:
                    g.write(open(f).read().strip() + "\n")
            shutil.copy(os.path.join(d, "allocation_log.jsonl"), os.path.join(outdir, "null_pilot_allocation_log.jsonl"))
        print(name, line, flush=True)
    # fast layer against the end-to-end layer: mean H1 residual SD over 200 fast-layer null datasets at 100 per arm
    rng = np.random.default_rng(seed)
    fast = [analyze.h1_contrast([r for r in scored_rows(rng, 100, "null") if r.get("t2_y1") is not None])[2]
            for _ in range(200)]
    e2e = json.load(open(os.path.join(outdir, "null_analysis.json")))["H1_A_minus_E_Y1"]["resid_sd"]
    manifest["layer_check"] = {"fast_mean_resid_sd_null_100": float(np.mean(fast)),
                               "fast_sd_of_resid_sd": float(np.std(fast)), "end_to_end_null_resid_sd": e2e}
    print("layer check: fast-layer mean residual SD %.4f (SD across datasets %.4f); end-to-end null dataset %.4f"
          % (np.mean(fast), np.std(fast), e2e), flush=True)
    json.dump(manifest, open(os.path.join(outdir, "LOGS_MANIFEST.json"), "w"), indent=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("datasets", "oc", "pilot-oc"))
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--seed", type=int, default=20261227)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="base", choices=tuple(MODELS))
    ap.add_argument("--scenarios", default=None, help="comma-separated subset for oc")
    a = ap.parse_args()
    if a.mode == "datasets":
        datasets(a.out, a.seed)
    else:
        if a.mode == "oc":
            kw = {"scenarios": tuple(a.scenarios.split(","))} if a.scenarios else {}
            r = oc(a.reps, a.n or 100, a.seed, a.model, **kw)
        else:
            r = pilot_oc(a.reps, a.n or 30, a.seed, a.model)
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        json.dump(r, open(a.out, "w"), indent=1)
