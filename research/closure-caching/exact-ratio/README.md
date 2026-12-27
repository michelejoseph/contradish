# Exact randomized ratio for closure caching: verification and paper draft (working note, 2026-12-24; published openly 2026-12-26)

This work is offline, uses numpy only, and made no model calls or paid calls.
- Paper draft: `PAPER.md`.
- Code: `prim_experiments.py` Part 6, with the drivers in this folder.
- Tables: `results/P6` to `results/P9`.

## Verdict on the proposed proof

**Correct, with one gap in the stated justification.** The ratio equals

Σ_{j=1}^m q^{j−1}/[j]_q,

a q-analogue of the harmonic number. As q → 1 it becomes H_m, the classical exact answer for paging with k = m and k + 1 pages. So in ambient dimension m + 1, closure caching is exactly the q-analogue of that case.

**Checked against the acquisition model:**
- **Hyperplane caches** are allowed (rank m), and changing between distinct hyperplanes costs exactly 1 because they meet in rank m − 1.
- **Initialization** costs m from the empty flat for the algorithm. That adds m − 1 to the bound, which the competitive ratio absorbs.
- **The segment boundary miss** is certain, because the cache equals U at that point.
- **The renewal argument** is valid: the greedy segment process regenerates at each segment's first request.
- **Offline: the stated reason is not enough.** "Maximal segmentation minimizes the number of segments" does not by itself bound OPT. What the bound needs is the window argument OPT ≥ s − 1, from Proposition 1 of the paper. With it, the conclusion holds.

**Independent checks:**
- **Zero violations** of the bounds in 2,176,647 exhaustively enumerated sequences, over F₂³, PG(2, 3) and F₂⁴, using exact offline optima.
- **The identity pL = R\*** holds exactly in rational arithmetic.
- **The exact offline formula** OPT = r(first segment) + (#segments − 1) held in every case. It is observed, not proved.

## Follow-up questions

1. **Arbitrary ambient dimension.** The ratio lies between H_m^{(q)} (a proved lower bound, valid in every dimension) and m.
   - **Conjecture:** it equals H_m^{(q)}, as in paging.
   - **Evidence:** i.i.d. requests in higher dimensions give smaller lower bounds, and so does the fresh-direction construction.
   - **Why it is open:** RH's segment analysis does not extend.
2. **Projective geometries and other geometric lattices.**
   - **The exact formula holds** for every projective geometry of order q, including non-Desarguesian planes, and for the Boolean lattice (q = 1).
   - **It does not transfer to non-modular lattices,** where hyperplane changes can cost more than 1.
3. **Which matroids are logarithmic and which linear?**
   - **Linear:** any matroid with a PG(m, q) restriction.
   - **Logarithmic:** uniform matroids, which are paging.
   - **Graphic matroids:** the i.i.d. bound tracks H_m (2.12 against H₅ = 2.28 at m = 5).
   - **Conjecture:** a dichotomy according to whether a class contains projective geometries of unbounded rank. Not proved.
4. **Uniform metric MSS literature.**
   - **Equivalence.** In ambient dimension m + 1, closure caching is the uniform metrical service system whose request sets are the hyperplanes of PG(m, q).
   - **Known q = 1 case.** The paging bounds, marking and H_k, from Fiat et al. 1991.
   - **Not new on its own:** the algorithm is the classical random-survivor strategy.
   - **No theorem found** that states the q-analogue.
   - **Correction to the last note:** Bubeck, Coester and Rabani already report uniform-metric MSS settings where randomization gives essentially no gain. Closure caching is therefore not the first counterexample to the polylogarithmic intuition.
5. **Paper.** A standalone draft is in `PAPER.md`. Novelty is still unverified, so it is marked as a draft with that status, and no submission is implied.
6. **Applications to AI memory** were not investigated, because novelty is not established.
