# Does turning contradictions into new features make new mechanisms cheaper to learn? A preregistered negative result

contradish research, December 2026.

**Status:** complete. The preregistration was frozen at commit `6378fdede3c715529cfbb98468d0c537a379473e` before any main run. `PREREG_PROVENANCE.md` sets out what that ordering rests on, and what cannot be independently checked. An independent agent then replicated the result on new seeds.

## Summary

The question: can a learner use its capabilities so that it gets systematically better at acquiring new ones? The specific claim tested was that **contradictions** (two inputs the current representation cannot tell apart that need different outputs) can be turned into new structural variables that make tasks with *never-seen* mechanisms cheaper to learn.

**The primary claim failed.** A learner that creates features from contradictions and refines them across tasks needed no fewer labels on held-out-mechanism tasks than a library learner that keeps features from solved tasks:

| | Family A | Family B |
|---|---|---|
| Ratio of median labels | 1.005 | 1.011 |
| 95% CI | 0.986–1.023 | 0.659–1.039 |

**New seeds gave the same result:** 0.995 in A and 0.996 in B. The preregistered bar was at least 30% fewer labels than the best baseline, in both families. It was not met.

**Equivalence was not preregistered, so these ratios are not claimed as proof of it.** A post hoc TOST at α = 0.05 is shown below; it supports equivalence within ±10% in seven of eight cells. The one exception is family B on the original seeds, where the 90% CI is 0.803–1.032. Any claim of equivalence would need a preregistered margin.

**What did help:** reusing verified features. Both library learners beat the same solver with no library, by 66–78% fewer labels on recombination tasks and 31–54% fewer on held-out-mechanism tasks.

**Recovering tangled mechanisms (exploratory, not preregistered).** When the curriculum hid mechanisms inside XOR tasks, splitting groups against later contradictions recovered more genuine mechanisms. The contradiction learner found 5.3–5.5 of 7, against 3.1–4.1 for the success library. It also cut labels on recombination tasks, by 47–78% across both families and both sets of seeds.

That benefit was not bought with more supervision: this learner used fewer curriculum labels than the success library. But it is partition refinement, the move CEGAR makes, and it needs its own confirmatory study (`NEXT_STUDY.md`).

## Design

**Worlds** (`lab/worlds.py`).

- **Inputs and mechanisms:** each task has 40 inputs. Ten hidden mechanisms per world, each a parity of a fixed set of inputs. A task's label is a Boolean function of two or three mechanisms.
- **Family A:** Boolean inputs, 3-bit mechanisms, no noise.
- **Family B:** continuous inputs, 2-bit sign mechanisms, 10% label noise.
- **Curriculum:** 24 training tasks over mechanisms 0–6.
- **Test set R:** 10 new combinations of mechanisms 0–6.
- **Test set H:** 10 tasks that each use at least one of mechanisms 7–9, which never appear in training.

`ADAPTATION_GEOMETRY.md` gives the motivation. Representations that are identical in competence, storage, information and statistics differed 22–44 times in how many samples a new task took.

**Learners.**

| Learner | Kind | Source |
|---|---|---|
| contradiction (the mechanism) | queries | `lab/query_learners.py` |
| success library (DreamCoder-style: keeps features found in two solved tasks) | queries | same file |
| no library | queries | same file |
| fine-tuning | random samples | `lab/passive.py` |
| continual backpropagation | random samples | same file |
| shrink-and-perturb | random samples | same file |
| ANIL | random samples | same file |
| random-feature library | random samples | same file |
| Reptile (added after the preregistration; see below) | random samples | same file |

**Outcome.** The number of labels used before held-out accuracy reaches 90%, capped at 100,000 per task. Every label counts, including each repeat of a query.

**Statistic.** The ratio of medians over 50 tasks (5 world seeds × 10 tasks), with a paired bootstrap CI.

## Preregistered results (seeds 0–4)

| Test | Family A | Family B | Verdict |
|---|---|---|---|
| H1: mechanism vs best baseline, set H | 1.005 (0.986–1.023) | 1.011 (0.659–1.039) | **fails**; the best baseline is the success library |
| H2: vs success library, set H | as H1 | as H1 | **fails** |
| H3: vs no library, set R | 0.354 (0.276–0.362) | 0.220 (0.177–0.236) | holds |
| H3: vs no library, set H | 0.687 (0.533–0.711) | 0.465 (0.439–0.622) | holds in B; A is borderline (0.711 here, 0.693 on new seeds) |
| H4: every sample learner fails on at least half the A tasks | | | **fails**: shrink-and-perturb solved 62% |
| H5: entangled curriculum, vs success library, set H | 0.995 (0.700–1.015) | 0.628 (0.464–1.029) | **fails** |

