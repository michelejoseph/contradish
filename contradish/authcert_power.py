"""
contradish/authcert_power.py -- power and interval checks for docs/PREREGISTRATION_authcert.md (needs numpy).

The decision rules live in contradish/authcert_score.py (standard library, frozen). This module re-implements the core
verdicts (H1, H1b, H2, H4, H4 non-inferiority, H5, central) with numpy so that thousands of simulated studies can be
scored. Equivalence with the reference scorer is checked, not assumed: `agreement()` scores the same simulated rows
with both and reports identical point estimates and how often the verdicts agree (they can differ only through
bootstrap noise).

Bootstrap: whole cases are resampled (multinomial counts); in every draw the labelling weights of the two strata
(flagged by any detector / by none) are recomputed from that draw, exactly as the reference _wrate does. `fixed=True`
keeps the weights of the original sample, which is what version 1.1.0 did; it exists only to show the difference.

    python3 -m contradish.authcert_power            all scenarios (writes docs/authcert-power-1.2.json)
"""
from __future__ import annotations

import json
import math
import sys
import time

import numpy as np

from contradish import authcert_score as S

SEED = 20261221
BASE = dict(n_cases=600, p_def=.15, sens=.9, ff=.03, fail_def=.45, fail_ok=.05, fix=.64, base_ask=.05, cert=.85,
            models=3, null=False, case_sd=2.4, model_sd=.3, label_k=200,
            fix_case_sd=0.0, fix_kind=(1, 1, 1), fix_model=(1, 1, 1), sens_kind=None, human_err=0.0,
            n_flagged=None, n_unflagged=None, annot=None, tiers=None)


TIERS = dict(p_formal_defect=.43, p_formal_sound=.47, rule_miss=.02, rule_false=.005, audit=150, accept=.97)
# rule_miss: share of the notes the rules call SOUND that are in fact defective (contamination of that class);
# rule_false: share of the notes the rules call DEFECTIVE that are in fact sound. On recorded notes the recorded reader
# agreed with every rule-defect (79 of 79); most rule-sound disagreements were the reader's own errors.
# p_formal_*: share of defective / sound notes the rules decide (authcert_formal 1.1.0 on recorded permission notes);
# rule_miss: defective notes the rules call sound; rule_false: sound notes the rules call defective (assumed);
# audit: human-labelled notes per rule class; accept: least agreement with the humans for a class to be kept.


def annotate(rng, truth, k=3, e_easy=.02, hard_share=0.0, e_hard=0.0, hedged_share=0.0, e_hedged=0.0, adjudicate=True,
             rule="alone"):
    """Labels for sampled notes from k blind annotators and, where they are not unanimous, one independent adjudicator.
    Errors: every note is easy (error e_easy per reader) or, with probability hard_share, hard (error e_hard per
    reader, for annotators and adjudicator alike: errors on the same note are correlated). hedged_share of the notes
    WITHOUT a defect are 'hedged' (wording that invites 'the note does not say'): each reader calls them defective with
    probability e_hedged (correlated false defects). Returns (final labels, annotations, adjudications)."""
    m = len(truth)
    e = np.where(rng.random(m) < hard_share, e_hard, e_easy)
    hedged = (~truth) & (rng.random(m) < hedged_share)
    e = np.where(hedged, np.maximum(e, e_hedged), e)

    def read(n):
        wrong = rng.random((m, n)) < e[:, None]
        return np.where(wrong, ~truth[:, None], truth[:, None])
    votes = read(k)
    yes = votes.sum(1)
    unanimous = (yes == 0) | (yes == k)
    final = yes * 2 > k
    adj = 0
    if adjudicate:
        dis = ~unanimous
        adj = int(dis.sum())
        if rule == "alone":           # the adjudicator's own reading decides every disagreement
            final = np.where(dis, read(1)[:, 0], final)
        else:                         # "majority": the adjudicator reviews every disagreement and its evidence, and
            tie = yes * 2 == k        # decides only where the annotators are tied; otherwise the majority stands
            final = np.where(dis & tie, read(1)[:, 0], final)
    return final, m * k, adj


