# Results: contradictions as a source of reusable structure (Steps 4–7)

contradish-lab (now public). Preregistration frozen at commit 6378fde, before any run on seeds 0–4. Data: `results/main/`. Code: `lab/`.

## Answer in one paragraph

The primary claim failed. On tasks that need a mechanism never seen in training, the contradiction-driven learner used no fewer labels than an ordinary library learner that keeps features from solved tasks.

- Family A: ratio of medians 1.005, 95% CI 0.986–1.023.
- Family B: ratio 1.011, CI 0.659–1.039.

Reuse itself helped a lot. Both library learners beat the same solver without a library: 65–78% fewer labels on recombination tasks and 31–54% fewer on held-out-mechanism tasks.

The one place the contradiction trigger mattered was not preregistered as a test. When the curriculum hides mechanisms inside XOR tasks, splitting groups against later contradictions recovered them. That cut labels on recombination tasks by 48% (family A) and 78% (family B) relative to the success-driven library. On held-out-mechanism tasks, the preregistered H5 test, it failed the decision rule on both sets of seeds. In family B, though, the new seeds showed a 37% cut (see the independent check below).

## Preregistered tests

Each entry is the ratio of medians (mechanism ÷ comparator) with its 95% paired-bootstrap CI, over 50 tasks (5 world seeds × 10 tasks).

| Test | Family A | Family B | Verdict |
|---|---|---|---|
| H1: vs best baseline, set H | 1.005 (0.986–1.023), best = success library | 1.011 (0.659–1.039), best = success library | **fails** |
| H2: vs success library, set H | 1.005 (0.986–1.023) | 1.011 (0.659–1.039) | **fails**, as predicted |
| H3: vs no library, set R | 0.354 (0.276–0.362) | 0.220 (0.177–0.236) | holds |
| H3: vs no library, set H | 0.687 (0.533–0.711) | 0.465 (0.439–0.622) | holds in B; misses the 0.70 bar in A (upper end 0.711) |
| H5: entangled curriculum, vs success, set H | 0.995 (0.700–1.015) | 0.628 (0.464–1.029) | **fails** (CI includes 1 in B) |

**Medians in labels.**

- **Set H**, mechanism vs success library: 309.5 vs 308.0 in A; 1,571 vs 1,553.5 in B.
- **Unsolved tasks** in the standard condition: the no-library solver failed 4 of 100 in B; neither library learner failed any.
- **H4 fails.** In family A, shrink-and-perturb solved 62% of R and H tasks within the cap and fine-tuning solved 22%; continual backprop, ANIL and the random-feature library solved none. So not every sample learner failed on half the tasks. Even so, every sample learner needed a median of 79,552–100,000 labels on set H, against about 310 for the query learners.
- **The plasticity finding repeats here:** shrink-and-perturb kept far more ability to learn than plain fine-tuning or continual backprop did.

## Exploratory (not preregistered)

In the entangled curriculum, on set R (new combinations of seen mechanisms), the mechanism against the success library gave:

- **Family A:** 0.517 (0.496–0.529); medians 160 vs 309.5.
- **Family B:** 0.223 (0.200–0.346); medians 556 vs 2,491.5.

This is the refinement step at work. A merged group (the parity of two mechanisms, learned from an XOR task) is split when a later task's contradiction isolates one of its parts. The success library keeps the merged group and never sees the parts alone often enough to store them.

The idea is not new. It is partition refinement, the same move CEGAR makes. It also does not reach the question that was asked, because it helps only with mechanisms the learner has already met, in tangled form. Any claim built on it would need its own preregistered test on new seeds.

## Independent check on new seeds 10–14 (Step 8)

A separate agent checked the work. It had not seen these results while it audited the code and wrote its own analysis. Its report is `check/INDEPENDENT_CHECK.md` and its data are in `results/check/`.

**Code audit.** It found no bug that favours one learner over another.

- Test tasks never update the library.
- Every label is counted.
- All three query learners see the same task randomness.
- Rerunning seeds 0–4 gave byte-identical results.
- One minor point: the sample learners decide when to stop using the same 2,000 inputs that score them, which slightly favours those baselines.

**What reproduced:**

- **H2 fails again:** 0.995 (0.981–1.007) in A and 0.996 (0.968–1.013) in B.
- **H3 on set R holds.**
- **The entangled-curriculum effect on set R:** 0.527 in A; 0.358 (0.227–0.369) in B, smaller than the original 0.223.

**What did not hold, and is corrected here:**

1. **H3 on set H in family A.** It passed on the new seeds (upper end 0.693), where the original seeds missed the bar (0.711). Both runs sit on the 0.70 line, so this test is borderline rather than a miss.
2. **H5.** The verdict (fails) reproduced, but which family is null flipped: on the new seeds A is borderline (0.899, CI 0.704–1.010).
3. **Held-out-mechanism tasks under the entangled curriculum.** In family B, refinement did help: 0.632 (0.616–0.732) against the success library. That is a 37% cut, against the original seeds' 0.628 with a CI reaching 1.029. The earlier sentence "it did not help on held-out-mechanism tasks" is therefore wrong for family B. Any claim about it needs its own preregistered test.
4. **Failures.** On the new seeds the contradiction learner failed 1 of 100 tasks in family A, so the claim that no library learner failed any task holds only for seeds 0–4.

## What this means for the original question

Can a learner use its capabilities so that it systematically gets better at acquiring new ones? In these worlds, yes, but through a mechanism that is already known: keeping verified features and reusing them.

Using contradictions as the trigger added nothing measurable once features appear cleanly in solved tasks. Its one benefit is to untangle structure that the curriculum presented mixed together. No learner here lowered the cost of a mechanism it had never met, beyond reusing the known parts of that task. This matches the adaptation-geometry diagnostic: what can be reused is alignment with variables already found, not a general ability to find new ones.
