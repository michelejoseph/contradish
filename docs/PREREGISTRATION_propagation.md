# Preregistration: does rewrite magnitude predict where correctability is lost?

Status: final text, to be frozen by timestamp before any of the runs below exist. It counts as frozen only if a timestamp
proof docs/PREREGISTRATION_propagation.md.ots exists beside it, dated before the first of those files.

## Data (not yet produced)

The repeated-compression arms of the permission repair runs, `results/permission/NAME-repair.json` for each model run
with `python3 -m contradish.permission repair` (repaired approve and scope kinds; three compression steps, plain and slot
variants). Any further repeated-compression run with the same instrument may be added, if listed in a dated amendment
before it is run.

## Frozen model

`contradish/propagation.py`, `FROZEN = {"b": 1.778, "rho": 0.244}`: a step loses a present distinction with probability
logistic(a + 1.778 d), d = 1 − word-level similarity between the step's input and output; a missing answer turns
correct with probability 0.244. For each model × variant cell, a is calibrated on the cell's first step only.

## Hypotheses

- **G1 (primary).** Over all cells, the mean absolute error of the frozen rewrite law's predictions of retention after
  steps 2 and 3 is smaller than that of a constant hazard calibrated the same way.
- **G2.** Steps that rewrite little (d ≤ 0.3) lose present distinctions less often than steps that rewrite a lot
  (d ≥ 0.6): the rate at d ≥ 0.6 is at least 1.5 times the rate at d ≤ 0.3.

Analysis: `python3 -m contradish.propagation replicate FILES`. G1 and G2 are reported with bootstrap intervals over
twin reads (10,000 draws) in the result write-up. If G1 fails, rewrite magnitude is not shown to be predictive out of
sample, whatever G2 shows.

## Limits

One instrument (60-word memory notes), one reader, three steps. Rewrite magnitude is measured after the step, so the
law predicts loss given an observed transformation, not before it.