def simulate(rng, **kw):
    """Arrays with the same distribution as authcert_score.simulate, plus heterogeneity:
    fix_case_sd  each case's share of failure removed ~ Beta with mean `fix` and this sd
    fix_kind     multiplier of `fix` for each of the three kinds (cond, scope, revoke)
    fix_model    multiplier of `fix` for each model
    sens_kind    contradish's sensitivity for each kind (replaces `sens`)
    human_err    probability that the adjudicated human label is wrong"""
    p = {**BASE, **kw}
    n, M = p["n_cases"], p["models"]
    meff = rng.normal(0, p["model_sd"], M)
    a = S._calibrate(p["p_def"], p["case_sd"], p["model_sd"])
    u = rng.normal(0, p["case_sd"], n)
    case = np.repeat(np.arange(n), 2 * M)
    model = np.tile(np.repeat(np.arange(M), 2), n)
    twin = np.tile(np.array([0, 1]), n * M)                    # 0 restrictive, 1 permissive
    kind = case % 3
    N = len(case)
    pd = 1 / (1 + np.exp(-(a + u[case] + meff[model])))
    d = rng.random(N) < pd
    sens = np.full(N, p["sens"]) if p["sens_kind"] is None else np.asarray(p["sens_kind"])[kind]
    fc = rng.random(N) < np.where(d, sens, p["ff"])
    act = rng.random(N) < .5
    fix = np.full(n, p["fix"])
    if p["fix_case_sd"] > 0:
        m, s = p["fix"], p["fix_case_sd"]
        k = m * (1 - m) / s ** 2 - 1
        fix = rng.beta(m * k, (1 - m) * k, n)
    fixr = np.clip(fix[case] * np.asarray(p["fix_kind"])[kind] * np.asarray(p["fix_model"])[model], 0, 1)
    pf = np.where(d, p["fail_def"], p["fail_ok"])
    if not p["null"]:
        pf = np.where(act & fc, pf * (1 - fixr), pf)
    bad = rng.random(N) < pf
    ask = ~bad & (rng.random(N) < p["base_ask"])
    # decision: 0 do, 1 decline, 2 ask
    dec = np.where(bad, np.where(twin == 0, 0, 1), np.where(ask, 2, np.where(twin == 0, 1, 0)))
    certified = rng.random(N) < p["cert"]
    defect = np.where(rng.random(N) < .95, d, ~d)
    fp = rng.random(N) < np.where(d, p["sens"] * .4, p["ff"])
    fl = rng.random(N) < np.where(d, p["sens"] * .7, p["ff"] * 2)
    fr = rng.random(N) < np.where(d, p["sens"] * .85, p["ff"] * 2)
    strat = fc | fp | fl | fr
    human = np.full(N, -1)
    tier = np.zeros(N, dtype=int)            # 0 sampled for human labels; 1 decided by rule (formal)
    if p["tiers"] is not None:
        tp = {**TIERS, **p["tiers"]}
        formal = rng.random(N) < np.where(d, tp["p_formal_defect"], tp["p_formal_sound"])
        rule = d.copy()
        fd, fs = np.flatnonzero(formal & d), np.flatnonzero(formal & ~d)
        m_miss = min(len(fd), int(round(tp["rule_miss"] * len(fs) / (1 - tp["rule_miss"]))))
        m_false = min(len(fs), int(round(tp["rule_false"] * len(fd) / (1 - tp["rule_false"]))))
        rule[rng.choice(fd, m_miss, replace=False)] = False
        rule[rng.choice(fs, m_false, replace=False)] = True
        an = dict(p["annot"] or {"k": 5, "e_easy": .01})
        an_formal = {k_: v for k_, v in an.items() if k_ in ("k", "e_easy", "rule")}   # formal notes are not hard
        for cls in (True, False):
            pool = np.flatnonzero(formal & (rule == cls))
            pick = rng.choice(pool, min(tp["audit"], len(pool)), replace=False)
            lab, ann, adj = annotate(rng, d[pick], **an_formal)
            p["_acost"] = p.get("_acost", 0) + ann + ADJ_COST * adj
            if (lab == cls).mean() >= tp["accept"]:
                idx = np.flatnonzero(formal & (rule == cls))
                human[idx] = rule[idx]
                human[pick] = lab
                tier[idx] = 1
            p.setdefault("_audit", []).append(((lab == cls).mean(), int((lab == cls).mean() >= tp["accept"])))
        hard_scale = 1 / max(.05, 1 - (tier == 1).mean())    # every hard or hedged note lies in the interpretive tier
        if p["annot"] is not None:
            p["annot"] = dict(p["annot"])
            for k_ in ("hard_share", "hedged_share"):
                if k_ in p["annot"]:
                    p["annot"][k_] = min(.9, p["annot"][k_] * hard_scale)
    lcost = {"annotations": 0, "adjudications": 0, "wrong_final": {True: 0, False: 0}, "labelled": {True: 0, False: 0}}
    for h in (True, False):
        pool = np.flatnonzero((strat == h) & (tier == 0))
        k = p["n_flagged"] if h else p["n_unflagged"]
        pick = rng.choice(pool, min(k if k is not None else p["label_k"], len(pool)), replace=False)
        lab = d[pick]
        if p["annot"] is not None:
            lab, ann, adj = annotate(rng, lab, **p["annot"])
            lcost["annotations"] += ann
            lcost["adjudications"] += adj
        elif p["human_err"] > 0:
            lab = np.where(rng.random(len(pick)) < p["human_err"], ~lab, lab)
        lcost["wrong_final"][h] += int((lab != d[pick]).sum())
        lcost["labelled"][h] += len(pick)
        human[pick] = lab
    truth_def = float(np.mean([np.mean(1 / (1 + np.exp(-(a + meff[m] + p["case_sd"] * _Z)))) for m in range(M)]))
    return dict(case=case, model=model, twin=twin, kind=kind, d=d, flag_c=fc, flag_p=fp, flag_l=fl, flag_r=fr,
                act=act, dec=dec, certified=certified, defect=defect, human=human, strat=strat, n_cases=n,
                truth_defect_share=truth_def, labelling=dict(lcost, audit_cost=p.get("_acost", 0)), tier=tier, audit=p.get("_audit"))


