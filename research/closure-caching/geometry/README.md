# The geometry of closure caching (working note, 2026-12-24; published openly 2026-12-26)

This work is offline, uses numpy only, and made no model calls or paid calls.
- Proofs: `PROOFS.md`.
- Tables: `results/Q1` to `results/Q3`.
- The standalone paper in `../exact-ratio/PAPER.md` is preserved unchanged.

## Answers

1. **R\* in arbitrary ambient dimension: neither proved nor disproved.**
   - **Proved:** (1 − 1/q)m ≤ H_m^{(q)} ≤ ratio ≤ m for every ambient dimension, so ratio/m → 1 as q → ∞.
   - **Supporting the conjecture:** every construction found stays at or below H_m^{(q)}, and the q = 1 analogue (paging) is known to hold for any number of pages.
   - **What blocks the proof:** the obstacle is identified in PROOFS Section F.
2. **Graphic matroids at corank 1 (K_n, cache rank n − 2): Θ(log m), proved.**
   - **Bounds:** H_m ≤ ratio ≤ 3 ln n + O(1).
   - **The mechanism:** isolate one random component; graphic matroids have small cocircuits (stars).
   - **Algorithm choice matters:** the uniform-hyperplane algorithm is linear on the same matroids.
   - **Open:** general graphs, and smaller caches.
3. **The dichotomy conjecture.**
   - **The direction "contains all PG(m, q) ⇒ linear" is true.**
   - **The family-level version is refuted.** Direct sums of √m copies of PG(√m − 1, q) contain projective geometries of unbounded rank, yet their computed ratios fall strictly between H_m and R*. There are intermediate regimes.
   - **Restrictions, not minors, are what matter.**
   - **The converse is open.**
4. **The structural parameter.**
   - **For modular geometries of rank m + 1,** each level costs at least 1/κ*. Here κ* is the fractional cocircuit packing number of the contraction, which by LP duality is the reciprocal of the best achievable miss probability.
   - **Values:** bounded for projective geometries (linear regime); growing like the residual rank for Boolean lattices and complete graphs (logarithmic regime); additive over direct sums (intermediate regimes).
   - **Tightness:** exact for flag-transitive geometries, and within about 3% of an explicit algorithm on all direct sums computed.
   - **Not proved:** that it is exact in general.
5. **Paging and projective caching as endpoints: yes, Theorem C1.** One formula, Σ q^{j−1}/[j]_q, holds for every modular rank-(m + 1) geometry whose flat sizes and hyperplane counts are q-analogues. That covers the Boolean lattice (q = 1) and all projective geometries, non-Desarguesian planes included.
6. **The exact offline formula** OPT = r(S_1) + s − 1.
   - **The lower bound holds in every matroid,** with a proof.
   - **Equality holds for modular matroids of rank m + 1,** with a proof.
   - **Equality fails** in K_4 (OPT 4 against 3) and in ambient dimension m + 2 (OPT 6 against 5), with explicit sequences.
7. **Novelty.**
   - **Read in full,** through a fetch tool's account of the full text:
     - Bubeck, Coester and Rabani on uniform metrical service systems: Θ(min{m, log n}) bounds, no structured request sets and no exact ratios.
     - Fiat et al. 1991: no set-system or subspace generalization.
   - **Not implied by either:** the exact q-harmonic ratio and the matroid results. They are also absent from my searches.
   - **Not exhaustive:** matroid caching and geometric online algorithms were reviewed from abstracts only.

## Not yet complete

- **Growth-constant fits** for direct sums (fixed k up to t = 64, and the k = t family up to m + 1 = 100). The run did not report back. Values up to m = 63 are in `Q2_direct_sums_regimes.csv`.

## For compression-aware intelligence (only what the mathematics supports)

The same set of facts, stored under different closure structures, has provably different worst-case online costs relative to the best offline schedule:
- facts treated as independent items behave like paging (logarithmic);
- facts closed under linear inference over a finite field behave linearly, with ratio about m(1 − 1/q);
- the controlling quantity is how large the smallest "refutations" (cocircuits) are compared with what remains.

This is a statement about competitive ratios, not absolute cost. Richer closure gives more free hits to every algorithm, OPT included. I have not shown any practical AI-memory consequence.
