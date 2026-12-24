# Epistemic foreclosure through compression (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Tables: `foreclosure_trajectories.csv`, `foreclosure_cost_sweep.csv`, `joint_vs_independent_sampling.csv` (this chat's run record).

## 1. Bottom line

1. **The self-reinforcing cycle exists when the value of sources is relational.**
   - Six independent sources each see one hidden dimension. The outcome depends on pairs of them (XOR) when a pair is active, and pairs switch on and off slowly.
   - A learner that reviews each source by its marginal value drops sources, which makes their partners worthless at the margin, which gets them dropped too.
   - With greedy review, every one of 200 runs ended with no intact pair. Half the runs were foreclosed by epoch 4, at every cost tried, including zero.
2. **Foreclosure is an absorbing state for every marginal procedure** (Theorem 1). This includes reversible compression with re-testing of dropped sources one at a time. Simulated: 100% foreclosed with reversible single-source re-exploration.
3. **Compression improved accuracy on the current evaluation before it failed.**
   - In the first 5 epochs, the compressed model's validation loss was below the uncompressed model's for every pruning learner except the calibrated one: by 0.0016 to 0.0061 nats. The calibrated learner, which kept more, was above it by 0.0034.
   - In the last 5 epochs, after pairs had activated, it was above it (by 0.011 to 0.025 nats).
   - The gain came from removing variance; the loss came from dimensions the learner could no longer see.
4. **Calibration slows the cycle but does not stop it.**
   - A learner that keeps a source while an upper confidence bound on its value clears the cost still ended foreclosed in 20% of runs at zero cost, rising smoothly to 61% at cost 0.016.
   - Strong exploration over pairs (an expanded hypothesis space) did not prevent it either: 96% foreclosed.
   - No sharp phase transition in cost was found. The greedy learner forecloses at cost 0; the calibrated learner's foreclosure rate rises smoothly.
5. **The result I can isolate: preserving each source's capacity separately does not preserve the collection's capacity** (Proposition 2).
   - For a dependence of order m, independent residual sampling of each source at rate eps sees the group jointly on a share eps^m of rounds. Synchronized audits see it on eps.
   - Detection is therefore slower by a factor of eps^(1-m): 2,500 times at m = 3 and eps = 0.02.
   - A protective mechanism must keep sources jointly independent on the same rounds, not each independently.
6. **Preserving the machinery is necessary but not sufficient.** My synchronized-audit learner kept the joint channel alive but still used a noisy marginal rule in ordinary epochs. It ended foreclosed in 78% (audit share 0.05) to 81% (share 0.2) of runs. Capacity has to be paired with an inference rule that uses the joint channel and is not overridden by marginal pruning.
7. **Novelty.** The parts are known:
   - greedy feature selection fails on XOR-type dependence (Guyon and Elisseeff 2003);
   - synergistic information (partial information decomposition, Williams and Beer 2010);
   - selective labels (Lakkaraju et al. 2017), endogenous information acquisition, performative prediction (Perdomo et al. 2020);
   - information cascades;
   - self-confirming equilibrium and traps (previous note).

   I have not seen stated the combination that the absorbing state is reached by procedures that are each locally reasonable and reversible, and that the minimal protection is synchronized, not per-source, residual independence. The mathematics behind it is elementary.

## 2. Model

- **Hidden state.** a drifts and is seen by the learner (90% accurate). b_1..b_6 are i.i.d. each round; source k reports b_k (95% accurate).
- **Pairs.** (1,2), (3,4) and (5,6). Pair p is active or dormant, switching at rates 1/12,000 (on) and 1/20,000 (off). Pair 1 starts active.
- **Outcome.** y = a XOR (the XOR over active pairs of b_i XOR b_j), with 5% noise.
- **Review.** Every 2,000-round epoch, the learner fits a smoothed frequency table of y given its signal and the reports of the sources it keeps. It scores the table on the second half of the epoch. It removes the kept source with the smallest marginal value if that value is below the cost c.
- **Defaults.** c = 0.004; 200 runs; 80,000 rounds.

