# Preregistration: can fragility profiles predict which distinctions a transformation will destroy?

Status: final text, to be frozen by timestamp together with `results/fragility/predictions.json`, before any fresh run.
It counts as frozen only if timestamp proofs of both files exist, dated before the first file in results/fragility/
other than predictions.json.

## Frozen predictions

`results/fragility/predictions.json`: 72 predicted loss probabilities, one for each of Claude Haiku, Sonnet and Opus 5.5
× summary, memory note, handoff, compaction × who had standing, which came first, whose consent, when, dispute,
content. Made by `python3 -m contradish.fragility predict` from the recorded retention runs only (model M3: system level,
shared kind difficulty, system profile, transformation profile; ridge 1.0).

## Fresh data

Fresh retention cases, never seen by any model, for each of the three models:

    python3 -c "from contradish import retention as R; R.run('anthropic:claude-haiku-5-5', 'results/fragility/haiku.json', seed=2)"

(and the same for sonnet and opus). All four transformations, 12 pairs per kind, reader claude-sonnet-5-5 as in the
retention study.

## Hypotheses

- **F1 (primary).** The frozen predictions fit the fresh data better than a shared-difficulty baseline (system level and
  kind only, fitted on the same recorded runs): higher log-likelihood.
- **F2.** Within each (system, transformation) cell, the frozen predictions rank the six kinds by fragility in the right
  order on average: mean Spearman correlation at least 0.4.
- **Reported:** the cells with the largest misses, and whether the memory-consent separation between Opus and Sonnet
  recurs.

Analysis: `python3 -m contradish.fragility confirm results/fragility/predictions.json results/fragility/haiku.json
results/fragility/sonnet.json results/fragility/opus.json`. If F1 fails, fragility profiles are not shown to predict
which distinctions are destroyed out of sample.

## Limits

Same instrument, reader and vendor as the data the predictions came from: a confirmation of predictability within this
setting, not across vendors or tasks.
