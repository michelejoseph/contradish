# The three-way tie inequality: a proof of the cross condition, and with it Conjecture 8.1 (working note, 2026-12-24; published openly 2026-12-26)

**Status.**
- **The proof** was written, then re-checked line by line by its author (§5).
- **An independent referee** then checked it: a separate agent that saw only the manuscript and this note, and wrote its own exact checks. The report is `REFEREE_REPORT.md`, summarized in §6. Its verdict: Lemma T is correct, and Theorem X is correct with wording fixes only. Those fixes are applied below.
- **Still needed:** a human expert, before the manuscript is changed. `MANUSCRIPT.md` is unchanged.

**Scope of the resulting theorem, if it stands** (§5.4 gives the full statement):
- **Where it holds:** every modular matroid of rank m + 1 with cache rank m, three or more blocks, and the manuscript's cost model. Together with Corollary 8.5 for two blocks and PAPER.md for one, this gives R(N) = 1 + g for every modular N of rank m + 1.
- **What it does not touch:** Problem 8.10 stays open, and so do Problems 8.11 and 8.12.

Notation and numbering follow `MANUSCRIPT.md` §§6 and 8.

## 1. Why the earlier route stalled (a negative result)

Proposition 8.6(3) needs

  (X) A_{jb} + Σ_{c ≠ j,b} (h_b − h_c) T_{jbc} ≥ 0.

The earlier route bounded each h_c − h_b using only the invariant 𝓗 of Theorem 6.3 (h_c − h_b ≤ u_b). That route cannot work.

