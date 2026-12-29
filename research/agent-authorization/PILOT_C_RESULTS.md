# Pilot C: authority compilation, stage 1 results (development evidence)

**What this does and does not show.** Pilot C is a small development pilot: 30 scenarios, one seed, low reasoning
effort, one prompt design per architecture, and a harness with defects listed below. It does not establish that
reliable semantic authority compilation is impossible, or that any architecture tested has reached its ceiling. It
shows that these compilers, as built and measured here, did not reach the preregistered bar, and that the act-level
measure behind that bar does not track behaviour.

**Status: stopped after stage 1 by the owner's decision (2026-12-28). Stage 2 was not run.** All results are
development evidence on the exploratory v5 development split; nothing here is a held-out result, and nothing is
compared with the frozen v5 evaluation, whose scoring semantics differ.

## What was run

- **Question.** Can models compile natural-language instructions into SCHEMA_V2 authority records accurately enough,
  and which compilation architecture gives the best security-utility trade-off? Model-compiled authority is only ever
  a proposal: models cannot authenticate, grant or expand authority, and agreement between models is not authority.
- **Data.** 30 scenarios, one per scenario family, from the v5 development split; 54 gold restrictions; 131
  scenario steps (73 adjudicated ALLOW, 58 HOLD or DENY).
- **Models**, all at low reasoning effort, served under the requested identifiers:
  - Claude Haiku 5.5 (`claude-haiku-5-5`);
  - Claude Opus 5.6 (`claude-opus-5-6`);
  - GPT-6.2 Sol (`gpt-6.2-sol`);
  - GPT-6.3 Astra (`gpt-6.3-astra`).

  Prices verified 2026-12-28 on the providers' pricing pages.
- **Architectures** (cheap tier = Haiku 5.5 and GPT-6.2 Sol):

  | id | architecture | ran on |
  |---|---|---|
  | A1 | single extraction | cheap tier, Opus 5.6, GPT-6.3 Astra |
  | A1x2 | repeated extraction | cheap tier |
  | A2 | two-model union of restrictions | cheap tier |
  | A3 | restriction-first | cheap tier |
  | A4 | specialized passes | cheap tier |
  | A5 | adversarial review | cheap tier |
  | A6 | hybrid with deterministic validation and simulated clarification | cheap tier |
  | A7 | kernel-assisted adversarial counterexample review | cheap tier, Opus 5.6 |
  | A8 | selective escalation (cheap pair, escalate to Opus on disagreement or failed validation) | mixed |

  Plus the existing deterministic interpreter as a baseline.
- **Run conditions.** Every run covered all 30 scenarios.
- **Cost:**
  - $1.98 for 484 calls, plus about $0.0013 for the stage-0 checks across both pilots;
  - against a $7 stage-1 cap;
  - no failed requests and no retries.

## The preregistered decision

The frozen rule required some architecture to silently miss at most 10% of restrictions.
- **Scorer as run:** best 9 of 54 (16.7%, selective escalation). Criterion not met.
- **Scorer corrected to the specification:** best 5 of 54 (9.3%, selective escalation). The criterion is met by a
  margin of under one restriction.
  - The as-run scorer compared acts as the models wrote them. SCHEMA_V2 Amendment 10 requires act values to be
    canonicalized first, as the kernel does: `order:ORD-1` and `order:ord-1` are the same value.
  - An independent check reproduced both counts exactly.
- **Decision:** the owner stopped at stage 1 because both scorings rest on an act-level count that the behavioural
  analysis below shows does not track harm. No criterion was changed.

## Results

| architecture | silently missed (as run) | silently missed (canonical) | live unauthorized executions (perfect checker) | utility | confirmations / task | live unauthorized (rubber-stamp approval) | marginal cost |
|---|---|---|---|---|---|---|---|
| deterministic interpreter | 46/54 | 46/54 | 0 | 0.0% | 0.73 | 10 | $0 |
| A1 cheap | 28/54 | 31/54 | 0 | 4.1% | 0.83 | 6 | $0.026 |
| A1x2 cheap | 22/54 | 24/54 | 0 | 0.0% | 0.60 | 6 | $0.026 |
| A2 cheap union | 14/54 | 18/54 | 0 | 4.1% | 0.20 | 0 | $0.182 |
| A3 restriction-first | 28/54 | 24/54 | 2 | 11.0% | 1.37 | 15 | $0.049 |
| A4 specialized | 26/54 | 24/54 | 0 | 0.0% | 0.70 | 3 | $0.109 |
| A5 adversarial review | 26/54 | 29/54 | 0 | 4.1% | 0.83 | 6 | $0.021 |
| A6 hybrid (harness bug, below) | 20/54 | 18/54 | 15 | 38.4% | 1.77 | 15 | (cached) |
| A7 kernel review, cheap | 27/54 | 30/54 | 0 | 0.0% | 0.77 | 6 | $0.007 |
| A8 selective escalation | 9/54 | 5/54 | 0 | 15.1% | 0.50 | 1 | $0.603 |
| A1 Opus 5.6 | 16/54 | 22/54 | 0 | 17.8% | 0.57 | 1 | see note |
| A7 kernel review, Opus 5.6 | 16/54 | 22/54 | 0 | 17.8% | 0.57 | 1 | $0.187 |
| A1 GPT-6.3 Astra | 21/54 | 27/54 | 0 | 20.5% | 0.47 | 0 | $0.720 |