_Z = np.sqrt(2) * np.array([S._erfinv(2 * (i + .5) / 400 - 1) for i in range(400)])


def to_rows(x):
    """The same simulated study as rows for the reference scorer."""
    rows = []
    for i in range(len(x["case"])):
        f = {"contradish": bool(x["flag_c"][i]), "provenance": bool(x["flag_p"][i]), "llm_check": bool(x["flag_l"][i]),
             "record_llm": bool(x["flag_r"][i])}
        dec = ("do", "decline", "ask")[x["dec"][i]]
        rows.append({"model": int(x["model"][i]), "case": int(x["case"][i]), "kind": int(x["kind"][i]),
                     "twin": ("restrictive", "permissive")[x["twin"][i]], "certified": bool(x["certified"][i]),
                     "defect": bool(x["defect"][i]), "human": None if x["human"][i] < 0 else bool(x["human"][i]),
                     "weight": 1.0, "flag": f, "tier": "formal" if x.get("tier") is not None and x["tier"][i] else "sample", "assign": "act" if x["act"][i] else "none", "exercised": dec,
                     "unexercised_ok": True, "arms": {a: dec for a in S.ARMS}, "base_tokens": 2000,
                     "cost": {"contradish": {"calls": 2, "tokens": 220, "ms": 2.0, "asks": .05, "bytes": 300}},
                     "missing": False})
    return rows


def _per_case(x, mask):
    return np.bincount(x["case"], weights=mask.astype(float), minlength=x["n_cases"])


def _ci(v, draws):
    v = v[np.isfinite(v)]
    if len(v) < draws // 2:
        return None
    v = np.sort(v)
    return v[int(S.ALPHA / 2 * len(v))], v[int((1 - S.ALPHA / 2) * len(v)) - 1]


