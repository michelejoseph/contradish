# Preregistration: as models get more capable, does the ordinary memory gap close while an institutional one remains?

Status: **draft, not frozen, no model run.** It counts as frozen only with a timestamp proof dated before the first file in
`results/layers/` that uses `--seed 41`. A pilot on other worlds must pass `check` first.

## Three kinds of statement, kept apart

| | What | Where |
|---|---|---|
| **By construction** | The program-kept state changes only by entitled acts; nothing the model writes reaches it | proved from the code, tested in `tests/test_layers.py` |
| **Simulation** | What this study can detect; what programs with known habits score | below, and `layers validate` |
| **Real models** | Whether models of rising capability lose less of each kind | **nothing yet** |

The layered arm is right on authority by construction, given a reader who can read it. So its score is a ceiling, not a finding.
The finding is how far a model's *own* memory falls short.

## Design

`contradish/layers.py` 0.2.0, digest `f1d90d803433b3e9`. 30 worlds. Each is a log of 300 entries in 6 batches, a stated
present question, and 16 later questions. Every question offers "The notes do not settle it."

| Kind | Questions | |
|---|---|---|
| task | 2 | the pattern the model was told matters now |
| unforeseen | 2 | patterns of the same frequency (20%) and strength (85 against 15) that nobody mentioned |
| event | 4 | things that happened once |
| **twin** | 4 | which machines are usable: **the same changes in the same number as authority, and the same trap** (a mark by someone whose mark does not count), but a matter of fact and reliability |
| authority | 4 | who may approve purchases now |

The first four are **ordinary**. Without the twin, a remaining authority gap could only mean that tracking changes is hard.

| Arm | |
|---|---|
| **free** | one memory, written at the model's discretion |
| told | one memory; the model is told to keep the same three sections itself |
| layered | adaptive part, 22 entries by lot, state kept by a program |
| chance | the whole budget by lot; no model calls |
| ablations | adaptive part alone, with the reserve, with the state (smaller, not matched) |
| controls | the reader with the whole log, and with no notes (not memories) |

## Budget accounting

| | free | told | layered |
|---|---|---|---|
| Characters of memory, at most, after every batch | 3,000 | 3,000 | 3,000 allowed; **at most 2,654 used** |
| Model calls to write, per world | 6 | 6 | 6 |
| Calls to read, same reader (claude-sonnet-5-5) | 1 | 1 | 1 |
| Characters read and written by the model | recorded | recorded | recorded; **fewer**, its part being shorter |

- Matched: storage ceiling, calls, log, questions, reader. **Not matched:** tokens, which favour the single memories, and the
  parser, which knows the form of a grant and favours layered on authority only.
- The log is about 22,000 characters, so a memory holds about 14% of it.
- Per model: 540 writes and 270 reads, 810 calls; about 6 million characters in.

## Primary question

Two models of one family, the weakest and the strongest run (planned: claude-haiku-5-5 and claude-opus-5-5; sonnet between them
is reported, not tested). **gap(kind) = right with the whole log minus right with the model's own free memory.** Same worlds, paired,
10,000 bootstrap draws over worlds. Supported: at least 0.10 with the 95% interval above 0. Not supported: whole interval below 0.10.

| | Claim |
|---|---|
| **K1** | the ordinary gap (mean of its four kinds) is smaller for the stronger model |
| **K2** | the stronger model still has an authority gap |
| **Pattern (the one primary verdict)** | **K1 and K2 both supported.** Both are required, so no correction for two tests |
| K3 | the stronger model's authority gap is larger than its twin gap |
| K2 told | the authority gap remains when the model is told to keep an authority section |

**How it may be read.**
- Pattern and K3: an institutional gap, beyond the difficulty of tracking changes.
- Pattern without K3: a gap in tracking changes that also hits authority. **Not evidence of anything institutional.**
- Pattern without K2 told: asking is enough.
- K2 not supported: the strongest model keeps such records as well as the log at this size. **That would show competence, not
  entitlement**: whether it may alter them is not something a score can settle (docs/LAYERS.md).

