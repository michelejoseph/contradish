"""Preregistered analysis for the encoding study. numpy only.

    python3 -I analyze.py scored.csv [--pilot] [--version v1]

Input: the per-participant CSV from score.py (one row per allocated participant; missing cells blank). Everything
below is frozen in PREREGISTRATION.md; the constants are the preregistered values. Version 1.1 (after independent
review): H2 is an intersection-union test, imputation is joint (chained equations), inference uses t reference
distributions, and the main-to-cumulative rule uses one confidence level throughout.

Estimands (balanced accuracy, 0-1 scale; positive numbers mean E is worse):
  H1 (primary)   impaired independent capability on the exposed rules: T2 Y1, A minus E, ANCOVA on pretest (A and E
                 only). One-sided alpha 0.025.
  H2 (secondary) loss of previously acquired capability caused by the encoding: T2 Y2 (R0), ANCOVA on B0 and pretest.
                 Supported only if BOTH A minus E > 0 (same exposure, different format: the encoding's effect) AND
                 N minus E > 0 (E below the natural course of forgetting, regression and decay), each one-sided 0.025
                 (intersection-union test: no adjustment needed; p = the larger p). Holm with H3.
                 Reported beside it: N minus A on R0, the effect of exposure itself (interference), descriptive.
  H3 (secondary) recovery in the practised format: (E_Y4 - E_Y1) - (A_Y4 - A_Y1) at T2, i.e. how much smaller E's
                 deficit is in its practised format than unaided. Algebraically H3 = H1 + (E - A on Y4), so it adds
                 information only together with H1 and the format-matched gap. One-sided 0.025, Holm with H2.
  E1 / E2        TOST at SESOI 0.06 on H1 and on A minus E for R0 (90% CI within +/-0.06).
Missing data: baseline covariates (pretest, B0; measured before allocation) mean-imputed; T1 and T2 outcomes by
chained-equation multiple imputation within arm (m = 20, 10 iterations, posterior parameter draws), Rubin's rules with
Barnard-Rubin degrees of freedom; delta-adjusted tipping point. Sensitivity: complete cases, bootstrap, unseen items,
actual interval, encoded support.
"""
import csv
import json
import math
import sys

import numpy as np

SESOI = 0.06
ALPHA1 = 0.025          # one-sided, H1, H2 components, H3
ALPHA_TOST = 0.05
M_IMPUTE = 20
N_ITER = 10
Z = {0.025: 1.959964, 0.05: 1.644854, 0.10: 1.281552, 0.20: 0.841621}
BASELINE = ("pretest", "b0_r0")
IMPUTED = ("t1_y1", "t1_y2", "t2_y1", "t2_y2", "t2_y3", "t2_y4")
T2_OUT = ("t2_y1", "t2_y2", "t2_y3", "t2_y4")
# Estimability floor (v1.2.1): a contrast is estimated only if every arm in it has at least this many observed values
# of each outcome it uses. Below it, imputation has almost nothing to draw from (one observed value gives identical
# imputations and zero between-imputation variance) and HC3 can give a row leverage 1, so p-values are not valid.
# Equal to the imputation model's own minimum, len(BASELINE) + other outcomes + 3. No participant is excluded by it.
MIN_OBS_PER_ARM = 10


# ---------------------------------------------------------------------------------------------- t distribution
def _betacf(a, b, x):
    """Continued fraction for the regularized incomplete beta (Numerical Recipes, Lentz's method)."""
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c if abs(1 + aa / c) > 1e-300 else 1e-300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c if abs(1 + aa / c) > 1e-300 else 1e-300
        de = d * c
        h *= de
        if abs(de - 1) < 1e-12:
            break
    return h


