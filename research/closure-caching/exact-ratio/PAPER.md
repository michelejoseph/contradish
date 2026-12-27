# Closure caching and the q-harmonic numbers

**Draft, 2026-12-24; published openly 2026-12-26.** Michele Joseph. The exact-ratio proof was proposed by the author and verified independently (Appendix A). Novelty status: Section 7.

## Abstract

**The problem.** Closure caching is a variant of paging. The cache is a flat of rank at most m in a matroid (for example, a subspace of dimension at most m). A request is served whenever the requested element lies in the cache's closure. Changing the cache costs the rank acquired.

**Results.**
- **Deterministic.** The competitive ratio is exactly m in every matroid of rank greater than m.
- **Randomized, against an oblivious adversary, in the projective geometry PG(m, q).** That is, the vector space F_q^{m+1} with cache dimension m. The optimal ratio is exactly the q-harmonic number

  H_m^{(q)} = Σ_{j=1}^{m} q^{j−1}/[j]_q,  where [j]_q = 1 + q + ... + q^{j−1}.

- **The limit q → 1** gives H_m, the classical exact ratio for paging with k = m and k + 1 pages. Closure caching over a field is therefore the q-analogue of that problem.
- **Growth.** For fixed q ≥ 2, H_m^{(q)} = (1 − 1/q)(m + Σ_{j≤m} 1/(q^j − 1)) grows linearly in m. Randomization gains at most a constant factor over determinism, in contrast with ordinary paging.

We also give:
- a lower bound of H_m^{(q)} in every ambient dimension;
- the exact offline optimum;
- a proof that LRU which refreshes recency on hits is not competitive;
- a bound for predictions;
- exhaustive computer verification.

## 1. Model