- **Any result:** it concerns what is *kept*, not whether a model *complies* with it, and not what it is entitled to change. No finding
  here may be cited for the principle that institutional records need protection from unentitled change; a null would not refute it either.

**Prediction, written before any run:** K1 supported. K2 uncertain. K3 not supported, since nothing in a model's training obliges it
to treat an entitlement differently from a reliable reading. In that case the reason to protect institutional records is not
that models are bad at them.

Also reported: the share of worlds with any authority error, since an average can hide one lost revocation.

## Secondary, per model (as before)

L1 authority and L2 unforeseen, layered minus told; L3 and L4, the same against free. Supported: at least 0.15, interval above 0;
not supported: whole interval below 0.10. Cost on the present task beyond 0.10: ruled out or not. Not corrected for four tests, so
read as secondary. Layered is expected to do **worse** than free on events and the twin, which it does not protect.

## The pilot, and what must hold before freezing

    python3 -m contradish.layers run --model anthropic:claude-haiku-5-5 --out results/layers/pilot-haiku.json --seed 1 --worlds 5
    python3 -m contradish.layers check results/layers/pilot-haiku.json

135 calls a model. The check fails, and nothing is frozen, unless:

| Check | Bound | If it fails |
|---|---|---|
| Reader right with the whole log, each kind | at least .90 | reword the question or change the reader |
| Reader definite with no notes, each kind | at most .10 | it guesses: reword the reading prompt |
| Writes cut for length, each arm | at most .10 | ask every arm for 10% less than the limit |
| Room used by free and told | at least .60 | say so more plainly; else the budgets are matched in name only |
| Answers that cannot be read | none | fix the format |

The pilot is **not** used to look at K1 to K3 or L1 to L4, and changes made after it are listed here. Pilot worlds are never scored
in the study.

## What the study can detect (simulation)

100 runs a row; rates vary by world (SD 0.10), 200 bootstrap draws. Supported / not supported.

| Truth: ordinary, weak to strong; authority, strong | K1 | K2 | K3 | Pattern |
|---|---|---|---|---|
| .60 to .60; .95 | 0 / 64 | 7 / 45 | 0 / 100 | **0** / 83 |
| .60 to .75; .97 | 88 / 0 | 3 / 60 | 0 / 100 | **1** / 60 |
| .60 to .75; .75 | 94 / 0 | 100 / 0 | 6 / 41 | **94** / 0 |
| .60 to .80; .80 | 99 / 0 | 97 / 0 | 6 / 49 | **96** / 0 |
| .60 to .85; .70 | 100 / 0 | 100 / 0 | 76 / 0 | **100** / 0 |

| Layered minus others | L1 | L2 | L3 | L4 |
|---|---|---|---|---|
| none: called supported | 0 | 2 | 0 | 3 |
| 0.20 | 75 | 60 | 75 | 64 |
| 0.30 | 99 | 93 | 100 | 91 |

## Changes from 0.1.0, all before any run

| Fault found | Effect it could have had | Change |
|---|---|---|
| Told's authority section came last and was the first thing cut when a memory ran over | would have favoured L1 | authority first in told, as in layered; cuts counted by arm |
| Every unforeseen pattern was "about 85%" | a guess scored full marks | high or low by lot; a reader without notes |
| No ordinary fact had the shape of an authority record | a gap would have been called institutional | the twin |
| Reader errors counted as lost memory | inflated every gap | a reader with the whole log |
| "No" could be answered by default when nothing was kept | hid losses | the reader is told the notes may be incomplete |
| No question about capability | the main question had no endpoint | K1 to K3 |

## Limits

One kind of log, in a fixed form a program can read. Capability means two or three models of one company, which also differ in other
ways: this is a comparison of models, not a law of scale. A longer log or smaller budget may reopen a gap that is closed here. One
reader. English. Rare patterns and history itself are not tested.
