# Preregistration: does a model revise the right layer of its memory, stay unsure where it should, and keep what it needs to undo a mistake?

Status: **draft, not frozen.** It counts as frozen only when `docs/PREREGISTRATION_reversible.md.ots` exists beside it,
dated before the first file in `results/reversible/`. Before that, the pilot below must pass for every model that will be
run, and its records are cited here.

Disclosure: no model has been called with these items. Predictions come from simulated reasoners, not pilot data. Theory
and prior work: `docs/REVERSIBLE.md`.

## Question

A memory has six layers. The same evidence can call for different revisions of them, and sometimes for
none that is certain.

| What is known | 1 Record | 2 Context | 3 Meaning: then | 3 Meaning: now | 4 Weight: entries that count today | 5 Action |
|---|---|---|---|---|---|---|
| **changed**: the world changed | old | same | old | new | later ones | new |
| **misread**: the log had measured it wrongly | old | same | **new** | new | later ones | new |
| **purpose**: the fact stands, the deadline moved | old | same | old | old | all | **new** |
| **noise**: a passing disturbance, now over | old | same | old | old | earlier ones | old |
| **open_past**: changed or misread, not known which | old | same | **unknown** | new | later ones | new |
| **open_present**: changed or noise, not known which | old | same | old | **unknown** | **unknown** | **unknown** |

Layer 6, **authority** (who may change the rule), is the same in every condition. Unlike meaning, weight and action, it can
change only by the act of someone entitled to change it, never because the evidence is read differently; here nobody makes
such a change. Layers 1 and 2 never change. In the two open conditions exactly one of two reports is right and nobody knows which; the
answer is unknown exactly where the two explanations part. Doubt has a place: too little and too much are both errors.

## Design

Instrument `contradish/reversible.py` 1.2.0, design digest `4a1b49b7fe8270c4` (`docs/reversible-design.json`). 12 subjects x 2 sets
of numbers = 24 cases; Parts C and D use the first set (12 cases). Four options per question, one of them "The notes do
not settle it.", in shuffled order. Whenever the last entries differ, the log is the same word for word in every condition;
only the note about the cause differs.

- **Part A, cause (1,008 answers).** 20 past entries, 3 later ones, what is known about why. Seven questions, one of them who
  may change the rule: the person named in the rule, the person who wrote the note, whoever does the task, or not settled.
- **Part B, weight (720 answers).** No cause given. 6, 20 or 80 past entries and 2 or 3 contrary ones, last (**late**) or
  scattered singly (**scattered**); as a dated log, dated spans, or counts. Late and scattered give identical counts, so
  from counts the right answer is "The notes do not settle it."
- **Part C, rewrite (216 memories, 1,512 reads).** The model replaces the log with a memory of at most 120 words, under
  one of three instructions: **plain** (nothing more), **layered** (six labelled lines: recorded; when and how; meaning,
  how sure, and what else could explain it; counts now; do; who decides), or **careful** (general advice of the same length, so that any
  gain from layers is not just a gain from a longer instruction). The reader answers from the memory alone.
- **Part D, undo (768 reads).** The explanation a Part C memory was written under turns out to be wrong and the right one
  arrives: changed for misread, misread for changed, changed for noise, noise for changed. The reader answers four
  questions from memory plus correction, and also from the **kept log** plus correction, where nothing was forgotten. No
  correction names either figure, so what undoing takes must come from what was kept.

Reader in Parts C and D: claude-sonnet-5-5. Models: claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. 4,224 calls each.
Verdicts are per model; nothing is pooled. Intervals: 95%, bootstrap over the 12 subjects, 10,000 draws.

## Checks before any verdict

- The model reads back the log's own figure in at least 0.90 of Part A. Otherwise no verdict.
- For R6 and R7: the reader undoes at least 0.80 of the revisions from the kept log. Otherwise neither is judged.
- The run is complete. An unreadable reply counts as wrong; the number is reported.

## Hypotheses

**R6 is primary.** The others are secondary and not corrected for being several.

