# Randomized closure caching on modular matroids: a race of clocks, forced starts, and the long-run ratio

**Manuscript for independent expert review. Working note, 2026-12-24; published openly 2026-12-26.** Michele Joseph.

**Status.**
- **This document consolidates and supersedes** the modular theory of `../modular/MODULAR.md` and the parts of `../structure/STRUCTURE.md` that concern modular matroids.
- **The single-block case** is `../exact-ratio/PAPER.md`, which stays unchanged and is consistent with everything here.
- **Superseded and corrected claims** are listed in `CONSOLIDATION.md`.
- **Section 8 is now a set of theorems,** with one remaining conjecture.
- **Computer-assisted statements** are marked as such and reproduced by `verify_v2.py` and `../modular/modular_reproduce.py`.

**How to read the results** (`REVIEW_GUIDE.md` gives the full classification):
- **Proved analytically:** everything labelled Theorem, Lemma, Proposition or Corollary in Sections 2 to 8. This includes the two-block theorem (Corollary 8.5) and the necessity theorem (Theorem 8.8, within span-respecting algorithms).
- **Computer-assisted:** R = 1 + g for the 249 checked configurations with three or more non-isomorphic blocks, by an exact rational verification of the hypothesis of Theorem 6.4(2).
- **Conjectured or open:** Conjecture 8.1 for three or more blocks, and Problems 8.10 to 8.12.

## Abstract

**The problem.** In closure caching with cache rank m, the cache is a flat of rank at most m in a matroid N. A request is free when it lies in the cache, and changing the cache costs the rank acquired. When N is modular of rank m + 1, it is a direct sum of blocks, each a projective geometry PG(k − 1, q) or a point. On such N, the randomized problem is a metrical service system on the uniform metric of hyperplanes.

**Results.** All are exact; only the last is partly computational.

1. **The single-segment game is solved.**
   - **Its value V** is the expected time, in a race of independent clocks, until one unit of rank remains. A block at residual rank r loses a unit at rate [r]_q / q^{r−1}.
   - **The optimal hedge** puts on each block the probability that it holds the last unit.
   - **The hedge is monotone,** so transport costs nothing beyond the misses.
2. **The competitive ratio is not 1 + max V.** Each new segment must start in the block that the previous segment left deficient, so the ratio is a long-run average. For every modular N:
   - **Lower bound:** R ≥ 1 + g, where g is the stationary mean of V along a Markov chain on blocks.
   - **Upper bound:** R ≤ 1 + μ, a maximum cycle mean.
   - **Equality for isomorphic blocks:** R = 1 + V(k − e_1). This covers PG(m, q), where R is the q-harmonic number H_m^{(q)}, Boolean matroids (paging with k + 1 pages, where R = H_m), and t copies of one geometry.
3. **The long-run optimal hedge is always a probability distribution.** This is proved analytically, using an invariant on the relative values of the block chain.
4. **The exact ratio, R = 1 + g, holds whenever this hedge is also monotone.**
   - **Proved analytically for two blocks.** For every modular matroid with two blocks, R = 1 + g in closed form.
   - **Proved in general for two of the three conditions:** the requested block's own condition, and the aggregate condition on the other blocks.
   - **Remaining for three or more blocks:** one inequality involving three-way tie densities. It is verified in exact arithmetic for 339 configurations.
5. **Monotonicity is necessary, not just sufficient.** Among algorithms that hold hyperplanes through the current span, the clock-race hedge is the unique optimal policy. So the remaining case is equivalent to the existence of a potential function, of a monotone optimal policy, and of a dual certificate built from the equalizing adversary (Theorem 8.8).
   - **Smallest heterogeneous example, PG(2,2) ⊕ point:** R = 554/273 ≈ 2.0293.
   - **This refutes the earlier conjecture.** That conjecture predicted 47/21 ≈ 2.2381, and the unconditional upper bound already gives at most 883/420 ≈ 2.1024.

## 1. Introduction

**Closure caching** generalizes paging. In paging the cache holds a set of at most m pages. Here it holds a flat of rank at most m of a matroid, and a request is served when it lies in the flat. Paging is the free matroid.

**Earlier results** (`../exact-ratio/PAPER.md`):
- **Deterministic:** the ratio is exactly m in every matroid of rank greater than m.
- **Randomized on the projective geometry PG(m, q):** the ratio is exactly the q-harmonic number H_m^{(q)} = Σ_{j=1}^{m} q^{j−1}/[j]_q, where [j]_q = 1 + q + ... + q^{j−1}.

**This paper** treats every modular matroid of rank m + 1, that is, every direct sum of projective geometries and points. Two phenomena appear that are absent from PG(m, q) and from paging.
- **The single-segment value has a closed form** as the expected duration of a race of independent exponential clocks. The optimal hedge is the probability of finishing last (Section 5).
- **Segments are not renewals.** The block in which a segment ends determines the block in which the next one starts. So the competitive ratio is an average over a Markov chain on blocks, not a maximum over starting blocks (Section 6). Overlooking this produced the incorrect Conjecture 3.3 of `../structure/STRUCTURE.md`.

Section 9 states exactly which ingredients follow from existing theory of metrical service systems and which do not.

## 2. Model and offline structure

