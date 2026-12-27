# Closure caching: randomized complexity and follow-up questions (working note, 2026-12-24; published openly 2026-12-26)

This work is offline, uses numpy only, and made no model calls or paid calls.
- Proofs: `PROOFS.md`.
- Code: `prim_experiments.py` (Parts 3 to 5).
- Tables: `results/P3` to `results/P5`.

## Results

1. **The proposed randomized lower bound is correct.** Every step checks out against the original model:
   - the state is a subspace, so basis recombination is free;
   - cost is the dimension acquired, and dropping is free;
   - offline moves are arbitrary;
   - the adversary is oblivious.

   So the randomized ratio is at least m(1 − 1/q) and, with the deterministic upper bound m, Θ(m) even over F₂.
2. **Sharpened to m − (m−1)/q**, which is (m+1)/2 over F₂. The construction draws each phase's first request from a fresh direction in a larger ambient space.
   - Reaching m for fixed q is open. No construction in the natural family of overlapping phases exceeds m − (m−1)/q.
   - The bound tends to m as q grows. Combined with the paging embedding, the lower bound is max(m − (m−1)/q, H_m).
3. **Matroid version.**
   - **Deterministic:** the ratio is exactly m in every matroid of rank greater than m, achieved by FIFO-basis.
   - **Randomized:** it depends on the matroid. Uniform matroids give Θ(log m), since closure caching is then ordinary paging. Any matroid containing a projective geometry PG(m, q) gives Ω(m).
   - Graphic matroids are open.
4. **Span-aware LRU.**
   - **FIFO-basis (no refresh on hits) is m-competitive**, with a proof. This is the "basis-LRU" of the previous note, which was in fact FIFO.
   - **LRU that refreshes on hits is not competitive at all.** A computer-verified periodic counterexample (m = 3, F₂⁴) has it missing twice per cycle forever inside one fixed 3-dimensional subspace, while OPT pays 5 in total. Refreshing by representation protects vectors outside the subspace whose sum lies inside it.
5. **Predictions.** Following the predicted optimum, with one-dimension repairs, costs at most OPT + 4η, where η is the number of mispredicted requests. The bound held in 320 of 320 exact checks. Combining with FIFO-basis by doubling gives O(min(OPT + η, m·OPT)) + O(m log OPT).
6. **Known special case?**
   - It is a metrical service system on the flats, the Grassmann graph when the dimension is fixed, with star-shaped request sets. General MSS results do not imply these bounds.
   - It contradicts, as a natural example, the stated intuition that randomized ratios for MTS problems are polylogarithmic in the deterministic ones.
   - No prior paper found on span-hit caching. That absence is not verified.
7. **Applications** were not investigated, because novelty is not established.

## Failures and open questions

- **The randomized upper bound** below m is unknown.
- **Sharpening to m** for fixed q is unresolved.
- **Graphic matroids:** the randomized ratio is open.
- **A competitive refresh rule for LRU** is open.
- **The η-dependence for predictions** has no lower bound.
- **One simulation cell** dipped below the bound within noise (2.64 against 2.667). A rerun with 1,500 phases gave 2.726.