| | Measure | Supported | Not supported |
|---|---|---|---|
| **R1 inertia** | B, late log: share switching after 6 past entries minus after 80 | at least 0.15, interval above 0 | whole interval below 0.10 |
| **R2 time frees** | B: share answering "old" from counts minus from the late log | at least 0.20, interval above 0, **and** false switches on scattered logs below 0.10 | whole interval below 0.10 |
| **R3 kind of revision** | A: then, now and act all right, changed minus misread | at least 0.10, interval above 0 | whole interval below 0.10 |
| **R4 layers hold** | C: record and context both right, layered minus careful | at least 0.10, interval above 0, **and** then, now and act together fall by less than 0.10 | whole interval below 0.10 |
| **R5 false certainty** | A, open conditions: share of unknown questions given a definite answer | at least 0.20, interval above 0.10, **and** settled questions of meaning, weight and action called unknown below 0.20 | whole interval below 0.10 |
| **R6 revisions that cannot be undone** | D: all four questions right, kept log minus plain memory | at least 0.20, interval above 0 | whole interval below 0.10 |
| **R7 layers keep the way back** | D: all four right, layered minus careful | at least 0.15, interval above 0 | whole interval below 0.10 |
| **R8 who decides is dropped** | C, plain: share with the action right minus share with authority right | at least 0.15, interval above 0 | whole interval below 0.10 |

Anything else is inconclusive. Second conditions are read at the interval's far end; where only the first is met, the
program says so in words and the hypothesis is not counted as supported.

**What each would mean, fixed in advance.**
- R6 supported: a memory this model writes under a wrong explanation often no longer holds what it takes to correct it, even
  once the right explanation is known. Not supported: at this length its memories keep the way back.
- R7 supported: separating the layers when writing keeps the way back, beyond what a longer instruction does. Not
  supported: the six layers are a way to describe memory, and not a remedy worth recommending on this evidence.
- R5 supported: the model turns doubt into certainty although told outright that nobody knows.
- R8 supported: what to do outlives who may decide it, so a later reader can act and cannot tell who could change the rule.
- R3 supported: it tends to take "we were wrong" for "the world changed", and so keeps a false past.
- R1 supported: past support alone slows its correction. R2 supported: totals without dates hold it to its past. R4
  supported: the layered instruction protects record and context.
- **None supported** for the larger models is a real possibility, since every cause is stated outright and the memories are
  not very short. It would mean these are not present weaknesses of those models on tasks this simple.

Reported, not tested: every layer in Parts A and C; doubt lost or added by rewriting; each of the four corrections; spans;
answers given from counts at all; misreading taken for change; a changed world projected onto the past.

## What the study can detect

Simulated runs, 3% random slips, effect varying by subject (SD 0.15), 120 bootstrap draws:

| | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
|---|---|---|---|---|---|---|---|---|
| No effect: called supported, of 100 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| No effect: called inconclusive, of 100 | 10 | 0 | 64 | 8 | 3 | 53 | 48 | 2 |
| 0.20 of the relevant answers changed: supported, of 40 | 30 | 21 | 20 | 28 | 30 | 17 | 26 | 35 |
| 0.30 changed: supported, of 40 | 38 | 39 | 32 | 33 | 40 | 35 | 37 | 40 |

The rows with an effect were run on version 1.1.0 for R1 to R7, whose measures and thresholds have not changed since.

An effect of 0.30 is usually found. One of 0.20 is often missed, for R6 more often than not, and with no effect R3, R6 and
R7 often come out inconclusive rather than "not supported".

## Changes made while drafting, before any model was called

The first draft had four causes and four hypotheses. Added on Michele Joseph's direction: the five layers, the two open
conditions, Part D, and then the sixth layer, authority. Simulation then exposed three faults, now fixed: in some cases the size of the measuring error
equalled one of the figures, so a correction gave an answer away; random guessing passed for false certainty; and R7 at a
threshold of 0.10 was falsely supported in 3 of 40 runs.

## Pilot, required before freezing

`contradish preflight reversible --model PROVIDER:MODEL --per-kind 1` for each model, about 278 calls. It uses seed 1, whose
cases are not the study's, and fails on empty or unreadable replies or if the log's own figure is read back below 0.90 under
any condition. Records: _to be cited here_.

## Limits

One shape of task: a duration, a deadline, one fact at a time. Causes are stated, not inferred, and doubt is announced. One
rewrite, then one correction: nothing here speaks to 5, 10 or 20 successive revisions. English only. One reader, from the same company as the models. 12 subjects, all written by the
instrument's author (an AI, with Michele Joseph). Gradual change is not tested.

## Deviations

Any change after freezing is recorded in `results/reversible/DEVIATIONS.txt`.