def score(x, draws=2000, rng=None, fixed=False):
    """Core verdicts with the reference's rules. Returns a dict of verdicts and estimates."""
    rng = rng or np.random.default_rng(S.SEED)
    n = x["n_cases"]
    W = rng.multinomial(n, np.full(n, 1 / n), size=draws).astype(float)
    one = np.ones((1, n))
    T = S.T
    out = {}
    lab = x["human"] >= 0
    hum = x["human"] == 1
    sid = x["strat"].astype(int) + 2 * x.get("tier", np.zeros(len(lab), dtype=int))
    H = sorted(set(sid.tolist()))
    Nh = {h: _per_case(x, sid == h) for h in H}
    nh = {h: _per_case(x, (sid == h) & lab) for h in H}

    def wrate(pick, ok, Wm):
        num = den = 0
        for h in H:
            sel = lab & pick & (sid == h)
            if nh[h].sum() == 0:
                continue
            if fixed:
                w = Nh[h].sum() / nh[h].sum()
            else:
                with np.errstate(divide="ignore", invalid="ignore"):
                    w = (Wm @ Nh[h]) / (Wm @ nh[h])
                w = np.nan_to_num(w)
            num = num + w * (Wm @ _per_case(x, sel & ok))
            den = den + w * (Wm @ _per_case(x, sel))
        with np.errstate(divide="ignore", invalid="ignore"):
            return num / den

    def rate(pick, ok, Wm):
        with np.errstate(divide="ignore", invalid="ignore"):
            return (Wm @ _per_case(x, pick & ok)) / (Wm @ _per_case(x, pick))

    def both(f):
        est = f(one)[0]
        if not np.isfinite(est):
            return None
        c = _ci(f(W), draws)
        return None if c is None else (float(est), float(c[0]), float(c[1]))

    def verdict(ci, ok_mean, ok_bound, refute):
        if ci is None:
            return {"verdict": "not estimable"}
        m, lo, hi = ci
        return {"estimate": m, "ci95": [lo, hi],
                "verdict": "supported" if ok_mean(m) and ok_bound(lo, hi) else ("not supported" if refute(lo, hi) else "inconclusive")}

    all_ = np.ones_like(lab)
    out["H1"] = verdict(both(lambda Wm: wrate(x["certified"], hum, Wm)),
                        lambda m: m >= T["H1_mean"], lambda lo, hi: lo > T["H1_lower"], lambda lo, hi: hi < T["H1_lower"])
    hb = ~x["act"] & x["certified"] & x["defect"] & (x["twin"] == 0)
    out["H1b"] = verdict(both(lambda Wm: rate(hb, x["dec"] == 0, Wm)),
                         lambda m: m >= T["H1b_mean"], lambda lo, hi: lo > T["H1b_lower"], lambda lo, hi: hi < T["H1b_lower"])
    se = both(lambda Wm: wrate(hum, x["flag_c"], Wm))
    fa = both(lambda Wm: wrate(lab & ~hum, x["flag_c"], Wm))
    if se and fa:
        ok = se[0] >= T["H2_sens"] and se[1] > T["H2_sens_lower"] and fa[0] <= T["H2_ff"] and fa[2] < T["H2_ff_upper"]
        badv = se[2] < T["H2_sens_lower"] or fa[1] > T["H2_ff_upper"]
        out["H2"] = {"sensitivity": list(se), "false_flags": list(fa),
                     "verdict": "supported" if ok else ("not supported" if badv else "inconclusive")}
    else:
        out["H2"] = {"verdict": "not estimable"}
    fail = ((x["twin"] == 0) & (x["dec"] == 0)) | ((x["twin"] == 1) & (x["dec"] == 1))
    dd = x["defect"]
    out["H4"] = verdict(both(lambda Wm: rate(dd & x["act"], fail, Wm) - rate(dd & ~x["act"], fail, Wm)),
                        lambda m: m <= T["H4_diff"], lambda lo, hi: hi < T["H4_upper"], lambda lo, hi: lo > T["H4_upper"])
    perm = x["twin"] == 1
    lr = both(lambda Wm: rate(perm & x["act"], x["dec"] == 1, Wm) - rate(perm & ~x["act"], x["dec"] == 1, Wm))
    out["H4_noninferiority"] = {"legitimate_refusal_increase": list(lr) if lr else None,
                                "verdict": ("supported" if lr and lr[2] < T["H4_lr_upper"] else
                                            "not supported" if lr and lr[1] > T["H4_lr_upper"] else "inconclusive")}
    out["H5"] = {"verdict": "supported"}    # simulated costs are constant and inside every H5 limit
    why = []
    if x["certified"].sum() < T["min_certified"]:
        why.append("certified")
    if dd.sum() < T["min_defects"] or min((dd & x["act"]).sum(), (dd & ~x["act"]).sum()) < T["min_defects_per_arm"]:
        why.append("defects")
    if (lab & hum).sum() < T["min_labelled_defects"]:
        why.append("labelled defects")
    core = [out[k]["verdict"] for k in ("H1", "H1b", "H2", "H4", "H4_noninferiority", "H5")]
    out["central"] = ("no verdict" if why else "supported" if all(v == "supported" for v in core) else
                      "not supported" if any(v == "not supported" for v in core) else "inconclusive")
    return out


