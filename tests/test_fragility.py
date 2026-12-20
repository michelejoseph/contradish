import math
import random

from contradish import fragility as FR


def _synthetic(seed=1):
    """Counts where the transformation decides which kinds are destroyed, plus a little system profile."""
    rng = random.Random(seed)
    trans = {t: {k: rng.uniform(-2.5, 1.5) for k in FR.R_KINDS} for t in FR.R_ARMS}
    sysp = {m: {k: rng.uniform(-0.3, 0.3) for k in FR.R_KINDS} for m in FR.MODELS}
    counts = {}
    for m in FR.MODELS:
        for t in FR.R_ARMS:
            for k in FR.R_KINDS:
                p = 1 / (1 + math.exp(-(trans[t][k] + sysp[m][k])))
                n = 40
                counts[(m, t, k)] = [sum(rng.random() < p for _ in range(n)), n]
    return counts


def test_transformation_profile_is_detected_and_predictive():
    c = _synthetic()
    dec = FR.decompose(c)["share_explained"]
    assert dec["transformation profile"] > dec["system profile"]
    ev = FR.evaluate(c)
    ll = ev["held_out_loglik"]
    assert ll["M3 + transformation profile"] > ll["M1 + shared kind difficulty"]
    assert ev["mean_rank_correlation"]["M3 + transformation profile"] > 0.5


def test_fit_matches_simple_rates_without_ridge():
    c = {("haiku", "summary", "consent"): [3, 10], ("haiku", "summary", "content"): [1, 10]}
    mod = FR.fit(c, 1, ridge=1e-6)
    assert abs(FR.prob(mod, ("haiku", "summary", "consent")) - 0.3) < 1e-3
    assert abs(FR.prob(mod, ("haiku", "summary", "content")) - 0.1) < 1e-3
