# Preregistration: does turning contradictions into reusable structure cut the cost of learning new mechanisms?

Private, contradish-lab. Written 26 December 2026. It is frozen at the git commit that first contains it, before any run on the main world seeds 0–4. Every run before that commit used development seed 999 only. Those pilot runs informed the predictions below and are reported as such.

## Design

**Worlds** (`lab/worlds.py`). Two families of 40-input tasks. Each family has 10 hidden mechanisms, each a parity of a fixed set of input bits.

- **Family A:** Boolean inputs, disjoint 3-bit mechanisms, noiseless labels.
- **Family B:** continuous inputs, disjoint 2-bit sign mechanisms, 10% label noise.
- **Tasks:** each label is a Boolean function of two or three mechanisms.
- **Curriculum:** 24 training tasks over mechanisms 0–6.
- **Test set R:** 10 new combinations of mechanisms 0–6.
- **Test set H:** 10 tasks that each use at least one of mechanisms 7–9, which never appear in training.
- **Seeds:** 0–4 for each family. Test tasks always start from the state left after the curriculum and do not update it.

**Learners.**

| Name | What it is | Kind |
|---|---|---|
| contradiction | the mechanism under test | queries |
| success | DreamCoder-style library from successes | queries |
| none | the same query solver with no library | queries |
| finetune | carried network, new head per task | random samples |
| cbp | continual backpropagation | random samples |
| snp | shrink-and-perturb | random samples |
| anil | multi-task body, frozen; head trained | random samples |
| randfeat | random-parity library | random samples |

Code for the query learners is in `lab/query_learners.py`, and for the sample learners in `lab/passive.py`.

**Matched resources.**

- **Labels.** Every label counts, whether sampled or queried, and repeated queries under noise count each time.
- **Curriculum budget.** The sample learners get 20,000 labels per training task. This is far more than any query learner uses, which favours the baselines.
- **Test cap.** 100,000 labels per test task. A task not solved to 90% within the cap is recorded at 100,000.
- **Compute.** Each learner runs to its own stopping rule; all of them together use under 1 CPU-hour.
- **Matching caveat.** Labels are matched, but the queries are not: query learners choose their inputs and sample learners cannot. Comparing the mechanism with `success` and `none` holds this constant.

**Outcome.** The number of labels used before a held-out accuracy of at least 90% against true labels, measured on 2,000 fresh inputs. For query learners this is the total spent on a task; their final hypothesis is the one evaluated.

**Statistic.** The ratio of medians over the 50 test tasks in a set (5 seeds × 10), mechanism divided by comparator. The 95% CI comes from a paired bootstrap over tasks: 10,000 resamples, seed 0.

## Hypotheses and decision rules

- **H1 (primary).** On set H, the mechanism needs at least 30% fewer labels than the best baseline (the comparator with the lowest median) in both families. **Supported** only if the upper end of the CI is below 0.70 in both A and B.
- **H2.** The contradiction trigger matters beyond reuse: the same test against `success`. **Unsupported** if the CI includes 1 in either family.
- **H3.** Reuse helps. The mechanism against `none` has an upper CI end below 0.70, on R and on H, in both families.
- **H4.** Every sample learner fails to reach 90% within the cap on at least half of the R and H tasks in family A.
- **H5 (secondary; the "entangled" condition).** The curriculum is rerun with `xor_frac=0.7`, so mechanisms mostly appear merged inside XOR tasks. Query learners only, seeds 0–4, both families. The decision rule is the same as H2.

## Predictions, informed by the seed-999 pilot

- H1 fails: on the pilot's H tasks, the mechanism and `success` had near-equal medians (A: 310 vs 310 labels; B: 1,518 vs 1,553).
- H2 fails.
- H3 holds.
- H4 holds: in the pilot, sample learners reached 90% on 6 of 60 test-task attempts (seed 999, first 3 R and 3 H tasks per learner and family), and 5 of those 6 were shrink-and-perturb.
- H5 is uncertain. It is the one place where the mechanism's refinement step (splitting groups against later contradictions) could matter.

## What would count as a discovery

Only H1 holding in both families, and then reproducing on new seeds in the Step 8 independent check. Anything else is reported as a negative or partial result, with the numbers.