Medians on set H, in labels:

| Learner | Family A | Family B |
|---|---|---|
| success library | 308 | 1,553.5 |
| contradiction learner | 309.5 | 1,571 |
| no library | 450.5 | 3,380.5 |
| every sample learner | 79,552 to 100,000 | 100,000 |

The predictions written before the main run said that H1, H2 and H5 would fail and that H3 and H4 would hold. H4 failing was the only surprise.

## Independent replication (seeds 10–14)

A separate agent audited the code, wrote its own analysis and reran everything on new seeds (`check/`). It found no bug that favours one learner over another, and rerunning seeds 0–4 gave byte-identical files.

- **H2 fails again:** 0.995 (0.981–1.007) in A and 0.996 (0.968–1.013) in B.
- **H3 holds in all four cells.**
- **H5 fails again,** but this time A is the borderline family, 0.899 (0.704–1.010), not B.

Three statements in the first draft were wrong, and they are corrected here:

1. H3 on set H in family A is borderline, not a miss.
2. On held-out-mechanism tasks under the entangled curriculum, refinement did help in family B on the new seeds: 0.632 (0.616–0.732), a 37% cut. That was not preregistered as a claim and is not claimed now.
3. The contradiction learner failed 1 of 100 tasks on the new seeds.

## Post hoc equivalence analysis (labelled as such)

TOST at α = 0.05, using the 90% CI of the ratio of medians from a paired bootstrap (`results/equivalence_posthoc.csv`). The margin column gives the smallest symmetric margin the data would support.

| Seeds | Set | Family A ratio (90% CI) | Smallest margin | Family B ratio (90% CI) | Smallest margin |
|---|---|---|---|---|---|
| 0–4 | H | 1.005 (0.989–1.020) | 2.0% | 1.011 (0.803–1.032) | 24.5% |
| 10–14 | H | 0.995 (0.984–1.005) | 1.6% | 0.996 (0.974–1.011) | 2.7% |
| pooled | H | 0.997 (0.987–1.007) | 1.3% | 1.000 (0.989–1.014) | 1.4% |
| all | R | 1.000 (1.000–1.000) | 0% | 1.000 (1.000–1.000) | 0% |

On set R the two library learners land on the same number because both reach the label floor: the 160 or 556 labels spent on the first sample and on validation. That identity is a floor effect, not evidence that the two mechanisms are the same.

## Reusable mechanisms or extra supervision?

**Mechanisms recovered after the curriculum** (`results/library_recovery.csv`; mean over 10 seeds):

| Condition | Family | Learner | True mechanisms recovered exactly (of 7) | Merged pairs |
|---|---|---|---|---|
| standard | A | success | 7.0 | 0 |
| standard | A | contradiction | 6.7 | 0.3 |
| standard | B | success | 7.0 | 0 |
| standard | B | contradiction | 6.7 | 1.2 |
| entangled | A | success | 4.1 | 0 |
| entangled | A | contradiction | 5.5 | 4.3 |
| entangled | B | success | 3.1 | 0 |
| entangled | B | contradiction | 5.3 | 3.6 |

**Labels spent on the curriculum** (`results/curriculum_labels.csv`; medians over 10 seeds):

| Condition | Family | Contradiction | Success library | No library |
|---|---|---|---|---|
| standard | A | 5,470 | 6,473 | 12,128 |
| standard | B | 24,905 | 33,734 | 167,185 |
| entangled | A | 5,180 | 8,302 | 9,287 |
| entangled | B | 22,884 | 44,784 | 46,718 |

**What this shows.** The library learners recover genuine, reusable mechanisms rather than task-specific fits. Under the entangled curriculum, the contradiction learner recovers more of them while using fewer labels, so its edge there is not extra supervision.