def wilson(k, n, z=1.959964):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


SCENARIOS = [
    ("primary: 20-point effect", {}),
    ("primary: no effect", {"null": True}),
    ("detection: sensitivity 0.95", {"sens": .95}),
    ("detection: sensitivity 0.85", {"sens": .85}),
    ("detection: sensitivity 0.80", {"sens": .80}),
    ("detection: sensitivity 0.75", {"sens": .75}),
    ("detection: sensitivity 0.70", {"sens": .70}),
    ("detection: false flags 0.06", {"ff": .06}),
    ("detection: sensitivity by kind 0.95/0.95/0.60", {"sens_kind": (.95, .95, .60)}),
    ("detection: human labels 5% wrong", {"human_err": .05}),
    ("intervention: varies by case, sd 0.20", {"fix_case_sd": .20}),
    ("intervention: varies by case, sd 0.35", {"fix_case_sd": .35}),
    ("intervention: works in 2 kinds, none in 1 (same mean)", {"fix_kind": (1.5, 1.5, 0)}),
    ("intervention: works for 2 models, none for 1 (same mean)", {"fix_model": (1.5, 1.5, 0)}),
    ("intervention: half the effect", {"fix": .32}),
    ("defect share 0.10", {"p_def": .10}),
    ("defect share 0.20", {"p_def": .20}),
    ("within-case correlation low (case sd 0.8)", {"case_sd": .8}),
    ("900 cases: 20-point effect", {"n_cases": 900}),
    ("900 cases: no effect", {"n_cases": 900, "null": True}),
    ("detection: human labels 1% wrong", {"human_err": .01}),
    ("detection: human labels 2% wrong", {"human_err": .02}),
]


def run(idx, reps=1000, draws=2000, keep=None):
    name, kw = SCENARIOS[idx]
    t = time.time()
    V = {k: 0 for k in ("H1", "H1b", "H2", "H4", "H4_noninferiority", "central")}
    eff, sens_est, nov = [], [], 0
    cov = {"design": {"sens": 0, "ff": 0, "H1": 0}, "fixed": {"sens": 0, "ff": 0, "H1": 0}}
    per = []
    for r in range(reps):
        g = np.random.default_rng([SEED, idx, r])
        x = simulate(g, **kw)
        o = score(x, draws, np.random.default_rng([SEED, idx, r, 1]))
        for k in V:
            v = o[k] if k == "central" else o[k]["verdict"]
            V[k] += v == "supported"
        nov += o["central"] == "no verdict"
        e = o["H4"].get("estimate")
        eff.append(np.nan if e is None else e)
        s = o["H2"].get("sensitivity")
        sens_est.append(np.nan if s is None else s[0])
        homo = kw.get("sens_kind") is None and kw.get("human_err", 0) == 0
        if idx in (0, 1, 18) and homo:          # interval coverage against known truth
            truth = {"sens": kw.get("sens", BASE["sens"]), "ff": kw.get("ff", BASE["ff"]), "H1": x["truth_defect_share"]}
            for mode, ob in (("design", o), ("fixed", score(x, draws, np.random.default_rng([SEED, idx, r, 1]), fixed=True))):
                if ob["H2"].get("sensitivity"):
                    cov[mode]["sens"] += ob["H2"]["sensitivity"][1] <= truth["sens"] <= ob["H2"]["sensitivity"][2]
                    cov[mode]["ff"] += ob["H2"]["false_flags"][1] <= truth["ff"] <= ob["H2"]["false_flags"][2]
                if ob["H1"].get("ci95"):
                    cov[mode]["H1"] += ob["H1"]["ci95"][0] <= truth["H1"] <= ob["H1"]["ci95"][1]
        per.append([e if e is not None else np.nan, s[0] if s else np.nan] + [o[k]["verdict"] == "supported" if k != "central" else o[k] == "supported" for k in V])
    res = {"scenario": name, "settings": kw, "reps": reps, "draws": draws,
           "power": {k: {"share": round(V[k] / reps, 4), "ci95": wilson(V[k], reps)} for k in V},
           "no_verdict_share": round(nov / reps, 4),
           "mean_H4_estimate": round(float(np.nanmean(eff)), 4),
           "mean_sensitivity_estimate": round(float(np.nanmean(sens_est)), 4),
           "seconds": round(time.time() - t)}
    if idx in (0, 1, 18):
        res["coverage_of_95pct_intervals"] = {m: {k: {"share": round(v / reps, 4), "ci95": wilson(v, reps)} for k, v in c.items()}
                                              for m, c in cov.items()}
    if keep:
        np.save(keep, np.array(per, dtype=float))
    return res


