# The three-way tie inequality: a proof of the cross condition, and with it Conjecture 8.1 (confidential, 2026-12-24)

**Status: a proof candidate written today. It has not had an independent check.** If it holds, Conjecture 8.1 of `../manuscript/MANUSCRIPT.md` is a theorem, and so R(N) = 1 + g for every modular matroid. `MANUSCRIPT.md` is unchanged. Integrate this only after someone other than its author has checked the proof.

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

**Theorem X.** For every modular matroid and every transition, (X) holds. Hence condition (O) holds, and with Theorem 8.4(1), the monotonicity hypothesis of Theorem 6.4(2) holds. So Conjecture 8.1 is true and R(N) = 1 + g.

*Proof.* Fix a state x, the requested block j (x_j ≥ 1) and another block b (x_b ≥ 1).
- **If no third block is active,** the tie sum is empty and A_{jb} ≥ 0 by §8 of the manuscript.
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
