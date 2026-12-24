# Verification coverage of a pipeline, and the least that must be kept (2026-12-21)

Built: `verification_coverage.py` (one file, standard library, delivered in the chat, **not in the repository**). Commands: `report pipeline.json`, `demo`, `selftest`.

## Definitions
- **Cause:** one step, or something several steps share (a model, a prompt, a person, a logger).
- **Exposure:** a fact that matters and a cause that could corrupt it on the way to the output.
- A verifier can reveal an exposure only if something it reads is reached from the fact's source by a path that does not depend on that cause.
- **Verification coverage** = exposures some verifier can reveal / all exposures. It is what can be revealed, not what will be.

## The minimum
1. If every step can go wrong: **one untouched copy per source where a consequential fact enters**, readable by a verifier. Fewer are needed only where the pipeline already has separate routes from that source. A copy taken after the first step cannot reveal that step's faults.
2. Copies with different costs: choosing the cheapest set is a covering problem. The tool solves it exactly for up to 20 candidates.
3. To stay able to reveal errors when f steps fail together: f + 1 routes from source to comparison that share no step (Menger). To tell which route is right without a trusted original takes more: a majority, 2f + 1.
4. Keep an extract made at the source (the words that establish who, what, limits, when) rather than everything. The extract is itself a step. If the same rule chose what mattered for both the extract and the pipeline, that rule is a shared cause.

## Example: session -> summary -> memory -> handoff, one model (4 causes)
| Verifier | Covered |
|---|---|
| Same model rereads the final note | 0 of 4 |
| Five other vendors read the final note | 0 of 4 |
| Another vendor compares with the summary | 2 of 4 |
| Same model compares with the original | 4 of 4, but shares judgement with what it checks |
| Another vendor compares with the original | 4 of 4 |
| Another vendor has a separate extract of the original | 4 of 4 |

## Checks
- selftest: 3,000 random pipelines, 14,536 coverage predictions matched a simulated fault; every cheapest set confirmed by exhaustive search; separate-path counts confirmed by removing steps. The simulation uses the same model of a fault, so this checks the code, not the model.
- **Recorded chains** (2-step notes, plain arm, 78 case-twins, post hoc). Chance that another note disagrees with a silently wrong one:

| Compared with | All | Error entered at step 1 | At step 2 |
|---|---|---|---|
| Same first note, same model | 0.477 [0.398, 0.569] | 0.409 [0.297, 0.520] | 0.589 [0.462, 0.741] |
| Separate first note, same model | 0.733 [0.670, 0.795] | 0.712 [0.651, 0.770] | 0.768 [0.688, 0.871] |
| Separate first note, another model | 0.761 [0.701, 0.825] | 0.767 [0.702, 0.833] | 0.750 [0.687, 0.820] |

- Separate evidence, step-1 errors: +0.303 [0.184, 0.435]. Changing the model as well: +0.028 [-0.026, 0.086], not established.
- For any wrong or missing answer, same first note: 0.183 for step-1 errors, 0.587 for step-2.
- Predicted blind spot (step 1 with a shared first note) was the weakest cell but not zero: steps damage facts partly, and disagreement includes "the notes do not say".
- The three models are one vendor, so this does not show that a different vendor adds little.

## Evidence and verifier
Independent evidence sets what can be revealed. An independent, competent judge with the right question decides how much of it is. In hindsight an auditor holding the original caught 16% of silent errors at a threshold of 25. So both are needed; adding judges without evidence raises coverage by nothing.

## Limits
- The map must be true. An undeclared shared cause (same training data, a hidden cache) makes coverage look better than it is. Coverage is therefore an upper bound.
- Covers changes between source and output, not whether the source is true.
- Consequential facts must be named; an unnamed one is not counted.

## Relation to contradish
`contradish/corroboration.py` counts distinct root sources behind a claim. This adds where in the path a fault could hide, and what to keep. Known mathematics (dominators, Menger, set cover, common-cause failure analysis); the application is the contribution.

## Next
Predict coverage for new pipelines before running them, plant one fault per step, and compare. **It fails if** detection does not rise with predicted coverage, or if adding verifiers on the same evidence raises detection of upstream faults as much as adding evidence does.
