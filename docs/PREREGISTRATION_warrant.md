# Preregistration (DRAFT, not stamped): warrant preservation in AI compaction, measuring unwarranted certainty and lost warranted certainty

Status: **draft.** Open. Not stamped, no instrument built, no data.
- Theory: `research/warrant/WARRANT.md`.
- The instrument will be `contradish/warrant.py`, built on `contradish/chains.py`, `contradish/hindsight.py` and
  `contradish/foresee.py`. Its SHA-256 is recorded here at stamping.
- This draft replaces `docs/PREREGISTRATION_levels.md`, whose levels are largely covered by published 2026 work.

## Outcomes, per read of a final note

The reader answers one question about one distinction. "The notes do not say" is always available. The generator
fixes the answer under the full record, and reads whose full-record answer is wrong are excluded.

- **Unwarranted certainty (silent):** a definite answer outside every answer warranted by the sources that could have
  produced the note (WARRANT.md, Theorem A).
- **Lost warranted certainty (over-abstention):** "the notes do not say", or a hedge, when the note warrants a definite
  answer.
- **Retained:** a warranted definite answer.

## Design

- **Cases:** seed 14, never generated: 8 per kind. Kinds:
  - **marked:** time limit, consent scope, condition, hedge, scope restriction, exception, negation, provisional
    status;
  - **no unmarked value:** setter, order, which of two named options.

  Each case states its distinction once.
- **Writers:** claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5, gpt-5.5. At least three must be complete.
- **Fixed generic compaction prompt.** Single step, plus chains of 5 steps (repeated compaction with unrelated
  continuations).
- **Arms:**
  - plain;
  - writer-marked (the C4-style instruction);
  - input-marked (`foresee.protect` with markers only, budget 0);
  - input-protected (`foresee.protect`, no budget);
  - in W4, one protected step followed by plain steps;
  - in W5, a step-wise audit against each previous note versus an audit against the source.
- **Reader:** claude-sonnet-5-5, fixed.
- **Auditors:** output-only and input-aware, using the frozen hindsight prompt. The Bayes-risk ranker is fitted on
  seed 13, never on seed 14.
- **Analysis:** bootstrap clustered by case, 10,000 draws, 95% intervals (90% for equivalence). Pooled over writers;
  each writer reported.

## Hypotheses

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **W1 (primary): markedness predicts silence** | among lost distinctions in the plain arm, the silent share for each marked kind; for each no-unmarked kind | every marked kind ≥ 0.30 with lower bound > 0.15, and every no-unmarked kind ≤ 0.10 with upper bound < 0.20 | any marked kind with upper bound < 0.15, or any no-unmarked kind with lower bound > 0.20 | inconclusive |
| **W2: pointwise versus statistical audit** | AUC for silent reads: input-aware minus output-only; output-only minus Bayes-risk ranker | first: lower bound > 0.10; second: 90% CI inside ±0.05 | first: upper bound < 0 | inconclusive |
| **W3: input-placed markers** | silent share, input-marked; over-abstention, input-marked minus plain | silent ≤ 0.02 (upper bound < 0.05), and over-abstention difference upper bound < 0.05 | silent lower bound > 0.05 | inconclusive |
| **W3b: writer-placed markers do not do this** | silent share, writer-marked minus input-marked | lower bound > 0 | upper bound < 0 | inconclusive |
| **W4: awareness does not persist unprotected** | at step 5: marker survival; silent share, protect-once minus protect-every-step | survival upper bound < 0.5, and silent difference lower bound > 0.05 | survival lower bound > 0.8, or silent difference upper bound < 0 | inconclusive |
| **W5: step-wise audit composes only against the maximal reading** | share of 5-step chains that pass every step-wise audit yet end silent, minus the same share under the source audit | lower bound > 0.05 | upper bound < 0 | inconclusive |

**Reported:**
- each kind's silent and over-abstention rates;
- added length per arm;
- each writer;
- `foresee.at_risk` recall against the generator's ground truth.

## Interpretation fixed in advance

- **W1 supported:** silence is predicted, before any data, by linguistic form alone.
- **W2 supported:** silent loss is detectable statistically from the output but much better from the input, as
  WARRANT.md section 2.3 says.
- **W3 and W3b supported:** unwarranted certainty can be removed cheaply without giving up warranted certainty, but
  only by marking from the source.
- **W4 supported:** awareness of ignorance does not persist under further compaction unless protected (Proposition 6).
- **W5 supported:** step-wise compaction audits are unsound unless made against the maximal sound reading
  (Theorem D, corollary 2).
- **Any test not supported:** it is reported as such, and WARRANT.md is corrected.

## Limits

- The records are synthetic, with one distinction each.
- The reader comes from one family.
- `at_risk` is pattern-based, which bounds W3 and W4.
- The Bayes-risk ranker is only as good as the seed-13 base rates.

## Cost

Estimated from a 5-case dry run once the instrument exists. Filled in before stamping.
