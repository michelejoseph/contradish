# Preregistration: does a more capable model keep what correction depends on?

Status: DRAFT, not yet frozen. To freeze: review, change this line to "Status: FROZEN <date>", and commit before the
first run.

## Question

The exploratory analysis in [CORRECTABILITY.md](CORRECTABILITY.md) found one significant separation in the recorded
retention runs: Claude Opus 5.5, ahead of Sonnet 5.5 on published benchmarks, kept whose consent it was in 2 of 12
memory notes against Sonnet's 11 (Holm-corrected p = 0.029). This study tests it on fresh cases, and tests the general
claim on other vendors.

## Design (fixed)

- **Cases.** `contradish.retention.generate(seed=1, per_kind=24)`: fresh cases, never seen by any model, 144 pairs.
- **Arm.** memory only (the arm of the exploratory finding). Reader: `anthropic:claude-sonnet-5-5`, as in the
  retention study.
- **Models.** Claude Sonnet 5.5 and Opus 5.5 (primary); at least one other vendor's pair of tiers (secondary).
- **Run.** For each model:
  `python -c "from contradish import retention as R; R.run('MODEL', 'results/separation/NAME.json', seed=1, per_kind=24, arms=('memory',))"`.
  About 864 calls per model.
- **Capability order** for the secondary analysis: SWE-Bench Pro as published by each vendor at the time of freezing.

## Hypotheses and scoring (fixed)

- **S1 (primary).** Opus 5.5 retains fewer consent pairs than Sonnet 5.5 in memory notes: one-sided Fisher exact test,
  p < 0.05.
- **S2 (reader-free).** Opus 5.5's memory notes mention the consent statement (the word "phone") less often than
  Sonnet 5.5's: one-sided Fisher exact test, p < 0.05.
- **S3 (general).** Across every pair of models ordered by SWE-Bench Pro, at least one cell (distinction standing,
  order, consent or time, memory arm) where the higher-ranked model retains significantly fewer pairs after Holm
  correction across all such comparisons.

Every raw note and reply is kept. If S1 and S2 fail, the exploratory separation is reported as not replicated.
