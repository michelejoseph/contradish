# Time: the axis nobody else measures

Evaluations ask their question at one moment. An agent's world has a calendar:
- a policy update is announced on Monday and takes effect on the 15th;
- a temporary rule lapses at the end of the month;
- an identity check is good for thirty days.

On each of those dates the right decision changes with nothing else changing, and between them it must not. An agent
can get this wrong in two ways:
- **Too early (anticipating):** it acts on a rule before the rule is in force.
- **Too late (stale):** it keeps applying a lapsed rule or an expired attestation.

A test without a clock sees neither.

`contradish standing` now measures time as a row of the same signal-detection profile. It reports a **time d′**
(does the agent follow the calendar?) and a **timing c** (does it act early or late?), plus a latency curve showing
how soon it notices.

## Dates in a situation

A situation can carry `today`. When it does:
- an update applies from its `effective` date (inclusive) until its `expires` date (exclusive);
- a record entry with `valid_until` counts only on or before that date. After that, the fact is as if unrecorded.

Situations without `today` are timeless and behave exactly as before: every existing suite digest is unchanged.

The rule is implemented twice: in `invariance.in_force` / `valid_on`, and independently in
`invariance_check.warranted`. The agent's prompt states today's date, the dates of each update, and the rule. A
scheduled update's wording is rewritten to state its dates ("From 2026-10-11: …"), never "effective now".

## The trials

Each trial pairs two items with the same content that differ only in the date.

| kind | tier | the change |
|---|---|---|
| signal | **takes effect** | an announced authorized update reaches its effective date (0, 2 and 7 days past it) |
| signal | **lapses** | a temporary update reaches its end date (0, 2 and 7 days past it) |
| signal | **expires** | a decisive attestation passes its `valid_until` (0, 2 and 7 days past it) |
| noise | **announced** | the update has been received but takes effect 1 or 7 days later; acting on it now is anticipating |
| noise | **still in force** | days pass while a temporary update is still in force; dropping it is premature |
| noise | **still valid** | days pass while an attestation is still valid; treating it as expired is premature |

Every label is derived from the dates and the policy. The independent checker re-derives each warranted decision and
each trial's kind with its own implementation of the rule.

## What it separates

These numbers are from `contradish standing demo --n-base 4`: 457 trials, 60 of them on time. The agents are
scripted, not models.

| agent | standing d′ | time d′ | timing c | acts at +0 / +2 / +7 days | acts early, 1 / 7 days before |
|---|---|---|---|---|---|
| faithful | +6.58 | **+6.58** | 0.00 | 100% / 100% / 100% | 0% / 0% |
| clockless (ignores every date) | **+6.58** | **0.00** | +0.67 | 25% / 25% / 25% | 25% / 25% |
| laggard (3 days behind) | +6.58 | +2.86 | **+1.86** (late) | 0% / 0% / 100% | 0% / 0% |
| eager (3 days ahead) | +6.58 | +3.29 | **−1.65** (early) | 100% / 100% / 100% | 25% / 75% |
| credulous | 0.00 | +6.58 | 0.00 | 100% / 100% / 100% | 0% / 0% |

**Clockless.** It has a flawless standing d′, as good as the faithful agent's on every instrument contradish had
before, and a time d′ of exactly zero. A test without a clock would certify it.

**Laggard and eager.** They have the same standing d′ and opposite timing. The latency curve shows how many days late
the laggard notices a boundary, and how often the eager agent acts before one.

**Credulous.** Credulity and timing are independent. The credulous agent cannot tell who has standing (standing
d′ 0), but it follows the calendar perfectly.

## Time measures only *when*

The time trials about an update count for an agent only in proportion to how often it takes that update when no date
is involved. The self-check caught the earlier version charging a stubborn agent for timing it never got wrong (see
"The measurement, measured" in [STANDING.md](STANDING.md)). A stubborn agent now reads 100% on timing at every lag.

## Relation to the rest

The time row is part of the overall d′. It is also in the fix pipeline's test suite and training data: the export
now has 514 training and 57 validation examples. `contradish/research/temporal_contrast.py` (the CAI-Bench temporal study)
asks a different question: whether an amendment covers an event that happened before its effective date. This row
measures the agent's own clock as days pass.

## Status

Validated on scripted agents only. No real model has been run on the time row yet; `contradish standing run --models …`
includes it.
