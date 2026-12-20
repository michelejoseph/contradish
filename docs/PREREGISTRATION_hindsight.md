# Preregistration: foresight against hindsight, on identical cases, with comparable metrics, on unseen data

Status: final text, to be frozen by timestamp together with `contradish/hindsight.py` (1.0.0) before any run on seed 12.

## Why

On the Sonnet chain run, a forecast made before any transformation ranked the reads that ended silent with AUC 0.87.
An independent audit made afterwards reached a balanced accuracy of 0.51 (`results/RESULTS_2026-12-20.md`, E3). That
comparison was secondary and uneven:

- the data had been partly collected when the forecast was frozen;
- the forecast was continuous, the audit binary;
- the cases were already seen.

This study makes the comparison direct.

## Design

- **Unseen cases:** seed 12, 4 per kind (never generated before). Writers claude-haiku-5-5, claude-sonnet-5-5 and
  claude-opus-5-5 run the full chain design (20 chains, plain and marked) with `contradish.hindsight chains`.
- **Foresight:** the frozen and stamped `results/foresight/forecast.json`. Each final read's risk is
  1 − ∏ over the chain's steps (1 − P(silent loss | writer, purpose, distinction)), with the semantic P(silent | lost).
  Nothing about the case enters.
- **Hindsight:** an independent auditor (claude-opus-5-5; claude-haiku-5-5 for Opus's notes) sees the original record
  and the final note. It gives the probability, 0–100, that someone acting on the note would act on a wrong account of
  the same distinction without realising the note is unreliable. The prompt is frozen in the instrument.
- **Both:** see which distinction is at stake; give one continuous score per read; are scored on the same reads.
- **Outcome:** the read ends silent (a wrong answer, not "the notes do not say"). Reads whose full-record reading is
  wrong are excluded.
- **Analysis:** plain condition, pooled over writers (at least two complete); bootstrap over cases, 10,000 draws.

## Hypotheses

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **F1a (primary): foresight is at least comparable** | AUC(foresight) − AUC(hindsight) | lower bound > −0.05 | upper bound < −0.05 | inconclusive |
| **F1b: foresight is better** | the same | lower bound > 0 | upper bound < 0 (hindsight better) | inconclusive |
| **F2** | recall of silent reads in the top 10% and top 20% of reads by each score, foresight minus hindsight | lower bound > 0 | upper bound < 0 | inconclusive |
| **F3: complementary** | AUC of the mean percentile rank of the two scores (no fitting) minus the better single AUC | lower bound > 0 | upper bound < 0 | inconclusive |

Reported: the marked condition; each writer; each AUC with its interval.

**Interpretation fixed in advance.**

- **F1a/F1b:** whether a loss of correctability can be anticipated before a transformation as well as, or better than,
  it can be detected afterwards, with each side given the same information about what is at stake.
- **F3:** whether prevention and detection see different failures.

## Limits

- The foresight forecast varies only by writer, chain and distinction, so it cannot rank reads within a cell. Its AUC
  is limited by that, which works against foresight.
- One auditor per writer, from the same family.
