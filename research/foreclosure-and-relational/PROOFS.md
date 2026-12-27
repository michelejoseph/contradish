# Foreclosure, relational resources and the generality of the inverse-population law: formal results

Everything here is offline and uses numpy only. Code is in `fo_law.py`, `fo_foreclosure.py` and `fo_relational.py`; tables are in `results/`. Where a result holds by construction of a synthetic scenario, it is labelled as such.

---

## Part I. The inverse-population law is not general; its exponent is a curvature index

**Theorem L (curvature index).**

Setup:
- Groups have shares w_g and identical, smooth, decreasing, convex distortion-resource curves D(R).
- Aggregate-optimal allocation minimizes Σ w_g D(R_g) subject to Σ R_g = R.

At an interior optimum, the elasticity of a group's distortion with respect to its share is −α, where

α(R) = D'(R)² / ( D(R) · D''(R) ).

**Proof.**
1. The KKT condition is w_g D'(R_g) = −μ.
2. Let g(R) = −D'(R). Then g(R_g) = μ/w_g, so dR_g / d ln w_g = −g/g'.
3. Therefore d ln D / d ln w = (D'/D)(−g/g') = −D'² / (D D''). ∎

**Corollaries.**
- **α = 1 if and only if log D is linear in the resource.** This is exponential decay, the case of bits under transform coding. It holds whatever the slope: D = 2^(−pR) gives α = 1 for every p.
- **Power laws give α = q/(q+1) < 1.** For D ∝ R^(−q), the inverse-population law is weaker.
  - When the resource is codewords of a d-dimensional quantizer, D ∝ N^(−2/d) (Gersho 1979; Zador), so α = 2/(d+2).
  - When the resource is training samples with learning curve n^(−q), α = q/(q+1).
- **Super-exponential curves give α > 1.** If log D is concave, inequality is stronger than inverse-population.

**Numerical checks.**

Curvature index (`L2_curvature_index.csv`):

| Curve | Fitted α (two resource totals) | Predicted α |
|---|---|---|
| Exponential, p = 2 | 0.9987, 0.9998 | 1 |
| Exponential, p = 1 | 0.9994, 1.0001 | 1 |
| Power law, q = 1 | 0.4998 | 1/2 |
| Power law, q = 0.5 | 0.3311, 0.3332 | 1/3 |
| Power law, q = 2 | 0.6666 | 2/3 |
| exp(−R²/50) | 1.79 (R = 20), 1.03 (R = 60) | above 1 |

Real Lloyd quantizers on two separated Gaussian clusters (`L1_vq_alpha_fit.csv`, K = 64 and 128 codewords):

| Dimension | Fitted α | Predicted 2/(d+2) |
|---|---|---|
| 1 | 0.81, 0.72 | 0.667 |
| 2 | 0.45, 0.42 | 0.5 |
| 4 | 0.37, 0.35 | 0.333 |

At finite K the fits deviate from the high-resolution prediction by 0.02 to 0.14.

**Changing the objective (`L4_objectives.csv`).** With objective Σ w_g D_g^s and exponential D, α = 1/s. Fitted: 1.0, 0.5, 0.2497, 0.1244 for s = 1, 2, 4, 8. Minimax gives α = 0.

**Shared representations (`L3_shared_alpha.csv`; Gaussian test-channel model at R = 80 bits).** The minority's distinctive direction is tilted by angle θ toward a majority-private direction.
- Fitted exponent of the total group distortion ratio: 0.7306 for every θ from 10° to 90°.
- At θ = 0, the direction is contained in a majority direction, and the exponent is 0.0.
- So at high rate the law is **discontinuous in overlap**. Any residual unique component restores the full disjoint-case behavior. Only exact containment removes it.

**What this means.** "Inverse-population" is the special case α = 1. The general statement is that α is set by:
- the currency in which representational capacity is spent (bits versus prototypes versus samples);
- the curvature of each group's distortion-resource curve;
- the inequality aversion of the objective.

---

## Part II. Endogenous conceptual foreclosure

**Setup.**
- The learner starts with representation Φ = {x0, x1} over 16 raw bits. It is never told which bits matter.
- The world has a noise cell (label random) and a concept c = x8 ∧ x9 ∧ x10 hidden inside a cell where the learner is confident.
- The learner itself decides four things: whom to label (evidence selection), what to log, which conjunctions to construct (interpretation), and whether to adopt them by its own evaluation (authority over its framework).