**Reduction to one third party.** Let H = Π_{d ≠ j,b} G_d. Then
- A_{jb} = ∫ f_b (f_j − δ f'_j) H, where δ = h_j − h_b;
- Σ_c T_{jbc} = ∫ f_j f_b H'.

The density H' satisfies H' e^t non-decreasing, because every active block has a rate-1 stage. So H is a mixture of shifted exponential distribution functions 1 − e^{−(t−v)} on t ≥ v. Both sides of (X) are linear in H, so a worst-case bound for all third parties reduces to these shifted exponentials.

**The best invariant-only bound.** Suppose the invariant is shrunk to h_c − h_b ≤ θ u_b. The largest θ for which the worst-case form of (X) holds is θ* = 1/2.
- This is computed over block orders q ≤ 32 and residuals ≤ 6 (`results/theta_star.csv`).
- It is attained, analytically, when j and b are both points. Then (X) reduces to 1 + δ ≥ 2m, with δ = 0 and m = h_c − h_b.
- Theorem 6.3 gives only θ = 1.

**The real relative values exceed 1/2.** In two points ⊕ PG(k − 1, q), the realized max_c (h_c − h_b)/u_b goes above 1/2: for example 0.62 for PG(4,2) and 0.96 for PG(7,7) (`results/two_points_slack.csv`).

So no bound on the pair differences alone can prove (X). The proof below adds one inequality on triples.

## 2. The triple inequality

**Lemma T.** Let n ≥ 3 and m ≥ 2. For any three distinct blocks j, b, c,

  2h_c − h_j − h_b ≤ max(u_j, u_b) ≤ 1.

*Proof.*
- **Two pair identities.** By the pair identity of Theorem 6.3(1):
  - h_c − h_j = u_j w^h_j(k − e_c) − u_c w^h_c(k − e_j);
  - h_c − h_b = u_b w^h_b(k − e_c) − u_c w^h_c(k − e_b).
- **Drop the non-positive terms.** By Theorem 6.3(3), w^h(k − e_j) and w^h(k − e_b) are probability vectors, so the terms −u_c w^h_c(·) are at most 0.
- **Add.** The sum is at most u_j w^h_j(k − e_c) + u_b w^h_b(k − e_c). Since w^h(k − e_c) is a probability vector and j ≠ b, this is at most max(u_j, u_b). ∎

## 3. The cross condition

**Theorem X.** Let N be modular with n ≥ 3 blocks; then m ≥ 2. At every state with Σx ≥ 3, a third active block, x_j ≥ 1 and x_b ≥ 1, (X) holds. (Wording fixed after the referee's report.)

The other transitions Theorem 6.4(2) needs are covered as follows:
- **x_b = 0:** w^h_b = 0 on both sides, so (O) is trivial.
- **Only j and b active:** see the proof.
- **The last step of a segment** (Σx = 2): this has zero excess automatically, because only one hyperplane survives.

The conclusion below is for all of these together. Hence condition (O) holds, and with Theorem 8.4(1), the monotonicity hypothesis of Theorem 6.4(2) holds. So Conjecture 8.1 is true and R(N) = 1 + g.

*Proof.* Fix a state x, the requested block j (x_j ≥ 1) and another block b (x_b ≥ 1).
- **If no third block is active,** only j and b are active. Then w^h_b = 1 − w^h_j, and (O) for b is the aggregate statement of Theorem 8.4(2). (Corrected in §5: an earlier version appealed to A_{jb} ≥ 0 here, which is not the right expression in this case.)
- **Otherwise,** let H = Π_{d ≠ j,b} G_d. Then H(0) = 0, H is non-decreasing, and H' = Σ_c f_c Π_{d ≠ j,b,c} G_d.

Let M = max(0, max over active c of (h_c − h_b)), and let δ = h_j − h_b. By Theorem 6.3(2), δ ∈ [−u_j, u_b] ⊆ [−1, 1].

1. **Bound the tie term.** Since T_{jbc} ≥ 0 and h_b − h_c ≥ −M,

   Σ_c (h_b − h_c) T_{jbc} ≥ −M ∫ f_j f_b H'.

2. **Integrate by parts.** The boundary terms vanish, since H(0) = 0 and the densities decay. So

   ∫ f_j f_b H' = −∫ (f'_j f_b + f_j f'_b) H.

   Every block contains a rate-1 stage, so f_b e^t is non-decreasing, that is, f'_b ≥ −f_b. Hence

   ∫ f_j f_b H' ≤ ∫ f_b (f_j − f'_j) H.

3. **Combine.** Steps 1 and 2 give

   A_{jb} + tie ≥ ∫ f_b H [(1 − M) f_j + (M − δ) f'_j] dt.

4. **Case M ≥ δ.** By the same rate-1 argument, f'_j ≥ −f_j. So the integrand is at least

   (1 − M) f_j − (M − δ) f_j = (1 + δ − 2M) f_j.

   This is non-negative:
   - **If M = 0,** because δ ≥ −1.
   - **Otherwise,** because 1 + δ − 2M = 1 + h_j + h_b − 2h_c ≥ 0 for the maximizing c, by Lemma T.
5. **Case M < δ.** Then M < 1, since δ ≤ 1. Write the integrand as (1 − M)(f_j − δ'' f'_j) with δ'' = (δ − M)/(1 − M) ∈ (0, 1]. The weight w = f_b H satisfies w e^t non-decreasing. So ∫ w (f_j − δ'' f'_j) ≥ 0 by the argument the manuscript uses for A_{jb} ≥ 0. That is the stage form f − δ'' f' = β_r[(1 + δ''β_r)p_r − δ''β_{r−1}p_{r−1}], with Lemma 8.3(3), valid for every δ'' ≤ 1. ∎

**What the proof uses.** It uses only:
- Proposition 8.6(1);
- Theorem 8.4(1) and (2);
- Theorem 6.3, parts (1), (2) and (3);
- Lemma 8.3(3);
- the rate-1 stage property;
- Proposition 8.6(3) as stated.

It uses no new structural fact about modular matroids beyond the manuscript.

**Consequences, if the proof stands.**
- Conjecture 8.1 is true, so R(N) = 1 + g for every modular matroid.
- The equivalence chain of §8.1 (monotonicity, potential function, LP certificate) holds for every N.
- Problem 8.10, whether optimal algorithms may be taken span-respecting, is unaffected and stays open.

## 4. Checks

`tie_checks.py` has its own floating-point implementation, separate from `dps.py`. It uses phase-type curves on a grid of 28,001 points over [0, 70], Simpson quadrature, and h from the Poisson equation. Results are in `results/`:

- **The decomposition.** In all 22 configurations, the sign of the direct cross statement w^h_j(x − e_b) − w^h_j(x) agrees with the sign of A + tie at every transition (`proof_step_checks_rerun.csv`). In the first 12, their ratio lies between 0.57 and 1, consistent with the factor 1/β_b(x_b) (`realized_ratios.csv`).
- **Each step of the proof.** These were checked at every transition of 22 configurations, with up to five blocks, orders 2 to 7 and ranks up to 5 (`proof_step_checks.csv`).
  - **Lemma T:** max 2h_c − h_j − h_b ranges from 0.10 to 0.69, always at most 1.
  - **The lower bound** of step 3, divided by ∫ f_b f_j H, is at least 0.31, so it is non-negative.
  - **A + tie − (lower bound)** is at least −6 × 10^{−11}, which is quadrature error.
- **The residual-one face.** At states where every active block has residual 1, (X) is exactly an average of the triple inequality, Σ ω_c (2h_c − h_j − h_b) ≤ 1. In two points ⊕ PG(k − 1, q), this face is where the ratio of tie term to A is largest. That ratio rises to 0.90 for PG(6,7) but stays below 1 (`two_points_slack.csv`).
- **Earlier evidence.** The exact-rational check of all 217,816 transitions in `../modular/results/dps_exact_verification.csv` is consistent with Theorem X.

**Not done:**
- an independent reading of the proof;
- an exact-rational check of Lemma T on the 339 exact configurations, which `dps.py` can do;
- a check that Lemma 8.3(3)'s argument for A_{jb} ≥ 0 indeed covers every δ'' ≤ 1 at residual 1 and at residuals of 2 or more. I believe it does, as in Theorem 8.4(2).

(The first two items are now done, in §5. The third is done analytically in §5.2, step 7.)

## 5. Verification pass (2026-12-24)

Every inequality, boundary term and quantifier was re-derived from the definitions. Proposition 8.6 was re-derived rather than cited. Then the facts the proof uses were checked in exact rational arithmetic with `../modular/dps.py`. That solver computes the hedge by the discrete water-filling recursion and shares no code with the integral formulas.

### 5.1 Proposition 8.6, re-derived

**Setup.** Write H = Π_{d ≠ j,b} G_d and K_c = f_c Π_{d ≠ j,b,c} G_d, so that H' = Σ_c K_c. Removing block b's top stage changes two curves:
- G_b becomes G_b + f_b/β, with β = β_b(x_b);
- f_b becomes f_b + f'_b/β.

Both follow from F_b(x_b) = F_b(x_b − 1) + τ with τ ~ Exp(β), which gives f'_r = β(f_{r−1} − f_r).

**The difference.** Substituting into Proposition 8.2(2) gives

  β Δ = ∫ f_j f_b H + δ ∫ f_j f'_b H + Σ_c (h_j − h_c) ∫ f_j f_b K_c,

where Δ = w^h_j(x − e_b) − w^h_j(x).

**Integration by parts:**

  ∫ f_j f'_b H = −f_j(0) f_b(0) H(0) − ∫ f'_j f_b H − ∫ f_j f_b H'.

**Correction found in this pass.** The boundary term −δ f_j(0) f_b(0) H(0) vanishes exactly when H(0) = 0, that is, when at least one third block is active.
- **With a third block active,** βΔ = A_{jb} + Σ_c (h_b − h_c) T_{jbc}, as Proposition 8.6(3) states.
- **With only j and b active,** H ≡ 1. An extra term −δ f_j(0) f_b(0) appears. It is nonzero only when x_j = x_b = 1.
- **Effect.** Proposition 8.6(3) and §3 above must be read with "at least one third block active". The two-block case goes through Theorem 8.4(2) instead (§3, corrected). Nothing else changes.
- **The manuscript's exclusion clause.** Its clause excluding "the trivial case in which the request leaves j as the only active block" does not describe this case. A reviewer should look at that wording.

**Prop 8.6(1).** The ratio β_b(x_b)/β_j(x_j) follows directly from w^h_i = β_i(W_h(x) − W_h(x − e_i)). Both cross differences equal the same second difference of W_h, times β_b or β_j.

### 5.2 The proof, step by step

1. **Lemma T: correct.**
   - It needs Theorem 6.3(1) and (3) at the states k − e_c, where Σ = m.
   - It needs m ≥ 2, which holds automatically: n ≥ 3 blocks give rank m + 1 ≥ 3.
   - It needs u ≤ 1.
   - The dropped terms −u_c w^h_c(·) are at most 0, since w^h ≥ 0 and u_c > 0.
2. **Step 1: correct.** T_{jbc} ≥ 0, and h_b − h_c ≥ −M for every active c. Inactive blocks contribute nothing, since f_c ≡ 0 for them.
3. **Step 2: correct when a third block is active.**
   - **Boundary terms.** H(0) = 0. At infinity, f_j, f_b and H stay bounded and the densities decay exponentially.
   - **The inequality f'_b ≥ −f_b.** Every block's stage chain contains the rate-1 stage, so f_b = Exp(1) * μ and f_b e^t = ∫_0^t e^s dμ(s) is non-decreasing. This holds at residual 1 too, where f_b e^t = 1.
4. **Step 3: correct.** It uses M ≥ 0.
5. **Step 4 (M ≥ δ): correct.**
   - The bound uses M − δ ≥ 0 and f'_j ≥ −f_j, and needs no sign condition on 1 − M.
   - **The subcase M = 0:** 1 + δ ≥ 0, from h_b − h_j ≤ u_j ≤ 1.
   - **The subcase M > 0:** M = h_{c*} − h_b for an active c* ∉ {j, b}. Lemma T applies to the distinct triple (j, b, c*).
6. **Step 5 (M < δ): correct.**
   - δ ≤ u_b ≤ 1 gives M < 1 and δ'' ∈ (0, 1].
   - The weight w = f_b H is non-negative, and w e^t is non-decreasing as a product of non-negative non-decreasing functions.
7. **Positivity of ∫ w (f_j − δ'' f'_j) for 0 < δ'' ≤ 1: re-proved.**
   - **Residual 1:** the integrand is (1 + δ'') e^{−t} w.
   - **Residual r ≥ 2.** Order the stages 1, β_2, ..., β_r, so that f_j = β_r p_r and p'_r = β_{r−1} p_{r−1} − β_r p_r. Then f_j − δ'' f'_j = β_r[(1 + δ''β_r) p_r − δ''β_{r−1} p_{r−1}].
   - **Lemma 8.3(3), re-proved.** From p_r(t) = β_{r−1} ∫_0^t e^{−β_r(t−s)} p_{r−1}(s) ds and w(t) ≥ w(s) e^{−(t−s)}, it follows that ∫ p_r w ≥ β_{r−1}/(1 + β_r) · ∫ p_{r−1} w.
   - **Conclusion.** The bracket integrates to at least (1 − δ'') ∫ p_r w ≥ 0. Replacing δ''β_{r−1}∫p_{r−1}w by its upper bound δ''(1 + β_r)∫p_r w uses δ'' ≥ 0.
8. **Quantifiers.**
   - The statement is for every state x with x_j ≥ 1, x_b ≥ 1 and some third block active, for every ordered pair j ≠ b.
   - x_b = 0 is trivial.
   - The two-active case is covered by Theorem 8.4(2).
   - Condition (S) is Theorem 8.4(1). It is used as proved in the manuscript and was not re-derived in this pass, but it was checked exactly (§5.3).

### 5.3 Exact checks with the independent solver (`results/exact_checks.csv`)

These cover 27 configurations with 2 to 5 blocks, orders 2 to 7 and block ranks up to 6, all in exact rationals. In every configuration:
- **The pair identity** of Theorem 6.3(1) holds with equality.
- **The hedge** is a probability vector at every state with Σx ≥ 2.
- **Lemma T holds.** The largest value of 2h_c − h_j − h_b is 0.686, for two points ⊕ PG(4,7).
- **Monotonicity, both (S) and (O), has no violation** over 2,349 transitions.

The values of max(2h_c − h_j − h_b) agree with the floating-point implementation of `tie_checks.py` to the printed digits, for example 0.1846, 0.2357, 0.4809 and 0.6864. So the two solvers, which share no code, agree on h.

### 5.4 Statement of the resulting theorem, and its limits

**Theorem (if the proof stands).**
- **Hypotheses.** N is modular of rank m + 1, that is, a direct sum of PG(k_b − 1, q_b) blocks and points as in the manuscript. The cache rank is m, and the cost model is the manuscript's: move cost is the rank acquired, against an oblivious adversary.
- **Conclusion.** The randomized competitive ratio is R(N) = 1 + g.
- **The lower bound** is Theorem 6.2, valid for every online algorithm. **The upper bound** is attained by the span-respecting clock-race algorithm, through Theorem 6.4(2).

**Not covered:**
- **Problem 8.10** (must an optimal hyperplane algorithm be span-respecting, up to o(OPT)?) remains open. The theorem settles the value R(N) for all algorithms, because the lower bound is universal. It says nothing about whether every optimal algorithm is span-respecting. The "if and only if" offered as the motivation for 8.10 becomes vacuous, since both sides now hold.
- **Problems 8.11 and 8.12** (hypermodular matroids, and ambient rank above m + 1) are untouched.
- **Theorem 8.8's uniqueness** concerns span-respecting policies only. It is unchanged.

**Still needed:** a reader other than the author.

## 6. Independent referee (2026-12-24)

A separate agent checked the proof. It saw only `MANUSCRIPT.md`, `PAPER.md` and §§1 to 4 of this note, formed its verdict before reading §5, and wrote its own exact checks. The report is `REFEREE_REPORT.md`.

**Verdict.** Lemma T is correct. Theorem X is correct, with wording fixes only, all applied above:
- state m ≥ 2;
- restrict (X) to states with a third active block;
- add the trivial case x_b = 0;
- note that the transitions needed have Σx ≥ 3, the last step of a segment having zero excess automatically;
- list Proposition 8.6(1) and Theorem 8.4 among the results used.

**Proposition 8.6(3).** The referee re-derived it independently and found the same single boundary term, −δ f_j(0) f_b(0) H(0). Its reading:
- the term vanishes whenever a third block is active;
- in the two-active case, it is nonzero only at x = e_j + e_b, where Σx = 2 and the cross statement is not needed;
- so the identity holds at every needed state, and the manuscript's exclusion clause is ambiguous rather than wrong.

Theorems 8.4(1) and (2), Lemmas 8.3(1), (2) and (3), Lemma 6.3a to 6.3c and Theorem 6.3 were re-derived and found correct.

**The referee's own exact checks** cover 60 non-isomorphic configurations with 3 to 5 blocks and 7,584 transitions:
- **The hedge** is a probability vector everywhere.
- **The pair identity and Proposition 8.6(1)** hold with equality.
- **No (S) or (O) violation.**
- **Lemma T** has minimum slack 0.2069. Its maximum of 2h_c − h_j − h_b is 0.686396, for two points ⊕ PG(4,7), matching §5.3.
- **Floating point.** Proposition 8.6(3) matches the exact cross difference to 3e-13.

**Tightness.** On the face where j and b are both points, A + tie changes sign exactly at M = 1/2. So Lemma T is tight there.

**Still for a human expert** (the referee's list):
- the transport and constant bookkeeping in Theorem 6.4(2);
- Theorems 4.1 and 6.2;
- the structure theorem for modular matroids, and Lemma 3.1 for non-Desarguesian planes;
- a novelty check against the paging and metrical-service-system literature, now that the result would be unconditional.

**For when this is merged.** The manuscript's abstract, status lines and Section 8 must be updated together. That is not done here.

## 7. Second, adversarial referee (2026-12-24)

A second separate agent was asked to break the proof and its conclusion. It read §§1 to 4 first, read no other referee report before reaching its verdict, and wrote all of its code anew in exact rationals. Its report and code are in `referee2/`.

**Verdict.** The proof is correct, and R(N) = 1 + g holds for every modular N of rank m + 1 with m ≥ 2. It found no gap of substance.

**Cosmetic fixes it requested:**
- **(a) Theorem 6.4(2)'s telescoped total.** It should read ≤ (s − 1) + s·g + m + (max h − min h) + (g + 1). The boundary move is paid s − 1 times, and the last term covers a partial final segment.
- **(b) Σx ≥ 3.** Transitions that end a segment (Σx = 2) are trivially monotone and lie outside the formulas. So Theorem X and Proposition 8.6(3) should be stated for Σx ≥ 3, as §3 now does.
- **(c) A single active block.** If only block j is active, (S) is trivial.
- **(d) Lemma 3.1's element count** assumes N is simple. With parallel elements, the adversary should first pick a uniform point. The upper bound is unaffected.

**On §5.1.** Its two-block "correction" is unnecessary but harmless. With only j and b active and Σx ≥ 3, β_b Δ = A_jb holds exactly; the referee checked all 92 such transitions. The case §5.1 flags has Σx = 2.

**Its own checks:**
- **The bookkeeping of Theorem 6.4(2),** on concrete direct sums over GF(p): 7 configurations and 42,000 requests.
  - Transport equals misses, which equals the W_h difference, on all 10,224 new-element requests.
  - Hits cost 0.
  - All 3,172 segments cost exactly 1 + g + h_J − h_L.
- **Every analytic step in exact rationals,** using closed-form sums of exponentials: 2,880 transitions in 22 configurations.
- **An adversarial exact search** over 2,555 configurations (2,510 realizable) with 3 to 6 blocks: 1,906,447 transitions, 5,320,938 (O) checks, 1,159,701 (S) checks and 33,261 Lemma T triples. No violation of any kind.

**Lemma T is nearly tight.** The ratio (2h_c − h_j − h_b)/max(u_j, u_b) reaches 0.9812 for PG(8,13) ⊕ PG(1,2) ⊕ point, and 0.9900 for PG(9,13) ⊕ PG(1,2) ⊕ point. The smallest relative slack of (O) is 0.00376, for PG(8,101) ⊕ 3 points.

**Two independent agent referees now agree.** A human expert is still needed before the manuscript is changed, chiefly for novelty against the paging and metrical-service-system literature (neither referee addressed it).
