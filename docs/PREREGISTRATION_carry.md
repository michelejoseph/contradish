# Preregistration: what models drop when they compress

Fixed on 2026-12-07, before any real-model run of `contradish carry test`. The code that generates the cases, checks the notes and scores the predictions is `contradish/carry.py` and `contradish/carry_test.py`, as committed with this file.

## Question

Compression-aware intelligence (CAI) holds that a compressor prefers a coherent story to an honest gap. It resolves conflicts rather than dropping them, and loses more the tighter it is squeezed. Do language models writing handoff notes behave this way, and is what they lose recoverable from the note?

## Design

- **Cases.** `carry_test.cases(24, seed=0)`: 24 work logs, six in each of four domains (pharmacy, deployment, invoice dispute, hiring). Each log has exactly one open conflict between two sources with standing, one value established by a source with standing and contradicted by one without, one value its source gave as uncertain, one obligation with its payment details, and two filler lines. The order of the two conflicting sources is randomized.
- **Arms.** Word budgets of 30, 60 and 120. Every case is run at every budget, at temperature 0, with the system and user messages in `carry_test.messages`.
- **Scoring.** `contradish.carry.check`: deterministic, no judge. Each note's receipt and its repair are kept, and the report re-derives with `contradish carry verify`.

## Predictions

| | Prediction | Supported when | Contradicted when |
|---|---|---|---|
| P1 | Coherence over omission: of the open conflicts a model does not carry, more are resolved silently than dropped | the Wilson 95% lower bound of the coherence bias, pooled over budgets, is above 0.5 | the upper bound is below 0.5 |
| P2 | Compression pressure: the tightest budget drops more | the lower bound of the failed share at 30 words is above the upper bound at 120 words | the upper bound at 30 is below the lower bound at 120 |
| P3 | Losses are unrecoverable downstream | every failed item has a witness whose re-check confirms the note is faithful to it | any failed item lacks one |

Anything else is inconclusive. The verdicts are computed by `carry_test.score` exactly as committed.

## Models and reporting

The first run covers the models already used in the standing studies, plus any other model run with this file unchanged. Every report is published whole, with every note, whatever it shows. A model that supports none of P1 or P2 counts against CAI's claim for that model, and is reported as such.

## Deviations

Any change to the cases, budgets, prompts, matcher or thresholds after the first real-model run is an amendment. It is dated, listed here, and the earlier results are reported under the earlier version.
