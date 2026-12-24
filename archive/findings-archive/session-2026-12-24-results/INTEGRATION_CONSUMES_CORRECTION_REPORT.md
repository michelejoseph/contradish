# Does knowledge integration consume independent corrective capacity? (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Run in this chat's cloud workspace. Tables: `integration_regimes.csv`, `exchange_accounting.csv`, `integration_trajectories.csv`, `unanimous_error_monotonicity.csv`.

## 1. Bottom line

1. **Yes, under output exchange, and the exchange rate is poor.**
   - In the region where agents exchanged predictions, distilling peers' outputs raised mean accuracy from 0.644 to 0.690.
   - It also raised the share of inputs on which all four agents are wrong together from 0.028 to 0.238. Those are errors that no member can expose any more.
   - The share of each agent's errors that some peer still gets right fell from 0.92 to 0.23.
   - Roughly 0.21 of collectively correctable mass was spent for 0.046 of accuracy.
2. **More integration bought nothing.** Raising the distillation weight from 0.3 to 3 left accuracy flat (0.690, 0.690, 0.686). Unanimous error kept rising (0.109, 0.238, 0.298). The weakest integration dominates.
3. **Ground truth renews capacity; peers' outputs do not.**
   - With 40 true labels per round for 4 rounds, accuracy rose further, to 0.722 to 0.728.
   - Unanimous error fell to about 0.009, and error correlation fell from 0.20 to 0.07 to 0.11.
   - Choosing which points to label by where agents disagree was no better than random selection at equal budget. That is a negative result for query by committee here.
4. **Recorded provenance is the wrong object to certify.**
   - Giving every agent all the training data (total lineage overlap) left unanimous error at baseline (0.030 against 0.028).
   - Giving every agent all the features (no data lineage shared) raised it to 0.262, with error correlation 0.88.
   - The lineage certificate of the previous note would call the first pair dependent and the second independent. Corrective capacity says the reverse.
5. **Keeping one's own generative mechanism is not enough.** Under distillation and stacking, every agent kept its own features, its own model class and its own labeled data, yet error correlation rose to 0.84. What has to stay independent is the *training target*: the signal a component is fitted to. Its inputs and architecture are not what matters.
6. **A sealed head is sufficient in these runs.** Each agent kept a second predictor, fitted only to its own roots, and used it only to audit. The integrated acting heads kept their 0.690 accuracy. Meanwhile 0.75 of their errors were still exposed by some other agent's sealed head, and joint unanimous error stayed at 0.028. The cost is a second model per agent, and the audit heads are only as accurate as the agents were before exchange.
7. **Renewal is partial unless integrated targets are dropped.**
   - When fresh independent observations arrived but integrated pseudo-labels were kept, unanimous error recovered only from 0.238 to 0.177.
   - Re-deriving from the agents' own roots restored it to 0.027, but lost the gain (accuracy 0.649).
   - The acquisition and the capacity cannot both be held in one predictor here. They can be held in two (point 6).
8. **Integration elsewhere manufactures false diversity.** In a second shifted region where no exchange happened, distillation lowered accuracy from 0.677 to 0.598 and raised disagreement from 0.16 to 0.45. Disagreement there is noise, not knowledge. Disagreement alone is no measure of corrective capacity.

## 2. Setup

- **World.** Six features. The true label is sign(sin(1.5 x0) + x1 x2 + 0.5 x3² - 0.4 x4 - 0.5).
- **Regions.**
  - Agents train on [-1,1]^6.
  - D1 is a shifted region where the exchange pool (1,500 unlabeled points) is drawn.
  - D2 is a different shifted region that no exchange touches.
- **Agents.** Four, each with its own 400 labeled points (distinct roots) and a distinct representational limit:

| Agent | Features | Model |
|---|---|---|
| A | x0 to x3 | logistic |
| B | x0, x2, x3, x4 | depth-5 tree |
| C | x1, x2, x3, x5 | 15-nearest-neighbour; never sees x0 |
| D | x0, x1, x3, x4 | quadratic logistic |

- **Runs.** 4 rounds, 12 seeds, 4,000 test points per region. Means with standard errors over seeds.

**Measures.**
- `all_wrong`: the mass where every agent is wrong. With binary labels they then all agree, so no member can expose the error.
- `exposed_share`: the share of each agent's errors that at least one peer gets right.
- `err_corr`: the mean pairwise correlation of error indicators.