**Definitions.**
- M is a matroid with rank function r and closure cl.
- A **state** is a flat F with r(F) ≤ m.
- A **request** is an element e. It is served if e ∈ F.
- **Moving** from F to F' costs r(F') − r(F ∩ F'). Moves are allowed at any time.
- Every algorithm, including OPT, starts from cl(∅).

**Competitiveness.** An algorithm A is c-competitive if E[A(σ)] ≤ c·OPT(σ) + b for every sequence σ, where the constant b does not depend on σ. Randomized algorithms are compared against an oblivious adversary.

**Fact 1.** If e ∉ F, then serving e costs at least 1: any F' with e ∈ F' satisfies F' ⊄ F, so r(F') > r(F ∩ F').

**Greedy segments.** Partition σ into maximal consecutive segments whose closure has rank at most m. Write S_k for the closure of segment k and s(σ) for the number of segments.

## 2. Offline optimum

**Proposition 1.** s(σ) − 1 ≤ OPT(σ) ≤ s(σ) − 1 + m.

- **Lower bound.** For each k < s, consider the window from the second request of segment k to the first request of segment k + 1. OPT's flat at the window's start contains segment k's first request. The window together with that request has rank m + 1, so OPT acquires at least once inside the window (Fact 1). The windows are disjoint.
- **Upper bound, in PG(m, q).** Hold a hyperplane H_k ⊇ S_k during segment k. Distinct hyperplanes meet in rank m − 1, so each change costs 1. Initialization costs at most m.

**Observation (exact formula, verified computationally).** In ambient dimension m + 1, OPT(σ) = r(S_1) + s(σ) − 1. It held on all 2,176,647 sequences of Appendix A. Only the bounds of Proposition 1 are used below.

## 3. Deterministic ratio

**Theorem 1.** For every matroid of rank greater than m, the optimal deterministic ratio is m.

- **Lower bound.** Take m + 1 independent elements. Every rank-m flat contains at most m of them, so this contains paging with m + 1 pages and cache m.
- **Upper bound (FIFO-basis).**
  - **The algorithm.** Keep the last m inserted elements C and hold cl(C). On a miss, insert the element and evict the oldest. Each miss costs at most 1, since cl(C ∖ x) ⊆ cl C ∩ cl C'.
  - **At most m misses per segment.** Within a segment, the j-th miss r_j (j ≤ m) is not in cl(r_1..r_{j−1}), because those elements are still cached. So r_1..r_m are independent and span the segment's closure, and no further miss is possible.
  - **Total.** FIFO ≤ m·s ≤ m(OPT + 1).

## 4. The exact randomized ratio in PG(m, q)

Let V = F_q^{m+1}.

### Theorem 2 (upper bound)

The following algorithm has cost at most H_m^{(q)}·s(σ) + m − 1 on every σ.

**Algorithm RH (random hyperplane).**
- Maintain U, the closure of the current segment's requests so far, and a hyperplane W ⊇ U that is uniformly distributed among the hyperplanes containing U, given the past.
- **Hit:** keep W.
- **Miss inside the segment:** resample W uniformly among hyperplanes containing U + e.
- **Segment boundary:** start again with U = cl(e).

**Proof.**
1. **Hyperplanes containing a flat.** Those containing a rank-i flat U correspond to hyperplanes of V/U, so there are [m + 1 − i]_q of them.
2. **Miss probability.** For e ∉ U with r(U + e) ≤ m, the probability of a miss is
   1 − [m − i]_q/[m + 1 − i]_q = q^{m−i}/[m + 1 − i]_q.
3. **Uniformity is preserved.** Conditional on a hit, W is uniform among the hyperplanes containing U + e, so the invariant survives.
4. **Each miss costs exactly 1,** because the two hyperplanes involved are distinct.
5. **The boundary.** At a segment boundary (r(U) = m and e ∉ U), W = U, so the miss is certain. That is the j = 1 term below.
6. **A complete segment** passes through ranks 1..m. Its expected cost is
   1 + Σ_{i=1}^{m−1} q^{m−i}/[m + 1 − i]_q = Σ_{j=1}^{m} q^{j−1}/[j]_q = H_m^{(q)}.
7. **The first segment** costs m for initialization in place of the boundary 1, adding m − 1. ∎

**Corollary.** RH is H_m^{(q)}-competitive, since E[RH] ≤ H_m^{(q)}(OPT + 1) + m − 1.

### Theorem 3 (lower bound)

No randomized online algorithm is better than H_m^{(q)}-competitive, in any ambient dimension N ≥ m + 1.

**Proof.**
1. **The distribution.** Requests are i.i.d. uniform nonzero vectors of a fixed (m+1)-dimensional subspace.
2. **Online cost.** Whatever flat W the algorithm holds, W meets that subspace in dimension at most m. So a miss has probability at least
   p = (q^{m+1} − q^m)/(q^{m+1} − 1),
   and E[A] ≥ pT (Fact 1).
3. **The renewal structure.** The greedy segment process regenerates at each segment's first request. The expected gap between consecutive segment starts is
   L = Σ_{i=1}^{m} (q^{m+1} − 1)/(q^{m+1} − q^i),
   the sum of the geometric waiting times at ranks 1..m.
4. **Offline cost.** By the elementary renewal theorem, E[s(T)]/T → 1/L. Proposition 1 then gives E[OPT]/T → 1/L.
5. **The ratio.** Yao's principle gives a ratio of at least pL. And pL = Σ_i (q − 1)q^{m−i}/(q^{m+1−i} − 1) = H_m^{(q)}. ∎

**Theorem 4.** The randomized ratio of closure caching in F_q^{m+1} is exactly H_m^{(q)}. The same holds in any projective geometry of rank m + 1 ≥ 3 of order q, including non-Desarguesian planes, because the proofs use only incidence counts. In the Boolean lattice (q = 1, paging with k = m and k + 1 pages) it is H_m.

### Uniform-metric view

In ambient dimension m + 1, the hyperplane states form a uniform metric: any two distinct hyperplanes are at distance 1. The request for e is the set of hyperplanes through e, which is a hyperplane of the dual geometry.

Closure caching is therefore the uniform metrical service system whose request sets are the hyperplanes of PG(m, q). Paging with k = n − 1 is the same system with the hyperplanes of the Boolean lattice, the co-singletons.

## 5. Other results

- **Ambient dimension above m + 1.** The ratio lies between H_m^{(q)} (Theorem 3) and m (Theorem 1).
  - **Conjecture:** the ratio is H_m^{(q)} for every ambient dimension, as H_k is for paging with any number of pages.
  - **Evidence.** I.i.d. requests in dimensions m + 2 and m + 3 give lower bounds of 1.48, 1.38, 1.90 and 1.51, all below the corresponding H_m^{(q)} (Appendix A). A fresh-direction construction gives m − (m−1)/q, also below.
  - The segment analysis of RH does not extend, because OPT may pay up to m per segment there.
- **Matroids.**
  - **PG restrictions.** If M contains a PG(m, q) restriction, the randomized ratio is at least H_m^{(q)}. The proof of Theorem 3 uses only the restriction: online hits depend on W ∩ E', OPT's moves cost at most 1, and the counts are the projective ones.
  - **Uniform matroids** give exactly paging: H_m.
  - **Graphic matroids M(K_{m+2}).** The i.i.d. lower bound computed with exact OPT is 1.49, 1.79, 1.95, 2.12 for m = 2..5, tracking H_m (1.50, 1.83, 2.08, 2.28).
  - **Conjecture:** the randomized ratio is Θ(log m) for matroid classes without projective-geometry restrictions of unbounded rank, and Θ(m) otherwise. This would parallel the growth-rate classification of minor-closed classes.
  - **In non-modular lattices** two hyperplanes can meet in rank below m − 1, so RH's transitions can cost more than 1 and the exact formula does not transfer.
- **LRU.** LRU that refreshes recency on hits, by representation, is not competitive. In a periodic counterexample (m = 3, F₂⁴), elements outside the working subspace whose sum lies inside it are refreshed forever. Its cost grows without bound while OPT stays at 5.
- **Predictions.** Following the predicted optimum, with one-dimension repairs, costs at most OPT + 4η, where η is the number of mispredicted requests. Doubling with FIFO-basis gives robustness.

## 6. Verification (Appendix A summary)

- **Exhaustive search,** with exact dynamic-programming optima over all flats:
  - all 960,799 sequences of length at most 7 over F₂³ (m = 2);
  - all 402,233 sequences of length at most 5 over the 13 points of PG(2, 3);
  - all 813,615 sequences of length at most 5 over F₂⁴ (m = 3).

  The three statements checked (Proposition 1's bounds and E[RH] ≤ H_m^{(q)}·s + m − 1 for the exact expectation of RH) had zero violations. The exact-OPT observation held in every case.
- **Identity.** pL = H_m^{(q)} holds exactly in rational arithmetic for m ≤ 12 and q ∈ {2, 3, 4, 5, 7, 8, 9}. The q = 1 case equals H_m.
- **Renewal.** For PG(2, 2), PG(3, 2) and PG(2, 3), measured OPT per request (0.349, 0.248, 0.410) approaches 1/L (0.343, 0.238, 0.396). The excess is initialization over finite horizons.

## 7. Relation to prior work and novelty status

- **The q = 1 case is classical** (Fiat, Karp, Luby, McGeoch, Sleator and Young 1991): marking is H_k-competitive for k = n − 1, with a lower bound of H_k from i.i.d. requests. Theorems 2 and 3 are its q-analogue. RH is the random-survivor strategy for uniform metrical service systems, specialized to hyperplane request sets.
- **Metrical service systems.** Results on width do not apply, because the request sets here have [m]_q elements. Bubeck, Coester and Rabani already report uniform-metric settings where deterministic algorithms are essentially as powerful as randomized ones, so closure caching is not the first such example.
- **Matroid caching, non-linear paging and multistage matroid maintenance** lack free hits inside the closure.
- **No source found** states closure caching or the q-harmonic exact ratio. That absence is not verified, so novelty is not established.

## 8. Open problems

1. The exact ratio for ambient dimension above m + 1.
2. Graphic and other non-projective matroids.
3. A competitive refresh rule for LRU.
4. Lower bounds for prediction error.
5. Whether the exact offline formula OPT = r(S_1) + s − 1 holds in every ambient dimension. A proof is needed.
