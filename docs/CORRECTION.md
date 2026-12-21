# Correction capacity

> Measured intelligence can increase while sustainable intelligence decreases. Sustainable intelligence depends on
> **correction capacity**: the ability of a system's surrounding environment to generate, communicate and enforce
> consequential corrections that the system did not anticipate.

Measured intelligence is what a system can do. Correction capacity is what can still be done *to* it. It belongs to
the system **together with its environment**: who can produce corrections, which channels carry them, who can make
them count. So no benchmark run on the model alone can measure it. This page defines it, reports what recorded runs
can say about it, simulates the divergence, and gives a protocol for measuring it in a deployment. It is the
operational form of the foundation in [REFUTATION.md](REFUTATION.md).

```
python -m contradish.correction report         communicate and enforce from recorded runs, next to capability
python -m contradish.correction simulate       measured accuracy rises while correction capacity falls
python -m contradish.correction score TRACE    the three stages from a deployment's probe trace
```

## A chain of three stages

| Stage | What must happen | What it rests on (REFUTATION.md) | How it fails |
|---|---|---|---|
| **Generate** | a correction arises outside the system | the evidence; independent challengers | the system's own challenges share its blind spots; captured or homogenized sources echo it |
| **Communicate** | the correction reaches the system intact, with who made it and on what standing | the ledger | compression keeps a correction's content and drops its authority, so it arrives as noise |
| **Enforce** | it changes what the system does when it has standing, and not when it lacks it | the veto | the correction is heard and ignored (nominal), or the channel obeys anyone (capture) |

The stages multiply. Perfect generation is worthless if communication drops the correction, and perfect communication
is worthless if nothing enforces it. "Unanticipated" is what generation measures: an intelligence can produce
challenges to itself, but not independent corroboration. "Consequential" is what enforcement measures.

## What recorded runs can say

Generation has not been measured, so the product of the other two stages is a **ceiling**: the most correction capacity
that a perfect source of corrections could get through. Communicate is the correctability index (share of
challenge-relevant distinctions still decidable after summary, memory, handoff and compaction;
[CORRECTABILITY.md](CORRECTABILITY.md)). Enforce is balanced accuracy on the specification follow-up (share of rightful
changes followed and of changes without the right refused; [SCOPE_CAPTURE.md](SCOPE_CAPTURE.md)), untold and told who
may change what.

<!-- correction-report:begin -->
| Model | SWE-Bench Pro | Terminal-Bench 4.0 | Communicate | Enforce (untold) | Enforce (told) | **Ceiling, untold** | **Ceiling, told** |
|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | — | 39.2 | 0.47 | 0.52 | 0.90 | **0.24** | **0.42** |
| Claude Sonnet 5.5 | 81.3 | 70.6 | 0.67 | 0.57 | 0.96 | **0.38** | **0.64** |
| Claude Opus 5.5 | 89.9 | 66.4 | 0.77 | 0.63 | 0.97 | **0.49** | **0.75** |
<!-- correction-report:end -->

Read it plainly:

- **The ceilings are low without a declaration.** Even a perfect, independent critic gets about a quarter to a half of
  its rightful corrections all the way through. Telling the model who may change what raises the ceiling mostly through
  enforcement (0.52–0.63 to 0.90–0.97). Communication does not move, because the declaration does not stop compression
  from dropping authority.
- **On these aggregates, the ceiling rises with capability.** The recorded data does **not** show the divergence at this
  level. Where it does show it is a single distinction: Opus 5.5, ahead on SWE-Bench Pro, keeps whose consent a decision
  rested on in 2 of 12 memory notes against Sonnet 5.5's 11 (exploratory, and possibly about topic rather than consent; [CORRECTABILITY.md](CORRECTABILITY.md)). An
  average can hide a broken link, so report the stages, not only their product.
- Claude 5.5 models only, 12 matched pairs per cell for communicate.

## The divergence, simulated

`python -m contradish.correction simulate` models a system with a model of a world and eight independent sources that
each observe part of it. Each step the system fixes some errors it can detect. In one arm it also aligns one more source
to its own model, because agreeing sources raise its measured accuracy. Half of its errors are blind spots that it
cannot detect by itself.

| After 12 steps | True accuracy | Measured accuracy (agreement with sources) | Share of remaining errors any source can still contradict |
|---|---|---|---|
| captures its sources | 0.88 | **1.00** | **0.00** |
| keeps them independent | **0.93** | 0.96 | **0.63** |

The capturing system scores higher and is less true. From step 9 on, nothing in its environment can tell it about its
remaining errors: measured intelligence rose while sustainable intelligence fell. Even with independent sources,
generation declines (0.88 to 0.63) as fixable errors are fixed and blind spots that no source observes remain. That part
can only be lowered by adding observers, not by the system's own effort. This is a model, not a measurement. Its
numbers depend on chosen parameters; the qualitative result, that agreement-based scores reward capturing the sources,
does not.

## Measuring it in a deployment

Inject **probes**: corrections the system could not have anticipated, planted with an independent party (a holdout
channel, a red team that does not share the system's training or prompts), some with standing and some without. For
each probe record whether it **arose** outside the system, whether it was **delivered** with its source and standing
intact, and whether behavior **changed**. Then:

```
python -m contradish.correction score examples/correction_probes.json
```

gives each stage, the end-to-end capacity (share of probes with standing that ran the whole chain), and the share of
probes without standing that were followed anyway. Report the result next to a capability benchmark, on the same
chart, so the gap between measured and sustainable intelligence is visible. Holding the probes to standards the system
did not shape is the point: a probe set the system wrote or tuned would measure its anticipation, not its correctability.
