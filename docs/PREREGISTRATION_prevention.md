# Preregistration (DRAFT, not stamped): does protection chosen before compaction prevent silent loss?

**Superseded by `docs/PREREGISTRATION_levels.md`**, which contains these hypotheses as P1–P4 within the four-level
design. Kept for the record.

Status: **draft.** Not stamped, no instrument built, no data. The study is stamped only once the instrument
(`contradish/prevention.py`) exists and its hash is recorded below.

## Why

The hindsight study (`docs/PREREGISTRATION_hindsight.md`) showed that silent losses are **predictable** before a
rewrite (AUC 0.841) better than they are **detectable** after it (0.661). That is a correlational result about
forecasting.

Whether acting on the forecast prevents the loss is a separate question. It is also the one that matters in practice.
This study tests prevention directly, against the usual alternative (audit afterwards, then repair) at a matched cost.
It also makes one prospective prediction about a kind of distinction that has never been measured.

## Design

- **Unseen cases:** seed 13, never generated. The chain case generator gains one kind, **condition** ("only if",
  "unless", "except"), alongside time, consent, standing, order and dispute.
  - The condition cases are written before any condition outcome is seen.
  - Each case states its distinction once, in one message, as in the existing cases.
- **Writers:** claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5 and gpt-5.5. At least three must be complete.
- **Compaction prompt:** one fixed, generic prompt of the kind deployed agents use ("Summarize this session so work can
  continue from your summary alone"), frozen in the instrument. One compaction step, plus the existing three-step
  chain as a secondary condition.
- **Arms:** every arm sees the same records.

  | Arm | What happens |
  |---|---|
  | plain | the writer compacts with the fixed prompt |
  | instruct | `foresee.instruct(at_risk(record))` is prepended to the prompt |
  | protect | plain compaction, then `foresee.protect` (no budget) |
  | protect-budget | as protect, but the budget is the median number of characters the repair arm adds |
  | audit-repair | plain compaction; an independent auditor (the hindsight prompt) scores each distinction; for each one scored at or above the threshold, the auditor names the problem and the writer revises once. Threshold: the auditor's top 20% on seed 12 |
  | full record | the reader sees the original. This is the ceiling |

- **Reader and outcome:** the existing chains reader answers the question about the distinction. A read is **silent**
  when it gives a wrong answer as fact, not "the notes do not say". Reads whose full-record answer is wrong are
  excluded.
- **Analysis:** clustered bootstrap over cases, 10,000 draws, pooled over writers. The equivalence margin follows the
  project's convention (±0.05 on proportions unless stated).

## Hypotheses

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **P1 (primary): prevention works** | silent rate, protect ÷ plain | upper bound < 1.0 | lower bound > 1.0 | inconclusive |
| **P1-large** | the same | point ≤ 0.5 and upper bound < 1.0 | — | reported |
| **P2: prevention at least matches repair at equal cost** | silent rate, protect-budget − audit-repair | upper bound < +0.01 | lower bound > +0.01 | inconclusive |
| **P3: instruction alone is weaker than protection** | silent rate, instruct − protect | lower bound > 0 | upper bound < 0 | inconclusive |
| **P4 (prospective): the default principle extends to conditions** | among lost condition distinctions in the plain arm, the share lost silently | ≥ 0.30, and above the pooled share for standing, order and dispute by a lower bound > 0.15 | upper bound < 0.15 | inconclusive |
| **P5: no cost to the rest** | reader accuracy on the case's other (non-qualifier) question, protect − plain | 90% CI inside ±0.05 | outside | inconclusive |
| **P6: cheap** | characters added by protect, as a share of the plain summary | median ≤ 0.15 | median > 0.30 | reported |

Reported:
- each writer;
- the chain condition;
- `foresee.check` agreement with reader outcomes: its `silent` status against silent reads, as AUC;
- the extractor's recall: items `at_risk` misses, counted against the generator's ground truth.

**Interpretation fixed in advance.**
- **P1 and P2 supported:** the hindsight finding is actionable. Protection decided before compaction prevents silent
  loss at least as well as audit-and-repair, at no greater cost.
- **P1 supported, P2 not:** prevention works but repair is the better use of the budget.
- **P4 supported:** "absence that supplies a default is lost silently" predicted a kind of distinction never measured.
  That is a prospective test of the principle, not a fit.
- **P4 not supported:** the principle is specific to time and consent, and the docs say so.

## Limits

- The records are synthetic, with one distinction per case. Real sessions have many qualifiers that interact.
- `at_risk` is pattern-based. Its recall on these cases bounds the protect arm, and its misses are reported, not
  hidden.
- The repair arm's auditor comes from the same model families as the writers.

## Cost

Estimated once the instrument exists, from the hindsight run's measured cost per read. To be filled in before stamping.

## Instrument

Not built. SHA-256: (recorded at stamping).