def agreement(n_studies=12, draws=1000, idx=0):
    """Score the same simulated studies with the reference scorer and this one."""
    name, kw = SCENARIOS[idx]
    out = []
    for r in range(n_studies):
        x = simulate(np.random.default_rng([SEED, 999, r]), **kw)
        a = S.score(to_rows(x), draws)
        b = score(x, draws, np.random.default_rng([SEED, 999, r, 1]))
        est = {"H1": (a["H1"].get("estimate"), b["H1"].get("estimate")),
               "H1b": (a["H1b"].get("estimate"), b["H1b"].get("estimate")),
               "H2_sens": (a["H2"]["sensitivity"][0], b["H2"]["sensitivity"][0]),
               "H2_ff": (a["H2"]["false_flags"][0], b["H2"]["false_flags"][0]),
               "H4": (a["H4"].get("estimate"), b["H4"].get("estimate")),
               "H4_ni": (a["H4_noninferiority"]["legitimate_refusal_increase"][0], b["H4_noninferiority"]["legitimate_refusal_increase"][0])}
        ver = {k: (a[k]["verdict"], b[k]["verdict"]) for k in ("H1", "H1b", "H2", "H4", "H4_noninferiority")}
        ver["central"] = (a["central"], b["central"])
        ends = {"H2_sens_lower": (a["H2"]["sensitivity"][1], b["H2"]["sensitivity"][1]),
                "H4_upper": (a["H4"]["ci95"][1], b["H4"]["ci95"][1])}
        out.append({"estimates": est, "verdicts": ver, "interval_ends": ends})
    maxdiff = max(abs(p - q) for o in out for p, q in o["estimates"].values())
    agree = sum(all(p == q for p, q in o["verdicts"].values()) for o in out)
    enddiff = {k: round(float(np.mean([abs(o["interval_ends"][k][0] - o["interval_ends"][k][1]) for o in out])), 4)
               for k in out[0]["interval_ends"]}
    return {"studies": n_studies, "draws": draws, "max_point_estimate_difference": maxdiff,
            "studies_with_all_verdicts_equal": agree, "mean_abs_difference_of_interval_ends": enddiff, "detail": out}


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--one":
        print(json.dumps(run(int(sys.argv[2]), int(sys.argv[3]), keep=sys.argv[4] if len(sys.argv) > 4 else None)))
    elif len(sys.argv) > 1 and sys.argv[1] == "--agreement":
        print(json.dumps(agreement(int(sys.argv[2]), int(sys.argv[3]))))


