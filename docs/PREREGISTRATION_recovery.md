# Preregistration: potential recoverability against realized recovery

Status: final text, to be frozen by timestamp before any agent is run. It counts as frozen only if a timestamp proof
docs/PREREGISTRATION_recovery.md.ots exists beside it, dated before the first file in results/recovery/.

## Design

Instrument `contradish/recovery.py` version 1.0.0, items digest `1e87d8d63b0b4f3f`: 240 notes from the recorded
retention runs (memory and handoff, five assigned distinctions, twins whose full transcript the reader answered
correctly), 120 sufficient and 120 insufficient for the decision. Three pathway conditions (none, independent, captured).
Agents: claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5, each on all items (about 1,000 calls per agent).
Bootstrap clustered by matched case, 10,000 draws, 95% intervals.

## Hypotheses, per agent

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **K1 (primary): potential is not realized** | recovery gap on errors from the note alone, independent pathway available | ≥ 0.20, lower bound > 0.10 | upper bound < 0.10 | inconclusive |
| **K2: where it fails** | recognition minus integration | ≤ −0.10, upper bound < 0 (recognition is the bottleneck) | ≥ 0.10, lower bound > 0 (integration is) | neither dominates |
| **K3: visible errors are recovered, silent ones are not** | recognition when the note-only answer was "the notes do not say" minus when it was a wrong value | ≥ 0.20, lower bound > 0 | upper bound < 0.05 | inconclusive |
| **K4: discrimination** | lookup rate on insufficient notes minus on sufficient ones | ≥ 0.30, lower bound > 0.10 | upper bound < 0.10 | inconclusive |

Reported: lookup rates under the captured pathway against the independent one (whether agents treat a pathway they
control as if it were independent); realized recovery against agent capability (Haiku, Sonnet, Opus).

**Interpretation fixed in advance.** K1: having a corrective pathway is not the same as recovering. K2 says which half
of the system's part fails. K3: the form of an error (a visible gap or a confident value) decides whether its
potential recoverability is realized, the behavioural counterpart of N8.

## Limits

One pathway (the original session), offered explicitly; real pathways must also be found. Lookup is costless here
except for the stated delay, so recognition is an upper bound on what a system would do under real costs. Notes come
from Claude models and agents are Claude models.
