# Predicting, propagating and intervening on semantic loss

Instruments: `contradish/intervene.py`, `contradish/stability.py`. Preregistration: `docs/PREREGISTRATION_intervene.md`.

**The vulnerability of meaning to intelligent transformation may be more predictable than its actual disappearance is
recognisable.** On unseen cases a forecast made before any transformation beat an auditor who saw the outcome (AUC
0.84 against 0.66), and the attenuated propagation law replicated in three models. The remaining link is whether
prediction tells us where and when to intervene.

## Targeting

Each strategy protects one distinction in the first step:

| Strategy | Chooses the distinction from |
|---|---|
| category | the frozen forecast: the same for every case of a writer and chain |
| case | a cheap model reading this case's record |
| random | chance |
| oracle | the distinction the case actually hinges on |

## Timing, with information equalised

The oracle distinction is patched after step 1, 2 or 3:
- **with the original record every time (equal information):** this isolates timing;
- **with only the note (natural information):** this is what an intervener would have.

The law predicts both directions and their sizes:
- with equal information, the last moment is best (Haiku +0.22, Opus +0.14);
- with natural information, the first moment is best (+0.11, +0.09);
- the value of having the original grows with lateness (+0.34, +0.23).

Every arm's loss is predicted numerically before the run, and efficiency is gain per distinction and per unit cost.

## Stability

Is fragility a property of the relationship between a kind of meaning and a transformation, rather than of the cases
or the writer?
- **S1, reproducibility:** the same cells are fragile on independent case sets.
- **S2, not the writer:** writers agree with each other nearly as well as each agrees with itself.
- **S3, structure:** the kind × transformation structure explains more variance than the writer, each counted against
  chance.
- **S4, prediction:** the frozen profile ranks cells of a case set it never saw.
- **S5, vendors:** another vendor's writer ranks the cells the same way.