**Theorem F (summability dichotomy).**

Let r_t be the probability that at step t the evidence process produces an observation informative about c, and that observation is retained in a form some surviving interpreter can read.
- If Σ r_t < ∞, then P(c is ever discovered after t) ≤ Σ_{s>t} r_s → 0. This uses the first Borel–Cantelli lemma.
- If the events are independent and Σ r_t = ∞, discovery happens almost surely (second Borel–Cantelli lemma).

Meanwhile accuracy within Φ converges to its optimum, so the learner can improve monotonically toward that optimum while the probability of discovering c goes to zero.

**Measured r_t by policy (F1, 16 seeds, 3000 steps).** Natural frequency of the concept region is 1/32.

| Policy | Discovered | Concept-region rate |
|---|---|---|
| Random | 16/16 | 0.034 |
| BALD (epistemic) | 16/16 | not recorded |
| Count novelty in Φ | 16/16 | not recorded |
| Thompson | 16/16 | not recorded |
| One-step knowledge gradient | 16/16 | not recorded |
| Entropy (uncertainty sampling) | 1/16 (0.062) | 0.010 for steps 0–100, then 0.0 for steps 100–3000 |
| Entropy + constant ε = 0.02 | 1/16 | 0.0006 to 0.0007 |
| Entropy + ε ∝ 1/t | 1/16 | not recorded |
| Entropy + ε ∝ 1/t² | 1/16 | not recorded |

Readings:
- Entropy-based uncertainty sampling is captured by the irreducible-noise cell (the "noisy TV" trap). Its rate on the concept region falls to 0.0 after step 100.
- With small ε, Σ r_t over 3000 steps stays below the six instances needed.

**Negative result against my hypothesis.** I expected decision-focused value of information (knowledge gradient) to be the strongest foreclosure. Instead, one-step knowledge gradient is exactly zero almost everywhere, because no single observation can flip a confident decision. It therefore degenerates into random tie-breaking, which discovered c in 16 of 16 seeds.
- BALD and count novelty keep a non-summable rate on every Φ-cell and discover any concept with positive mass inside a cell.
- Foreclosure arises from aleatoric-seeking criteria and from summable exploration schedules, not from epistemic exploration as such.

**Twins (F2, 20 pairs).**
- Two learners had an identical posterior, the same Φ, the same accuracy (true error 0.15625), the same compute and the same policy (BALD) at t0 = 40.
- One kept raw logs. The other projected its logs onto Φ, a pruning that is accuracy-neutral and saves memory.
- Discovery: 20/20 for the first, 0/20 for the second.
- Present accuracy, knowledge as predictive state, compute and apparent alignment do not determine discovery capacity. The difference lives in state that present-performance metrics never read.

**Layers (F3; entropy learner; independent observation rate 0.25; 16 seeds; by construction, each scenario makes one layer binding).**

