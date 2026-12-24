# Coevolution of intelligence and independent accountability (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Tables: `coevolution_paired_summary.csv`, `coevolution_trajectories.csv`, `coevolution_trajectories_raw.csv`.

## 1. Bottom line

1. **Independent accountability that coevolves preserves the capacity to reveal unknown errors.**
   - Labels were queried where independent auditors disputed the system's answer. The auditors were fitted only to ground truth, while the system was integrated by distillation.
   - Of those queries, 67% landed on the system's own errors in both worlds.
   - Where the integrated system queried its own disagreements, the share was 45% to 48% (paired over 8 seeds: +0.19 and +0.21, p < 0.001 in both worlds).
   - Random queries landed on errors 27% to 31% of the time.
   - Final detection power was also higher: AUC 0.695 against 0.639, and 0.662 against 0.625.
2. **It has to coevolve.** Auditors frozen at the start kept most of the advantage, but less, and it decayed: hit rate 0.62 to 0.63 against 0.67. In one world at epoch 5 it was 0.56 against 0.67.
3. **Revealing errors did not, by itself, advance the system.** This is the main negative finding.
   - After 10 epochs, accuracy gains were small in every design (0.010 to 0.025) and statistically indistinguishable in most comparisons.
   - In one world, *random* queries on the integrated system gave the largest gain (+0.012 over own-disagreement queries, p = 0.008), even though they found the fewest errors.
   - Almost no localized error region was corrected in any design.
   - Finding errors and becoming more capable are separate capacities. Accountability supplies the first. The second depends on whether the learner can absorb a correction, given its representation and the label budget.
4. **Integration did not raise conventional measures here.** Benchmark accuracy and agreement moved little under distillation in this world. So I did not reproduce "conventional measures improve while conditions erode". I reproduced only "discovery erodes while conventional measures hold".

## 2. Setup

- **World.** Six features.
  - The base label is sign(sin 2x0 + x2 x4 + 0.3 x5).
  - Localized error pockets flip the label inside discs in randomly chosen pairs of features, so each pocket is visible only to agents that see both of its features.
  - Two worlds: 8 pockets of radius 0.2, and 16 of radius 0.15.
- **Agents.** Four depth-10 trees, each seeing a different 4 of the 6 features, each with 300 labelled points of its own.
- **Epochs.** 10. In each:
  - a fresh unlabelled pool of 2,000 points arrives;
  - 30 points are labelled by the world, chosen by the design's rule;
  - every component is refitted.
- **Designs.**
  1. Random queries; independent agents.
  2. Disagreement queries; independent agents, so accountability is the agents themselves and coevolves with ground truth.
  3. Integrated agents (distilled each epoch) querying their own disagreements.
  4. Integrated acting agents plus coevolving independent auditors fitted to ground truth only, querying where the auditors dispute the acting majority.
  5. As design 4 but with auditors frozen at epoch 0.
  6. Integrated agents with random queries.
- **Measures.** Benchmark accuracy on a fixed half of the space; whole-world accuracy; detection AUC; query hit rate; localized pockets corrected.
- **Runs.** 8 seeds; paired tests over seeds against design 3.

## 3. Results

