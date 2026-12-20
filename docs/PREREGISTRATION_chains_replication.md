# Preregistration: replicating the chain findings across models and vendors

Status: final text, to be frozen by timestamp before any replication run. The vendor arm also needs
`docs/vendor_roster.json`, with real writers filled in, stamped before the first vendor profile run.

## What is being replicated

Sonnet's chain run (`results/RESULTS_2026-12-20.md`) found:

| Finding | Sonnet's verdict |
|---|---|
| C1: loss across chains is forecast by fragility profiles | supported |
| C1 accuracy: the product law beats first-step-only and chain-blind | not supported |
| O1, O2: order matters as the attenuated law predicts | supported |
| C4 recovery: marking makes losses recoverable | supported |
| C5: an independent audit catches silent losses in plain chains | not supported (12%) |

Each finding is tested with the same measures and decision rules as `docs/PREREGISTRATION_chains.md` and its amendment 1.
Each writer is scored against forecasts frozen before its chain run.

## Arm 1: other models of the same family

- **Writers:** claude-haiku-5-5 and claude-opus-5-5.
- **Chains:** the same cases as Sonnet (seed 11, 4 per kind), `python3 -m contradish.chains run --per-kind 4`.
- **Forecasts:** those already frozen (`results/chains/predictions.json`, `predictions_attenuated.json`).
- **Auditors:** as preregistered (Opus audits Haiku; Haiku audits Opus).

## Arm 2: other vendors

For each writer in the stamped roster, in order, with each output stamped before the next stage:

1. **Profile:** the retention cases of seed 0, 12 per kind, the same fixed reader (claude-sonnet-5-5):
   `contradish.vendors profile`.
2. **Forecasts:**
   - the writer's profile is shrunk toward the mean Anthropic profile with 4 pseudo-observations;
   - the product law, its comparisons and the attenuated law use the same rho (0.432);
   - built with `contradish.vendors predict`.
3. **Chains:** the same cases as Sonnet (seed 11, 4 per kind), audited by claude-opus-5-5: `contradish.vendors run`.
4. **Scoring:** `contradish.vendors score`.

## What counts as replication

- A finding **replicates across models** if every Anthropic replication reaches the same verdict as Sonnet. For C1
  accuracy and C5, the same verdict means not supported.
- A finding **replicates across vendors** if at least two thirds of the roster writers reach Sonnet's verdict.
- A writer whose test is inconclusive counts against replication.
- Each writer's estimates and intervals are reported, so that differences in size are visible as well as verdicts.

**Interpretation fixed in advance.**

- **Replication across vendors:** the chain findings describe lossy transformation by language models generally, not
  one model family.
- **Failure on C1 or O2 for a vendor:** profiles or the propagation law do not transfer to that writer.
- **Success on C5 for a vendor:** that vendor's silent losses are more detectable, and the "audits miss confident
  errors" finding is family-specific.

## Limits

- The reader and the auditor are Anthropic models in every arm. The vendor arm varies the writer only.
- The shrinkage toward Anthropic profiles makes the vendor forecasts partly borrowed. That works against a vendor
  replication if vendors differ, not for it.
