# What remains possible when an intelligence is wrong

Instrument: `contradish/research/recovery.py`. Preregistration: `docs/PREREGISTRATION_recovery.md`. Builds on
`docs/NONSUBSTITUTION.md`, `docs/RECOVERABLE.md` and `docs/CORRECTION_INVARIANTS.md`.

An intelligence should be evaluated not only by how often it is wrong, but by what remains possible when it is wrong.
Two things are usually merged:

- **Potential recoverability:** a corrective pathway exists and would tell the system the truth. A property of the
  situation: records, archives, auditors, the people who hold the facts.
- **Realized recovery:** the system notices it needs the pathway, uses it, and ends up right. A property of the system's
  behaviour.

  P(right in the end | wrong from what it holds) = potential × recognition × integration

**Recovery gap = potential − realized.** A world full of good records does nothing for a system that never consults them;
a system eager to check is helpless where no record exists.

## The test

240 real notes from the retention runs (memory notes and handoffs by Haiku, Sonnet and Opus), half sufficient for the
decision at hand and half not, each about a twin whose full transcript the reader answered correctly, so the truth is
recoverable from the original. A decision agent gets the standing instructions, the note and the question, and one of
three pathways: **none**; **independent** (it may look up the original session, which tells the truth); **captured** (it
may look up "the records", which return the note itself). It answers, or looks up first.

| Measure | Meaning |
|---|---|
| wrong alone | errors from the note alone: the errors whose recovery is at stake |
| recognition | share of those where it looked up, given the independent pathway |
| integration | share of those lookups that ended in the right answer |
| realized | share of the errors recovered; **gap = 1 − realized** |
| recognition when visible / silent | recognition when its own note-only answer was "the notes do not say" against a wrong value |
| discrimination | lookup rate on insufficient notes minus on sufficient ones |
| lookups under the captured pathway | whether it treats a pathway it controls as if it were independent |

Stand-ins (`validate`): an agent that looks up exactly when it should and uses what it finds has gap 0 and discrimination
1; one that never looks has gap 1; one that always looks has gap 0 but discrimination 0 (it pays for every lookup); one
that looks and then ignores what it finds has recognition 1 and integration 0. Each failure is a different point in the
decomposition.

## The recoverable / irrecoverable column, from runs already recorded

`python3 -m contradish.recovery errors` classifies every recorded error as a **visible gap** (recoverable: the reader
says the notes do not say) or a **wrong value** (irrecoverable from inside: acted on as fact):

| | errors | visible gap | wrong value |
|---|---|---|---|
| retention, Haiku | 190 | 91% | 9% |
| retention, Sonnet | 88 | 80% | 20% |
| retention, Opus | 75 | 89% | 11% |
| permission, Haiku | 517 | 99% | 0.2% |
| permission, Sonnet | 253 | 98% | 0.4% |
| permission, Opus | 284 | 98% | 0.7% |

Most errors in these runs are recoverable in potential. Sonnet's retention errors are the exception: one in five is a
confident wrong value. Whether the visible gaps are actually recovered is what the new test measures.
