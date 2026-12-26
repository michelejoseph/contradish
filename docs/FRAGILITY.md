# Transformation fragility profiles

Instrument: `contradish/research/fragility.py`. Frozen predictions: `results/fragility/predictions.json`. Confirmation:
`docs/PREREGISTRATION_fragility.md`.

Not only how much a transformation loses, but **which distinctions it destroys**. A **fragility profile** F(m, t, k)
is the probability that system m, performing transformation t, destroys a distinction of kind k. The question is where
fragility lives:

- **shared difficulty:** some kinds are hard for every system under every transformation;
- **system profile:** this system is fragile on this kind whatever it is doing;
- **transformation profile:** this transformation destroys this kind whichever system performs it;
- **the pair:** only this system under this transformation.

## Exploratory results (recorded runs)

Two data sets: the retention study (Claude Haiku, Sonnet, Opus 5.5 × summary, memory note, handoff, compaction × who
had standing, which came first, whose consent, when, a dispute, content; 12 pairs per cell) and the permission study
(× default, relevance-told and slot compressions × who, when, count, status, condition, revocation; excluded kinds left
out).

**Where the variation lives** (share of the deviance beyond each system's overall level):

| | Retention | Permission |
|---|---|---|
| Shared kind difficulty | 26% | 13% |
| System profile | 13% | 19% |
| **Transformation profile** | **47%** | **57%** |
| The pair (residual) | 14% | 11% |

**Can it be predicted?** Hold out one (system, transformation) cell, fit on every other, predict which kinds the
held-out cell destroys:

| | Retention: log-likelihood | rank correlation | Permission: log-likelihood | rank correlation |
|---|---|---|---|---|
| System level only | −565.5 | | −489.6 | |
| + shared kind difficulty | −532.6 | 0.53 | −491.6 | 0.12 |
| + system profile | −526.4 | **0.72** | −503.2 | 0.15 |
| + transformation profile | **−497.5** | 0.60 | **−465.9** | **0.48** |

## What this says

1. **Fragility profiles exist and are measurable**, and which distinctions a transformation will destroy can be
   predicted for a system-transformation pair never observed together: the full model's held-out likelihood beats
   every simpler one in both data sets.
2. **Most of it belongs to the transformation, not the system.** Handoffs destroy consent and timing for every model;
   compaction spares almost everything; memory notes lose consent more than summaries do. Which distinctions survive
   is mostly decided by what the transformation is for.
3. **System profiles are real but smaller** (13-19%), and on small data they overfit (permission: adding them alone
   worsened the held-out fit). In the retention data they give the best kind ranking within a cell (0.72).
4. **The pair matters too** (11-14%). The largest single miss: Opus lost whose consent it was in 10 of 12 memory notes
   while Sonnet lost it in 1 of 12; the model predicted the opposite ordering. That is the separation reported in
   `docs/CORRECTABILITY.md`, now located precisely as a system-by-transformation effect that neither profile alone
   predicts.

So a system has a fragility profile, but asking "which distinctions does this system destroy?" is the wrong unit: the
predictable unit is **the system performing a given transformation**, and most of the prediction comes from the
transformation.

## Limits

Exploratory: the analysis was designed after seeing these data. Small cells (12 pairs, or 24 twin reads). One reader
per study, whose own errors are part of what is measured. Three models from one vendor. The frozen predictions and their
confirmation on fresh cases are in `docs/PREREGISTRATION_fragility.md`.