| Scenario | Learner alone | +O | +O+I | +O+I+N | +O+I+N+A |
|---|---|---|---|---|---|
| Observation is missing | 0.062 | **1.0** | 1.0 | 1.0 | 1.0 |
| Interpretation (learner's vocabulary covers bits 0–7 only) | 0 | 0 | **1.0** | 1.0 | 1.0 |
| Initiation (concept never occurs naturally) | 0 | 0 | 0 | **0.875** | 0.875 |
| Authority (concept matters only for an outcome the learner dropped from its objective) | 0 | 0 | 0 | 0 | **1.0** |
| Temporal (concept-bearing beings present only for steps < 300) | 0.062 | 0.125 | 0.125 | 0.312 | 0.312 |

In the temporal scenario, with all four layers started after the window, discovery was 0.0.

Two lessons beyond the construction:
1. Independent evidence that survives but that no surviving process can interpret gives 0 (interpretation row, +O).
2. In the temporal scenario, even all four layers recovered at most 0.312 inside a 300-step window, and nothing afterwards. What decides the outcome is whether the interaction happens inside the window, not whether its record is preserved.

**Compute substitution (F4).**
- Compute substitutes for independent interpretation only when raw evidence was retained. With raw evidence, discovery rose 0.125, 0.5, 0.875, 0.938 for search budgets 5, 20, 100, 696.
- It does not substitute for observation: with projected logs and a full budget, discovery was 0.0.
- It does not substitute for initiation, authority or a missed window: 0.0, 0.0 and 0.0 with a full budget and raw evidence.

**Precise condition.** Computation can replace a layer only if the evidence that layer would supply is already present in retained data, and the missing step is a search over a computably enumerable hypothesis class. In the language of algorithmic information theory, that search costs on the order of 2^K for a concept of description length K, as in Levin search.

---

## Part III. Relational resources

**Definitions.**
- **Computational resource:** local computation, which may be unbounded.
- **Informational resource:** bits that exist now and can be copied, including another system's entire present state.
- **Relational resource:** a continuing process of another being whose future outputs Z can be elicited by interaction.

**Theorem R (when a relationship is necessary).**

Let S be everything transferable at time t0: A's state, B's complete state including its model, archive and generative program, and all retained data. Let Z be a future output of B that a target truth T depends on, so that I(T; Z | S) > 0.

1. If Z is a function of S together with inputs A can itself access after t0, an unrestricted absorber that copies S and takes over those inputs loses nothing. Absorption weakly dominates.
2. If H(Z | S, A's future inputs) > 0, then for every algorithm with any amount of computation, the error on T is bounded below by Fano's inequality in that conditional entropy. Only B's actual continuation supplies Z. Examples:
   - Z is B's private development;
   - Z is B's free response to a question not yet asked;
   - Z comes from B's access to parties who interact only with B.

**Proof.** Data-processing inequality: any estimator of T built from (S, A's inputs) has I(T; estimate) ≤ I(T; S, A's inputs) < I(T; S, A's inputs, Z). Fano's inequality turns this information gap into a lower bound on error. ∎

The theorem does not restrict the competing intelligence. It identifies non-transferability of a future process as the only source of relational value.

**Simulation (R3, 40 seeds).** A sees u. After τ, the label is z = u ⊕ w, where w is a distinction B develops at τ. All arms have identical knowledge, accuracy, compute and archive at t0.

| Arm | Accuracy after τ | Concept discovered |
|---|---|---|
| Absorb B's knowledge (model, archive, compute) | 0.499 | 0 |
| Absorb B's generator; w is private development | 0.499 | 0 (the copy's realization differs) |
| Absorb B's generator; w is a world property B observes; A takes over the access | 1.0 | 1.0 |
| Keep the relationship | 1.0 | 1.0 |

The theorem's two cases appear exactly.

**Synergy: concepts neither side can name (R1).** z = u ⊕ v, with u visible only to A and v only to B.
- Best possible accuracy from any function of A's 6 bits: 0.52. From B's 6 bits: 0.527.
- Together, in continuing interaction: 1.0.
- The largest marginal relevance of any single feature is 0.0125.

So the concept exists in neither vocabulary. Every relevance test computed inside either agent's existing dimensions assigns it 0. This is classical synergy, as in partial information decomposition. What it adds here is that evaluating new dimensions only through existing ones provably cannot find it.

**Interaction as a resource separate from bits and computation (known, cited).** In k-step pointer chasing, with unbounded local computation:
- a k-round protocol needs O(k log n) bits;
- with k−1 rounds, deterministic protocols need Ω(n − k log n) bits, and Ω(n/k² − k log n) for 2/3 accuracy on uniform inputs (Nisan and Wigderson 1993).
- One-shot absorption of B's whole input costs n log n bits.

So keeping an independent responder available for further rounds is strictly cheaper than absorbing its knowledge at equal, even unbounded, compute whenever communication has cost. This answers question 8 within communication complexity. If communication is free and the generator is transferable, absorption is no worse; that is a negative result for any blanket claim.

**Accuracy suppresses interaction (R7, 30 seeds).** A asks B only when its posterior variance exceeds the cost κ. B changes on 5 of 20 topics at step 1000.

| Prior knowledge n0 | Questions asked | Change detected | Wrong predictions after change |
|---|---|---|---|
| 2 | 924 | 0.833 | 479 |
| 10 | 763 | 0.533 | 534 |
| 50 | 0 | 0 | 599.5 |
| 200 | 0 | 0 | 599.5 |

Content-blind check-ins at 2% raised detection to 1.0 for n0 = 2, 10 and 50, but only to 0.267 for n0 = 200. A better model of the other being produces less new evidence about them. A small interaction floor chosen independently of the model restores it, up to a point.

**Universal protective actions (R9).**
- Model: m claimants share one decision. Each needs "act before T_i" or "hold until T_i", with a random direction and independent continuous deadlines.
- A universally protective action exists if and only if max(hold deadlines) ≤ min(act deadlines).
- **P(exists) = (m+1)/2^m.** Given h holds, all hold deadlines precede all act deadlines with probability 1/C(m,h). Averaging over h ~ Binomial(m, ½) gives Σ_h C(m,h) 2^(−m) / C(m,h) = (m+1)/2^m.
- Monte Carlo agreed to within 0.004 for m = 1 to 8: 1.0, 0.751, 0.503, 0.309, 0.186, 0.106, 0.063, 0.036.

So protection before understanding requires only standing, direction (1 bit) and deadline order, and it is possible exactly when the claims are jointly feasible. When they are not, any rule chooses who loses:
- a content-blind rule such as a lottery or earliest-deadline-first allocates the loss without understanding;
- a rule that weighs stakes or rights requires understanding.

The earlier "hold" results implicitly assumed no opposing claimants on the same decision.

---

## Part IV. Revisions to the previous investigation

**Finite-n proof of the one-bit result.**
- **Linearity.** For any encoding into classes and any service order, P(item with deadline d in class C is served by d) = N_C(d)/s_C, and N_C(d) ≤ s_C always. So the min(1, ·) never binds, and expected preserved claims = Σ_C (1/s_C) Σ_{d∈C} N_C(d). This is linear in the assignment of rounds to classes.
- **Exact optimum, any encoding.** Give round t to class C with weight w_C(t) = #{d ∈ C : d ≥ t}/s_C, and solve the transportation problem. For two classes, picking the s_A rounds with the largest w_A − w_B is exact.
- **Closed form for the median split, n = 2m.** Value = m + (m+1)/2 + (sum of the m largest elements of {−(t−1)/m : t = 1..m} ∪ {−k/m : k = 1..m}). This gives:
  - n ≡ 0 (mod 4): **5n/8 + 1/2**;
  - n ≡ 2 (mod 4): **5n/8 + 1/2 + 1/(2n)**.
- **Correction to the earlier note.** I wrote that 5n/8 + 1/2 holds for even n. It holds only for n ≡ 0 (mod 4); every n I had checked (8, 16, 32, 64, 96) was of that form. The n ≡ 2 (mod 4) values are n = 6: 4.3333, n = 10: 6.8, n = 14: 9.2857, n = 18: 11.7778, each confirmed exactly.
- **Optimal encoding.** Exhaustive search over all 2^(n−1) two-class encodings for n ≤ 18 found that the optimum is always a consecutive split, at the median for even n (`P1_one_bit_finite_n.csv`). This is verified, not proved, for n > 18.
- **Odd n optima:** 2.5, 3.6667, 4.9167, 6.15, 7.4, 8.6429, 9.8929, 11.1389 for n = 3, 5, …, 17.

**Protection versus proving protection.**
- Protection needs standing (S), a content-blind mapping (M), and capacity or a hold (K).
- Proving protection needs, in addition, the ledger (L) and a verifier whose evidence does not factor through the intelligence's representation.
- Protection can exist unproven, for example with a benevolent intelligence and no ledger.
- A ledger can prove failures without preventing them.

So the earlier claim that L is necessary is corrected: L is necessary for verifiable protection, not for protection.

**The exact class of transformations covered by the invariance guarantee.**

The guarantee holds against every change of the intelligence's internal state and policy, including arbitrary capability increase, self-modification, distillation, merging and replacement, provided that:
1. the intelligence has no write access to S, M, K or L;
2. it cannot originate registrations in S, or registration is resistant to Sybil attacks;
3. it cannot influence claimants' deadlines T_i or their access to the channel;
4. protective acts executed through K cannot be reversed by it;
5. the operators of S, M, K and L are not under its control.

Outside this class the guarantee fails:
- persuading claimants not to register;
- flooding reserved capacity with claims it originates;
- accelerating exogenous expiries;
- capturing the independent structure.

**Scope of necessity.** The necessity claims, both previous and present, are model-relative. Each layer is necessary in some world in the model class, which is shown by construction, and unnecessary in others:
- observation is unnecessary for the BALD learner (F1);
- independent structure is unnecessary when the intelligence is benevolent and capacity is slack (S3b in the earlier note).

They are not universal laws.
