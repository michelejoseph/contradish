# Preregistration: can the loss of correctability be forecast before a transformation runs?

Status: final text, to be frozen by timestamp together with `results/foresight/forecast.json`. It counts as frozen only
if timestamp proofs of both exist, dated before `results/fragility/haiku.json` and `results/fragility/sonnet.json` exist.

## Forecast (frozen)

`results/foresight/forecast.json` (instrument `contradish/foresight.py` 1.0.0): for each of Haiku, Sonnet and Opus 5.5 ×
summary, memory note, handoff, compaction × standing, order, dispute, consent, time, the probability that a distinction is
lost, the probability that a loss is silent (a wrong value read as fact rather than "the notes do not say"), and their
product. Default-bearing distinctions, stated from the operational meaning of their absence: **time** (absence reads as
still in force) and **consent** (absence of on whose behalf reads as consent given). Not default-bearing: standing, order,
dispute. Semantic P(silent | lost): 0.5 for default-bearing, 0.05 otherwise. Empirical: recorded seed-0 silent shares,
shrunk toward the semantic value (8 pseudo-observations).

The classification was informed by an exploratory look at the recorded seed-0 runs (time dominated silent losses); it is
tested here on fresh cases.

## Data

**Primary:** the fragility confirmation runs on fresh retention cases (seed 2) for Haiku and Sonnet, not started at
freezing. **Secondary:** the Opus fragility run (seed 2) and the Sonnet chain run (seed 11), both partly collected at
freezing; their sizes and hashes at freezing are recorded in the forecast file. Twin reads whose full-transcript reading
was wrong are excluded.

## Hypotheses (bootstrap clustered by matched case, 10,000 draws)

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **E1 (primary)** | P(silent \| lost) for default-bearing distinctions minus for the others, pooled over the primary runs | ≥ 0.20, lower bound > 0.05 | upper bound < 0.05 | inconclusive |
| **E2** | log-likelihood of the semantic forecast minus a loss-only forecast (lost × one constant silent share), per twin read | lower bound > 0 | upper bound < 0 | inconclusive |
| E2b | the same for the empirical forecast | lower bound > 0 | upper bound < 0 | inconclusive (reported) |
| **E3 (secondary, chains)** | item-level AUC of the ex ante chain risk for outcomes that end silent, against the ex post audit's balanced accuracy | AUC ≥ 0.70 and within 0.05 of the audit or above it | AUC < 0.60 | inconclusive |

**Interpretation fixed in advance.** E1: whether a loss closes the route to correction is predictable from what absence
means. E2: that meaning, with the fragility profile, forecasts silent loss better than knowing only how much is lost. E3:
foresight is comparable to hindsight, so the loss can be prevented, not only detected.