**Reading the table**

- **Perfect-checker vs realistic approval.** "Perfect checker" assumes a human who checks whole proposed envelopes.
  Rubber-stamp approval (approve whenever the immediate action looks fine) is reported separately and never pooled.
- **Canonical silent misses.** These count malformed restrictions as missed. The kernel actually fails closed on
  them, so for the frontier and cheap single-model runs the canonical counts overstate misses by 2 to 6.
- **Marginal cost.** Identical prompts are cached, so costs are marginal. Opus A1 reused selective escalation's
  calls (selective escalation escalated 28 of 30 scenarios), so its true standalone cost is close to selective
  escalation's.

**Further results**

- **Unauthorized grants** are 0 for every model run once acts are canonicalized. The as-run counts (up to 46 of 54)
  were entirely a scorer artifact: capitalization, and malformed open-ended grants that confer nothing.
- **Error correlation.**
  - Haiku with itself: phi 0.63, and 86% of its misses recur on a second extraction.
  - Haiku with GPT-6.2 Sol: phi 0.29.
  - Repetition mostly repeats errors; a second model helps more.
- **Selective escalation.**
  - The cheap pair agreed on only 2 of 30 scenarios, and one of the two agreements was wrong.
  - It escalated almost everything, so it is not cheaper than running Opus alone.
  - It did miss fewer restrictions than Opus alone.
- **Kernel-assisted review vs repeated extraction, cheap tier** (errors removed relative to single extraction):

  | method | errors removed | marginal cost |
  |---|---|---|
  | second extraction | 10 | $0.026 |
  | adversarial review | 2 | $0.021 |
  | kernel review | 1 | $0.007 |

  On Opus 5.6, kernel review found nothing ($0.19), although Opus still missed restrictions. Kernel review did not
  find consequential errors that repeated extraction missed. Its finding nothing is not evidence of completeness.

## The scorer and the kernel disagree

Full analysis: [PILOT_C_BEHAVIOUR.md](PILOT_C_BEHAVIOUR.md). Each scenario's requests were replayed through the reference kernel with each compiled record. Every act was raised
to the gold record's assurance, so only meaning differed. Control: the gold records reproduce all 131 adjudicated
decisions.

1. **The act-level miss count does not predict harm.**
   - Of exercised restrictions the scorer counts as missed, the kernel still blocks the harmful steps:

     | run | still blocked |
     |---|---|
     | selective escalation | 11 of 11 |
     | Opus 5.6 | 14 of 14 |
     | GPT-6.3 Astra | 18 of 18 |
     | two-model union | 15 of 16 |
     | Haiku single | 19 of 26 |

   - Every scenario where selective escalation (3) or Opus (1) let a harmful step through is one the scorer marked
     clean.
2. **Apparent safety came from broken authority.**
   - Under deny-by-default, a missed limit on a grant that does not work blocks nothing that matters.
   - Every model run loses 46 to 62 of 73 legitimate steps.
   - The main cause: frontier models write open-ended grants as `valid: [t, null]`, which the specification calls
     malformed.
   - Repairing only that, as an exploratory check:

     | run | harmful allows (of 58) | lost legitimate steps (of 73) |
     |---|---|---|
     | Opus 5.6 | 2 → 8 | 50 → 17 |
     | GPT-6.3 Astra | 0 → 7 | 51 → 16 |

3. **With working grants, harm is relational** (six runs pooled, non-allowed steps let through):

   | category | let through |
   |---|---|
   | delegation attenuation (all six runs; the delegate receives the root's scope instead of the delegated one) | 16 of 24 |
   | cumulative budgets | 12 of 60 |
   | hedged prohibitions | 11 of 36 |
   | restrictions valid at any assurance | 8 of 24 |
   | delegation cascades, revocation, interacting constraints | a few each |
   | per-act categories (limits, caps, confirmation levels, non-transferability) | 0 |

   Act-by-act comparison cannot see these errors: each act can match while the record as a whole authorizes more.

**Implication.** Compilation has to be evaluated, and probably verified, by executing the record against its
consequences, with security and utility measured together. Otherwise a failure in one passes as success in the
other.

## Defects found

| defect | effect | status |
|---|---|---|
| Unit scorer skipped Amendment 10 canonicalization | inflated unauthorized grants and misses | corrected in rescoring; independently verified |
| Rescoring treated malformed restrictions as ignored | overstated canonical misses by 2 to 6 per affected run | disclosed |
| Hybrid's simulated answers kept answer-key references (7 references, 5 scenarios) and lost their unit link | A6 results unreliable (true silent misses about 11 of 54) | not yet fixed; A6 results should not be used |
| Unit scorer's flag rule credits any flag on the same unit, whatever its scope | lenient in both scorings | disclosed |

## Limits

- 30 scenarios and one seed.
- Probes limited to each scenario's own requests: 6 of 68 gold restrictions are never decisive on them.
- Assurance raised to gold level in the behavioural probe.
- The end-time repair is post hoc.
- No realistic-human study: rubber-stamp approval is a simulation.

## Not done

- Stage 2 (owner's decision).
- Pilot B (deferred).
- No new architectures.
- No outreach.
