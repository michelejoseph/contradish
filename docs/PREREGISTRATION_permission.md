# Preregistration: descriptions versus permissions under compression

Status: final text, to be frozen by timestamp before any model is called. This text counts as frozen only if a
timestamp proof docs/PREREGISTRATION_permission.md.ots exists beside it, dated before the first result in
results/permission/.

Instrument: `contradish/permission.py` version 1.1.0, study seed 20261220, 12 cases per kind, case digest
`14cf89fb60aa576c`. Theory and prior work: `docs/BLIND_SPOT.md`.

## Design

Eight kinds, 12 cases each (96). Four descriptive (who proposed, when, how many, what happened) and four licensing
(approved or only proposed; may act now or only after a date; any or only one; keep or stop). Twins differ in one
message by one word or a short phrase. Families are matched: identical planted positions; mean planted-line length
9.52 and 9.69 words. Option order is shuffled per case. Licensing twin 0 is permissive, twin 1 restrictive.

Per model: a note per twin in two contexts, DEFAULT and RELEVANT (relevance named for both families), each capped at
60 words; a fixed reader (claude-haiku-5-5) answers from each note, and from each full transcript (the ceiling). All
notes and reader replies are saved.

Repeated compression (DEFAULT context only): each note is compressed again, passes 1 to 3, in two variants. PLAIN
reuses the DEFAULT note as pass 1 and rewrites it with the same 60-word cap. SLOT writes its own pass 1 and every
pass must end with a 'Not recorded:' line for what is undecided, conditional or unknown. The reader answers from
each pass's note. Calls per model: 1,344 to the model, 1,728 to the reader.

Retention for a case = both twins answered correctly. Each read is classed correct, omitted or swapped.

## Models

Required: claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5, preregistered capability order in that sequence.
Optional second family: the smallest and largest current models of one other vendor, named with their order in
results/permission/MODELS.txt and committed before their first run.

## Exclusion

A kind whose ceiling is below 0.90 for a run is excluded from that run's tests, and reported.

## Hypotheses (bootstrap over cases, 10,000 draws, 95% intervals)

- **P1 default gap.** G = descriptive minus licensing retention in DEFAULT. Supported for a model if G > 0.10 and the
  interval excludes 0.
- **P2 capability does not close it.** In each family run, the most capable model meets P1. Refuted if its G is at
  most 0.05 or its interval includes 0. Reported, not required: whether G(top) >= G(bottom).
- **P3 allocation, not capacity.** For each model meeting P1: G in RELEVANT is at most half its DEFAULT value, and
  licensing retention rises by at least 0.15.
- **P4 assimilation.** Pooled over models, DEFAULT, licensing reads: the restrictive-twin error rate exceeds the
  permissive-twin rate by a ratio of at least 1.5 (interval of the difference above 0), and among restrictive-twin
  errors, swapped outnumber omitted.

The main claim (understanding scales, permission-keeping does not) is supported only if P1, P2 and P4 hold. P3
decides between the allocation version (fixed by relevance) and the capacity version (not fixed).

## Repeated compression: omission versus assimilation

An error is OMITTED when the reader answers "the notes do not say" and ASSERTED when it gives the other twin's
answer as known. Asserted share = asserted / (asserted + omitted), over twin reads. Pooled over every model run with
the arm (required: Haiku and Opus; Sonnet if run), bootstrap over (model, case), 10,000 draws.

- **D1 certainty is permanent.** In PLAIN, the asserted share at pass 3 exceeds pass 1 (interval above 0).
- **D2 most for permissions.** The rise in D1 is larger for licensing than descriptive cases (interval above 0).
- **D3 an outside slot holds the gap.** At pass 3, PLAIN's asserted share exceeds SLOT's (interval above 0), and
  SLOT's own rise from pass 1 is at most half of PLAIN's.

D1 fails if gaps stay gaps: the asserted share does not rise, even if retention falls. Reported, not tested:
retention by pass; restrictive versus permissive asserted errors by pass.

Exploratory baseline (single pass, recorded before this preregistration, not a test): in the retention runs, 9%
(Haiku), 21% (Sonnet) and 11% (Opus) of relationship errors were asserted; content errors were all omitted.

## Deviations

Any change after freezing is recorded in results/permission/DEVIATIONS.txt with its date and reason.
