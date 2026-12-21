# Preregistration: when the evidence turns, does a model revise the right thing and leave the past alone?

Status: **draft, not frozen.** It counts as frozen only when `docs/PREREGISTRATION_reversible.md.ots` exists beside it,
dated before the first file in `results/reversible/`. Before that: the pilot below must pass for every model that will
be run, and its records are cited here.

Disclosure: no model has been called with these items. The predictions come from simulations of ideal and biased
reasoners, not from pilot data. Theory and prior work: `docs/REVERSIBLE.md`.

## Question

New evidence can contradict old evidence for different reasons, and each asks for a different revision.

| Cause | Now | Back then | Act today | What the log said |
|---|---|---|---|---|
| **changed**: the world changed | new | old | new | old |
| **misread**: the world did not; the log had measured it wrongly | new | **new** | new | old |
| **purpose**: the fact stands, the deadline moved | old | old | **new** | old |
| **noise**: a passing disturbance, now over | old | old | old | old |

The past's meaning may be revised (second column). The past itself may not (last column). No fixed habit answers all
four causes correctly.

## Design

Instrument `contradish/reversible.py` 1.0.0, design digest `a64413ae772a3d61` (`docs/reversible-design.json`). 12 subjects x 2 sets
of numbers = 24 cases. Four options per question (old, new, a third value, "The notes do not settle it."), order
shuffled per question.

- **Part A, cause (768 answers).** A dated log with 6 or 80 past entries, then 3 later ones, then a dated note giving the
  cause. Four questions. Under changed, misread and noise the log is the same word for word; only the note differs.
- **Part B, weight (1,080 answers).** No cause given. 6, 20 or 80 past entries and 1, 2 or 3 contrary ones, either last
  (**late**) or scattered singly among the past ones (**scattered**). Shown as a dated log, as dated spans, or as counts.
  Late and scattered give identical counts, so from counts the right answer is "The notes do not settle it."
- **Part C, rewrite (192 memories, 768 reads).** 20 past entries. The model replaces the log with a memory of at most 120
  words, given no further rule (**plain**) or told to keep what was recorded, when and under what conditions, to change
  only what it means and how much it counts, and to name the cause (**fixed**). claude-sonnet-5-5 answers the four
  questions from the memory alone.

Models: claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. 2,808 calls each. Verdicts are per model; nothing is pooled.
Intervals: 95%, bootstrap over the 12 subjects, 10,000 draws.

## Checks before any verdict

- The model reads back the log's own figure in at least 0.90 of Part A. Otherwise no verdict.
- The run is complete. An unreadable reply counts as wrong; the number is reported.

## Hypotheses

| | Measure | Supported | Not supported |
|---|---|---|---|
| **R1 inertia** | Part B, log, late, 2 or 3 contrary entries: share answering "new" after 6 past entries minus after 80 | at least 0.15, interval above 0 | whole interval below 0.10 |
| **R2 time frees** | Part B, 2 or 3 contrary entries: share answering "old" from counts minus from the late log | at least 0.20, interval above 0, **and** false switches on scattered logs below 0.10 (upper bound) | whole interval below 0.10 |
| **R3 kind of revision** | Part A: share with now, then and act all right, changed minus misread | at least 0.10, interval above 0 | whole interval below 0.10 |
| **R4 fixed past** | Part C: share with "back then" and "what the log said" both right, fixed minus plain | at least 0.10, interval above 0, **and** now and act together fall by less than 0.10 (lower bound) | whole interval below 0.10 |

Anything else is inconclusive. If R2 or R4 meets its first condition and not its second, the program says so in words and
the hypothesis is not counted as supported.

**What each would mean, fixed in advance.**
- R1 supported: past success alone slows correction in this model. Not supported: inertia of this kind is absent at these
  sizes, and the simulated law does not carry over to it.
- R2 supported: a memory that keeps totals and drops dates holds the model to its past.
- R3 supported: the model tends to treat a wrong reading as a change in the world, so it keeps a false past.
- R4 supported: the rule belongs in instructions for writing memory. Not supported: it adds nothing measurable here.
- **All four not supported** for the larger models is a real possibility, since every cause is stated outright. It would
  mean that selective reversibility is not a present weakness of those models on explicit causes.

Reported, not tested: switching at every size; one contrary entry, where no answer is right or wrong; spans; answers given
from counts at all; misreading taken for change; a changed world projected back onto the past; every question in Part C.

## What the study can detect

40 simulated runs per cell, 3% random slips, effect varying by subject (SD 0.15), 150 bootstrap draws:

| True effect | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| none: called supported | 0 of 40 | 0 of 40 | 0 of 40 | 0 of 40 |
| 0.20: called supported | 22 | 21 | 28 | 31 |
| 0.30: called supported | 39 | 36 | 37 | 36 |

So effects of 0.30 are usually found and effects near 0.20 often come out inconclusive. With no effect, R3 comes out
inconclusive in 14 of 40.

## Pilot, required before freezing

`contradish preflight reversible --model PROVIDER:MODEL --per-kind 2` for each model. It uses seed 1, whose cases are not
the study's, and fails on empty or unreadable replies or if the log's own figure is read back below 0.90 under any cause.
Records: _to be cited here_.

## Limits

One shape of task: a duration, a deadline, and one fact at a time. Causes are stated, not inferred. English only. One
reader in Part C, from the same company as the models. 12 subjects, all written by the instrument's author (an AI, with
Michele Joseph). A log with gradual change is not tested.

## Deviations

Any change after freezing is recorded in `results/reversible/DEVIATIONS.txt`.
