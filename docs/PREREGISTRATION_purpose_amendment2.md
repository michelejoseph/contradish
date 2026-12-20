# Amendment 2 to docs/PREREGISTRATION_purpose.md

Dated 2026-12-20, after amendment 1 was timestamped, before any note was written or any model was run. It counts only if
a timestamp proof docs/PREREGISTRATION_purpose_amendment2.md.ots exists, dated before the first file in results/purpose/
other than packets. The seed-3 design (digest `373c055cee1fc4c9`) and its packets are unchanged.

## 1. Clustered uncertainty (replaces the bootstrap over pairs)

Repeated notes from the same participant, the two writers of each matched pair, and scores from the same scorer are not
independent observations. All intervals use a crossed-cluster ("pigeonhole") bootstrap (Owen 2007): matched cases,
writers and scorers are each resampled with replacement, independently, and each pair outcome is weighted by the product
of the multiplicities of its case, its two writers (people only; a model is a single writer) and its scorers
(human-scored analyses). This is conservative for crossed designs. Implemented in `contradish.purpose.resample`.

## 2. What the pooled tests can claim (replaces amendment 1, section 3, on pooling)

People and three related Claude models are not four independent kinds of intelligence. Pooled estimates weight each
**family** equally (people; Claude models; any other vendor's models as their own family), and each model equally within
its family. With people and one model family, the study is a limited test of whether one human sample and one family of
related models share a purpose-driven pattern of loss. It cannot establish universality, and results are reported in
those terms.

## 3. Sample size and what it allows (added)

Under the clustered bootstrap, simulations in which people follow the frozen profile exactly give these chances that
H1 meets amendment 1's "supported" rule (estimate at least 0.50, lower bound above 0.20): about 17% with 24
participants, 17% with 48, 67% with 96. With 24 participants, H1 is therefore expected to be inconclusive even if the
profile is right. The target is **96 writers**: four packet sets (seeds 3-6, `python3 -m contradish.purpose packets
--seed N`), each with its own participant codes. Whatever number of writers completes is analysed; the achieved number is
reported beside the simulated chance of support at that number. People-only H2a had little chance of meeting its rule at
any of these sizes in simulation and is reported descriptively; the family-pooled H2a remains primary.

## 4. The prospective prediction of human loss, published in advance (added)

`results/purpose/human_predictions.json` (made by `python3 -m contradish.purpose human-predictions`, timestamped with
this amendment) states, for each purpose and distinction, the loss rate people are predicted to show in free writing:
the average of the three Claude models' frozen predictions (`results/fragility/predictions.json`), the range across
the models, and the predicted rank of each distinction within each purpose. No human data inform it. For example: in
handoffs, people are predicted to lose whose consent it was in 86% of pairs and when an instruction applies in 86%,
against 37% for who had standing; in compactions, timing 33% and order 7%.

Models and people may differ in overall level (people might lose more or less of everything) while sharing the pattern.
So, besides the absolute error in amendment 1, one further measure is fixed now: **level-calibrated error**. Writers are
split in two halves by participant code; a single logit offset is fitted to the frozen profile on one half's
free-writing pairs and the other half's per-cell loss rates are predicted, in both directions, averaged. The profile's
shape is never refitted on human data (`contradish.purpose.calibrated_mae`).

| | Supported | Not supported | Otherwise |
|---|---|---|---|
| Level-calibrated error | at most 0.12, and below the absolute error of shared difficulty by at least 0.03 | not below shared difficulty's error | inconclusive |

The profile **prospectively predicts human information loss** if H1 (ranking) is supported and either the absolute or
the level-calibrated error rule is supported: it gets the order right, and either the levels or, after one shared
offset, the cell-by-cell rates.