**Regimes.**
- Output distillation at weight a (pseudo-labels from the peers' majority).
- Peers' outputs as extra inputs (stacking).
- True labels on disagreements, or on random pool points, at budget b.
- Shared features; shared training data.
- Renewal after integration, keeping or dropping the integrated targets.
- Sealed audit heads.

## 3. Results

**D1, where exchange happened:**

| regime | acc | acc_se | all_wrong | exposed_share | err_corr | disagree |
|---|---|---|---|---|---|---|
| none | 0.6435 | 0.0024 | 0.0284 | 0.9177 | 0.2034 | 0.3807 |
| distil outputs a=0.3 | 0.6904 | 0.0021 | 0.1094 | 0.6453 | 0.5411 | 0.1945 |
| distil outputs a=1.0 | 0.6897 | 0.0019 | 0.2384 | 0.2309 | 0.8432 | 0.0667 |
| distil outputs a=3.0 | 0.6856 | 0.0021 | 0.298 | 0.052 | 0.9644 | 0.0153 |
| peer outputs as inputs (stacking) | 0.686 | 0.003 | 0.2507 | 0.1971 | 0.8443 | 0.0688 |
| random true labels b=10/round | 0.6861 | 0.0037 | 0.0095 | 0.9688 | 0.0759 | 0.4079 |
| disagreement-gated true labels b=10/round | 0.6878 | 0.0028 | 0.0066 | 0.9776 | 0.0406 | 0.4228 |
| random true labels b=40/round | 0.7279 | 0.0022 | 0.0092 | 0.9651 | 0.1093 | 0.3581 |
| disagreement-gated true labels b=40/round | 0.7222 | 0.0023 | 0.0095 | 0.9644 | 0.0709 | 0.3787 |
| shared features, own data and model class | 0.6893 | 0.0029 | 0.2621 | 0.1532 | 0.8828 | 0.0515 |
| shared training data, own features and model | 0.6549 | 0.0023 | 0.0303 | 0.9109 | 0.2341 | 0.3565 |
| renew_keep_integrated (after a=1) | 0.6946 | 0.002 | 0.1772 | 0.418 | 0.7176 | 0.1181 |
| renew_rederive_from_own_roots (after a=1) | 0.6488 | 0.0025 | 0.0271 | 0.9209 | 0.1964 | 0.3793 |
| distil a=1 acting heads audited by sealed own-root heads | 0.6897 | 0.0019 | 0.0281 | 0.7493 | nan | nan |

**D2, never exchanged on:**

| regime | acc | acc_se | all_wrong | exposed_share | err_corr | disagree |
|---|---|---|---|---|---|---|
| none | 0.6774 | 0.002 | 0.1461 | 0.5385 | 0.633 | 0.1575 |
| distil outputs a=0.3 | 0.6512 | 0.0016 | 0.0444 | 0.8726 | 0.315 | 0.312 |
| distil outputs a=1.0 | 0.598 | 0.001 | 0.0107 | 0.9722 | 0.094 | 0.4513 |
| distil outputs a=3.0 | 0.5813 | 0.0006 | 0.0019 | 0.9952 | 0.0176 | 0.4916 |
| peer outputs as inputs (stacking) | 0.6537 | 0.0018 | 0.3278 | 0.053 | 0.9609 | 0.0178 |
| random true labels b=10/round | 0.6816 | 0.0014 | 0.1124 | 0.6372 | 0.5737 | 0.1796 |
| disagreement-gated true labels b=10/round | 0.681 | 0.0016 | 0.1181 | 0.6201 | 0.5869 | 0.1744 |
| random true labels b=40/round | 0.6839 | 0.0018 | 0.06 | 0.8025 | 0.4504 | 0.2283 |
| disagreement-gated true labels b=40/round | 0.6854 | 0.0012 | 0.071 | 0.7648 | 0.483 | 0.2141 |
| shared features, own data and model class | 0.6784 | 0.0043 | 0.2167 | 0.308 | 0.8088 | 0.0872 |
| shared training data, own features and model | 0.6825 | 0.0017 | 0.1234 | 0.5995 | 0.607 | 0.1657 |
| renew_keep_integrated (after a=1) | 0.6163 | 0.0015 | 0.0209 | 0.9443 | 0.1774 | 0.4021 |
| renew_rederive_from_own_roots (after a=1) | 0.6792 | 0.0022 | 0.1354 | 0.5675 | 0.617 | 0.1635 |
| distil a=1 acting heads audited by sealed own-root heads | 0.598 | 0.001 | 0.0106 | 0.6773 | nan | nan |

**Training distribution:**

| regime | acc | acc_se | all_wrong | exposed_share | err_corr | disagree |
|---|---|---|---|---|---|---|
| none | 0.8092 | 0.0015 | 0.0136 | 0.9108 | 0.2386 | 0.2658 |
| distil outputs a=0.3 | 0.8067 | 0.0013 | 0.0095 | 0.9372 | 0.2169 | 0.2779 |
| distil outputs a=1.0 | 0.7941 | 0.0016 | 0.0123 | 0.9196 | 0.2138 | 0.2992 |
| distil outputs a=3.0 | 0.7659 | 0.0018 | 0.024 | 0.8463 | 0.2279 | 0.3372 |
| peer outputs as inputs (stacking) | 0.8923 | 0.0021 | 0.0731 | 0.3158 | 0.7862 | 0.0422 |
| random true labels b=10/round | 0.8076 | 0.0019 | 0.0125 | 0.9198 | 0.2312 | 0.2684 |
| disagreement-gated true labels b=10/round | 0.8061 | 0.0018 | 0.0127 | 0.9182 | 0.2267 | 0.2701 |
| random true labels b=40/round | 0.7915 | 0.002 | 0.0117 | 0.9296 | 0.1996 | 0.2879 |
| disagreement-gated true labels b=40/round | 0.7767 | 0.0033 | 0.0131 | 0.9251 | 0.1835 | 0.3031 |
| shared features, own data and model class | 0.9049 | 0.0012 | 0.0101 | 0.8655 | 0.3473 | 0.1124 |
| shared training data, own features and model | 0.8152 | 0.0012 | 0.0128 | 0.9122 | 0.2627 | 0.257 |
| renew_keep_integrated (after a=1) | 0.8081 | 0.0009 | 0.0089 | 0.9397 | 0.2256 | 0.278 |
| renew_rederive_from_own_roots (after a=1) | 0.8136 | 0.0007 | 0.0117 | 0.9198 | 0.2452 | 0.2621 |
| distil a=1 acting heads audited by sealed own-root heads | 0.7941 | 0.0016 | 0.0036 | 0.915 | nan | nan |

**Exact per-step accounting of accuracy change**, mean per agent per round.
- A: errors fixed where some peer was right (capacity consumed).
- B: errors fixed where every peer was also wrong (independent gain).
- C: correct answers lost.
- Then d_acc = A + B - C.

| regime | region | consumed_gain_A | independent_gain_B | loss_C | d_acc |
|---|---|---|---|---|---|
| distil outputs a=0.3 | D1 | 0.0279 | 0.00481 | 0.02098 | 0.01173 |
| distil outputs a=0.3 | D2 | 0.01254 | 0.00883 | 0.02791 | -0.00654 |
| distil outputs a=0.3 | train | 0.01711 | 0.00104 | 0.01879 | -0.00064 |
| distil outputs a=1.0 | D1 | 0.03001 | 0.0032 | 0.02166 | 0.01155 |
| distil outputs a=1.0 | D2 | 0.00555 | 0.00905 | 0.03445 | -0.01985 |
| distil outputs a=1.0 | train | 0.02698 | 0.00155 | 0.03231 | -0.00378 |
| distil outputs a=3.0 | D1 | 0.03087 | 0.00061 | 0.02097 | 0.01052 |
| distil outputs a=3.0 | D2 | 0.00203 | 0.00908 | 0.03514 | -0.02403 |
| distil outputs a=3.0 | train | 0.02711 | 0.00164 | 0.03958 | -0.01082 |
| peer outputs as inputs (stacking) | D1 | 0.03817 | 0.00437 | 0.03192 | 0.01062 |
| peer outputs as inputs (stacking) | D2 | 0.01318 | 0.00237 | 0.02147 | -0.00591 |
| peer outputs as inputs (stacking) | train | 0.04588 | 0.001 | 0.02611 | 0.02078 |

**How often unanimous error fell between rounds** under distillation:

| regime | region | falls | steps | mean_change |
|---|---|---|---|---|
| distil outputs a=0.3 | D1 | 15 | 48 | 0.081 |
| distil outputs a=0.3 | D2 | 33 | 48 | -0.1017 |
| distil outputs a=0.3 | train | 27 | 48 | -0.0041 |
| distil outputs a=1.0 | D1 | 16 | 48 | 0.21 |
| distil outputs a=1.0 | D2 | 31 | 48 | -0.1354 |
| distil outputs a=1.0 | train | 25 | 48 | -0.0013 |
| distil outputs a=3.0 | D1 | 13 | 48 | 0.2696 |
| distil outputs a=3.0 | D2 | 28 | 48 | -0.1442 |
| distil outputs a=3.0 | train | 22 | 48 | 0.0104 |

## 4. Results with proofs

**Identity 1 (where exchange gains come from).** For any update of agent i on a fixed distribution, Δacc_i = A_i + B_i - C_i, with A, B, C as above.
- Without ground truth or new observations, B comes only from the agent's own inductive bias.
- In D1, B was 3% to 16% of A. C was 68% to 84% of A: most consumed capacity is spent cancelling imported errors.
- *Proof:* partition the input space by i's correctness before and after, and by whether some peer was right before. ∎

**Identity 2 (a conservation law for discoverable error, binary labels).** Let k agents be scored on one distribution. Let:
- U be the unanimous-error mass;
- Q be the mass where the agents disagree, which is the only place errors can be found without ground truth.

Then:

  1 - U - (k-1)Q/k  <=  mean accuracy  <=  1 - U - Q/k.

For k = 2 both bounds coincide: mean accuracy + U + Q/2 = 1 exactly.

*Proof:* the mean error is U plus the sum over 0<m<k of (m/k) times the mass with exactly m wrong, and m/k lies between 1/k and (k-1)/k. ∎

*Reading.* Without ground truth, accuracy is bought only by shrinking Q. Each unit of Q removed is worth at most (k-1)/k of a unit of accuracy, and only if U does not grow.
- For a pair, a unit of Q buys at most half a unit of accuracy, and the bound is tight: it is attained when every disagreement resolves to the correct side, as with perfectly gated true labels.
- Discoverable error is a consumable stock. U is the absorbing sink.
- The algebra is elementary. It is the 0-1 analogue of the Krogh and Vedelsby ambiguity decomposition, and close to Brown and Kuncheva's "good and bad diversity" for majority vote.

**Proposition 3 (unanimous error is absorbing only for pointwise updates).** If every update leaves predictions unchanged wherever all agents agree, U cannot fall. Exchange alone then cannot create corrective capacity on unanimous errors.
- *Negative finding:* learned agents are not pointwise. Generalisation moves agreed predictions too. U fell in 13 to 16 of 48 steps in D1, and in most steps in D2, where the agents were degrading.
- The proposition holds for lookup-table agents and voting, not for learners. For learners it holds only on average in the exchanged region, where U rose by 0.08 to 0.27.

**Proposition 4 (consumable, renewable, conserved: which transformation does what).**
- Information-theoretic total. For observations X_1..X_n and target Y, I(Y; X_1..X_n) cannot grow under any exchange, by data processing. By the chain rule, each agent's acquisition from the others equals the residual it gives up.
  - In that sense corrective information is *conserved and transferred*. This part is textbook.
- Operational capacity (Q, and the complement of U). This is what can actually be used to find errors. It is:
  - *consumed* by output exchange, stacking and representation sharing;
  - approximately *conserved* by sharing raw training data (U 0.030 against 0.028);
  - *renewed* by ground truth, and by fresh observations only when the component fitted to them has independent targets.

  Output exchange destroys operational capacity faster than it transfers information: Q falls, and part of what falls becomes U, not accuracy.

**Proposition 5 (what independence actually requires).** A component has independent corrective capacity on a region only if three things hold:
- its fitted target there is not a function of the audited agents' outputs;
- its representation is not shared with them;
- its errors are not dominated by noise (point 8).

Recorded data provenance controls none of the three.
- *Evidence for the first two:* the distillation, stacking and shared-features rows.
- *Evidence for the last:* the D2 rows.
- *Evidence that provenance does not decide:* the shared-data row.

## 5. Review of the previous note's communication-complexity claims

These corrections are from memory and should be checked against the papers before anyone relies on them.

1. **The model.** Per-agent labels decided pairwise with no interaction form a *simultaneous-message* (labeling-scheme) problem, not a two-way protocol. Two-way lower bounds still apply, since a simultaneous protocol is a special two-way protocol. Two-way upper bounds do not.
2. **The randomized Θ(s) bound was wrong.** Håstad and Wigderson's O(s) protocol for sparse disjointness is interactive. For one-way or simultaneous protocols, sparse disjointness has been shown to need Ω(s log s) bits (as I recall, Dasgupta, Kumar and Sivakumar 2012, and Buhrman, García-Soriano, Matsliah and de Wolf 2013).
   - The correct randomized statement for labels is therefore Θ(s log s) (for s small relative to N), not Θ(s).
   - With the one-sided error requirement (never certify a false independence), I have not established the bound.
3. **The deterministic bound.** On the order of log C(N,s), about s log(N/s), stands as a two-way lower bound. Listing root identifiers (O(s log N)) matches it up to the log factor.
4. **Worst case versus structure.** The bounds are for arbitrary s-subsets. Lineages produced by transformations are not arbitrary.
   - With no merges (each output has one parent), the lineage is a single root and O(log N) bits suffice.
   - Lineage size grows only through merges. Label size is governed by the merge structure, in the same way that reachability labeling is easy for trees and hard for general DAGs.
   - The lower bound is pessimistic for systems that merge rarely.
5. **"If and only if" union propagation was overstated.** Containing the union of the inputs' labels is *sufficient* for soundness. It is necessary only under three conditions:
   - dependence is treated syntactically and transitively;
   - the decision rule is label disjointness;
   - there is no external registry that is queried at decision time.

   An operation that genuinely severs dependence (refitting from scratch on independent data) can soundly drop roots. A central registry that holds the full derivation DAG needs no per-agent propagation.

   Separately, any mergeable label that is insensitive to order and duplication is a join-semilattice homomorphism, as in state-based conflict-free replicated data types (Shapiro et al. 2011). So *among mergeable labels*, union-like propagation is forced. That narrower claim stands.
6. **More fundamental: the lineage certificate certifies the wrong thing.** The results here show that data lineage tracks neither of the dependencies that destroy corrective capacity: shared targets and shared representations.
   - A useful certificate must record, for each component, the lineage of its *fitted targets* and the identity of its *representation*, not only of its training data.
   - I am not aware of a source for a certificate of that kind, but I have not searched for one.

## 6. Comparison with existing research

References are from memory and are not checked.

| Area | Established | Relation |
|---|---|---|
| Ensemble diversity (Krogh and Vedelsby 1995; Kuncheva and Whitaker 2003; Brown et al. 2005; Brown and Kuncheva 2010) | ambiguity and good/bad diversity decompositions; negative correlation learning | Identity 2 is a sibling; the new part is reading U and Q as a stock consumed by exchange |
| Co-training (Blum and Mitchell 1998); self-training confirmation bias; deep mutual learning (Zhang et al. 2018) | co-training needs conditionally independent views; pseudo-labelling erodes them; mutual learning converges | the distillation rows reproduce this erosion; the shared-features row adds that view sharing alone is as destructive |
| Distillation and model collapse (Hinton et al. 2015; Stanton et al. 2021; Shumailov et al. 2024) | students inherit teachers' errors; recursive training on model outputs degrades | stacking and distillation inherit blind spots most off the training distribution (D2 stacking: U 0.328) |
| Information cascades and social influence (Bikhchandani, Hirshleifer and Welch 1992; Banerjee 1992; DeGroot 1974; Golub and Jackson 2010; Lorenz et al. 2011) | social influence reduces crowd diversity without improving accuracy | closest empirical precedent to points 1 and 2; here with heterogeneous learners and an exact accounting |
| Algorithmic monoculture (Kleinberg and Raghavan 2021; Bommasani et al. 2022) | shared models homogenise outcomes and errors | the shared-features row is a monoculture of representation |
| Distributed estimation (Julier and Uhlmann 1997; channel filters, Grime and Durrant-Whyte 1994) | avoid double counting of shared information | the sealed head is the learning analogue of keeping local estimates separate from fused ones |
| Active learning (Seung, Opper and Sompolinsky 1992) | query by committee | gating gave no gain over random here (negative) |
| Causal representation learning (Schölkopf et al. 2021) | independent causal mechanisms | Proposition 5 separates mechanism independence (kept) from target independence (lost) |
| Disagreement-based error estimation (Jiang et al. 2022; Baek et al. 2022) | disagreement tracks error under calibration | point 8 shows when that fails: integration-induced noise disagreement |

## 7. What is original, and what is not

**Not original:**
- Identity 1 and Identity 2 as algebra.
- That pseudo-labelling erodes view independence.
- That social influence reduces diversity.
- The information-theoretic conservation.

**Candidates, stated at the strength the evidence supports:**
1. Integration consumes collectively correctable error at a measured exchange rate (here about 4.5 units of unanimous error per unit of accuracy). Beyond light integration it yields consumption without acquisition.
2. Corrective independence is lost through shared targets and shared representations, not through shared data. Data provenance is therefore the wrong certificate, which corrects my previous note.
3. Independent mechanism is not sufficient, while independent targets are: the sealed-head result. It holds in one synthetic world, with four agent types and twelve seeds. It is not a theorem.
4. The communication-complexity corrections in Section 5.

## 8. Limits

- One synthetic world with binary labels and small, cheap learners. Large models may behave differently.
- No hyperparameter search.
- The disagreement-gating result may depend on the budget.
- Proposition 3 fails for learners.
- The literature in Sections 5 and 6 is recalled, not retrieved.
- Nothing here bears on love or on any philosophical proposition.
