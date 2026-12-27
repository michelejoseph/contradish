# The geometry of closure caching: general theorems, counterexamples and open problems (working note, 2026-12-24; published openly 2026-12-26)

## Model

- **Matroid and cache.** M is a matroid. The cache is a flat F with r(F) ≤ m. Every algorithm, including OPT, starts from cl(∅).
- **Requests.** A request is an element e, served when e ∈ F.
- **Cost.** Moving F → F' costs r(F') − r(F ∩ F').
- **Fact 1.** If e ∉ F, serving e costs at least 1.
- **Segments.** The greedy segments of σ are maximal runs whose closure has rank at most m. S_k is the closure of segment k, and s(σ) is the number of segments.

## A. Results that hold in every matroid

### Theorem A1 (offline lower bound)

OPT(σ) ≥ r(S_1) + s(σ) − 1, in every matroid and every ambient rank.

**Proof.**
1. **Rank grows at most by what is acquired.** Let G be the closure of everything an algorithm has held so far. A move F → F' raises r(G) by at most r(F') − r(F ∩ F'), by submodularity together with G ∩ F' ⊇ F ∩ F'. So the rank of everything requested is at most the total acquired.
2. **Up to the second segment.** From the start through the first request of segment 2, the requests have rank m + 1 = r(S_1) + 1, because segment 1 is maximal. So OPT acquires at least r(S_1) + 1 by then.
3. **Each later boundary.** For each k ≥ 2, the window from segment k's second request to segment k + 1's first request is disjoint from the earlier interval. OPT's flat at the window's start contains segment k's first request, and the window together with that request has rank m + 1. So OPT acquires at least once inside the window (Fact 1).
4. **Total:** r(S_1) + 1 + (s − 2) when s ≥ 2. When s = 1 the bound is r(S_1). ∎

### Theorem A2 (deterministic)

The optimal deterministic ratio is exactly m in every matroid of rank greater than m. The lower bound is paging on m + 1 independent elements. The upper bound is FIFO-basis, which makes at most m misses per segment, each costing at most 1, so its cost is at most m(OPT + 1).

### Theorem A3 (universal randomized lower bound)

Every matroid of rank greater than m has randomized ratio at least H_m.

**Proof.**
- **Requests.** Take an independent set I of m + 1 elements and request them i.i.d. uniformly.
- **Online cost.** Any flat of rank at most m contains at most m elements of I. So every request misses with probability at least 1/(m + 1), and each miss costs at least 1.
- **Offline cost.** For S ⊂ I with |S| = m, cl(S) ∩ I = S. Two such closures sharing m − 1 elements of I meet in a flat of rank at least m − 1, so OPT pays at most 1 per paging phase, plus m to initialize.
- **Renewal.** Phases have expected length (m + 1)H_m.

Yao's principle gives the ratio. ∎

## B. Modular matroids of rank m + 1: closure caching is a uniform service system

**Lemma B1.** If N is a modular matroid of rank m + 1, any two distinct hyperplanes meet in rank m − 1, by the modular law.

Consequences:
- **Hyperplanes suffice.** Any algorithm can be made to hold only hyperplanes without increasing its cost after initialization: pad with elements of the flat it is leaving.
- **A uniform metric.** The hyperplanes form a uniform metric.
- **The request sets** are R_e = {H : e ∈ H}.

**Theorem B2 (exact offline optimum).** If N is modular of rank m + 1, then OPT(σ) = r(S_1) + s(σ) − 1.
- **Lower bound:** Theorem A1.
- **Upper bound.** Acquire segment 1 lazily, at cost r(S_1). Then hold, for each later segment k, a hyperplane H_k ⊇ S_k. Consecutive distinct hyperplanes cost 1 (Lemma B1).

**Domain (verified counterexamples; table Q1).**
- **Graphic K_4 with m = 2,** which is rank 3 and not modular. The sequence 01, 23 | 02, 13 has OPT = 4 against a formula value of 3. The two perfect-matching hyperplanes meet in rank 0.
- **The vector space F₂⁴ with m = 2** (ambient m + 2). The sequence 1010, 1001, 0100, 1000, 0011, 1100, 1000, 0001 has OPT = 6 against 5.
- **The lower bound of A1 had no violations** in 55,986 exhaustive K_4 sequences and 20,000 F₂⁴ sequences.
- **Whether modularity is necessary** for equality is not proved.

## C. The unified exact theorem

**Theorem C1.** Let N be a rank-(m+1) geometric lattice that is modular, in which every rank-i flat has [i]_q elements, and in which the number of hyperplanes containing a rank-i flat equals [m + 1 − i]_q, for some q ≥ 1. Then the optimal randomized competitive ratio of closure caching with cache rank m is exactly

H_m^{(q)} = Σ_{j=1}^{m} q^{j−1}/[j]_q.

**Instances.**
- The Boolean lattice, with q = 1. This is paging with k = m and k + 1 pages, and the ratio is H_m.
- Every projective geometry of order q, including non-Desarguesian planes.
- For m = 1, every line U_{2,ℓ}, with ratio 1.

**Proof.**
- **Upper bound:** algorithm RH (a uniformly random hyperplane containing U, resampled on a miss). Uniformity is preserved, the miss probability at rank i is 1 − h_{i+1}/h_i, and each miss costs exactly 1 (Lemma B1).
- **Lower bound:** i.i.d. uniform elements, together with renewal, Theorem B2 and Yao's principle.
- **The algebra:** with h_i = [m + 1 − i]_q, the two bounds both reduce to Σ q^{j−1}/[j]_q. ∎

Paging and projective closure caching are therefore the q = 1 and q = prime power endpoints of a single theorem. The hypothesis is the incidence condition, which holds for flag-transitive modular geometries.

## D. General modular matroids of rank m + 1: a game and its structural parameter

For a modular N of rank m + 1, the competitive ratio equals the value of a finite per-segment game. The online holds a distribution over hyperplanes containing the current flat U. The adversary adds an element. The online pays for the probability mass that misses, plus any mass it re-places.

**Theorem D1 (lower bound through fractional cocircuit packing).** For each flat U, let κ*(N/U) be the maximum fractional packing of cocircuits of the contraction N/U. These cocircuits are the complements of hyperplanes through U. Then every online algorithm misses with probability at least 1/κ*(N/U) at each step against an optimal element distribution x_U. So

ratio ≥ 1 + max_x E_x [Σ_i 1/κ*_{x}(N/U_i)],

with the chain driven by x. Computed exactly, this is the recursion LB in the code.

**Proof.** At flat U, the adversary draws e from the optimal mixed strategy x_U of the zero-sum game "hyperplane through U against element outside U". By LP duality its value is 1/κ*(N/U). Whatever distribution the online holds, the miss probability is at least that value. OPT pays 1 per segment (Theorem B2). The process renews at segment boundaries. ∎

**Values of the parameter.**
- PG(ρ − 1, q): κ* = [ρ]_q/q^{ρ−1} < q/(q − 1), which is bounded.
- Boolean of rank ρ: κ* = ρ.
- κ* is additive over direct sums.
- For M(K_c) (not modular, used heuristically): κ* = c/2, by packing the star cuts with weight 1/2.

**Upper bound (algorithm).** Hold a distribution π(U) over hyperplanes through U, and on each request re-place mass to π(U + e). The worst case is computed exactly by dynamic programming. Uniform-over-hyperplanes and harmonic (∝ 1/miss) choices were tested.

**Results for direct sums of t copies of PG(k − 1, q)** (tables Q2), all in exact rational arithmetic.
- **Endpoints:** LB = UB = H_m^{(q)} for t = 1, and LB = UB = H_m for k = 1.
- **For t ≥ 2,** UB_uniform is within about 3% of LB in every case computed. Exact values for these sums remain open.
- **Fixed k:** growth is logarithmic in t, with a slope that increases with k (slopes in Q2_fixed_k_log_slopes).
- **k = t = √(m + 1):** see Q2_sqrt_family. The values lie strictly between H_m and R*(m, q). At m = 35, LB = 5.94, against H_m = 4.15 and R* = 18.30.

**The structural law, as far as it is established.** For modular geometries of rank m + 1, the per-level difficulty is 1/κ*, the reciprocal of the fractional cocircuit packing number of the contraction. It is exact for the flag-transitive cases and gives valid lower bounds everywhere.
- **Linear regime:** κ* stays bounded along long flags, as in projective geometries, where every cocircuit contains a fraction of about 1 − 1/q of the elements.
- **Logarithmic regime:** κ* grows linearly with residual rank, as in Boolean lattices and complete graphs, where small cocircuits allow hedging.
- **Intermediate:** direct sums with growing blocks.
- **The general characterization is open:** I have not proved that 1/κ* summed along optimal chains always equals the ratio.

## E. Graphic matroids

**Theorem E1.** For M(K_n) with cache rank m = n − 2 (corank 1), the randomized ratio is Θ(log m):

H_m ≤ ratio ≤ κ(n) = 1 + 1/(n − 1) + Σ_{c=3}^{n−1} (3c − 4)/(c(c − 1)) ≤ 3 ln n + O(1).

**Algorithm IRC.** The hyperplanes of M(K_n) are the bipartitions. Within a segment, hold (C, V ∖ C), where C is a uniformly random component of the segment's request graph.

**Proof of the upper bound.**
1. **A merge of components A and B,** with c components present:
   - it misses exactly when C ∈ {A, B}, with probability 2/c;
   - after a hit, IRC moves to the merged component with probability 1/(c − 1), which restores uniformity;
   - every move between isolating bipartitions has a meet with 3 blocks, so it costs exactly 1;
   - the expected cost per merge is therefore (3c − 4)/(c(c − 1)).
2. **The boundary request,** when c = 2, costs at most 1 + 1/(n − 1).
3. **Comparison with OPT.** OPT ≥ s − 1 (Theorem A1).

The measured ratio against exact OPT, for n = 4..7 on uniform and star-growth sequences, ranged from 1.65 to 2.93, below κ(n) in every case (table Q3).

**The mechanism.** Graphic matroids have small cocircuits, the stars. Isolating one component concentrates the online's risk on a 2/c fraction of the possible merges. This is the matroid version of marking.

The uniform-hyperplane algorithm (RH) is linear on K_n, with miss probability about 1/2 per merge. So the choice of algorithm, not only the geometry, decides the order of growth.

**Open:** general graphs, and cache ranks m below n − 2.

## F. Arbitrary ambient dimension

**Theorem F1.** For a vector space F_q^N with N ≥ m + 1, the ratio lies between H_m^{(q)} and m.
- **Lower bound:** restriction to an (m+1)-subspace.
- **Upper bound:** Theorem A2.
- **Hence** (1 − 1/q)m ≤ ratio ≤ m uniformly in N, and ratio/m → 1 as q → ∞.

**Neither proved nor disproved: that the ratio equals H_m^{(q)} for all N.**
- **Supporting evidence:** i.i.d. lower bounds in N = m + 2 and m + 3 are below H_m^{(q)}, and the fresh-direction construction gives m − (m − 1)/q < H_m^{(q)}.
- **The analogue holds in paging:** the q = 1 ratio is H_k for every number of pages (McGeoch and Sleator; Achlioptas, Chrobak and Noga).
- **What blocks the obvious proof.** When N > m + 1 the states form the Grassmann graph, which is not a uniform metric, and OPT can pay up to m per segment. So RH's segment analysis does not apply. A q-analogue of the partition or equitable algorithm would be needed.

## G. On the proposed dichotomy (projective minors against log/linear)

- **True direction, for minor-closed classes.** If a class contains PG(m, q) for every m, its ratio at cache rank m is at least H_m^{(q)}, which is linear.
- **False for families, and therefore stated wrongly with "unbounded rank" alone.** Direct sums of √m copies of PG(√m − 1, q) contain projective geometries of unbounded rank, yet their computed ratios lie strictly between H_m and R*(m, q).
- **Restrictions, not minors, are what matter,** because contraction would use up cache rank.
- **The converse is open:** whether every class without large PG restrictions is O(log m). Graphic K_n at corank 1 and direct sums of bounded-rank geometries are logarithmic, consistent with it.