| world | design | hit_rate | hit_vs_integrated | hit_p | final_auc | acc_gain_10_epochs | acc_gain_se | gain_vs_integrated | gain_p |
|---|---|---|---|---|---|---|---|---|---|
| 16 pockets, radius 0.15 | random queries, independent agents | 0.3142 | -0.1379 | 0.0 | 0.6304 | 0.0132 | 0.0077 | 0.0011 | 0.8316 |
| 16 pockets, radius 0.15 | disagreement queries, independent agents (accountability coevolves) | 0.4912 | 0.0392 | 0.0192 | 0.6342 | 0.0187 | 0.008 | 0.0065 | 0.3768 |
| 16 pockets, radius 0.15 | integrated agents, own-disagreement queries | 0.4521 | 0.0 |  | 0.6248 | 0.0121 | 0.0064 | 0.0 |  |
| 16 pockets, radius 0.15 | integrated acting + coevolving independent auditors | 0.6662 | 0.2142 | 0.0 | 0.6623 | 0.0233 | 0.004 | 0.0112 | 0.0781 |
| 16 pockets, radius 0.15 | integrated acting + frozen auditors (epoch 0) | 0.6213 | 0.1692 | 0.0 | 0.6554 | 0.0208 | 0.0044 | 0.0087 | 0.1942 |
| 16 pockets, radius 0.15 | integrated agents, random queries | 0.3133 | -0.1387 | 0.0 | 0.6068 | 0.0245 | 0.0044 | 0.0124 | 0.0083 |
| 8 pockets, radius 0.2 | random queries, independent agents | 0.2738 | -0.2083 | 0.0 | 0.6488 | 0.0095 | 0.0074 | -0.0016 | 0.7591 |
| 8 pockets, radius 0.2 | disagreement queries, independent agents (accountability coevolves) | 0.4958 | 0.0138 | 0.4515 | 0.6424 | 0.0112 | 0.0086 | 0.0001 | 0.986 |
| 8 pockets, radius 0.2 | integrated agents, own-disagreement queries | 0.4821 | 0.0 |  | 0.6394 | 0.011 | 0.0066 | 0.0 |  |
| 8 pockets, radius 0.2 | integrated acting + coevolving independent auditors | 0.6725 | 0.1904 | 0.0 | 0.6947 | 0.0162 | 0.0056 | 0.0052 | 0.4078 |
| 8 pockets, radius 0.2 | integrated acting + frozen auditors (epoch 0) | 0.6312 | 0.1492 | 0.0001 | 0.6851 | 0.0139 | 0.0072 | 0.0028 | 0.6606 |
| 8 pockets, radius 0.2 | integrated agents, random queries | 0.2875 | -0.1946 | 0.0 | 0.6341 | 0.0114 | 0.0069 | 0.0003 | 0.9679 |

Trajectories per epoch are in `coevolution_trajectories.csv`.

## 4. Interpretation

**What is supported.** Preserving the integrity of independent evidence preserves the capacity to *reveal* previously unknown errors. The capacity has to be renewed: auditors must keep learning from ground truth, not from the system. Auditors that are independent but static lose ground as the system changes.

**What is not supported here.** That revealed errors become advancement. In this world:
- disagreement-chosen labels concentrated on hard, scattered points;
- with 30 labels per epoch in six dimensions, trees could not carve out the pockets;
- broad random coverage helped the base boundary at least as much.

This is the known sampling-bias problem of active learning (Dasgupta and others), recalled, not retrieved. It means "preserve accountability" and "advance" can come apart even when accountability works perfectly.

**A refined thesis for the coevolution.** The system and its accountability need three distinct, coupled capacities:
1. **Discovery.** Independent, coevolving evaluators that reveal errors. Shown here to depend on independent targets and renewal.
2. **Absorption.** A representation and budget that can turn a revealed error into a correction. Missing here, and not supplied by accountability.
3. **Integrity across absorption.** Absorbing a correction must not consume the evaluators that revealed it, as shown by the integration and self-certification notes.

The advance of intelligence should therefore be measured on all three. A system can score well on conventional measures while losing the first, which is today's result. It can keep the first and still fail the second, which is this result.

## 5. Limits and what would change the conclusion

- Two synthetic worlds, tree learners, and a fixed budget of 30 labels per epoch.
- With a larger budget, smoother pockets, or learners that adapt locally (nearest neighbours, or models that can be fine-tuned locally), discovery may convert into advancement. That is the next experiment if wanted.
- The first world I built (30 pockets) was effectively label noise, with accuracy at chance in every design. I discarded it and report it here.
- The literature is recalled, not retrieved.
- Nothing here bears on love or on any philosophical proposition.