**What it does not show.** All query learners do receive a stronger form of supervision than the sample learners: labels on inputs they choose. That is why every query learner beats every sample learner by more than two orders of magnitude, and that comparison should not be read as evidence for any mechanism. Unsupervised disentanglement is known to be impossible without inductive biases or supervision (Locatello et al., 2019, arXiv 1811.12359). Bit-flip queries are interventions on inputs, and interventional causal representation learning already proves that such data identifies latent factors (Ahuja et al., ICML 2023; Squires et al., ICML 2023; von Kügelgen et al., NeurIPS 2023). The mechanism tested here is largely a special case of that theory applied to a known input space.

## Limitations

- **The success library approximates DreamCoder; it is not DreamCoder.** It keeps exact features that recur in two solutions; it does no program compression or refactoring.
- **Reptile was added after the preregistration** to complete the planned list of baselines. With the settings used (10 inner Adam steps of 64 labels, outer step 0.1, untuned), it solved no test task in either family within the cap on seeds 0–4 or 10–14. A tuned Reptile could do better; this run does not show that meta-learning fails here.
- **Stopping rule for sample learners.** They checked accuracy for early stopping on the same 2,000 inputs used to score them, which slightly favours them.
- **Synthetic worlds only,** with parity mechanisms on disjoint input sets. Mechanisms that overlap broke the grouping procedure in development and were removed from family B before the preregistration.
- **Query and sample learners have different access to data.** That is why the mechanism is judged only against the other query learners.

## Files

| File | Contents |
|---|---|
| `PREREG.md` | the preregistration, frozen at `6378fde` |
| `RESULTS.md` | the working results log, with its corrections |
| `PRIOR_WORK.md` | map of prior work |
| `ADAPTATION_GEOMETRY.md` | the diagnostic |
| `AUDIT.md` | what in contradish was reusable |
| `NEXT_STUDY.md` | the next question, a gate on it, and a draft confirmatory preregistration for the mixed-mechanism finding |
| `lab/` | all code: `python3 lab/run_main.py OUT query`, and likewise `entangled`, `passive` and `reptile` |
| `results/` | every per-task result |
| `check/` | the independent replication |

To reproduce: Python 3 with numpy (and pandas for the analysis). Everything runs in under an hour on two CPU cores.

## References

- Ahuja, K., Mahajan, D., Wang, Y., Bengio, Y. (2023). Interventional causal representation learning. ICML. https://doi.org/10.48550/arXiv.2209.11924
- Angluin, D. (1988). Queries and concept learning. Machine Learning 2, 319–342. https://doi.org/10.1007/BF00116828
- Ash, J., Adams, R. (2020). On warm-starting neural network training. https://doi.org/10.48550/arXiv.1910.08475
- Bengio, Y. et al. (2019). A meta-transfer objective for learning to disentangle causal mechanisms. https://doi.org/10.48550/arXiv.1901.10912
- Dohare, S. et al. (2024). Loss of plasticity in deep continual learning. Nature. https://doi.org/10.1038/s41586-024-07711-7
- Ellis, K. et al. (2021). DreamCoder. PLDI. https://doi.org/10.1145/3453483.3454080
- Houlsby, N. et al. (2011). Bayesian active learning for classification and preference learning. https://doi.org/10.48550/arXiv.1112.5745
- Khemakhem, I. et al. (2020). Variational autoencoders and nonlinear ICA: a unifying framework. AISTATS. https://doi.org/10.48550/arXiv.1907.04809
- Locatello, F. et al. (2019). Challenging common assumptions in the unsupervised learning of disentangled representations. ICML. https://doi.org/10.48550/arXiv.1811.12359
- Nichol, A., Achiam, J., Schulman, J. (2018). On first-order meta-learning algorithms. https://doi.org/10.48550/arXiv.1803.02999
- Raghu, A. et al. (2020). Rapid learning or feature reuse? ICLR. https://doi.org/10.48550/arXiv.1909.09157
- Squires, C., Seigal, A., Bhate, S., Uhler, C. (2023). Linear causal disentanglement via interventions. ICML. https://doi.org/10.48550/arXiv.2211.16467
- von Kügelgen, J. et al. (2023). Nonparametric identifiability of causal representations from unknown interventions. NeurIPS. https://doi.org/10.48550/arXiv.2306.00542
- Clarke, E. et al. (2000). Counterexample-guided abstraction refinement. CAV. https://doi.org/10.1007/10722167_15
