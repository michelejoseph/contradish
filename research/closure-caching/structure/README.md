# Closure, packing and adaptation (working note, 2026-12-24; published openly 2026-12-26)

This work is offline and made no model calls or paid calls.
- Mathematical treatment: `STRUCTURE.md`.
- Solver: `struct_lp.py`, using numpy and scipy (HiGHS).
- Tables: `results/S1` to `results/S3`.
- The standalone paper `../exact-ratio/PAPER.md` is unchanged.

## Answers

1. **Inverse packing sums along a single chain are not the ratio.** In 50 of 61 computations the exact ratio lies strictly between the minimum and maximum chain sums.
   - **The dynamic packing value V is a proved lower bound.** It is a dynamic program over flats whose stage game is the fractional cocircuit packing LP, and it lets the adversary make zero-cost steering moves.
   - **An upper bound is proved under a monotone-hedge condition.** Under that condition the two bounds coincide, so the value is exact.
   - **Exact in every case computed.** V equalled the exact game value (a history-tree LP) in all 61 computations, to 4 × 10⁻¹⁶.
   - **Conjecture:** equality holds for every modular geometry.
2. **The extra structure needed is dynamic.** It is the order in which contractions can be reached, equivalently whether optimal hedges are monotone along covers.
   - **Same chain profiles, different ratios:** L_6 ⊕ PG(2,2) against U_{1,1} ⊕ L_3 ⊕ L_6 (2.4290 against 2.4145).
   - **Different packing numbers, same ratio:** PG(2,2) ⊕ U_{1,1} against PG(3,2).
3. **Direct sums, proved.** For t copies of PG(k−1, q), R = Θ(k + log t), with explicit bounds max(H_m, H_k^{(q)}) ≤ R ≤ 1 + ln(t[k]_q).
   - **Every growth rate between log m and m is realizable.** The proof replaces the earlier numerical fits.
   - **Conjectured closed form at rank 4:** (9q² + 10q + 3)/(2(q+1)(2q+1)) for lines. It matched all 14 computed cases but is not proved.
4. **Graphic matroids beyond K_n at corank 1: not resolved.**
   - **Negative result:** the isolation mechanism fails on stars, where it drops the whole cache.
   - **The repaired variant also fails,** with unbounded move costs on theta graphs.
   - **The obstacle** is non-hypermodularity.
5. **Inference against adaptation (proved: quotient monotonicity).** Exploiting more sound closure never increases the optimal cost or any online algorithm's cost, and never decreases the number of queries answerable without acquisition. Storage, acquisition cost and the request sequence are held fixed.
   - **No trade-off in absolute terms.**
   - **The competitive ratio can move either way.** It rises from Boolean to projective, and falls to 1 under truncation.
6. **Inference capacity can rise at no relative cost.** PG(3,2) answers 15 queries and PG(2,2) ⊕ point answers 8, at the same ratio.
7. **Representation learning.** Updating closure along quotients is acquisition-free and monotone on every sequence (proved). The costs of computation and of certifying a dependency are identified but not modelled.
8. **Lower bound connecting compression, reuse and responsiveness (proved; T6.2).** If each stored dimension multiplies the answerable-query universe by a leverage factor λ, every online algorithm pays at least 1 − 1/λ per dimension relative to the offline optimum.
   - **For PG(m, q),** λ = q exactly at every level.
   - **The upper companion** is 1 + ln(number of hyperplanes through a point).

**The law, as far as it is proved.** Richer sound closure lowers absolute cost and raises the value of foresight. In modular geometries, the premium is governed by inferential leverage, and the ratio is given exactly (conjecturally) by the dynamic cocircuit-packing value. This is a law about one model, closure caching. It is not established for intelligence in general.

## Corrections to earlier notes

- **Hypothesis of the offline formula and the uniform-metric reduction.** `../geometry/PROOFS.md` states these for modular matroids. They need only hypermodularity (every pair of hyperplanes meets in corank 2). That file is left as committed; this note supersedes it on this point.

## Prior-art review

**Read through a fetch tool's account of the full text:**
- **Bubeck, Coester and Rabani, on parametrized metrical service systems.** For uniform metrics: deterministic ratio min{m, n} and randomized Θ(min{m, log n}). There is no structured request family and no exact ratio.
- **Fiat et al. 1991.** The H_k lower bound tracks the algorithm's distribution, with OPT paying 1 per phase. There is no set-system or subspace generalization.

**Terminology verified through search excerpts:**
- quotient as a rank-difference inequality, or as every flat being a flat of the larger matroid;
- strong maps;
- hypermodular matroids, and deletions of projective geometries that preserve the property;
- the coordinatization of modular matroids;
- modular rank-3 restrictions;
- Kantor's conjecture on pairwise-modular hyperplanes.

**From abstracts only:**
- non-linear paging (Doron-Arad and Naor), where the full model was not read;
- matroid caching;
- multistage matroid maintenance.

**Not found:** closure (span-hit) caching, the dynamic packing value, or quotient monotonicity for online caching. That absence is not verified.
