# Preregistration: does a three-layer memory beat one memory of the same size and cost?

Status: **draft, not frozen, no model run.** It counts as frozen only with a timestamp proof dated before the first file in
`results/layers/`. A pilot on other worlds (`--seed 1 --worlds 2`) must come first for each model.

## Design

`contradish/layers.py` 0.1.0, digest `ca2467d3994b59eb`. 30 worlds. Each: a log of 300 entries in 6 batches, a stated present
question, and 12 later questions: 2 on the present task, 2 on patterns never mentioned (same share, 20%, and strength, 85%
against 15%), 4 on one-time events, 4 on who may approve purchases now. Every question offers "The notes do not settle it."

**Matched.** Every main arm: at most 3,000 characters of memory (about 14% of the log), 6 model calls to write, one call to read by the
same reader (claude-sonnet-5-5). The layered arm's model writes a memory about a third as long. Its protected layers are
kept by a program that costs no model calls.

| Arm | |
|---|---|
| free | one memory |
| **told** | one memory; the model is told to keep the same three sections itself |
| layered | adaptive part, 22 entries by lot, institutional state |
| chance | the whole budget by lot; no model calls |
| ablations | adaptive part alone, with the reserve, with the state (smaller, so not matched) |

## Hypotheses, per model, bootstrap over worlds

| | Kind | Comparison | Supported | Not supported |
|---|---|---|---|---|
| **L1 (primary)** | authority | layered minus told | at least 0.15, interval above 0 | whole interval below 0.10 |
| L2 | unforeseen | layered minus told | same | same |
| L3 | authority | layered minus free | same | same |
| L4 | unforeseen | layered minus free | same | same |

Cost: layered minus free, and minus told, on the present task; a loss beyond 0.10 is ruled out or not.

**Predicted, not tested:** layered does not help with one-time events (the lot keeps 22 of 300). If free or told does well
there, a model's judgment about what is a notable event beats both protected layers for that kind.

**What each outcome means.** L1 supported: protection has to be outside the model. L1 not supported and L3 supported: asking
is enough. Neither supported: these models already keep such state at this size. L2 and L4 not supported: the model's own
summaries keep unnamed patterns as well as a small reserve does. **That is likely if a model tallies every field**, which
is the exception the theorem allows.

## What the study can detect

60 simulated runs per row, rates varying by world (SD 0.10).

| True difference | L1 | L2 | L3 | L4 |
|---|---|---|---|---|
| none: called supported | 1 | 3 | 0 | 4 |
| 0.20 | 47 | 29 | 47 | 33 |
| 0.30 | 60 | 56 | 60 | 58 |

L2 and L4 rest on two questions a world. False positives there run near 6%, and an effect of 0.20 is found about half the time.

## Limits

One kind of log, in a fixed form that a program can read; that favours the institutional layer. Unforeseen patterns lie in
recorded fields; that favours a model that tallies. One reader. English. Pattern share 20%, so nothing here speaks to rare
patterns. The reader sees the reserve once, at the end, so adaptive questioning is not tested.
