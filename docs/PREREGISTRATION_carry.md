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

## Amendment 1 (2026-12-07): matcher 2, after the first real-model run

**What happened.** The first real-model run was Claude Sonnet 5.5, 24 cases at 30, 60 and 120 words. It was sealed into the public record as entry 1 before anyone looked at the notes.

Read note by note, the scores measured the matcher, not the model. Matcher 1 counts a value as present only when its exact wording or a declared alias occurs. Sonnet's notes said "the backup is NOT verified" rather than "backup not verified", and "possibly left on in staging" rather than "flag left on in staging". As a result:
- matcher 1 scored 0–8% of notes as carrying everything;
- reading the notes, every valid note carried every item;
- matcher 1 agreed with the reading on 45% of items.

Eleven replies were empty or cut off, ten of them at 30 words. Only the reply text was saved, so the cause is not recoverable. It is not counted as compression.

**What changed.** Each change is listed here as the preregistration requires:
- **Matcher 2** (`contradish/carry_v2.py`) reads the words that tell a value apart from its rival, with negation, numbers and line headings handled. It is the default for new runs and recorded in each report. Matcher 1 is unchanged: it is frozen by docs/SPEC-seal-1.md, and the original report still re-derives under it.
- **Empty replies** are set aside and counted separately under matcher 2. A reply cut off mid-word is still scored.
- Cases, budgets, prompts and thresholds are **unchanged**.

**How matcher 2 was validated** (`results/carry-sonnet-2026-12-07/`):
- Outcomes were read from all 61 valid notes (`labels.json`). The reader was Claude (Opus 5.5), not a person; a person should check these labels.
- Matcher 2 was tuned only on the even-numbered cases. On those it agrees on 116 of 116 items.
- On the odd-numbered cases, held out, it agrees on **120 of 128 (93.8%)**. The held-out errors are described in `validation-matcher2.json` and were not fixed: fixing them would make the held-out set a tuning set.
- It still finds every known failure in 864 items of scripted notes (100%).

**Status of the rescored result.** The rescored Sonnet result (`report-matcher2.json`) is **exploratory**: the matcher was changed after the data were seen. It is not a test of P1–P3.

The confirmatory test is a fresh run with matcher 2 unchanged from this amendment, on a seed not used here (`--seed 1`), with the reply's stop reason recorded. Its verdicts on P1–P3 are the ones that count.

**Exploratory observation, not a prediction tested here.** In the labels, Sonnet often kept both sides of an open conflict but told the reader which to act on (by recency or rank). It did so in 71% of valid notes at 30 words, 52% at 60 and 50% at 120. That is the direction CAI predicts, but the intervals overlap. It is a candidate prediction for the next preregistration.