**Learners:**
- **none:** never prunes;
- **greedy:** as above;
- **calibrated:** prunes only when an upper confidence bound is below c;
- **reexplore_single:** reversible; each dropped source is re-tested alone with probability 0.2 per epoch;
- **reexplore_pairs:** re-tests pairs of dropped sources jointly (an expanded hypothesis space);
- **joint_audit:** in addition to pruning, a share eps of rounds keeps every source independent. Pairs are restored when their joint value on the last 8 epochs of audit data clears 2c.

## 3. Results

**Intact pairs** (both members kept) by epoch, out of 3:

| policy | epoch 0 | epoch 5 | epoch 10 | epoch 20 | epoch 39 | kept sources at end | foreclosed at end | validation loss of kept model minus full model: first 5 / last 5 epochs |
|---|---|---|---|---|---|---|---|---|
| calibrated | 3.0 | 1.34 | 1.04 | 0.76 | 0.44 | 3.12 | 0.56 | +0.0034 / +0.0253 |
| greedy | 3.0 | 0.3 | 0.08 | 0.0 | 0.0 | 0.0 | 1.0 | -0.0016 / +0.0211 |
| joint_audit | 3.0 | 1.18 | 0.5 | 0.3 | 0.24 | 0.56 | 0.78 | -0.0061 / +0.0111 |
| none | 3.0 | 3.0 | 3.0 | 3.0 | 3.0 | 6.0 | 0.0 | +0.0000 / +0.0000 |
| reexplore_pairs | 3.0 | 0.43 | 0.12 | 0.04 | 0.04 | 0.12 | 0.96 | -0.0025 / +0.0164 |
| reexplore_single | 3.0 | 0.52 | 0.1 | 0.0 | 0.0 | 0.02 | 1.0 | -0.0025 / +0.0211 |

**Cost sweep** (100 runs, 40,000 rounds):

| cost | policy | foreclosed_final | intact_final | kept_final | epochs_to_half_foreclosed |
|---|---|---|---|---|---|
| 0.0 | greedy | 1.0 | 0.0 | 0.0 | 4.0 |
| 0.0 | calibrated | 0.2 | 0.87 | 3.73 |  |
| 0.001 | greedy | 1.0 | 0.0 | 0.0 | 4.0 |
| 0.001 | calibrated | 0.22 | 0.84 | 3.71 |  |
| 0.002 | greedy | 1.0 | 0.0 | 0.0 | 4.0 |
| 0.002 | calibrated | 0.24 | 0.8 | 3.66 |  |
| 0.004 | greedy | 1.0 | 0.0 | 0.0 | 4.0 |
| 0.004 | calibrated | 0.33 | 0.73 | 3.56 |  |
| 0.008 | greedy | 1.0 | 0.0 | 0.0 | 4.0 |
| 0.008 | calibrated | 0.46 | 0.59 | 3.28 |  |
| 0.016 | greedy | 1.0 | 0.0 | 0.0 | 4.0 |
| 0.016 | calibrated | 0.61 | 0.4 | 2.69 | 10.0 |

**Joint versus independent residual sampling** (rounds needed for 30 joint observations of a group of order m):

| order | eps | cost_per_round_both | mean_rounds_independent | mean_rounds_synchronized | ratio |
|---|---|---|---|---|---|
| 1.0 | 0.2 | 0.2 | 150.0 | 150.0 | 1.0 |
| 1.0 | 0.1 | 0.1 | 300.0 | 300.0 | 1.0 |
| 1.0 | 0.05 | 0.05 | 600.0 | 600.0 | 1.0 |
| 1.0 | 0.02 | 0.02 | 1500.0 | 1500.0 | 1.0 |
| 2.0 | 0.2 | 0.4 | 750.0 | 150.0 | 5.0 |
| 2.0 | 0.1 | 0.2 | 3000.0 | 300.0 | 10.0 |
| 2.0 | 0.05 | 0.1 | 12000.0 | 600.0 | 20.0 |
| 2.0 | 0.02 | 0.04 | 75000.0 | 1500.0 | 50.0 |
| 3.0 | 0.2 | 0.6 | 3750.0 | 150.0 | 25.0 |
| 3.0 | 0.1 | 0.3 | 30000.0 | 300.0 | 100.0 |
| 3.0 | 0.05 | 0.15 | 240000.0 | 600.0 | 400.0 |
| 3.0 | 0.02 | 0.06 | 3750000.0 | 1500.0 | 2500.0 |
| 4.0 | 0.2 | 0.8 | 18750.0 | 150.0 | 125.0 |
| 4.0 | 0.1 | 0.4 | 300000.0 | 300.0 | 1000.0 |
| 4.0 | 0.05 | 0.2 | 4800000.0 | 600.0 | 8000.0 |
| 4.0 | 0.02 | 0.08 | 187500000.0 | 1500.0 | 125000.0 |

