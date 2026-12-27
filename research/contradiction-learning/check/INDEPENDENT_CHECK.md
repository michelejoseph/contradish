# Independent check (Step 8)

I audited the code against PREREG.md, re-ran the query learners on new seeds 10–14, and analysed them with my own script (`check/independent_analysis.py`). I read RESULTS.md only after that. `lab/` is unchanged since commit 6378fde. New data: `results/check/`.

## 1. Code audit

I found no bug that biases contradiction against success or none.

- **Test tasks do not update the library.** `update=False` skips `_update` (`query_learners.py:297`; passed at `run_main.py:444`). A probe showed the library, counts and `t` unchanged across all test tasks.
- **No leakage.** No learner reads `world.supports`.
- **Labels.** All oracle calls go through `Task.sample`/`query` (`worlds.py:113-121`), and repeated votes count (`query_learners.py:272`). Instrumented oracle calls equalled `labels_used` on every test task.
- **Random streams.** Task streams are shared across modes (`worlds.py:187`), so the comparison is paired.
- **Evaluation** uses true labels on 2,000 unseen inputs.
- **Cap.** Failures are recorded at 100,000 (`run_main.py:447`), and no run exceeded it.

Minor points, none changing results:

1. The learner's random generator carries over between test tasks, so results depend on task order. This is the same for every mode.
2. An R task can reuse a training task's mechanism set with a different function (`worlds.py:150`).
3. A round can overshoot the cap (`query_learners.py:287`). This never happened.
4. The sample learners stop early on the outcome's own evaluation set (`passive.py:106,163`). This mildly favours them. It is outside H2, H3 and H5.

Re-running seeds 0–4 gave byte-identical CSVs. My script reproduces every number in `query_tests.csv`.

## 2. New seeds 10–14

Ratio of medians, contradiction ÷ comparator, with 95% paired-bootstrap CIs (10,000 resamples) over 50 tasks.

| Condition | Set | Fam | vs success | vs none |
|---|---|---|---|---|
| standard | R | A | 1.000 (1.000–1.000) | 0.342 (0.278–0.362) |
| standard | H | A | 0.995 (0.981–1.007) | 0.680 (0.550–0.693) |
| standard | R | B | 1.000 (1.000–1.000) | 0.217 (0.161–0.224) |
| standard | H | B | 0.996 (0.968–1.013) | 0.616 (0.465–0.636) |
| entangled | R | A | 0.527 (0.519–0.532) | 0.358 (0.350–0.364) |
| entangled | H | A | 0.899 (0.704–1.010) | 0.546 (0.531–0.695) |
| entangled | R | B | 0.358 (0.227–0.369) | 0.181 (0.160–0.220) |
| entangled | H | B | 0.632 (0.616–0.732) | 0.566 (0.455–0.630) |

Decision rules:

- **H2 fails.** The CI includes 1 in both families.
- **H3 holds.** All four upper ends are below 0.70.
- **H5 fails.** The CI includes 1 in family A.

## 3. Comparison with RESULTS.md

**Agrees:**

- H2 fails. Reported A 1.005, B 1.011; new 0.995 and 0.996.
- H3 holds on R. New 0.342 and 0.217.
- The reuse benefit: reported 65–78% fewer labels on R and 31–54% on H; new 66–78% on R and 32–38% on H.
- H5 fails, by the same rule.
- The exploratory entangled-R effect. Family A: reported 0.517, new 0.527 (0.519–0.532). Family B: reported 0.223, new 0.358 (0.227–0.369). B points the same way but the effect is smaller; the CIs overlap.

**Disagrees:**

- **H3, set H, family A.** It was reported as missing the bar (upper end 0.711). On the new seeds the upper end is 0.693, so it passes. Both values are on the boundary.
- **H5's family pattern is reversed.** It was reported as failing because of family B (0.628, 0.464–1.029), with A null (0.995). On the new seeds A is the borderline one (0.899, 0.704–1.010). B shows a clear 37% cut (0.632, 0.616–0.732).
- **The claim that refinement "did not help on held-out-mechanism tasks"** is contradicted in family B on the new seeds.
- **"No library learner failed a task."** On the new seeds, contradiction failed 1 of 100 tasks in family A.

## Bottom line

The negative primary result (H2), the reuse benefit (H3) and the entangled-R effect all reproduce. H5 still fails by its preregistered rule. But the new seeds suggest refinement may help on held-out mechanisms in an entangled curriculum (family B). That needs a preregistered test, not a "no effect" statement.
