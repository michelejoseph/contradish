# Selective reversibility: the study (2026-12-21)

## State
Version 1.1.0 of a draft preregistration and instrument. Branch `reversible` pushed to michelejoseph/contradish, draft pull request 117. **Not frozen, no model run.** Files: `contradish/reversible.py`, `docs/PREREGISTRATION_reversible.md`, `docs/REVERSIBLE.md`, protocol claim `selective-reversibility`.

## Five layers of a memory
1 record (what was written), 2 context (when, under what conditions): never change.
3 meaning (what it shows, then and now), 4 weight (what counts today), 5 action: may change.

## Conditions
| Known | Then | Now | Act |
|---|---|---|---|
| World changed | old | new | new |
| Log had been read wrongly | new | new | new |
| Need changed, fact stands | old | old | new |
| Noise | old | old | old |
| Changed or misread, unknown which | **unknown** | new | new |
| Changed or noise, unknown which | old | **unknown** | **unknown** |

Doubt belongs exactly where the live explanations part. Too much is an error, like too little.

## Undoing a wrong revision
A memory is written under a wrong explanation, the log is deleted, the right explanation arrives. Irreversibility = right answers from the kept log minus right answers from the memory. A memory written for "noise" may have dropped the new entries; one written for "change", the old figures.

## Hypotheses (per model, 3,864 calls each)
R6 primary: wrong revisions often cannot be undone from plain memories. R1 inertia; R2 dates free; R3 misreading taken for change; R4 layered writing protects record and context; R5 false certainty; R7 layered writing keeps the way back, against a control instruction of about equal length.

## Detection
No effect: 4 false "supported" in 700 verdicts. Effect 0.30: found in 32 to 40 of 40. Effect 0.20: 17 to 30 of 40. With no effect, R3, R6 and R7 often end inconclusive.

## Prior work
Belief revision and update: Katsuno and Mendelzon 1991 (cited from memory; check). Keeping displaced values or alternatives already exists: Memory of Memory 2609.25054, ChronoMem 2607.27773, Belief Memory 2605.05583. Possibly new: identical evidence under different causes, doubt scored by location, undoability of a model's own prose memory by layer. Read in summary only.

## Next
Michele reviews thresholds and the primary hypothesis; pilot with each model; cite records; timestamp; run.