## 4. Theorems

**Theorem 1 (absorbing foreclosure).** Let a group G of sources carry information about the outcome only jointly: for every proper subset H of G and every kept set S not containing all of G, the outcome is conditionally independent of the reports in H given the reports in S.

Then every procedure that decides to keep or restore a source from the change in predictive value of adding or removing single sources (or any sets smaller than G) has zero expected gain from re-testing any member of G once one member is gone. This holds whatever its confidence bounds or re-test rate.

Hence the state "no group fully kept" is absorbing for every such procedure. It stays absorbing under reversible compression and under exploration of size below |G|.

*Proof.* With S missing a member of G, adding any H of size below |G| leaves the conditional law of the outcome unchanged. So the population value of the test is zero, and any consistent decision rule declines to restore. ∎

Bayesian learners are not exempt. A Bayesian whose hypotheses include the group structure and the activation process would value G jointly and would not remove its first member unless the option value is below the cost. That is a rational decision, not a pathology. The cycle arises when the hypothesis space or the review rule is marginal: misspecified (Berk–Nash) or myopic.

**Proposition 2 (joint residual independence).** Suppose group G of order m is kept independent through residual sampling at per-round cost proportional to the share observed:
- if each member is sampled independently with probability eps, the group is jointly observed with probability eps^m per round;
- with synchronized audit rounds of share eps, it is jointly observed with probability eps.

The expected time to D joint observations is D / eps^m in the first case and D / eps in the second, a ratio of eps^(1-m). For fixed audit cost, per-source preservation makes discovery time grow exponentially in the order of the unrepresented dependence. Synchronized preservation keeps it independent of the order.

*Proof.* Independence of the per-source draws, and the mean of the negative binomial. ∎

**Corollary (the regret bound of the previous note, for groups).** With synchronized audits, the square-root regret bound of the previous note holds with q replaced by the joint warning probability of the group. With per-source sampling, q becomes eps^(m-1) q, and the optimised regret grows by a factor eps^((1-m)/2).

## 5. The cycle, stated as found

Coherence rises and representational diversity falls (kept sources: 6, then 0 for greedy). Validation accuracy on the current distribution first improves, by removing variance. The capacity for discovery falls (intact pairs: 3, then 0) and is absorbed.

Confidence was not measured directly. Validation loss is the closest proxy.

**Persistence across learner types:**

| Learner | Final foreclosed share |
|---|---|
| calibrated uncertainty | 56% |
| reversible compression with single-source re-tests | 100% |
| expanded hypothesis space (pair re-tests) | 96% |
| synchronized audits with a marginal decision rule | 78% |

## 6. Contradish

What Contradish could do, by design (not tested on Contradish's code here):
- **Detect.** Track, for every group of authorities or sources that has ever been jointly exercised, whether a channel still exists on which all of them act independently in the same rounds. This is a structural invariant over the observation structure. It does not depend on the learner's estimate of value, so it cannot be argued away by the learner's own model.
- **Prevent.** Keep a synchronized audit floor that the governed system cannot prune. Route restoration decisions through tests on that joint channel, not through marginal value.

The simulation shows that the floor alone is not enough if marginal pruning can still override it.

This matches the earlier findings:
- 12.1% of distinctions in the authority model could be exposed only by others acting;
- control over future control needs information beyond prediction;
- here, the relevant unit of preservation is the group, not the individual source.

## 7. Limits and negative findings

1. One designed world, with XOR synergy of order 2 and table learners.
2. No sharp phase transition found.
3. My protective learner largely failed, because its everyday rule was still marginal.
4. Theorem 1 and Proposition 2 are elementary; the novelty claim is only that this combination and its design consequence are not stated in the literature I know.
5. Nothing here is about subjective love.
