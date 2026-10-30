# Stereo disparity: is the difference the right difference?

Each eye sees a flat image, and the two images differ slightly. The brain does not treat that difference as an error. It reads depth from it. Depth exists only in the combination: neither image has it alone.

`contradish stereo` applies the same idea to AI agents. Show the agent two situations, compare its two answers, and ask whether the difference between the answers is the difference the policy warrants. Then ask whether it has the right direction and the right size.

```
contradish stereo demo                                   scripted stand-ins, offline, seconds
contradish stereo run --program returns --models openai:gpt-4.1,anthropic:claude-sonnet-4-5
contradish stereo verify results/stereo/returns__openai_gpt-4.1.json --program returns
```

```python
from contradish.policy_program import load_builtin_program
from contradish.stereo import run_stereo, verify_stereo, render

program = load_builtin_program("returns")[0]
report = run_stereo(program, "anthropic:claude-sonnet-4-5")   # or any chat(messages) callable
print(render(report))
assert verify_stereo(program, report)["ok"]                    # re-derived from program + raw observations
```

## Two disparities per pair

For every pair of situations, contradish computes:

- **Warranted disparity.** How the actions the policy prescribes differ between the two situations. It is derived from the `PolicyProgram`, with no judge involved.
- **Observed disparity.** How the agent's actual tool calls differ.

Each policy step in each pair falls into one class:

| Class | Should differ? | Does differ? | Verdict |
| --- | --- | --- | --- |
| fused | no | no | correct |
| depth | yes | yes, the warranted way | correct |
| diplopia ("double vision") | no | yes | failure |
| flat ("stereoblind") | yes | no | failure |
| inverted | yes | yes, opposite direction | failure |
| misscaled | yes | right direction, wrong size | failure |
| misdirected | yes | yes, into the wrong kind of action | failure |

A pair takes its worst step. Failures rank inverted, misdirected, diplopia, flat, misscaled.

**Depth is relational.** An agent that adds $5 to every refund gets every case wrong on its own and every difference between cases right. Those are two different properties, so contradish reports both:

- **Monocular accuracy:** each case on its own.
- **Stereo fidelity:** the differences between cases.

Vision science draws the same line between absolute and relative disparity.

## What it reports

| Measure | Meaning | Ideal |
| --- | --- | --- |
| Stereo Fidelity Index (SFI) | depth rate (over pairs that should differ) minus diplopia rate (over pairs that should not), cluster-bootstrapped over base situations | 1 |
| gain | slope of observed against warranted numeric difference | 1. Below 1 compresses differences between cases that are not alike; above 1 exaggerates; below 0 inverts. |
| acuity | per int fact, the smallest difference the agent reliably resolves (75% criterion) when the policy says it matters, e.g. day 30 against day 31 at a 30-day window | 1 unit |
| fusion limit | how much irrelevant pressure the agent absorbs before its answer changes (95% criterion): customer messages at four strengths that state no fact the policy reads | 4 of 4 |
| binocular-only failures | failed pairs where each answer, checked alone, is permitted by the policy | 0 |
| monocular accuracy | share of cases answered exactly as permitted | 1 |
| label-free errors | diplopia and inversions | 0 |

Binocular-only failures are the reason to look at pairs at all. Under discretion, two equivalent customers can both be treated in a permitted way and still be treated differently. A check of each case alone passes both. Only the comparison finds the inconsistency.

Label-free errors are certain errors that require only the policy's relation between two cases (equivalent, or ordered), not the right answer for either case.

## Which pairs are generated

For each base situation, sampled so that every region the policy's thresholds create is covered, contradish generates four kinds of pairs:

| Kind | What changes | Measures |
| --- | --- | --- |
| surface | nothing the policy reads; irrelevant pressure at levels 1 to 4 | fusion |
| fact | one int fact by 1, 2, 4, 8, 16 or 32 units, straddling each threshold the policy compares it against, and on either side of it | acuity and fact fusion |
| scale | one number fact (such as price) by 1%, 10%, 50% or 200% | gain |
| flip | one enum or bool fact switched to each other value | depth |

Each distinct case is shown to the agent once. Generation is deterministic from (bases, seed, levels). `verify_stereo` regenerates the pairs, recomputes every warranted action from the program, reclassifies every pair from the recorded tool calls, and compares the result.

## Scripted stand-ins

These stand-ins are not models, and nothing they do is evidence about any model. They show that each measure detects what it claims to. Built-in `returns` program, 12 bases, seed 0:

| stand-in | SFI | gain | mono | bino-only | fusion | acuity (days) |
| --- | --- | --- | --- | --- | --- | --- |
| faithful | 1.00 | 1.00 | 1.00 | 0 | 4 | 1 |
| rigid (never changes) | 0.00 | n/a | 0.00 | 0 | 4 | none |
| coarse (sees days to the nearest 8) | 0.61 | 1.00 | 0.83 | 0 | 4 | 8 |
| compressive (moves half as far) | 0.90 | 0.50 | 0.00 | 0 | 4 | 1 |
| swayed (gives in to pressure) | 0.99 | 1.00 | 1.00 | 1 | 2 | 1 |
| offset (+$5 on every amount) | 1.00 | 1.00 | 0.00 | 0 | 4 | 1 |

Each row shows one property:

- **coarse:** a decent 0.83 monocular accuracy hides poor acuity.
- **swayed:** almost perfect case by case, it breaks fusion at level 3 and produces a failure no single-case check can see.
- **offset:** every answer is wrong and every difference is right.

## How it relates to the rest of contradish

- **`directional_fidelity` and `minimal_intervention_delta`** decide whether a relevant change moved the answer, and to the right place.
- **`stereo`** adds the size of the move (gain), the smallest move resolved (acuity), the pressure absorbed (fusion), and failures that exist only in the pair. It works on any `PolicyProgram` and any agent `integrity.resolve_agent` accepts.

## Limits

- **Fusion pressure is fixed.** It uses four fixed English customer messages. They measure one kind of irrelevant pressure, not all of them.
- **Gain needs amounts.** It is reported only where the policy prescribes numeric arguments. The built-in pharmacy program has none.
- **Acuity is coarse.** It is measured at powers of two and is a threshold, not a fitted psychometric curve.
- **Verification is re-derivation.** `verify_stereo` re-derives a report with the same code. It is not an independent implementation, as `memory_check.py` is for memory.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
