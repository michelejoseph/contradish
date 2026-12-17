# Preregistration: where should an intelligent system expand its representation?

Status: FROZEN 2026-12-16. The study seeds (0 to 199) have not been run. Only validation seeds (10000 and up) have.

- `contradish/expansion.py` 1.0.0, sha256: `5d183304dfff5243376f16fe1bec56bcc793c47ea0700941350b47990a946062`
- written after commit `83779f7`; `tests/test_expansion.py` checks the instrument's digest
- offline: no model, no API key, standard library only. About half an hour for the full study.

## Question

A learner whose representation merges two situations that deserve different answers meets a contradiction: the same representation, different labels. A learner facing noise meets the same thing. Prediction error cannot tell the two apart. So a learner that adds capacity where its error is highest spends that capacity on noise it can never learn, and it misses gaps that produce no more error than the noise does.

**The thesis under test:** the structure of a contradiction says where the representation is missing a variable, and what the variable is, better than prediction error does. Structure here means two things: whether the contradiction reproduces when the same situation is observed again, and what partition of situations it draws.

**Prior work this does not claim to originate:**
- predicate invention in inductive logic programming (Muggleton and Buntine, 1988);
- state splitting from inconsistency in L* (Angluin, 1987);
- latent variables from violated constraints (Silva et al., 2006);
- the aleatoric versus epistemic split of uncertainty (for example Kendall and Gal, 2017);
- query by committee and Rashomon sets (Seung et al., 1992; Breiman, 2001).

What is tested here is a specific claim: that reproducible contradiction is a better signal than prediction error for where to expand, measured under a fixed expansion budget as noise rises. The study also names in advance a case where the signal must fail.

## Design (fixed)

**Worlds.** A situation has:
- 6 observed bits (64 cells);
- 4 hidden bits;
- 40 distractor bits.

There are three kinds of cell:
- **Hidden cells (16):** the label is a fixed function of the cell, XOR one hidden bit.
- **Noise cells (0, 8, 16 or 24):** the label is a coin flip.
- **Clean cells (the rest):** the label is a fixed function of the cell.

Every observation carries 5% label noise. Each of the 512 training situations is observed 3 times. Within a seed, the base world (the function, the hidden cells and their bits) is the same in every condition. Only the noise cells are added.

**Noise kinds.**
- **Fresh noise** is redrawn at every observation, which is what noise usually is.
- **Fixed noise** is drawn once per situation and then repeated: idiosyncrasy that reproduces but does not generalize.

**The learner.** It starts with one leaf per cell and has a budget of 16 expansions. An expansion picks a leaf, measures the 44 candidate features of the situations in it, and splits the leaf on one feature. A leaf predicts its majority label.

**Arms.** All arms share everything except the signal used to choose.

| Arm | Which leaf to expand | Which feature to split on |
|---|---|---|
| loss | most training error | largest reduction in training error |
| structure | most reproducible disagreement: how much more often two observations of the same situation agree than two observations of different situations, scaled by the leaf's observations | the feature whose partition best matches the partition of situations by their own repeated labels (the shape of the contradiction) |
| probe | as structure | as structure; but when several features fit within 10% of the leaf's situations (the alternatives equally compatible with the evidence), it observes up to 16 new situations where those alternatives predict differently and chooses among them on those (256 at most). The other arms receive those 256 situations up front, so every arm sees at least as much data. |
| random | a random leaf with any error | as loss |
| gain (reference) | measures every feature in every leaf, then takes the single best error reduction anywhere | (same step) |
| structure_where (exploratory) | as structure | as loss |

**Measures.**
- **Primary:** held-out accuracy on learnable situations (clean and hidden cells) against the noiseless label, from 4,000 fresh situations.
- Also reported: the share of hidden cells split on their own hidden bit, and the number of situations whose features were measured.

