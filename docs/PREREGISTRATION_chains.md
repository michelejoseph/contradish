# Preregistration: do selective losses accumulate across chains of purposes, and does marking keep them correctable?

Status: final text, to be frozen by timestamp together with `results/chains/predictions.json` before any run. It counts
as frozen only if timestamp proofs of both exist, dated before the first file in results/chains/ other than the
predictions.

## Design

Instrument `contradish/chains.py` version 1.0.0: fresh retention pairs (seed 11, 8 per kind; the five assigned kinds are
scored, content runs as a control), 20 chains (4 single purposes, 12 ordered pairs, 4 triples), conditions plain and
marked, reader claude-sonnet-5-5. Models: claude-sonnet-5-5 (primary), claude-haiku-5-5 and claude-opus-5-5. Predictions:
`results/chains/predictions.json`, from the frozen fragility profile (`results/fragility/predictions.json`, timestamped
2026-12-20), for each model, chain and distinction, under the product law and three simpler models (first step only;
product without interaction; chain-blind).

## Hypotheses, per model (bootstrap over matched cases, 10,000 draws, 95% intervals)

| | Measure (plain condition unless stated) | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **C1 (primary)** | Spearman between the product law's predicted loss and observed loss over the 100 chain × distinction cells | ≥ 0.50, lower bound > 0.20 | < 0.30 or interval including 0 | inconclusive |
| C1 (accuracy) | mean absolute error of the product law, against first-step-only and chain-blind | at least 0.03 below both | not below both | inconclusive |
| **C1b (accumulation)** | pair-level log-likelihood, product law minus first step only | lower bound > 0 | upper bound < 0 | inconclusive |
| **C2 (selectivity in chains)** | pair-level log-likelihood, product law minus product without interaction | lower bound > 0 | upper bound < 0 | inconclusive |
| **C4 (correctability)** | share of pairs with a silent loss, marked minus plain | ≤ −0.10, upper bound < 0 | lower bound > −0.05 | inconclusive |
| C4 (recovery) | (correctable − retained) in marked minus the same in plain | ≥ 0.10, lower bound > 0 | upper bound < 0.05 | inconclusive |

Reported: hollowing (C3, complementary minus overlapping two-step chains, observed against the predicted 0.06); retention
in marked against plain (the cost of marks under a 200-word cap); all four models' errors per cell.

**Interpretation fixed in advance.** C1 and C1b: selective losses accumulate as the product law says. C2 adds that which
purposes are chained, not just how many lossy steps, decides what survives. C4: independent recovery, made possible by
marking, decides whether losses become permanent. The combined law is supported for a model only if C1, C1b, C2 and C4
are all supported.

## Limits

Models only (a human version would need people to rewrite each other's notes in sequence); one reader; the route back is
the original session, so recovery is measured as the ceiling read, an upper bound on real recovery; three chain lengths.
