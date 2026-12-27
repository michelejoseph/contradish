# Closure caching: randomized lower bound, matroid version, LRU, predictions (working note, 2026-12-24; published openly 2026-12-26)

## The model (unchanged from the earlier note)

- **Space:** a vector space over F_q (later, a matroid M).
- **State:** a flat F with rank at most m. In the vector-space case this is a subspace. No basis is stored: the state is the subspace itself, so recombining the representation is free.
- **Requests:** elements e (or subspaces R). A request is served when e ∈ F.
- **Movement cost:** moving from F to F' costs r(F') − r(F ∩ F'), the rank acquired. Dropping costs nothing, and moves are allowed at any time.
- **OPT** is the offline optimum under the same costs, computed exactly by dynamic programming in the checks.
- **Requests not in F:** any algorithm whose flat does not contain the current request must pay at least 1 before serving it, because F' ⊄ F.

## 1. Verification of the proposed randomized lower bound

**Statement.** In the ambient space F_q^{m+1}, each phase draws a uniform hyperplane H together with a uniform ordered basis of H, and requests that basis.

**Each step checked against the model:**

1. **The joint law of a phase's m requests** is uniform over linearly independent m-tuples. Every independent m-tuple spans exactly one hyperplane, and every hyperplane has the same number of ordered bases.

   It follows that, given the previous requests b_1..b_i with span U (dimension i < m), the next request is uniform on V \ U. Any vector outside U extends to an independent m-tuple, and the number of extensions depends only on dimensions. Phases are independent, so history from earlier phases carries no information. **Correct.**

2. **The hit probability.** For any flat W the online algorithm holds at request time, chosen from the history only (the adversary is oblivious):

   Pr(hit) = (q^{dim W} − q^{dim(W∩U)}) / (q^{m+1} − q^i).

   - With dim W = m: dim(W ∩ U) ≥ m + i − (m+1) = i − 1, so Pr(hit) ≤ (q^m − q^{i−1}) / (q(q^m − q^{i−1})) = 1/q.
   - With dim W = w < m: the numerator is q^w(1 − q^{i−m−1}) or less, which is smaller still.
   - With i = 0: Pr(hit) = (q^m − 1)/(q^{m+1} − 1) < 1/q.

   **Correct.**

3. **Online cost.** Each miss costs at least 1 under the acquisition model. Moving before a request costs at least 0, so counting misses gives a valid lower bound. Hence E[online cost per phase] ≥ m(1 − 1/q). **Correct.**

4. **Offline cost.** OPT holds H_p exactly (rank m is allowed). It moves to H_{p+1} at the first request of the phase, paying m − dim(H_p ∩ H_{p+1}), which is at most 1 because distinct hyperplanes meet in dimension m − 1. Initialization costs m. So OPT ≤ m + (P − 1) over P phases. **Correct.**

5. **Conclusion.** By Yao's principle the randomized competitive ratio against an oblivious adversary is at least m(1 − 1/q) − o(1) as P → ∞. With the deterministic upper bound m (Section 3), the randomized ratio is Θ(m) for every fixed q, including q = 2. **Correct.**

**Simulation (P3).** 150 phases each, three online algorithms (FIFO-basis, phase-span, random flat), q ∈ {2, 3} and m ∈ {2, 3, 4, 6}.
- Every cost per phase was at or above m(1 − 1/q), with one exception within sampling noise: q = 3, m = 4, random flat gave 2.64 against 2.667.
- Rerun with 1,500 phases, that cell gave 2.726, above the bound.

## 2. A sharpened lower bound: m − (m−1)/q

**Construction.** Take the ambient F_q^N with N > m + 1.
- Phase p + 1 sets H_{p+1} = K + ⟨v⟩, where K is a uniform hyperplane of H_p and v is uniform outside H_p.
- The requests are v first, then a uniform completion of v to an ordered basis of H_{p+1}.

**Analysis.**
- **The first request:** Pr(hit) ≤ q^m / (q^N − q^m).
- **The rest, inside S = H_p + ⟨v⟩ (dimension m + 1).** The hyperplanes of S that contain v correspond one to one with hyperplanes K of H_p, through K ↦ K + ⟨v⟩. So H_{p+1} is uniform among hyperplanes of S containing the revealed span U ∋ v, and each later request is uniform on S \ U.
- Since W ∩ S has dimension at most m, the argument of Section 1 gives Pr(hit) ≤ 1/q for each of the remaining m − 1 requests.
- **OPT** still pays at most 1 per phase, because H_p ∩ H_{p+1} = K has dimension m − 1.

**Result:** the randomized competitive ratio is at least 1 + (m − 1)(1 − 1/q) − O(q^{m−N}) = m − (m − 1)/q − o(1). For q = 2 this is (m + 1)/2. The simulations (P3, "fresh") stayed above it in all 24 cells.

**Can the bound be pushed to m for fixed q? Open.**
- **What I could show.** Consider the family in which OPT pays j per phase: j fresh directions, then m − j requests revealing which (m − j)-subspace of H_p is kept. The same counting gives a ratio of at most 1 + (m − j)(1 − q^{−j}) / j. That is largest at j = 1, so no construction in this family exceeds m − (m − 1)/q. The bound tends to m as q → ∞.
- **Combined with paging.** Embedding m + 1 independent vectors gives standard paging, so the randomized lower bound is max(m − (m − 1)/q, H_m).
- **The upper side is unknown.** I have no randomized algorithm better than m. Whether the true value is m, or m − Θ(m/q), is open.

## 3. Matroid version

Let M be a matroid. States are flats of rank at most m, a request is an element e, a hit means e ∈ F, and moving costs r(F') − r(F ∩ F').

**Theorem A (deterministic, any matroid of rank greater than m).** The competitive ratio is exactly m.

- **Lower bound.** Take m + 1 independent elements. Every rank-m flat contains at most m of them, so the problem contains paging with m + 1 pages and cache size m.
- **Upper bound (FIFO-basis, which is the `lru_basis` routine used earlier; it does not refresh recency on hits).**
  - **The algorithm.** Keep the last m inserted elements C and hold F = cl(C). On a miss, insert e and evict the oldest element.
  - **Cost per miss.** cl(C) ∩ cl(C') ⊇ cl(C ∖ {x}), and C' = (C ∖ {x}) + e, so the cost is r(C') − r(cl C ∩ cl C') ≤ 1.
  - **Misses per phase,** where a phase is a maximal run whose closure has rank at most m. Let r_1, ..., r_j be the phase's misses. While j ≤ m, the elements r_1..r_{j−1} are still among the last m insertions, so r_j ∉ cl(r_1..r_{j−1}). After m misses, {r_1..r_m} is independent and has rank m inside the phase's closure, so it spans that closure. No further miss is possible in the phase.
  - **OPT,** by the window argument of the earlier note: the phase's requests plus the next request have rank m + 1, so OPT acquires at least 1 per window.
  - **Hence FIFO-basis ≤ m(OPT + 1).** The checks held in 120 of 120 random instances.

**Theorem B (the randomized ratio depends on the matroid).**
- **Uniform matroids U_{r,n} with r > m.** Flats of rank at most m are just sets of at most m elements, so closure caching is ordinary paging. The randomized ratio is H_m = Θ(log m).
- **Any matroid with a PG(m, q) restriction.** The argument of Section 1 goes through unchanged:
  - W ∩ E' is a flat of rank at most m in PG(m, q).
  - Points replace vectors, and the counts carry the same factor (q − 1), which cancels.
  - OPT's move costs at most 1, because cl(H_p) ∩ cl(H_{p+1}) ⊇ cl(K), which has rank m − 1.

  So the randomized ratio is at least m(1 − 1/q). It is at least m − (m − 1)/q when the matroid also contains PG(m + s, q) for large s.
- **Consequence.** The randomized complexity ranges from Θ(log m) to Θ(m) depending on how much projective structure the matroid contains.
- **Open.** For matroids such as graphic matroids, which contain no Fano plane and so no PG(m, 2) with m ≥ 2, the randomized ratio is unknown.

## 4. Span-aware LRU that refreshes recency on hits is not competitive

**The rule.** On a hit, express the request as a combination of cached elements, preferring the most recently used elements when choosing pivots, and refresh exactly the elements used. On a miss, insert the element and evict the least recently used.

**Counterexample** (m = 3, over F_2^4, computer-verified; P4).
- The prefix is 1110, 0001, 1000, 1101, 1001, 1100.
- The cycle is 1111, 1100, 0011, 1000, 1100, 0100, 1111, repeated.
- Every cycle request lies in V = span{1100, 1011, 1111}, which has dimension 3.
- From the first cycle on, the cache state at the end of each cycle is the same: {1101, 0001, 1111}. Refresh-LRU misses twice per cycle forever.
- OPT holds V and pays nothing after the prefix: 5 in total over 20 cycles.

**The mechanism.** The cache keeps 1101 and 0001, which both lie outside V, because their sum 1100 lies inside V. Each hit on 1100 refreshes them, so the element of V gets evicted instead. Refresh-LRU's cost therefore grows without bound while OPT stays at 5: the competitive ratio is unbounded.

**Lesson.** Recency computed from representations protects the elements that represent a request, not the subspace the requests live in. FIFO-basis does not have this failure (Theorem A). It is open whether some refresh rule, for example refreshing a basis of the smallest flat containing the request, would be m-competitive.

## 5. Predictions

**The algorithm (follow-the-prediction, FTP).** Hold the predicted optimum's flat at each step. When the actual request falls outside it, swap one dimension for the request, at cost 1, and return to the schedule at the next step.

**Bound.** If the prediction differs from the actual sequence in η requests, then FTP ≤ OPT(actual) + 4η.
- Repairs cost at most 2η, so FTP ≤ OPT(predicted) + 2η.
- Applying the same repairs to OPT(actual)'s schedule gives OPT(predicted) ≤ OPT(actual) + 2η.
- **Check (P5):** the bound held in 320 of 320 cases with exact OPT, η ∈ {0, 2, 5, 10}, m ∈ {2, 3}. With η = 0, FTP equalled OPT.

**Robustness.** Alternate between FTP and FIFO-basis with doubling: follow one algorithm until its simulated total cost reaches 2^j, then switch, paying at most m per switch (the diameter). The combined cost is at most 8·min(OPT + 4η, m(OPT + 1)) + m(log₂ min + 3). The constants have not been optimized.

**Answer to question 4.** Yes. Predictions with error η overcome the Ω(m) randomized lower bound whenever η = o(m·OPT). Whether the linear dependence on η can be improved is not established.

## 6. Prior art and whether this is a known special case

- **Metrical service systems.** Closure caching is an MSS. The states are flats of rank at most m. Restricted to flats of rank exactly m, the cost is the Grassmann-graph distance, and each request is a star {W : e ∈ W}.

  General MSS results are stated in terms of width, the largest request set. Here the request sets are exponentially large, so those results give nothing better than the bounds above.

- **The "polylogarithmic randomization" intuition.** One line of work states it as an "ubiquitous intuition/conjecture" that, for most problems that can be modeled as metrical task systems, the randomized ratio is polylogarithmic in the deterministic one. Closure caching over a fixed field is a natural problem where the gap is at most a constant factor: m against at least (m + 1)/2 for q = 2. Convex body chasing is, from memory and unverified, another known case where randomization helps little.

- **Matroid caching.** The cache must be an independent set, and requests in its span are not free hits.

- **Non-linear paging.** A monotone set function bounds which page sets fit, and only pages in the cache are hits. With the rank function, the cache could be a whole flat, but requests in a flat's span still count as faults on new pages, so the cost model differs.

- **Multistage matroid maintenance.** A base is maintained under changing costs with acquisition costs. There is no closure-hit structure.

- **Learning-augmented paging.** The framework of competitive analysis with predictions. Its error measure counts next-arrival times of pages, not request mismatches as here.

- **Coded caching.** Placement and delivery to multiple users under broadcast. The setting is different.

- **Online PCA.** Regret in a quadratic loss over subspaces. Learning, not movement cost.

**Novelty.** I found no paper on closure caching (span-hit paging over vector spaces or matroids) or its randomized complexity. My searches don't establish absence. Per the request, I did not investigate applications.