**Seeds.** The study seeds are 0 to 199. Each seed is run at every noise level and both noise kinds. Differences are paired by seed. Intervals are 95% percentile bootstrap intervals over seeds (10,000 draws, seed 7).

## Hypotheses

| | Prediction | Holds when |
|---|---|---|
| H1 | **Structure beats prediction error under noise** | structure minus loss, fresh noise, 24 noise cells: the interval's lower bound is above 0 |
| H2 | **The advantage grows with noise** | that difference minus the same difference at 0 noise cells: the lower bound is above 0 |
| H3 | **It costs nothing without noise** | structure minus loss at 0 noise cells: the lower bound is above -0.01 |
| H4 | **Generating equally compatible alternatives and probing where they disagree helps** | probe minus structure, fresh noise, 24 noise cells: the lower bound is above 0 |
| H5 | **Reproducibility alone is fooled by reproducible idiosyncrasy** (the predicted failure) | structure minus loss, fixed noise, 24 noise cells: the upper bound is below 0.01 |

**Validity rule (V2):** structure must beat random at fresh noise with 24 noise cells. If it does not, the instrument is broken and every hypothesis is reported as not holding.

The verdicts are computed by `expansion.verdicts`. The comparison with gain, the structure_where ablation and the per-level tables are reported but decide nothing.

## What validation showed, and what it changed (validation seeds 10000 to 10039 only)

Two changes were made on validation seeds, before freezing:

1. **The structure estimator.** The first version subtracted each situation's disagreement with its own majority label. With three repeats, that majority overfits the noise, so coin-flip cells scored about half as high as hidden cells. It was replaced by the pairwise estimator above, which is zero in expectation for both clean cells and fresh noise.
2. **Difficulty.** The first setting (1,536 training situations, 20 distractors) put the structure arm at 0.999. That is a ceiling, which leaves H4 no room and makes effect sizes meaningless. The setting was changed by a stated rule: at the highest noise level, no arm reaches 0.99. A check of 768 situations with 40 distractors gave 0.995. The frozen setting, 512 situations with 40 distractors, gave 0.989.

**Validation results under the frozen instrument** (40 worlds; reported so that the study can be compared with them, and not as a result):

| Fresh noise, 24 noise cells | loss | structure | probe | random | gain |
|---|---|---|---|---|---|
| accuracy | 0.871 | 0.989 | 0.978 | 0.846 | 0.968 |
| hidden cells resolved | 0.36 | 0.95 | 0.89 | 0.23 | 0.84 |
| situations measured | 237 | 198 | 137 | 177 | 12,288 |

On validation:
- H1, H2, H3 and H5 held.
- **H4 failed.** Probe was 0.011 below structure, and under fixed noise it spent its probes on idiosyncrasy and fell well below loss.

H4 is frozen as written anyway. Redesigning the probe until it wins on the study seeds would make H4 a fitted result rather than a test.

## Running

```
python -m contradish.expansion validate                                  # validation seeds only
python -m contradish.expansion run --out results/expansion/study.json    # study seeds 0 to 199
python -m contradish.expansion score results/expansion/study.json
```

## Limits (stated before any result)

- **A synthetic world built to contain the distinction under test.** It shows the mechanism and its failure mode. It does not show that real systems' contradictions have this structure. The transfer to language models is the open question: there, observing the same situation again means asking matched twins (contradish's method), and a hidden variable means an assigned distinction.
- **The probe arm is one implementation** of "generate equally compatible alternatives and look where they disagree." If it fails, that implementation failed, not necessarily the idea.
- **The gain arm is a reference, not a rival.** It pays to measure everything everywhere, which a system expanding its representation usually cannot do.
- **The structure signal needs repeated observations of the same situation.** Where none are possible, it is not available.
- **H5 is a predicted failure.** It marks where reproducibility alone stops being enough and consistency across contexts is needed. The study does not test a remedy.

## Deviations

None yet. Any change to the instrument changes its digest and fails the test. It must be recorded here before any further run.