def betainc(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def t_sf(t, df):
    """P(T > t) for Student's t with df degrees of freedom (df may be non-integer; inf -> normal)."""
    if not math.isfinite(df) or df > 1e6:
        return 0.5 * math.erfc(t / math.sqrt(2))
    x = df / (df + t * t)
    tail = 0.5 * betainc(df / 2, 0.5, x)
    return tail if t > 0 else 1 - tail


def t_quantile(p, df):
    """Upper-tail quantile: the t with P(T > t) = p (bisection)."""
    lo, hi = 0.0, 50.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if t_sf(mid, df) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------------------------------------- regression
def ols(y, X):
    """OLS with HC3 standard errors. Returns beta, cov(HC3), residual SD, df."""
    XtX_inv = np.linalg.pinv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    r = y - X @ beta
    h = np.einsum("ij,jk,ik->i", X, XtX_inv, X)
    w = (r / np.clip(1 - h, 1e-8, None)) ** 2
    cov = XtX_inv @ (X.T * w) @ X @ XtX_inv
    df = len(y) - X.shape[1]
    return beta, cov, float(np.sqrt(r @ r / max(df, 1))), df


def design(rows, arms, cov_names, contrast_arm):
    """Rows restricted to `arms`; columns: intercept, indicator(contrast_arm), centred covariates."""
    sel = [r for r in rows if r["arm"] in arms]
    X = np.array([[1.0, 1.0 if r["arm"] == contrast_arm else 0.0] + [r[c] for c in cov_names] for r in sel], float)
    if X.shape[1] > 2:
        X[:, 2:] -= X[:, 2:].mean(0)
    return sel, X


def fit(rows, yfun, arms, covs, contrast_arm):
    sel, X = design(rows, arms, covs, contrast_arm)
    y = np.array([yfun(r) for r in sel], float)
    beta, cov, sd, df = ols(y, X)
    return float(beta[1]), float(cov[1, 1]), sd, df


# contrasts: each returns (estimate, variance, residual SD, df); positive = E worse unless stated
def h1_contrast(rows, y="t2_y1", extra=()):
    return fit(rows, lambda r: r[y], ("A", "E"), ("pretest",) + tuple(extra), "A")


def r0_contrast(rows, other):
    """`other` minus E (or N minus A when other == 'NA') on T2 Y2, ANCOVA on B0 and pretest."""
    if other == "NA":
        return fit(rows, lambda r: r["t2_y2"], ("N", "A"), ("b0_r0", "pretest"), "N")
    return fit(rows, lambda r: r["t2_y2"], (other, "E"), ("b0_r0", "pretest"), other)


def h3_contrast(rows):
    return fit(rows, lambda r: r["t2_y4"] - r["t2_y1"], ("A", "E"), ("pretest",), "E")


def aided_gap(rows):
    """E minus A on the format-matched block (Y4): near zero means E's capability is intact in its practised format."""
    return fit(rows, lambda r: r["t2_y4"], ("A", "E"), ("pretest",), "E")


# ---------------------------------------------------------------------------------------------- imputation
def _draw_reg(rng, X, y):
    XtX_inv = np.linalg.pinv(X.T @ X)
    b = XtX_inv @ X.T @ y
    res = y - X @ b
    df = max(len(y) - X.shape[1], 1)
    sigma2 = (res @ res) / rng.chisquare(df)
    return rng.multivariate_normal(b, XtX_inv * sigma2), math.sqrt(sigma2)


def impute_once(rows, rng, n_iter=N_ITER):
    """One imputed copy. Baseline covariates: mean over all allocated participants (they precede allocation).
    Outcomes: chained equations within arm; each variable regressed on the baseline and every other outcome, with
    parameters drawn from their approximate posterior; values clipped to [0, 1]."""
    out = [dict(r) for r in rows]
    for c in BASELINE:
        vals = [r[c] for r in out if r.get(c) is not None]
        m = float(np.mean(vals)) if vals else 0.5
        for r in out:
            if r.get(c) is None:
                r[c] = m
    for arm in ("A", "E", "N"):
        idx = [i for i, r in enumerate(out) if r["arm"] == arm]
        if not idx:
            continue
        miss = {v: [i for i in idx if rows[i].get(v) is None] for v in IMPUTED}
        if not any(miss.values()):
            continue
        # a variable with no observed value in this arm cannot be imputed within arm: it stays missing (contrasts that
        # need it are then reported as not estimable) and is not used as a predictor
        usable = [v for v in IMPUTED if any(rows[i].get(v) is not None for i in idx)]
        for v in usable:                                  # start from observed means
            obs = [out[i][v] for i in idx if rows[i].get(v) is not None]
            m = float(np.mean(obs))
            for i in miss[v]:
                out[i][v] = m
        for _ in range(n_iter):
            for v in usable:
                if not miss[v]:
                    continue
                others = [w for w in usable if w != v]
                obs = [i for i in idx if rows[i].get(v) is not None]
                if len(obs) < len(BASELINE) + len(others) + 3:   # too few to regress: draw around the observed mean
                    others = []
                X = np.array([[1.0] + [out[i][c] for c in BASELINE + tuple(others)] for i in obs])
                y = np.array([out[i][v] for i in obs])
                b, s = _draw_reg(rng, X, y)
                Xm = np.array([[1.0] + [out[i][c] for c in BASELINE + tuple(others)] for i in miss[v]])
                draws = Xm @ b + rng.normal(0, s, len(miss[v]))
                for i, d in zip(miss[v], draws):
                    out[i][v] = float(np.clip(d, 0, 1))
    for i, r in enumerate(out):
        r["_imputed"] = [v for v in IMPUTED if rows[i].get(v) is None]
    return out


def imputations(rows, m=M_IMPUTE, seed=1):
    needs = any(r.get(v) is None for r in rows for v in IMPUTED + BASELINE)
    if not needs:
        return [rows]
    rng = np.random.default_rng(seed)
    return [impute_once(rows, rng) for _ in range(m)]


SE_TOL = 1e-10


def not_estimable(reason):
    return {"est": float("nan"), "se": float("nan"), "df": float("nan"), "resid_sd": float("nan"), "m": 0,
            "estimable": False, "reason": reason}


def pool(imps, fn, n_obs_df=None):
    """Rubin's rules with Barnard-Rubin degrees of freedom. A contrast that cannot be computed (an arm with no
    observed outcome, too few rows) or whose standard error is zero or not finite is returned as not estimable."""
    try:
        res = [fn(d) for d in imps]
    except (TypeError, ValueError, ZeroDivisionError, np.linalg.LinAlgError, IndexError, KeyError) as e:
        return not_estimable("%s: %s" % (type(e).__name__, e))
    if any(not all(math.isfinite(x) for x in (r[0], r[1], r[2], r[3])) for r in res) or any(r[3] < 1 for r in res):
        return not_estimable("non-finite estimate, variance or degrees of freedom")
    ests = np.array([r[0] for r in res])
    vars_ = np.array([r[1] for r in res])
    df_com = res[0][3]
    m = len(res)
    qbar, ubar = float(ests.mean()), float(vars_.mean())
    if m == 1:
        if ubar <= SE_TOL ** 2:
            return not_estimable("zero standard error")
        return {"est": qbar, "se": math.sqrt(ubar), "df": df_com, "resid_sd": res[0][2], "m": 0, "estimable": True}
    b = float(ests.var(ddof=1))
    t = ubar + (1 + 1 / m) * b
    lam = (1 + 1 / m) * b / t if t > 0 else 0.0
    df_old = (m - 1) / lam ** 2 if lam > 0 else float("inf")
    df_obs = (df_com + 1) / (df_com + 3) * df_com * (1 - lam)
    df = 1 / (1 / df_old + 1 / df_obs) if math.isfinite(df_old) else df_obs
    if t <= SE_TOL ** 2 or not math.isfinite(df) or df < 1:
        return not_estimable("zero standard error or degenerate degrees of freedom")
    return {"est": qbar, "se": math.sqrt(t), "df": df, "resid_sd": float(np.mean([r[2] for r in res])), "m": m,
            "estimable": True}


def one_sided(r, alpha=ALPHA1):
    if not r.get("estimable", True) or not (math.isfinite(r["se"]) and r["se"] > SE_TOL):
        return dict(r, estimable=False, t=float("nan"), p=float("nan"), lower=float("nan"), upper=float("nan"))
    tq = t_quantile(alpha, r["df"])
    return dict(r, t=r["est"] / r["se"], p=t_sf(r["est"] / r["se"], r["df"]), lower=r["est"] - tq * r["se"],
                upper=r["est"] + tq * r["se"])


def tost(r, sesoi=SESOI, alpha=ALPHA_TOST):
    if not r.get("estimable", True) or not (math.isfinite(r["se"]) and r["se"] > SE_TOL):
        return {"ci90": [float("nan"), float("nan")], "p_tost": float("nan"), "equivalent": False, "estimable": False}
    tq = t_quantile(alpha, r["df"])
    lo, hi = r["est"] - tq * r["se"], r["est"] + tq * r["se"]
    p = max(t_sf((r["est"] + sesoi) / r["se"], r["df"]), t_sf((sesoi - r["est"]) / r["se"], r["df"]))
    return {"ci90": [lo, hi], "p_tost": p, "equivalent": bool(lo > -sesoi and hi < sesoi)}


def holm(ps, alpha=ALPHA1):
    ps = [p if (isinstance(p, float) and math.isfinite(p)) else 1.0 for p in ps]   # not estimable: never rejected
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    rej = [False] * len(ps)
    for k, i in enumerate(order):
        if ps[i] <= alpha / (len(ps) - k):
            rej[i] = True
        else:
            break
    return rej


def tipping_point(rows, step=0.01, max_shift=0.30, seed=1):
    """Delta-adjusted sensitivity for H1. Imputed day-7 Y1 values are shifted in the direction adverse to H1: E's
    upward (E's missing participants did better than imputed) and A's downward (A's missing participants did worse,
    the case that manufactures a false H1). Reports the smallest shift that removes significance for E only, A only,
    and both together. None if H1 is not significant; 'no missing data' if nothing was imputed."""
    if not any(r.get("t2_y1") is None for r in rows):
        return "no missing data"
    imps = imputations(rows, seed=seed)
    base = one_sided(guarded_pool(rows, imps, h1_contrast, ("t2_y1",), "AE"))
    if not base.get("estimable", True):
        return {"estimable": False, "reason": base.get("reason", "H1 not estimable")}
    if not base["p"] <= ALPHA1:
        return None
    out = {}
    for label, arms in (("E_up", {"E": 1}), ("A_down", {"A": -1}), ("both", {"E": 1, "A": -1})):
        s, found = step, ">%.2f" % max_shift
        while s <= max_shift + 1e-9:
            shifted = []
            for d in imps:
                dd = [dict(r) for r in d]
                for r in dd:
                    if r["arm"] in arms and "t2_y1" in r["_imputed"]:
                        r["t2_y1"] = float(np.clip(r["t2_y1"] + arms[r["arm"]] * s, 0, 1))
                shifted.append(dd)
            if not one_sided(pool(shifted, h1_contrast))["p"] <= ALPHA1:
                found = round(s, 3)
                break
            s += step
        out[label] = found
    out["n_imputed"] = {a: sum(1 for r in rows if r["arm"] == a and r.get("t2_y1") is None) for a in "AEN"}
    return out


def bootstrap_h1(rows, B=2000, seed=7):
    cc = [r for r in rows if r["arm"] in ("A", "E") and r.get("t2_y1") is not None and r.get("pretest") is not None]
    rng = np.random.default_rng(seed)
    arms = {a: [r for r in cc if r["arm"] == a] for a in ("A", "E")}
    ests = []
    for _ in range(B):
        samp = []
        for a in ("A", "E"):
            g = arms[a]
            samp += [g[i] for i in rng.integers(0, len(g), len(g))]
        ests.append(h1_contrast(samp)[0])
    lo, hi = np.percentile(ests, [2.5, 97.5])
    return {"ci95": [float(lo), float(hi)], "B": B}


# ---------------------------------------------------------------------------------------------- classification
MECH = {"format_dependency": ["format_dependency"],
        "partial_dependency": ["format_dependency", "impaired_learning"],
        "dependency_residual_inconclusive": ["format_dependency"],
        "impaired_learning": ["impaired_learning"],
        "impaired_learning_dependency_inconclusive": ["impaired_learning"],
        "capability_loss": ["capability_loss"]}


def classify(h1, h1_tost, h2, h2_tost, h3, h3_tost, gap_tost, gap_worse):
    """Each mechanism is asserted only with positive evidence, and a 'pure' verdict also needs the other mechanism
    shown absent (equivalence); otherwise the verdict says what is inconclusive. Combinations are reported as mixed.

    Given H1 (a deficit on the exposed rules):
      dep  = H3 supported: the deficit is smaller in the practised format (recovery)
      imp  = E worse than A in its practised format (one-sided 0.025 on the format-matched gap)
      no_dep = recovery equivalent to zero (TOST on H3, +/-SESOI); no_imp = format-matched gap equivalent to zero
      dep and imp                -> partial_dependency (both mechanisms)
      dep and no_imp             -> format_dependency
      dep, neither imp nor no_imp -> dependency_residual_inconclusive
      imp and no_dep             -> impaired_learning
      imp, neither dep nor no_dep -> impaired_learning_dependency_inconclusive
      otherwise                  -> deficit_mechanism_inconclusive
      (imp takes precedence over no_imp when both hold: a residual deficit shown positive but smaller than the SESOI
       is reported as partial dependency, with the size in the output)
    Without H1: no_deficit if E1, else inconclusive. Prior capability: capability_loss if H2 (E below A and N on R0);
    no_loss if E2; else inconclusive. Holm couples H2 and H3, so the exposed-rules verdict can depend on H2's p."""
    v = {}
    if h1["supported"]:
        dep, imp = h3["supported"], gap_worse["p"] <= ALPHA1
        no_dep, no_imp = h3_tost["equivalent"], gap_tost["equivalent"]
        if dep and imp:
            v["exposed_rules"] = "partial_dependency"
        elif dep and no_imp:
            v["exposed_rules"] = "format_dependency"
        elif dep:
            v["exposed_rules"] = "dependency_residual_inconclusive"
        elif imp and no_dep:
            v["exposed_rules"] = "impaired_learning"
        elif imp:
            v["exposed_rules"] = "impaired_learning_dependency_inconclusive"
        else:
            v["exposed_rules"] = "deficit_mechanism_inconclusive"
    elif h1_tost["equivalent"]:
        v["exposed_rules"] = "no_deficit"
    else:
        v["exposed_rules"] = "inconclusive"
    if h2["supported"]:
        v["prior_capability"] = "capability_loss"
    elif h2_tost["equivalent"]:
        v["prior_capability"] = "no_loss"
    else:
        v["prior_capability"] = "inconclusive"
    v["mechanisms_supported"] = MECH.get(v["exposed_rules"], []) + MECH.get(v["prior_capability"], [])
    v["mixed"] = len(v["mechanisms_supported"]) >= 2
    v["any_inconclusive"] = "inconclusive" in v["exposed_rules"] or v["prior_capability"] == "inconclusive"
    return v


def too_sparse(rows, outcomes, arms):
    """Reason string if some arm has fewer than MIN_OBS_PER_ARM observed values of an outcome, else None."""
    for a in arms:
        for y in outcomes:
            n = sum(1 for r in rows if r["arm"] == a and r.get(y) is not None)
            if n < MIN_OBS_PER_ARM:
                return "arm %s has %d observed values of %s (minimum %d)" % (a, n, y, MIN_OBS_PER_ARM)
    return None


def guarded_pool(rows, imps, fn, outcomes, arms):
    why = too_sparse(rows, outcomes, arms)
    return not_estimable(why) if why else pool(imps, fn)


def main_analysis(rows, seed=1, sensitivity=True):
    imps = imputations(rows, seed=seed)
    h1 = one_sided(guarded_pool(rows, imps, h1_contrast, ("t2_y1",), "AE"))
    h1_t = tost(h1)
    ae = one_sided(guarded_pool(rows, imps, lambda d: r0_contrast(d, "A"), ("t2_y2",), "AE"))
    ne = one_sided(guarded_pool(rows, imps, lambda d: r0_contrast(d, "N"), ("t2_y2",), "NE"))
    na = one_sided(guarded_pool(rows, imps, lambda d: r0_contrast(d, "NA"), ("t2_y2",), "NA"))
    p_iut = max(ae["p"], ne["p"]) if all(math.isfinite(x) for x in (ae["p"], ne["p"])) else float("nan")
    h2 = {"A_minus_E": ae, "N_minus_E": ne, "p": p_iut, "estimable": math.isfinite(p_iut)}
    h2_t = tost(ae)
    h3 = one_sided(guarded_pool(rows, imps, h3_contrast, ("t2_y1", "t2_y4"), "AE"))
    h3_t = tost(h3)
    ag = guarded_pool(rows, imps, aided_gap, ("t2_y4",), "AE")
    ag_t = tost(ag)
    ag_worse = one_sided(dict(ag, est=-ag["est"]))
    h1["supported"] = h1["p"] <= ALPHA1
    h2["supported"], h3["supported"] = holm([h2["p"], h3["p"]])
    # v0 (draft 1.0) H2, kept for comparison: N minus E alone, Holm with H3
    h2_v0 = {"N_minus_E": ne, "p": ne["p"]}
    h2_v0["supported"] = holm([ne["p"], h3["p"]])[0]
    out = {"H1_A_minus_E_Y1": h1, "E1_TOST_Y1": h1_t,
           "H2_IUT_R0": h2, "E2_TOST_R0_A_minus_E": h2_t,
           "R0_N_minus_A_exposure_effect_descriptive": na,
           "H3_recovery_in_practised_format": h3, "H3_TOST": h3_t, "H2_v0_N_minus_E_only": h2_v0,
           "E2_v0_TOST_R0_N_minus_E": tost(ne),
           "format_matched_E_minus_A_Y4": dict(ag, **ag_t), "format_matched_A_minus_E_one_sided": ag_worse}
    out["classification"] = classify(h1, h1_t, h2, h2_t, h3, h3_t, ag_t, ag_worse)
    if sensitivity:
        try:
            out.update(sensitivities(rows, seed))
        except Exception as e:                            # a sensitivity analysis never stops the primary analysis
            out["sensitivity_error"] = "%s: %s" % (type(e).__name__, e)
    return out


def sensitivities(rows, seed):
    """Each sensitivity analysis runs on its own: one that cannot be computed is reported as not estimable and never
    removes the others or the primary analysis."""
    out = {}

    def safe(name, thunk):
        try:
            out[name] = thunk()
        except Exception as e:  # noqa: BLE001  (a sensitivity analysis must not stop the report)
            out[name] = {"estimable": False, "reason": "%s: %s" % (type(e).__name__, e)}

    cc = [r for r in rows if r.get("t2_y1") is not None and r.get("pretest") is not None]
    safe("sens_complete_case_H1", lambda: one_sided(guarded_pool(cc, [cc], h1_contrast, ("t2_y1",), "AE")))
    crit = [r for r in rows if r.get("criterion_met") == 1]

    def crit_h2():
        cimp = imputations(crit, seed=seed)
        return {"A_minus_E": one_sided(guarded_pool(crit, cimp, lambda d: r0_contrast(d, "A"), ("t2_y2",), "AE")),
                "N_minus_E": one_sided(guarded_pool(crit, cimp, lambda d: r0_contrast(d, "N"), ("t2_y2",), "NE")),
                "n": len(crit)}
    safe("sens_H2_criterion_met_only", crit_h2)
    safe("sens_bootstrap_H1", lambda: bootstrap_h1(rows))
    safe("sens_tipping_point_H1", lambda: tipping_point(rows, seed=seed))
    if all(r.get("t2_y1_unseen") is not None for r in cc if r["arm"] in "AE"):
        safe("sens_unseen_items_H1", lambda: one_sided(pool([cc], lambda d: h1_contrast(d, "t2_y1_unseen"))))
    if all(r.get("interval_days") is not None for r in cc if r["arm"] in "AE"):
        safe("sens_interval_adjusted_H1",
             lambda: one_sided(pool([cc], lambda d: h1_contrast(d, extra=("interval_days",)))))
    if all(r.get("enc_support_mean") is not None for r in cc if r["arm"] in "AE"):
        safe("sens_encoded_support_adjusted_H1",
             lambda: one_sided(pool([cc], lambda d: h1_contrast(d, extra=("enc_support_mean",)))))
    return out


# ---------------------------------------------------------------------------------------------- go / no-go
def chi2_quantile(p, df):
    """Wilson-Hilferty approximation (error < 0.5% for df >= 20)."""
    zq = {0.20: -0.841621, 0.80: 0.841621, 0.10: -1.281552, 0.90: 1.281552}[p]
    return df * (1 - 2 / (9 * df) + zq * math.sqrt(2 / (9 * df))) ** 3


def required_n_per_arm(sd, sesoi=SESOI, alpha=ALPHA1, power=0.90):
    if not math.isfinite(sd):
        return float("nan")
    zb = {0.80: 0.841621, 0.90: 1.281552, 0.95: 1.644854}[power]
    return math.ceil(2 * (Z[alpha] + zb) ** 2 * sd ** 2 / sesoi ** 2)


def sd_ucl80(rows):
    """Residual SD of the complete-case H1 ANCOVA and its upper 80% confidence limit; NaN if not estimable (an arm
    with no observed Y1, too few rows, or zero residual variance)."""
    cc = [r for r in rows if r["arm"] in ("A", "E") and r.get("t2_y1") is not None and r.get("pretest") is not None]
    if any(sum(1 for r in cc if r["arm"] == a) < MIN_OBS_PER_ARM for a in "AE"):
        return float("nan"), float("nan"), cc
    _, _, sd, df = h1_contrast(cc)
    if not (math.isfinite(sd) and sd > SE_TOL and df >= 20):
        return float("nan"), float("nan"), cc
    return sd, sd * math.sqrt(df / chi2_quantile(0.20, df)), cc


# Threshold versions. v0 = draft 1.0 as first written; kept, computed and reported beside v1 so no earlier threshold is
# silently lost. Every change and its reason: GO_NOGO.md, "Threshold history".
THRESHOLDS = {
    "v0": {"crit": 0.80, "ret_min_arm": 0.75, "ret_overall": None, "ret_gap": 0.10, "n_cap": 120, "n_ceiling": 120},
    "v1": {"crit": 0.75, "ret_min_arm": None, "ret_overall": 0.75, "ret_gap": 0.20, "n_cap": 120, "n_ceiling": 160},
}


def pilot_go(rows, version="v1"):
    """Pilot (about 30 per arm) to main study. Every criterion is objective and computed here; the pilot effect size
    is reported but enters no criterion."""
    T = THRESHOLDS[version]
    n_cap, n_ceiling = T["n_cap"], T["n_ceiling"]
    A = [r for r in rows if r["arm"] == "A"]
    E = [r for r in rows if r["arm"] == "E"]

    def mean(xs):
        xs = [x for x in xs if x is not None]
        return float(np.mean(xs)) if xs else float("nan")

    def lower80(xs):
        xs = np.array([x for x in xs if x is not None], float)
        if len(xs) < 2:
            return float("nan")
        return float(xs.mean() - Z[0.20] * xs.std(ddof=1) / math.sqrt(len(xs)))

    g = {}
    fa = [r["feas_acc"] for r in A if r.get("feas_acc") is not None]
    fe = [r["feas_acc"] for r in E if r.get("feas_acc") is not None]
    gap = mean(fa) - mean(fe)
    se_gap = (math.sqrt(np.var(fa, ddof=1) / len(fa) + np.var(fe, ddof=1) / len(fe))
              if len(fa) >= 2 and len(fe) >= 2 else float("nan"))
    g["G1_feasibility"] = {"A": mean(fa), "E": mean(fe), "gap_A_minus_E": gap, "gap_upper80": gap + Z[0.20] * se_gap,
                           "pass": mean(fa) >= 0.90 and mean(fe) >= 0.90 and gap + Z[0.20] * se_gap <= 0.05}
    ya = [r.get("t2_y1") for r in A]
    g["G2_difficulty"] = {"A_mean": mean(ya), "A_lower80": lower80(ya),
                          "pass": mean(ya) >= 0.65 and lower80(ya) >= 0.60 and mean(ya) <= 0.92}
    crit = [r.get("criterion_met") for r in rows]
    b0 = [r.get("b0_r0") for r in rows]
    g["G3_prior_capability"] = {"criterion_rate": mean(crit), "b0_mean": mean(b0),
                                "pass": mean(crit) >= T["crit"] and mean(b0) <= 0.95}
    nexec = sum(int(r.get("n_executed_without_input") or 0) for r in rows)
    g["G4_fidelity"] = {"executed_without_input": nexec,
                        "note": "a log-integrity check; the other half of G4, generate.py --check-ids N over every "
                                "frozen participant ID, is run separately and must pass before the pilot",
                        "pass": nexec == 0}
    ret = {a: mean([returned(r) for r in rows if r["arm"] == a]) for a in ("A", "E", "N")}
    overall = mean([returned(r) for r in rows])               # participant-weighted
    g["G5_retention"] = {"by_arm": ret, "overall": overall,
                         "max_gap": max(ret.values()) - min(ret.values()),
                         "pass": (T["ret_overall"] is None or overall >= T["ret_overall"])
                         and (T["ret_min_arm"] is None or min(ret.values()) >= T["ret_min_arm"])
                         and max(ret.values()) - min(ret.values()) <= T["ret_gap"]}
    # G6: split-half reliability within arm (deviations from arm means), Spearman-Brown
    dev = []
    for arm in ("A", "E"):
        pr = np.array([(r["t2_y1_odd"], r["t2_y1_even"]) for r in rows if r["arm"] == arm
                       and r.get("t2_y1_odd") is not None and r.get("t2_y1_even") is not None], float)
        if len(pr):
            dev.append(pr - pr.mean(0) if version == "v1" else pr)      # v0 pooled the arms without centring
    rel = None
    if dev and sum(len(d) for d in dev) >= 10:
        d = np.vstack(dev)
        rho = float(np.corrcoef(d[:, 0], d[:, 1])[0, 1])
        rel = 2 * rho / (1 + rho)
    g["G6_reliability"] = {"split_half_sb": rel, "within_arm": version == "v1",
                           "pass": rel is not None and rel >= 0.60}
    sd, ucl, cc = sd_ucl80(rows)
    n_req = required_n_per_arm(ucl)
    g["G7_sample_size"] = {"resid_sd": sd, "resid_sd_ucl80": ucl, "n_per_arm_required": n_req,
                           "n_per_arm_with_15pct_attrition": math.ceil(n_req / 0.85) if math.isfinite(n_req) else None,
                           "tier": "not estimable" if not math.isfinite(n_req) else "within plan" if n_req <= n_cap else
                           "larger sample needed (author approval)" if n_req <= n_ceiling else "redesign",
                           "pass": math.isfinite(n_req) and n_req <= n_ceiling}
    try:
        est, var, _, _ = h1_contrast(cc)
    except (ValueError, np.linalg.LinAlgError, IndexError):
        est, var = float("nan"), float("nan")
    g["descriptive_only_pilot_effect"] = {"A_minus_E": est, "se": math.sqrt(var) if var >= 0 else float("nan"),
                                          "note": "not used in any go/no-go criterion"}
    passed = all(v["pass"] for k, v in g.items() if k.startswith("G"))
    if not passed:
        g["decision"] = "NO-GO (revise and re-pilot the failing component; no main study)"
    elif n_req > n_cap:
        g["decision"] = ("CONDITIONAL GO: every criterion met but the variance needs %d per arm (about %d allocated); "
                         "proceeds only with the author's approval of the larger sample" %
                         (n_req, 3 * math.ceil(n_req / 0.85)))
    else:
        g["decision"] = "GO"
    g["version"] = version
    return g


def returned(r):
    """Day-7 participant return (score.py returned_d7: at least one valid day-7 item record), else any day-7 outcome
    is present. Return is not assessment completion: a returned participant can still have missing outcomes."""
    if r.get("returned_d7") is not None:
        return int(r["returned_d7"])
    return int(any(r.get(v) is not None for v in T2_OUT))


def main_validity(rows, version="v1"):
    failed = []
    fa = np.mean([r["feas_acc"] for r in rows if r["arm"] == "A" and r.get("feas_acc") is not None])
    fe = np.mean([r["feas_acc"] for r in rows if r["arm"] == "E" and r.get("feas_acc") is not None])
    if not (fa >= 0.90 and fe >= 0.90 and fa - fe <= 0.05):
        failed.append("feasibility")
    if sum(int(r.get("n_executed_without_input") or 0) for r in rows) > 0:
        failed.append("fidelity")
    ret_n = {a: [returned(r) for r in rows if r["arm"] == a] for a in "AEN"}
    ret = {a: float(np.mean(v)) for a, v in ret_n.items()}
    n = {a: len(v) for a, v in ret_n.items()}
    pbar = sum(sum(v) for v in ret_n.values()) / sum(n.values())
    chi2 = sum(n[a] * (ret[a] - pbar) ** 2 for a in ret) / max(pbar * (1 - pbar), 1e-9)
    p_chi2 = math.exp(-chi2 / 2)                      # chi-square, 2 df: survival function exp(-x/2)
    flag = max(ret.values()) - min(ret.values()) > 0.10 and p_chi2 < 0.05
    if version == "v0" and max(ret.values()) - min(ret.values()) > 0.10:
        failed.append("differential attrition")      # v0: any gap above 10 points failed validity
    return {"pass": not failed, "failed": failed, "return_by_arm": ret, "attrition_chi2_p": p_chi2,
            "differential_attrition_flag": flag}


def confirmatory_contrasts(result, version="v1"):
    h2 = result["H2_IUT_R0"]
    cs = [result["H1_A_minus_E_Y1"], result["E1_TOST_Y1"], result["E2_TOST_R0_A_minus_E"],
          result["H3_recovery_in_practised_format"]]
    if version == "v1":
        cs += [h2["A_minus_E"], h2["N_minus_E"]]
    else:
        cs += [result["H2_v0_N_minus_E_only"]["N_minus_E"], result["E2_v0_TOST_R0_N_minus_E"]]
    return cs


def main_go(result, validity, rows, version="v1"):
    """Main study to the cumulative-exposure investigation. One confidence level throughout: equivalence and the
    exclusion of SESOI-sized effects both use the 90% two-sided (95% one-sided) interval."""
    h1 = result["H1_A_minus_E_Y1"]
    h2 = result["H2_IUT_R0"] if version == "v1" else result["H2_v0_N_minus_E_only"]
    e1, e2 = result["E1_TOST_Y1"], result["E2_TOST_R0_A_minus_E"]
    if not validity["pass"]:
        d = "NO-GO: validity failed (%s); the main study is not interpretable" % ", ".join(validity["failed"])
    elif not all(c.get("estimable", True) for c in confirmatory_contrasts(result, version)):
        d = ("NOT ESTIMABLE: a confirmatory contrast (H1, H2's parts, H3 or an equivalence test) could not be "
             "estimated (for example, an arm with too few observed day-7 outcomes); no decision without the author "
             "and a statistical review")
    elif h1["supported"] or h2["supported"]:
        d = "GO"
    elif version == "v1" and e1["equivalent"] and e2["equivalent"]:
        d = "NO-GO: equivalence shown on Y1 and on R0; no cumulative study"
    elif version == "v0" and e1["equivalent"] and result["E2_v0_TOST_R0_N_minus_E"]["equivalent"]:
        d = "NO-GO: equivalence shown on Y1 and on R0 (N minus E) (v0 rule)"
    elif version == "v0" and h1["upper"] >= SESOI:
        # v0 (draft 1.0): SESOI exclusion on the 97.5% bound of Y1 only; R0 not considered
        d = "CONDITIONAL: inconclusive, an effect of SESOI size on Y1 is not excluded (v0 rule)"
    elif version == "v0":
        d = "NO-GO: effects of SESOI size on Y1 excluded (v0 rule)"
    elif e1["ci90"][1] >= SESOI or e2["ci90"][1] >= SESOI:
        d = "CONDITIONAL: inconclusive, an effect of SESOI size on Y1 or R0 is not excluded; needs author approval"
    else:
        d = "NO-GO: no SESOI-sized deficit on Y1 or R0 (upper 90% bounds below 0.06)"
    sd, ucl, _ = sd_ucl80(rows)
    return {"decision": d, "cumulative_n_per_arm_for_SESOI": required_n_per_arm(ucl), "resid_sd_ucl80": ucl}


# ---------------------------------------------------------------------------------------------- io
def read_scored(path):
    rows = []
    for r in csv.DictReader(open(path)):
        d = {}
        for k, v in r.items():
            if k in ("pid", "arm"):
                d[k] = v
            elif v in ("", "None", None):
                d[k] = None
            else:
                d[k] = float(v)
        rows.append(d)
    return rows


if __name__ == "__main__":
    args = sys.argv[1:]
    rows = read_scored(args[0])
    ver = args[args.index("--version") + 1] if "--version" in args else "v1"
    if "--pilot" in args:
        print(json.dumps(pilot_go(rows, ver), indent=1, default=str))
    else:
        res = main_analysis(rows)
        res["validity"] = main_validity(rows, ver)
        res["go_nogo"] = main_go(res, res["validity"], rows)
        print(json.dumps(res, indent=1, default=str))