**Definitions.**
- N is a matroid on a finite set E, with rank r and closure cl.
- A **state** is a flat F with r(F) ≤ m.
- A **request** is an element e. It is served at no cost if e ∈ F.
- **Moving** from F to F' costs r(F') − r(F ∩ F'). Every algorithm starts at cl(∅).
- A randomized online algorithm A is **c-competitive** against an oblivious adversary if E[A(σ)] ≤ c · OPT(σ) + b for every request sequence σ, with b independent of σ. The **ratio** R(N) is the infimum of such c.

**Fact 2.1.** If e ∉ F, then serving e from F costs at least 1. Any F' ∋ e satisfies F' ⊄ F, so r(F') > r(F ∩ F').

**Greedy segments.** Partition σ into maximal consecutive segments whose closure has rank at most m. Write S_t for the closure of segment t and s(σ) for the number of segments.

From here on, N is **modular** of rank m + 1 with m ≥ 2. Then N is a direct sum N = ⊕_{b=1}^{n} N_b of connected modular matroids ([Oxley 2011](https://doi.org/10.1093/acprof:oso/9780198566946.001.0001), Chapter 6 (not read in full)). Each block N_b is a point (rank 1) or a projective geometry of rank k_b ≥ 2 and order q_b. A line with ℓ points has k = 2 and q = ℓ − 1, and non-Desarguesian planes are allowed. For a point we set q_b = 1. We write k = (k_1, ..., k_n), so Σ_b k_b = m + 1.

**Lemma 2.2 (hyperplanes form a uniform metric).** Distinct hyperplanes H ≠ H' of N satisfy r(H ∩ H') = m − 1. So moving between them costs exactly 1.

*Proof.* Modularity gives r(H) + r(H') = r(H ∪ H') + r(H ∩ H') = (m + 1) + r(H ∩ H'). ∎

**Proposition 2.3 (offline cost).** s(σ) − 1 ≤ OPT(σ) ≤ s(σ) − 1 + m.

*Proof.*
- **Upper bound.** Each S_t has rank at most m, so it lies in some hyperplane H_t. Acquiring H_1 costs at most m. By Lemma 2.2, each change from H_t to H_{t+1} costs at most 1.
- **Lower bound.** For t < s, take the window from the second request of segment t to the first request of segment t + 1. At the start of the window, OPT's flat contains segment t's first request. The window together with that request has rank m + 1, so OPT acquires at least once inside the window (Fact 2.1). The windows are disjoint. ∎

So, up to an additive constant, the offline optimum pays exactly 1 per segment.

## 3. Reduction to residual ranks

**Within a segment.**
- **The span.** Let U be the closure of the segment's requests so far, with block components U_b = U ∩ E_b. The residual rank of block b is x_b = k_b − r(U_b).
- **The state.** Call x = (x_b) the state. While the segment lasts, Σ_b x_b ≥ 1. A segment ends at a state with Σ x = 1.
- **Hyperplanes through U.** These are the sets (E − E_b) ∪ H_b with H_b a hyperplane of N_b containing U_b. Write "deficient in block b" for these. There are [x_b]_{q_b} of them for block b, with [x]_1 = x for points, so [1]_q = 1.

**Lemma 3.1 (counting).** Let e ∈ E_i − U_i.
- **Membership.** e lies in every hyperplane through U deficient in a block b ≠ i, and in exactly [x_i − 1]_{q_i} of those deficient in block i.
- **The miss fraction.** A uniform element of E_i − U_i lies outside a given hyperplane H ⊇ U deficient in block i with probability

  a_i(x_i) = q_i^{x_i − 1} / [x_i]_{q_i}.

- **The new state.** After the request it is x − e_i.

*Proof.*
- **The hyperplanes of N_i containing U_i** correspond to the hyperplanes of the contraction N_i / U_i, a projective geometry of rank x_i and order q_i. There are [x_i] of them.
- **Those also containing e** correspond to the hyperplanes of N_i / cl(U_i + e), of rank x_i − 1. There are [x_i − 1] of them.
- **The second claim** follows by counting points. Each point of N_i / U_i corresponds to the same number, q^{k_i − x_i}, of elements of E_i − U_i, and a hyperplane of a rank-x geometry of order q misses q^{x−1} of its [x] points.
- **No transitivity is needed.** Only these incidence counts are used, so automorphisms play no part. ∎

**The free re-placement game.** At each state the online chooses a distribution y on hyperplanes through U and pays its miss probability. The adversary chooses the next element, and the online may re-place y freely afterwards.
- **Block masses.** Let w_b = y(hyperplanes deficient in b).
- **Uniform spreading.** By Lemma 3.1 the online may spread each block's mass uniformly without loss: then a request in block i misses exactly w_i a_i(x_i).
- **Uniform adversary.** Symmetrically, the adversary may choose a block and then a uniform element in it.
- **Terminal values.** For terminal values h = (h_b) we write W_h for the game value. At a terminal state, W_h(e_b) = h_b.

**Lemma 3.2 (minimax recursion).** For Σx ≥ 2, write β_i = 1 / a_i(x_i) and v_i = W_h(x − e_i), over the blocks with x_i ≥ 1. Then

  W_h(x) = min_{w ∈ Δ} max_i [w_i a_i(x_i) + v_i],

and W_h(x) is the smallest λ ≥ max_i v_i with Σ_i β_i (λ − v_i) ≥ 1.

When the solution λ of Σ_i β_i (λ − v_i) = 1 satisfies λ ≥ max_i v_i, it is attained by the **equalizing hedge** w_i = β_i (λ − v_i), which is then a probability vector. Otherwise the state is **clipped**.

*Proof.* This is the minimax theorem for the stage game, which is a finite zero-sum game. An online holding λ must keep w_i ≥ β_i(λ − v_i)^+ with Σ w_i = 1. ∎

## 4. A lower bound valid against every online algorithm

The free game lets the online re-place for free. The next theorem shows that its stage values still bound every real online algorithm, including those that hold flats other than hyperplanes.

**Theorem 4.1 (transfer of stage bounds).** Fix an adversary for the free game that, at each state x, chooses its next element from a distribution D_x on E_i − U_i, over blocks i. Modify it as follows: before each new element, request once each element of a fixed basis of the current span U.
- **OPT is unchanged.** These insertions do not change the segments, and OPT pays nothing for them.
- **The bound.** Every online algorithm, on the insertion cycle together with the new element, pays at least min_{H ⊇ U} P_{e ∼ D_x}(e ∉ H) in expectation.
- **At segment boundaries,** the first element of each new segment costs it at least 1.

*Proof.*
1. **The flat contains U at the cycle's start.** Let F be the online's flat at the start of the cycle. If the online pays nothing during the cycle, then every flat it holds is reached by zero-cost moves, which only shrink it, and each basis element is in the flat when requested. So F ⊇ U.
2. **F lies in a hyperplane through U.** F has rank at most m, so it lies in a hyperplane H ⊇ U, which is determined before e is drawn.
3. **The new element.** The flat after the cycle is contained in F ⊆ H. So the new element e costs at least 1 whenever e ∉ H (Fact 2.1).
4. **Combining the cases.** The expected cost of cycle plus element is at least P(pay in the cycle) + P(no pay) · P(e ∉ H) ≥ min_{H ⊇ U} P(e ∉ H), since that minimum is at most 1.
5. **At a boundary,** U is itself a hyperplane. So F = U, and the first element of the next segment lies outside it. ∎

## 5. The single segment: a race of independent clocks

For a block b and r ≥ 1 let

  β_b(r) = 1 / a_b(r) = [r]_{q_b} / q_b^{r−1} = 1 + q_b^{−1} + ... + q_b^{−(r−1)},  with β_b(0) = 0,

and let B(x) = Σ_b β_b(x_b). Note that β_b(1) = 1 for every block, and that β_b(r) is increasing in r.

**The race.** Give each block an independent clock. Block b at residual rank r ≥ 1 waits an exponential time of rate β_b(r) and then drops to r − 1.
- **F_b(x)** is the time at which block b reaches 0.
- **S(x)** is the first time at which Σ x = 1.
- **L(x)** = argmax_b F_b(x), almost surely unique, is the block holding the last unit at time S(x).
- **P_b(x)** = P(L(x) = b).
- **The embedded jump chain** moves from x to x − e_i with probability β_i(x_i) / B(x), and the holding time at x has mean 1 / B(x).

**Theorem 5.1 (value and hedge).** Let V = W_0, the value with zero terminal values. For every state x with Σx ≥ 2:
1. **The value is an expected time:** V(x) = E[S(x)]. Equivalently V(x) = (1 + Σ_i β_i(x_i) V(x − e_i)) / B(x).
2. **Monotonicity:** V(x) ≥ V(x − e_b) whenever x_b ≥ 1.
3. **The hedge:** no state is clipped, and the equalizing hedge is w_b(x) = β_b(x_b)(V(x) − V(x − e_b)) = P_b(x).
4. **Equalization:** along every request path from x_0 to the end of the segment, the online that plays this hedge has total miss probability exactly V(x_0).

*Proof.*
1. **The expected time satisfies the linear recursion.** Conditioning on the first jump of the race shows that E[S] satisfies the recursion, with E[S] = 0 at Σx = 1. Call this function V*.
2. **Monotonicity, by coupling.** Couple x with x − e_b by giving block b an extra independent first holding time τ of rate β_b(x_b). Every block's residual under x then dominates its residual under x − e_b at all times, so S(x) ≥ S(x − e_b) pathwise. Hence V*(x) ≥ V*(x − e_b).
3. **V* is the value.** Induct on Σx. If V = V* on the states x − e_i, then by step 2 the numbers β_i(V*(x) − V*(x − e_i)) are non-negative, and by the recursion they sum to 1. So λ = V*(x) solves Σ β_i(λ − v_i) = 1 with λ ≥ max v_i. By Lemma 3.2, V(x) = V*(x) and the state is not clipped. This proves (1) and (2).
4. **The hedge satisfies the recursion for P_b.** Let D_b(x) = V(x) − V(x − e_b) and y = x − e_b. Subtracting the recursion at y from the recursion at x gives

   B(x) D_b(x) = Σ_{i ≠ b} β_i(x_i) D_b(x − e_i) + β_b(x_b − 1) D_b(x − e_b).

   Multiply by β_b(x_b), and note that (x − e_i)_b = x_b for i ≠ b. Then w_b(x) = Σ_i (β_i(x_i) / B(x)) w_b(x − e_i), with w_b = 0 when x_b = 0. This is the recursion obeyed by P_b under the jump chain, valid for Σx ≥ 3.
5. **The two agree on the boundary Σx = 2.**
   - **x = 2e_c:** V(x) = 1/β_c(2) and V(e_c) = 0, so w_c = 1 = P_c.
   - **x = e_c + e_d:** V(x) = 1/2 because β(1) = 1 for both blocks, so w_c = w_d = 1/2 = P_c = P_d. This proves (3).
6. **Equalization.** A request in block i costs w_i a_i(x_i) = V(x) − V(x − e_i). These telescope to V(x_0) − 0. ∎

**Theorem 5.2 (the single-segment hedge is monotone).** Let p_b(x) = w_b(x) / [x_b]_{q_b} be the mass on each hyperplane deficient in block b. For every request x → x − e_i and every hyperplane that survives, p does not decrease:
- p_b(x − e_i) ≥ p_b(x) for b ≠ i;
- p_i(x − e_i) ≥ p_i(x) when x_i ≥ 2.

Hence the online can follow the hedge by moving only on a miss, and its transport cost equals its miss probability.

*Proof.*
- **Another block (b ≠ i).** Removing block i's first holding time lowers F_i pathwise. So P(F_b > max_{c ≠ b} F_c) does not decrease, and [x_b] is unchanged.
- **The requested block (b = i, r = x_i ≥ 2).** Let M = max_{c ≠ i} F_c, which is independent of block i. Write F^{(r)} = τ + F^{(r−1)} for block i's finishing time from residual r, with τ of rate β = β_i(r), and S_r for its survival function. The claim is P(F^{(r)} > M) ≤ c P(F^{(r−1)} > M) with c = [r]/[r − 1]. It suffices to prove S_r(t) ≤ c S_{r−1}(t) for all t.
  1. **The ratio.** Write S_r = S_{r−1}(1 + ρ), with ρ(t) = ∫_0^t f(u) e^{−β(t−u)} du / S_{r−1}(t), where f is the density of F^{(r−1)}.
  2. **Its differential equation.** Differentiating gives ρ' = z(1 + ρ) − βρ with ρ(0) = 0, where z = f / S_{r−1}.
  3. **The hazard is at most 1.** F^{(r−1)} = E_1 + G, with E_1 the rate-1 last level and G ≥ 0 independent of it. Then f(t) = E[e^{−(t−G)}; G ≤ t] ≤ P(G > t) + E[e^{−(t−G)}; G ≤ t] = S_{r−1}(t). So z ≤ 1.
  4. **Grönwall.** Hence ρ' ≤ 1 − (β − 1)ρ, and Grönwall's inequality gives ρ < 1/(β − 1).
  5. **The constant.** Since β(r) − 1 = β(r − 1)/q, we have 1/(β − 1) = q/β(r − 1) = [r]/[r − 1] − 1 = c − 1. ∎

**Corollary 5.3 (exact single-segment value).** The single-segment game with exact transport has value V(x_0) from every starting state x_0. This is the "history-tree LP" value of `../structure/STRUCTURE.md` §3.
- **Upper bound:** Theorems 5.1(4) and 5.2.
- **Lower bound:** Theorem 4.1, applied to the equalizing adversary of Theorem 6.2 within one segment.

For a single block, V(r) = Σ_{j=2}^{r} q^{j−1}/[j]_q. For points only, V(x) = H_{Σx} − 1.

## 6. The long run: forced starts and the block chain

**Lemma 6.1 (forced starts).** Suppose a segment ends at state e_L, with span a hyperplane deficient in block L. The next segment's first element lies outside that hyperplane, so it lies in E_L. The next segment therefore starts at k − e_L.

**The block chain.** For blocks j and b let

  r_j = V(k − e_j),  P(j, b) = P_b(k − e_j),  u_b = 1/β_b(k_b) = q_b^{k_b − 1}/[k_b]_{q_b} ∈ (1/2, 1].

From k − e_j, every block b ≠ j has positive probability of finishing last. So with n ≥ 2 blocks the chain P is irreducible. Let π be its stationary distribution, and define

  g = Σ_j π_j r_j.

**Relative values.** Let h solve the Poisson equation g + h_j = r_j + Σ_b P(j, b) h_b. It is unique up to an additive constant.

**Long-run values and hedges.** Define W_h(x) = V(x) + Σ_b P_b(x) h_b. This equals E[S(x) + h_{L(x)}] and satisfies the linear recursion of Theorem 5.1 with terminal values h. Note W_h(k − e_j) = g + h_j. Define w^h_b(x) = β_b(x_b)(W_h(x) − W_h(x − e_b)). By the recursion, Σ_b w^h_b(x) = 1.

**Theorem 6.2 (lower bound).** R(N) ≥ 1 + g for every modular N of rank m + 1.

*Proof.*
1. **The adversary.** At state x it chooses block i with probability β_i(x_i)/B(x) and then a uniform element of E_i − U_i. It also makes the insertions of Theorem 4.1.
2. **Every hyperplane misses equally.** By Lemma 3.1, a hyperplane through U deficient in block i misses with probability (β_i/B) · a_i = 1/B(x). This is the same for every hyperplane. So by Theorem 4.1, every online algorithm pays at least 1/B(x) at each new element.
3. **Cost per segment.** Under this adversary the state follows the jump chain of the race. So every online algorithm pays at least 1 + E[Σ_t 1/B(x_t)] = 1 + V(x_0) per segment, by Theorems 4.1 and 5.1(1).
4. **The adversary does not steer.** Segments end in block b with probability P_b(x_0), whatever the online does. So by Lemma 6.1, the sequence J_1, J_2, ... of starting blocks is a Markov chain with transition matrix P.
5. **Averaging.** Over s segments, every online algorithm pays at least Σ_{t ≤ s}(1 + E r_{J_t}) = s(1 + g) − O(1), while OPT ≤ s − 1 + m (Proposition 2.3).
6. **Yao's principle** ([Yao 1977](https://doi.org/10.1109/SFCS.1977.24) (not read in full)), with s → ∞, gives the bound. ∎

**Remark.** For paging with n = k + 1 (all blocks points), this adversary is the classical i.i.d. uniform one. The weights β_i/B are what make every hyperplane equally likely to miss in the general case.

**Theorem 6.3 (the long-run hedge is a probability distribution).** Let n ≥ 2 and m ≥ 2, and let h solve the Poisson equation. Then:
1. **Pair identity:** for all blocks b ≠ c,

   h_c − h_b = u_b w^h_b(k − e_c) − u_c w^h_c(k − e_b);

2. **Bounded relative values:** h_c − h_b ≤ u_b ≤ 1 for all b, c. In particular max h − min h ≤ 1.
3. **No clipping:** for every state x with Σx ≥ 2, w^h(x) is a probability vector. Equivalently, the minimax value of the segment game with terminal values h is the linear function W_h.

The proof rests on three lemmas. Let 𝓗 = {h ∈ ℝ^n : h_c − h_b ≤ u_b for all b ≠ c}, a closed convex set invariant under adding constants.

**Lemma 6.3a (switching formula).** Couple the races from x and x − e_b as in Theorem 5.1, by adding to block b an independent first holding time of rate β_b(x_b). Let π_{bc}(x) = P(L(x − e_b) = c, L(x) = b) for c ≠ b. Then

  w^h_b(x) = w_b(x) + β_b(x_b) Σ_{c ≠ b} (h_b − h_c) π_{bc}(x),  and  Σ_{c ≠ b} π_{bc}(x) ≤ w_b(x).

*Proof.*
- **Only block b's finishing time changes.** The coupling raises F_b and leaves every other F_c unchanged. So L can change only by becoming b.
- **The last-block probabilities.** For c ≠ b, P_c(x) − P_c(x − e_b) = −π_{bc}(x), and P_b(x) − P_b(x − e_b) = Σ_{c ≠ b} π_{bc}(x).
- **Assembling.** Insert these, together with β_b(V(x) − V(x − e_b)) = w_b(x) (Theorem 5.1), into the definition of w^h_b. The bound holds because every switch ends with L(x) = b. ∎

**Lemma 6.3b.** If h ∈ 𝓗, then w^h(x) ≥ 0 at every state with Σx ≥ 2.

*Proof.* By Lemma 6.3a and h ∈ 𝓗,
- w^h_b(x) ≥ w_b(x) − β_b(x_b) max_c (h_c − h_b)^+ w_b(x);
- this is at least w_b(x)(1 − β_b(x_b) u_b);
- and that is ≥ 0, because x_b ≤ k_b and β_b is increasing. ∎

**Lemma 6.3c.** Let T(h) = r + Ph. If h ∈ 𝓗, then T(h) ∈ 𝓗.

*Proof.*
- **Rewrite T.** T(h)_j = W_h(k − e_j).
- **Two increments.** For b ≠ c, let z = k − e_b − e_c, which has Σz = m − 1 ≥ 1. Then:
  - W_h(k − e_c) − W_h(z) = w^h_b(k − e_c)/β_b(k_b);
  - W_h(k − e_b) − W_h(z) = w^h_c(k − e_b)/β_c(k_c).
- **Subtract.** T(h)_c − T(h)_b = u_b w^h_b(k − e_c) − u_c w^h_c(k − e_b).
- **Bound.** By Lemma 6.3b both hedges are probability vectors, so this is at most u_b. ∎

*Proof of Theorem 6.3.*
1. **Damped iteration.** Fix α ∈ (0, 1) and iterate T_α(h) = (1 − α)h + αT(h) from h = 0 ∈ 𝓗, subtracting a constant at each step.
2. **Convergence.** (1 − α)I + αP is irreducible and aperiodic. So the iterates converge to a solution of the Poisson equation, which is unique up to constants.
3. **The limit lies in 𝓗.** By Lemma 6.3c and convexity, T_α maps 𝓗 into 𝓗. So every iterate lies in 𝓗, and since 𝓗 is closed, so does the limit. This proves (2), since u_b ≤ 1.
4. **The rest.** (3) follows from Lemma 6.3b. The computation in Lemma 6.3c, at the fixed point where T(h) = g + h, is (1). ∎

**Theorem 6.4 (upper bounds).**
1. **Unconditional:** R(N) ≤ 1 + μ, where μ is the maximum cycle mean of r on the digraph with an edge j → b whenever (k − e_j)_b ≥ 1.
2. **Conditional:** suppose the long-run hedge is monotone in the sense of Theorem 5.2:
   - p^h_b(x − e_i) ≥ p^h_b(x) for b ≠ i;
   - p^h_i(x − e_i) ≥ p^h_i(x) for x_i ≥ 2;

   where p^h_b = w^h_b / [x_b]. Then R(N) ≤ 1 + g, and hence R(N) = 1 + g.

*Proof.*
1. **The unconditional bound.**
   - Play the hedge of Theorems 5.1 and 5.2 in each segment. Each segment then costs exactly 1 + V(x_0) on every request sequence: the boundary move, plus the equalized misses.
   - The successive starting blocks J_t form a walk in the digraph, and Σ_{t ≤ s} r_{J_t} ≤ sμ + O(1).
   - Proposition 2.3 completes the proof.
2. **The conditional bound.**
   - By Theorem 6.3 the hedge w^h is a probability vector. By the assumption it can be followed with transport equal to misses.
   - A request in block i costs W_h(x) − W_h(x − e_i). So a segment from k − e_j ending in block L costs 1 + W_h(k − e_j) − h_L = 1 + g + h_j − h_L.
   - These telescope over segments, giving s(1 + g) + (max h − min h) + m.
   - Theorem 6.3(2) bounds the middle term by 1. ∎

**Corollary 6.5 (isomorphic blocks).** If all blocks are isomorphic, then R(N) = 1 + V(k − e_1). This covers:
- PG(m, q), where R = H_m^{(q)} (PAPER.md Theorem 4);
- Boolean matroids, where R = H_m (paging with n = k + 1);
- t copies of PG(k − 1, q).

*Proof.* All r_j are equal, so g = μ. ∎

**Proposition 6.6 (closed forms).**
1. **A pair identity for r:** for blocks j ≠ l, r_j − r_l = u_l P(j, l) − u_j P(l, j).
2. **Two blocks.** With p = P(1, 2) and p' = P(2, 1):
   - g = (p' r_1 + p r_2)/(p + p');
   - h_1 − h_2 = (u_2 p − u_1 p')/(p + p').

*Proof.*
- **(1).** With z = k − e_j − e_l, V(k − e_j) − V(z) = w_l(k − e_j)/β_l(k_l) and V(k − e_l) − V(z) = w_j(k − e_l)/β_j(k_j). Then use Theorem 5.1(3).
- **(2).** The two-state chain has π_1 = p'/(p + p'), and h_1 − h_2 = (r_1 − r_2)/(p + p'). Apply (1). ∎

## 7. Examples

**Example 7.1: PG(2,2) ⊕ point, computed by hand.** Let A be the Fano plane (k = 3, q = 2) and B the point.
- **The rates.** β_A(3) = 7/4, β_A(2) = 3/2, β_A(1) = β_B(1) = 1. So u_A = 4/7 and u_B = 1.
- **From k − e_B = (3, 0).** Only A remains, so P(B, A) = 1. And r_B = V(3, 0) = 1/β_A(3) + 1/β_A(2) = 4/7 + 2/3 = 26/21.
- **From k − e_A = (2, 1).** B finishes last if its rate-1 clock outlasts A's two stages, so P(A, B) = E[e^{−F_A}] = (3/2)/(5/2) · 1/2 = 3/10.
- **r_A from the pair identity.** r_A − r_B = u_B P(A, B) − u_A P(B, A) = 3/10 − 4/7 = −19/70, so r_A = 29/30.
- **The stationary average.** π = (10/13, 3/13), so g = (10/13)(29/30) + (3/13)(26/21) = 281/273.
- **The bracket.**
  - Lower bound (Theorem 6.2): R ≥ 554/273 ≈ 2.0293.
  - Upper bound (Theorem 6.4(1)): the cycles are A → A, with mean 29/30, and A → B → A, with mean 463/420. So R ≤ 883/420 ≈ 2.1024.
  - Exact value: the monotonicity check of Theorem 6.4(2) holds here (Appendix A), so R = 554/273.
- **The old conjecture.** 1 + max_j r_j = 47/21 ≈ 2.2381 exceeds the proved upper bound. This refutes Conjecture 3.3 of STRUCTURE.md with no computer assistance.

`verify_v2.py` recomputes every number in this example in exact arithmetic.

**Table 7.2 (selected exact values).**

| N | R = 1 + g | Unconditional upper bound 1 + μ | 1 + max_j V(k − e_j) |
|---|---|---|---|
| PG(2,2) ⊕ point | 554/273 = 2.029304 | 883/420 = 2.102381 | 47/21 = 2.238095 |
| U_{2,3} ⊕ point | 14/9 = 1.555556 | 1.583333 | 1.666667 |
| U_{2,6} ⊕ PG(2,2) | 70977/29326 = 2.420276 | 2.429004 | 2.429004 |
| U_{2,3} ⊕ U_{2,3} | 59/30 = 1.966667 | 59/30 | 59/30 |
| PG(3,2) | 47/21 = 2.238095 | 47/21 | 47/21 |

## 8. Long-run monotonicity: what is proved and what remains

**Conjecture 8.1 (long-run monotonicity).** For every modular N, the long-run hedge w^h satisfies the monotonicity hypothesis of Theorem 6.4(2). Consequently R(N) = 1 + g.

The hypothesis has two parts, for a request in block j at state x:
- **(S) the requested block:** p^h_j(x − e_j) ≥ p^h_j(x) when x_j ≥ 2;
- **(O) every other block b:** w^h_b(x − e_j) ≥ w^h_b(x).

This section proves (S) in general, proves (O) in aggregate in general, and proves (O) in full for two blocks. That establishes the conjecture for every modular matroid with two blocks, and reduces the general case to one explicit inequality.

**Notation for one block.** Fix a block i at residual rank r. Run its stages in the order β_1 = 1, β_2, ..., β_r; by exchangeability this does not change the law of its finishing time.
- **p_j(t):** the probability that this stage chain is in stage j at time t. So p_1' = −p_1 and p_j' = β_{j−1}p_{j−1} − β_j p_j.
- **Survival and density:** the survival function of F_i^{(r)} is s_r = Σ_{j ≤ r} p_j, and its density is f_i = β_r p_r.
- **The other blocks:** let M = max_{c ≠ i} F_c and C = argmax_{c ≠ i} F_c. These are independent of block i and are unchanged by a request in block i.

**Proposition 8.2 (two representations).**
1. **The value is an expected maximum:** V(x) = E[max_b F_b(x)] − 1. After S(x), the block holding the last unit finishes after an independent rate-1 time.
2. **The long-run hedge is a tie Laplacian:** w^h_i(x) = E[s_r(M) + (h_i − h_C) f_i(M)], and equivalently

   w^h_b(x) = P_b(x) + Σ_{c ≠ b} κ_{bc}(x)(h_b − h_c),  κ_{bc} = ∫_0^∞ f_b(t) f_c(t) Π_{d ≠ b, c} G_d(t) dt,

   where f_d and G_d are the density and distribution function of F_d(x). The weights κ_{bc} = κ_{cb} are the densities of a tie between b and c for the lead.

*Proof.*
- **(1).** The holding time at residual 1 is exponential of rate β(1) = 1 and starts after S(x). So E[max F] = E[S] + 1.
- **(2).** In Lemma 6.3a, π_{bc}(x) = P(F'_b < M < F'_b + τ, C = c) = E[p_{x_b}(M); C = c], and β_b(x_b) p_{x_b} = f_b. ∎

**Lemma 8.3 (stage-chain inequalities).** For a block of order q ≥ 2 and every t ≥ 0:
1. **Consecutive stages:** p_j(t) ≤ q p_{j−1}(t) for j ≥ 2.
2. **The single-segment inequality:** p_r(t) ≤ (q/β_{r−1}) s_{r−1}(t) for r ≥ 2. This is Theorem 5.2's inequality S_r ≤ ([r]/[r−1]) S_{r−1}.
3. **A weighted inequality:** let w ≥ 0 be a weight such that w(t)e^t is non-decreasing. Then ∫ p_r w ≥ (β_{r−1}/(1 + β_r)) ∫ p_{r−1} w for r ≥ 2.

*Proof.*
1. **Consecutive stages.** Let ψ_j = p_j/p_{j−1}, with ψ_j(0+) = 0.
   - **The equation:** ψ_j' = β_{j−1} − ψ_j(β_j − β_{j−1}) − ψ_j β_{j−2}/ψ_{j−1}, where the last term is absent for j = 2.
   - **Induction:** by induction ψ_{j−1} ≤ q. Since β_j − β_{j−1} + β_{j−2}/q = β_j − 1 = β_{j−1}/q, this gives ψ_j' ≤ β_{j−1}(1 − ψ_j/q). Hence ψ_j ≤ q.
2. **The single-segment inequality** is Theorem 5.2, since S_r = s_{r−1} + p_r.
3. **The weighted inequality.**
   - **Write p_r as a convolution:** p_r(t) = β_{r−1} ∫_0^t e^{−β_r(t−s)} p_{r−1}(s) ds.
   - **Use the weight's condition:** w(t) ≥ w(s) e^{−(t−s)} for t ≥ s.
   - **Integrate:** ∫ p_r w = β_{r−1} ∫ p_{r−1}(s) ∫_s^∞ e^{−β_r(t−s)} w(t) dt ds ≥ β_{r−1} ∫ p_{r−1}(s) w(s) ds / (1 + β_r). ∎

**The weights that arise satisfy the condition of Lemma 8.3(3).** Every block's finishing time contains a rate-1 stage, so f_c(t) = ∫_0^t e^{−(t−u)} dμ(u) for a measure μ, and f_c(t)e^t is non-decreasing. Products with distribution functions G_d keep this property.

**Theorem 8.4 (the requested block's conditions hold for every modular matroid).** For every request x → x − e_i:
1. **(S) holds:** p^h_i(x − e_i) ≥ p^h_i(x) when x_i ≥ 2.
2. **(O) holds in aggregate:** w^h_i(x − e_i) ≤ w^h_i(x). Equivalently, the total mass on the other blocks does not decrease.

*Proof.* Condition on (M, C) = (t, c) and write δ = h_i − h_c. By the invariant of Theorem 6.3, δ ≥ −u_i ≥ −1/β_r and δ ≤ u_c ≤ 1. By Proposition 8.2, the conditional contribution to w^h_i at residual r is s_r(t) + β_r δ p_r(t).

1. **(S).**
   - **Reduce to one inequality.** Using [r] = q^{r−1}β_r and qβ_r = q + β_{r−1}, the inequality [r] w^h_i(x − e_i) ≥ [r − 1] w^h_i(x) follows from

     s_{r−1}(t) + β_r β_{r−1} δ p_{r−1}(t) ≥ (β_{r−1}/q)(1 + β_r δ) p_r(t)

     for every t.
   - **It is affine in δ, and non-decreasing.** The coefficient of δ is β_r β_{r−1}(p_{r−1} − p_r/q) ≥ 0, by Lemma 8.3(1). So it suffices to check δ = −1/β_r.
   - **The endpoint.** There the inequality reduces to s_{r−1} ≥ β_{r−1} p_{r−1}, that is, p_{r−1} ≤ (q/β_{r−2}) s_{r−2}. This is Lemma 8.3(2) at level r − 1, and it holds trivially for r = 2.
2. **(O) in aggregate.**
   - **For r = 1,** w^h_i(x − e_i) = 0.
   - **For r ≥ 2,** w^h_i(x) − w^h_i(x − e_i) = Σ_c ∫ [(1 + β_r δ_c) p_r − β_{r−1} δ_c p_{r−1}] w_c dt, with weight w_c = f_c Π_{d ≠ c, i} G_d.
   - **When δ_c ≤ 0,** the integrand is non-negative.
   - **When 0 < δ_c ≤ 1,** Lemma 8.3(3) gives (1 + β_r δ_c) ∫ p_r w_c ≥ δ_c(1 + β_r) ∫ p_r w_c ≥ δ_c β_{r−1} ∫ p_{r−1} w_c. ∎

**Corollary 8.5 (two blocks).** For every modular matroid with exactly two blocks, Conjecture 8.1 holds. Hence

  R(N) = 1 + (p' r_1 + p r_2)/(p + p'),  with p = P(1, 2) and p' = P(2, 1).

This covers, for example, every PG(k − 1, q) ⊕ point and every line ⊕ projective plane. Example 7.1 is now a complete analytic proof that R(PG(2,2) ⊕ point) = 554/273.

*Proof.* With two blocks, w^h_b = 1 − w^h_i, so (O) for block b is the aggregate statement of Theorem 8.4(2). Then apply Theorem 6.4(2) and Proposition 6.6. ∎

**Proposition 8.6 (the remaining condition, three or more blocks).** For a request in block j and another block b, (O) is equivalent to each of the following.
1. **A cross statement:** w^h_j(x − e_b) ≥ w^h_j(x). This holds because w^h_b(x − e_j) − w^h_b(x) = (β_b(x_b)/β_j(x_j))(w^h_j(x − e_b) − w^h_j(x)).
2. **Submodularity of W_h:** W_h(x) + W_h(x − e_j − e_b) ≤ W_h(x − e_j) + W_h(x − e_b).
3. **An explicit inequality** (excluding the trivial case in which the request leaves j as the only active block):

   A_{jb} + Σ_{c ≠ j, b} (h_b − h_c) T_{jbc} ≥ 0, where:
   - A_{jb} = ∫ f_b (f_j − δ f_j') Π_{d ≠ b, j} G_d dt, with δ = h_j − h_b;
   - T_{jbc} = ∫ f_j f_b f_c Π_{d ≠ j, b, c} G_d dt, the density of a three-way tie.

**What is known about the explicit inequality.**
- **The first term is non-negative.** A_{jb} ≥ 0 always, by the argument of Theorem 8.4(2): f_j − δ f_j' = β_r[(1 + δβ_r)p_r − δβ_{r−1}p_{r−1}], and the weight f_b Π G_d satisfies the condition of Lemma 8.3(3).
- **The obstruction is the three-way tie term.** It vanishes whenever the relative values of all blocks other than j are equal, for example when all blocks other than j are isomorphic.

*Proof of 3.* Removing block b's top stage replaces G_b by G_b + f_b/β_b and f_b by f_b + f_b'/β_b. Insert this into Proposition 8.2(2) for w^h_j, then integrate the f_b' term by parts, using H_c = s + (h_j − h_c) f_j and H_c − H_b = (h_b − h_c) f_j. ∎

**Status of Conjecture 8.1** (see also §8.1 on necessity).
- **Proved:** for two blocks, and for (S) and aggregate (O) in general.
- **Open:** the cross condition 8.6(3) for three or more blocks, in configurations whose relative values differ among the non-requested blocks.

**Evidence for the open part.**
- **Exact rationals:** all 217,816 transitions of the 339 configurations of `../modular/results/dps_exact_verification.csv` satisfy it.
- **Floating point:** so do 516 extreme configurations (`verify_v2.py`).
- **The decomposition itself** was checked against direct computation to ten digits (`verify_v2.py`, part 4). There the three-way tie term took both signs and was dominated by A_{jb}.

### 8.1 Is monotonicity necessary? Uniqueness of the optimal policy and three equivalent formulations

**Span-respecting algorithms.** An online algorithm is **span-respecting** if, at every time, it holds a hyperplane containing the closure U of the current segment's requests. The clock-race algorithms of Sections 5 and 6 are span-respecting. For such an algorithm:
- **Only marginals matter.** Its cost is determined by its marginal distribution y_ν over hyperplanes ⊇ U_ν at each node ν of the history tree of new elements.
- **Movement cost.** Moving from y to y' costs at least the total variation distance TV(y, y') = Σ_H (y(H) − y'(H))^+, and an optimal coupling achieves it.
- **Excess.** When y' is supported on hyperplanes containing the requested element e, TV(y, y') ≥ y(H ∌ e), the miss mass. Equality holds exactly when y' ≥ y on every surviving hyperplane. Call the difference the **excess** of the step.

**The segment game with transport.** Let W*_h(x_0) be the value of the segment game played by span-respecting algorithms with exact transport and terminal values h. The online minimizes the expected total movement plus h_L; the oblivious adversary maximizes it. The game tree is finite, and the online's set of marginal plans is compact and convex with a convex payoff. So the infimum is attained, and by Sion's minimax theorem the adversary has an optimal mixed strategy.

**Lemma 8.7 (any optimal policy is the clock-race policy).**
1. **A lower bound:** W*_h(x) ≥ W_h(x) for every state x.
2. **The equality case:** if a span-respecting plan attains W_h(x_0) from x_0, then at every node ν reachable from x_0:
   - its marginal is u^h(x_ν), the clock-race hedge with block masses w^h(x_ν), spread uniformly over each block's hyperplanes;
   - every step has zero excess.

*Proof.*
1. **Lower bound.** Against the equalizing adversary 𝒜 of Theorem 6.2, every hyperplane through U misses with probability 1/B(x), whatever the online holds. So the expected miss mass along the segment is V(x_0), and E[h_L] = Σ_b P_b(x_0) h_b is fixed by 𝒜. The online's expected payoff is therefore W_h(x_0) + E[total excess] ≥ W_h(x_0).
2. **Equality forces zero excess and C(ν) = W_h(x_ν).** Suppose a plan attains W_h(x_0). Let C(ν) be its worst-case continuation value from ν, and E^ν its expected continuation against 𝒜, so C(ν) ≥ E^ν ≥ W_h(x_ν).
   - 𝒜 reaches every node with positive probability p_ν.
   - An adversary that follows 𝒜 and switches to a best response on reaching ν obtains E^{root} + p_ν (C(ν) − E^ν) ≤ C(root) = W_h(x_0) ≤ E^{root}.
   - Hence C(ν) = E^ν, every step has zero excess, and C(ν) = W_h(x_ν).
3. **The marginal is optimal in the stage game.** At ν, for every element e of a block i with x_i ≥ 1: y_ν(H ∌ e) + W_h(x_ν − e_i) ≤ C(ν) = W_h(x_ν). In other words, y_ν(H ∌ e) ≤ w^h_i a_i.
4. **The block masses are forced.** Averaging over the elements of E_i − U_i gives y_ν(block i) a_i ≤ w^h_i a_i. Both vectors sum to 1, so y_ν(block i) = w^h_i, and every e then attains equality.
5. **The distribution inside a block is forced.** Inside block i, the mass on hyperplanes through each point of the contraction N_i / U_i is the same constant. The point-hyperplane incidence matrix of a finite projective geometry of rank at least 2 is nonsingular; this includes non-Desarguesian planes, where AAᵀ = qI + J. So the mass is uniform over the block's hyperplanes. ∎

**Theorem 8.8 (necessity and three equivalent formulations).** Let N be modular with n ≥ 2 blocks and relative values h. The following are equivalent.
1. **(a) Monotonicity:** the clock-race hedge u^h is monotone at every transition (Conjecture 8.1 for N).
2. **(b) Optimal ratio:** some span-respecting online algorithm has competitive ratio 1 + g.
3. **(c) A potential function:** there exist a span-respecting algorithm and a bounded potential Φ on its states such that, for every request,

   E[movement cost] + E[Φ(next)] − Φ(current) ≤ (1 + g) · 1{the request starts a new segment}.

4. **(d) Value of the segment game:** W*_h(k − e_j) = W_h(k − e_j) = g + h_j for every block j.
5. **(e) A dual certificate:** in the linear program of (d), the equalizing adversary is an optimal dual solution, and a primal solution exists that satisfies complementary slackness with it. Because the equalizing adversary uses every edge of the history tree, complementary slackness means zero excess on every edge.

When these hold, u^h is the only span-respecting policy that attains W_h at every node. So no alternative optimal hedge exists to be found.

*Proof.*
- **(a) ⇒ (c).** Take Φ = W_h. Within a segment, a step costs exactly W_h(x) − W_h(x − e_i). At a boundary, 1 + Φ(k − e_L) − Φ(e_L) = 1 + g + h_L − h_L = 1 + g. By Theorem 6.3, |Φ| is bounded.
- **(c) ⇒ (b).** Sum over requests and use Proposition 2.3.
- **(d) ⇔ (a).** Lemma 8.7, together with Theorem 6.4(2) for the converse.
- **(d) ⇔ (e).** This is linear programming duality and complementary slackness.
- **(b) ⇒ (d), by contraposition.**
  1. **The gap.** Suppose W*_h(k − e_{j_0}) = g + h_{j_0} + γ with γ > 0. Let σ be an optimal adversary for the segment game from k − e_{j_0}.
  2. **The composite adversary.** It plays σ in segments that start in block j_0 and 𝒜 in all other segments.
  3. **The guarantee per segment.** A span-respecting algorithm holds the completed hyperplane deterministically at each boundary. So, conditional on the past, each segment from block j costs it at least 1 + g + h_j − E[h_{next}] + γ · 1{j = j_0}.
  4. **The starting blocks form a Markov chain.** From j ≠ j_0 it moves by P(j, ·), with P(j, j_0) > 0. From j_0 it moves by the fixed distribution that σ induces. So j_0 has positive long-run frequency φ.
  5. **Conclusion.** Telescoping, and using Proposition 2.3 and Theorem 6.3(2), the ratio is at least 1 + g + γφ > 1 + g, for every span-respecting algorithm. ∎

**What this answers.**
1. **Necessary as well as sufficient.** Within span-respecting algorithms, monotonicity of the clock-race hedge is necessary for ratio 1 + g, not merely sufficient.
2. **Not alternative routes.** A potential-function proof, an alternative optimal hedge and a primal-dual certificate are each equivalent to Conjecture 8.1, not substitutes for it. The optimal hedge is unique, so the conjecture can be settled only by proving or refuting monotonicity of u^h itself.

**Lemma 8.9 (hyperplanes suffice).** Every online algorithm A can be simulated by an algorithm A' that always holds a hyperplane, with cost(A') ≤ cost(A) + m on every request sequence.

*Proof.* A' holds a hyperplane H_t ⊇ F_t, where F_t is A's flat.
- **When A moves from F to F'.** If F' ⊆ H, A' stays put. Otherwise A' moves to a hyperplane containing F', at cost 1 (Lemma 2.2). In that case F' ⊄ F, so A's own move cost r(F') − r(F ∩ F') is at least 1.
- **Requests.** Every request A serves lies in F_t ⊆ H_t, so A' serves it too.
- **Initialization** costs at most m. ∎

**Problem 8.10.** Must an optimal hyperplane algorithm be span-respecting, up to o(OPT)?
- **What is known.** Theorem 4.1 shows that holding a hyperplane that omits an already-requested element is punished against insertion cycles, as far as misses are concerned.
- **What a yes would give.** A positive answer would make Theorem 8.8 an equivalence for all algorithms: R(N) = 1 + g if and only if Conjecture 8.1 holds for N.


**Other open problems.**
- **Problem 8.11.** Hypermodular but non-modular matroids of rank m + 1. Theorem 4.1 and Proposition 2.3 hold there; the block reduction does not.
- **Problem 8.12.** Ambient rank above m + 1, where hyperplanes no longer form a uniform metric.

## 9. What follows from existing theory, and what does not

**The framing.** On a modular N of rank m + 1, the online problem restricted to hyperplanes is a **metrical service system** (MSS, also called set chasing) on the uniform metric over the hyperplanes. The request for e is the set of hyperplanes containing e. Within a segment these request sets are nested.

**What follows from existing theory, up to translation:**
- **Generic uniform bounds.** On the uniform metric with n_H states, randomized metrical task systems have ratio between H_{n_H} and about 2H_{n_H} ([Borodin, Linial and Saks 1992](https://doi.org/10.1145/146585.146588) (not read in full)). This gives R = O(log n_H) = O(m log q_max). It is the right order for PG(m, q) with fixed q, but not the constant.
- **Different problems with similar names.**
  - *Matroid caching* ([Buchbinder, Chen and Naor 2014](https://doi.org/10.1007/978-3-662-44777-2_18) (not read in full)): the cache must be independent in a matroid, and a request needs the requested item itself. Here the cache is a flat and a request is served by its closure.
  - *Multistage matroid bases* ([Gupta, Talwar and Wieder 2014](https://doi.org/10.1007/978-3-662-43948-7_47) (not read in full)).
  - *Paging with request sets* ([Epstein, van Stee and Tamir 2007](https://doi.org/10.1007/s00224-007-9029-2) (not read in full)).
  - *Paging with heterogeneous cache slots* ([Chrobak et al. 2024](https://doi.org/10.1007/s00453-024-01270-z), arXiv 2206.05579; the full text was searched for matroids, subspaces and closure, and its laminar-family definitions were read). It treats laminar slot and page families. Its only exact randomized ratios are the classical paging values H_k and H_{N−1}, which it cites.
  - None of these treats closure-served requests or gives the exact ratios here.
- **Parametrized MSS.**
  - **Bubeck and Rabani** ([Bubeck and Rabani 2020](https://doi.org/10.4230/LIPIcs.APPROX/RANDOM.2020.54), arXiv 1904.03874; theorem statements read directly). Their Theorem 6: for metrical service systems on a uniform metric with m request types, the deterministic ratio is min{m, n} and the randomized ratio is Θ(min{m, log n}).
  - **Gan, Sun and Umboh** ([Gan, Sun and Umboh 2026](https://doi.org/10.4230/LIPIcs.APPROX/RANDOM.2026.11), arXiv 2607.07098; theorem statements read directly) treat weighted stars and HSTs.
  - **Why they are weaker here.** Both bounds are asymptotic and depend only on the number of request types, which here is the number of elements. Neither paper mentions matroids, subspaces or q-analogues.
- **The Boolean case is classical.** All-points N, which is paging with k = m and k + 1 pages, has ratio exactly H_m:
  - the lower bound is from [Fiat et al. 1991](https://doi.org/10.1016/0196-6774%2891%2990041-V) (arXiv cs/0205038; Sections 1 and 5 read directly). Its Theorem 4 uses a nemesis sequence against an algorithm that may re-place its distribution for free. That is the device behind our free re-placement game and Theorem 4.1. Our Theorem 6.2 replaces the nemesis with a fixed random adversary that equalizes every hyperplane;
  - H_k-competitive algorithms are in [McGeoch and Sleator 1991](https://doi.org/10.1007/BF01759073) (not read in full) and [Achlioptas, Chrobak and Noga 2000](https://doi.org/10.1016/S0304-3975%2898%2900116-9).
  - Corollary 6.5 recovers it.
- **What Achlioptas, Chrobak and Noga do.** They treat uniform paging with general n and prove that EQUITABLE is H_k-competitive, using work functions and lazy adversaries. They use no exponential clocks or continuous-time processes, and they do not treat structured or matroidal request families.
- **Standard tools used:**
  - Yao's principle;
  - i.i.d. adversaries;
  - average-cost optimality and Poisson equations for finite Markov chains ([Puterman 1994](https://doi.org/10.1002/9780470316887) (not read in full));
  - the work-function view of the offline optimum ([Koutsoupias and Papadimitriou 1995](https://doi.org/10.1145/210118.210128) (not read in full)).

**What does not follow, as far as we found:**
1. **The exact ratio H_m^{(q)}** on PG(m, q), and the reduction by incidence counting that covers non-Desarguesian planes (PAPER.md; Lemma 3.1).
2. **The closed form of the single-segment value** as a q-weighted race of clocks, and of its optimal hedge as a last-finisher probability (Theorem 5.1). For points only this is the classical "last page standing" argument. The q-weighted rates and the heterogeneous blocks are not in the papers above.
3. **The monotonicity of the single-segment hedge** for heterogeneous blocks (Theorem 5.2). It is what makes the free game exact.
4. **The forced-start phenomenon.** The ratio of a heterogeneous direct sum is a long-run average over a block chain, strictly below the best single-segment value in general (Theorem 6.2, Example 7.1).
5. **The equalizing adversary** of Theorem 6.2, which makes every hyperplane equally likely to miss and so cannot steer the chain.
6. **The invariant and the non-negativity** of the long-run hedge (Theorem 6.3), the tie-Laplacian form of the hedge (Proposition 8.2), and the two-block theorem (Corollary 8.5).
7. **The bracket** 1 + g ≤ R ≤ 1 + μ, and the exact rational ratios.

**The extent of the search.** The novelty search used OpenAlex and web queries on metrical service systems, uniform metrics, nested requests, subspace and matroid caching, and q-analogues in competitive analysis. It is not exhaustive.
- **Original text read directly:** Fiat et al. (Sections 1 and 5); the theorem statements of Bubeck and Rabani and of Gan, Sun and Umboh; the relevant parts of Chrobak et al.
- **Known only through an automated summary of its full text:** Achlioptas, Chrobak and Noga. Its host was not reachable from the computing environment, so its arguments still need to be read in the original.
- **Read only in abstract:** the others.

Before submission, an expert in online algorithms should check items 2 and 5 against the randomized paging and MSS literature. Those two are the most likely to have unrecorded precedents.

### 9.1 The general tools behind the proofs, and their sources

None of the following is claimed as new; each places a step of the proofs in known mathematics. `GENERALITY.md` gives the assessment that led to this section.

1. **The exponential Stein identity.** Let F be a vector of independent finishing times, each a sum of independent exponential stages, and let Δ_b remove block b's top stage, of rate β_b. Then for every φ absolutely continuous in coordinate b,

   β_b Δ_b E[φ(F)] = E[∂_b φ(F)].

   *Proof.* Write F = F' + τ e_b and integrate by parts in τ. ∎

   With φ = max, this gives Theorem 5.1(3). The coupling form of the same identity underlies Lemma 6.3a and Proposition 8.2.
2. **The Williams-Daly-Zachary theorem.** With G_x(θ) = E[max_c(F_c(x) + θ_c)], the gradient ∇G_x is the vector of argmax probabilities, and the Hessian ∇²G_x is the Laplacian of the two-way tie densities κ_{bc} ([Williams 1977](https://doi.org/10.1068/a090285); [Sørensen and Fosgerau 2022](https://doi.org/10.1016/j.jmateco.2021.102629); not read in full). Proposition 8.2 therefore reads:
   - W_h(x) = G_x(0) − 1 + ⟨h, ∇G_x(0)⟩;
   - w^h(x) = ∇G_x(0) + ∇²G_x(0) h.

   The long-run hedge is the first-order expansion, in h, of the shifted choice probabilities.
3. **Submodularity of the maximum.** max is submodular on ℝⁿ. So V(x) + 1 = E[max F(x)] has the cross property under stage removals pathwise, which gives the other-block half of Theorem 5.2.
   - **What breaks for W_h.** Proposition 8.6's three-way tie term is the failure of the same property for the label term E[h_{argmax F}].
   - **When it vanishes.** It vanishes when h is constant on the non-requested blocks.
4. **Linear programs over histories.** Formulating randomized online algorithms as linear programs over request histories, and reading lower bounds from the dual, follows Lund and Reingold (SODA 1994; not read). Our segment LP (Section 8.1) is an instance of that approach.
5. **The scope of the proofs.** Sections 3 to 6 use only the following structure:
   - **Product structure:** alive states split into components, with n_b(r) alive states at residual r and n_b(0) = 0.
   - **Uniform kills:** each request in component i kills exactly n_i(r) − n_i(r − 1) of them and none elsewhere.
   - **Segments:** OPT pays one per segment, and the metric is uniform. Theorem 6.3 also needs kill fractions that do not increase.

   Section 8 uses the q-structure of projective geometries. We know of no uniform-kill families beyond points and projective geometries, and we claim no results beyond modular matroids.


## Appendix A. Computational certificates

| Statement | Kind | Reproduced by |
|---|---|---|
| R = 1 + g for 339 configurations: monotone long-run hedge, exact rationals, 64,245 states, 217,816 transitions | Computer-assisted proof (Theorem 6.4(2)) | `../modular/modular_reproduce.py` |
| Pair identity of Theorem 6.3 and its invariant, on 327 multi-block configurations: identity error 0, minimum slack 0.1679 | Check of a proved theorem | `verify_v2.py` |
| Example 7.1 | Check of a hand computation | `verify_v2.py` |
| No violation of Conjecture 8.1 in 516 extreme configurations | Floating-point evidence only | `verify_v2.py` |
| The decomposition of Proposition 8.6(3) against direct computation, in four states | Check of a proved identity | `verify_v2.py` (part 4) |
| V agrees with every exact history-tree value of STRUCTURE.md, to the recorded precision | Consistency check | `../modular/modular_reproduce.py` |