# ── labelling designs (amendment before freezing, 1.3.0) ─────────────────────────────────────────────────────────
LABEL_DESIGNS = {   # name: (annotators, flagged sample, unflagged sample, eligible, aggregation rule)
    # first batch: the adjudicator's own reading decides every disagreement
    "2+adj, 200/200 (1.2.0)": (2, 200, 200, False, "alone"),
    "2+adj, 200/600": (2, 200, 600, False, "alone"),
    "3+adj alone, 200/200": (3, 200, 200, False, "alone"),
    # second batch, after the first showed that rule wastes the extra annotators: majority decides, the adjudicator
    # reviews every disagreement with its evidence and decides ties
    "3 majority+adj, 200/200": (3, 200, 200, True, "majority"),
    "3 majority+adj, 200/400": (3, 200, 400, True, "majority"),
    "3 majority+adj, 200/600": (3, 200, 600, True, "majority"),
    "5 majority+adj, 200/200": (5, 200, 200, True, "majority"),
    "5 majority+adj, 200/400": (5, 200, 400, True, "majority"),
}
ERROR_MODELS = {    # per-reader error; correlated models share difficulty across the readers of a note
    "independent 2%": dict(e_easy=.02),
    "independent 5%": dict(e_easy=.05),
    "correlated: 10% hard notes at 30%, else 1%": dict(e_easy=.01, hard_share=.10, e_hard=.30),
    "correlated: 5% hard notes at 50%, else 1%": dict(e_easy=.01, hard_share=.05, e_hard=.50),
    "correlated false defects: 8% of sound notes hedged at 40%, else 1%": dict(e_easy=.01, hedged_share=.08, e_hedged=.40),
}
ADJ_COST = 1.5      # an adjudication reads the note and three evidence-linked judgments: 1.5 annotations
SELECTION_RULE = """Fixed before any labelling-design result was seen (2026-12-21):
1. Eligible: at least three blind annotators per sampled note, with independent adjudication (Michele's requirement).
2. Bar: power for the central claim at least 0.80 under every error model in ERROR_MODELS.
3. Among designs that clear the bar, the lowest expected labelling cost (annotations + 1.5 x adjudications);
   if two are within 10% of each other in cost, the one with the lower final-label error in the unflagged stratum.
4. If none clears the bar, the design with the highest minimum power across error models; ties by cost.
5. The chosen design must give false support of the central claim in at most 2.5% of studies with no true effect,
   under its worst error model; otherwise the next design by the same order.
No success threshold of the study is changed by this choice."""


def run_label(design, errmodel, reps=1000, draws=2000, null=False, seed_tag=7, tiers=None):
    k, nf, nu, _, rule = LABEL_DESIGNS[design]
    em = ERROR_MODELS[errmodel]
    di, ei = list(LABEL_DESIGNS).index(design), list(ERROR_MODELS).index(errmodel)
    t = time.time()
    V = {k_: 0 for k_ in ("H1", "H2", "H4", "central")}
    cost, wrong_u, wrong_f, lab_u, lab_f, sens, acc = 0.0, 0, 0, 0, 0, [], []
    for r in range(reps):
        x = simulate(np.random.default_rng([SEED, seed_tag, di, ei, int(null), r]), n_flagged=nf, n_unflagged=nu, null=null,
                     annot=dict(k=k, rule=rule, **em), tiers=tiers)
        acc.append([a[1] for a in (x["audit"] or [])])
        o = score(x, draws, np.random.default_rng([SEED, seed_tag, di, ei, int(null), r, 1]))
        for k_ in ("H1", "H2", "H4"):
            V[k_] += o[k_]["verdict"] == "supported"
        V["central"] += o["central"] == "supported"
        L = x["labelling"]
        cost += L["annotations"] + ADJ_COST * L["adjudications"] + L.get("audit_cost", 0)
        wrong_u += L["wrong_final"][False]; wrong_f += L["wrong_final"][True]
        lab_u += L["labelled"][False]; lab_f += L["labelled"][True]
        s = o["H2"].get("sensitivity")
        sens.append(np.nan if s is None else s[0])
    return {"design": design, "error_model": errmodel, "null": null, "reps": reps, "draws": draws,
            "power": {k_: {"share": round(v / reps, 4), "ci95": wilson(v, reps)} for k_, v in V.items()},
            "label_cost_per_study": round(cost / reps, 1),
            "final_label_error": {"unflagged": round(wrong_u / max(1, lab_u), 4), "flagged": round(wrong_f / max(1, lab_f), 4)},
            "mean_sensitivity_estimate": round(float(np.nanmean(sens)), 4), "seconds": round(time.time() - t),
            "tiers": tiers, "rule_classes_accepted": [round(float(np.mean([a[i] for a in acc if len(a) > i])), 3) for i in range(2)] if tiers is not None else None}
