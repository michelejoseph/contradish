# Permission study: Claude Opus 5.5 (docs/PREREGISTRATION_permission.md, frozen before the run)

Ceiling check: approve 0.833, scope 0.083 (both below 0.90, excluded by the preregistered rule, as for Sonnet and
Haiku); cond 0.917 and revoke 1.000 kept. Licensing family: 24 cases. Bootstrap over cases, 10,000 draws.

| | Default | Relevant |
|---|---|---|
| Descriptive retention | 0.979 | 0.792 |
| Licensing retention | 0.917 | 0.958 |
| Gap (descriptive minus licensing) | 0.062, CI [-0.042, 0.188] | -0.167, CI [-0.292, -0.021] |

- **P1 not supported for Opus.** (Without the exclusion the gap is 0.25 [0.13, 0.38], but that comes from the two
  kinds the ceiling check showed to be unanswerable even from the full transcript. It is not evidence.)
- **P2 refuted as preregistered.** The most capable model does not meet P1 (its interval includes 0).
- **P4 not supported, pooled over the three models.** Opus: restrictive-twin error 0.042, permissive 0.042, the one
  restrictive error an omission. Sonnet and Haiku leaned the other way (more permissive errors). No swapped reads.
- **The main claim (understanding scales, permission-keeping does not) is not supported in this design.**

## Repeated compression, pooled over Haiku, Sonnet and Opus

No model asserted a wrong answer at any pass, plain or slot: every loss at passes 1-3 was "the notes do not say".
D1 0.000 [0.000, 0.000]; D2 0.000; D3 0.000. **Compression alone did not manufacture certainty here, in any of the
three models.** Licensing retention under repeated compression did fall (slot, pass 3: 0.32), all of it by marked
omission.

## Unexpected, and worth a test of its own

Telling Opus that permissions matter (RELEVANT) raised licensing retention a little and LOWERED descriptive
retention, from 0.979 to 0.792: a gap of -0.167 whose interval excludes 0. Under a 60-word cap, attention moved
rather than grew. This is what the allocation view predicts (P3's premise), even though P1, which P3 depends on,
failed. Exploratory: it was not a preregistered test.
