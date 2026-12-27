# Closure, packing and adaptation: a structural theory of online closure caching

**Mathematical treatment, 2026-12-24; published openly 2026-12-26.** Michele Joseph. Companion to `../exact-ratio/PAPER.md`, which is unchanged.

## 0. Conventions and verified terminology

- **Matroids and flats.** M is a matroid on a finite ground set E, with rank r and closure cl. Flats, hyperplanes (flats of rank r(M) − 1) and cocircuits (complements of hyperplanes) are standard.
- **Modular pairs.** Flats X and Y form a modular pair if r(X) + r(Y) = r(X ∨ Y) + r(X ∧ Y).
- **Modular.** M is modular if every pair of flats is modular.
- **Hypermodular.** M is hypermodular if every pair of hyperplanes meets in a flat of rank r(M) − 2. Modular implies hypermodular. Hypermodular matroids of rank at most 3 are modular. Projective geometries stay hypermodular after deleting up to q − 3 points.
- **Classification.** Simple connected modular matroids of rank at least 4 are projective geometries PG(r − 1, q). Modular geometric lattices are direct sums of projective geometries, lines U_{2,ℓ} and Boolean points.
- **Quotients.** N is a quotient of M (same ground set) if r_N(B) − r_N(A) ≤ r_M(B) − r_M(A) for all A ⊆ B. Equivalently, every flat of N is a flat of M. Every matroid on E is a quotient of the free matroid on E.

**Closure caching CC(M, m).**
- **State:** a flat F with r(F) ≤ m.
- **Request:** an element e, served when e ∈ F.
- **Cost:** moving F → F' costs r(F') − r(F ∩ F'), the rank acquired. All algorithms start at cl(∅).
- **Fact 1.** A request e ∉ F costs at least 1.
- **Segments.** Greedy segments are maximal runs whose closure has rank at most m. S_k denotes the closure of segment k, and s the number of segments.

**Ambient case.** "Rank m + 1" below means r(M) = m + 1: the cache is a hyperplane short of everything.

## 1. Results valid in every matroid

**T1.1 (offline lower bound).** OPT ≥ r(S_1) + s − 1.

*Proof.*
1. An algorithm's moves raise the rank of everything it has held by at most the rank it acquires (submodularity).
2. Up to the first request of segment 2, the requests have rank r(S_1) + 1.
3. For each k ≥ 2, the window from segment k's second request to segment k + 1's first request needs one acquisition (Fact 1).
4. These intervals are disjoint. ∎

**T1.2 (deterministic).** The deterministic ratio is exactly m whenever r(M) > m.
- **Lower bound:** paging embedded on an independent set of m + 1 elements.
- **Upper bound:** FIFO over inserted elements, which makes at most m misses per segment, each costing at most 1.

**T1.3 (universal randomized lower bound).** The randomized ratio is at least H_m whenever r(M) > m.
- **Requests:** i.i.d. over an independent set I of m + 1 elements.
- **Online cost:** any rank-m flat contains at most m elements of I, so each request misses with probability at least 1/(m + 1).
- **Offline cost:** OPT pays at most 1 per paging phase, because for S ⊂ I with |S| = m, cl(S) ∩ I = S.
- **Ratio:** Yao's principle. ∎

## 2. Hypermodular matroids of rank m + 1

**L2.1.** Distinct hyperplanes are at acquisition distance exactly 1, so the hyperplanes form a uniform metric.

**T2.2 (exact offline optimum).** OPT = r(S_1) + s − 1.
- **Lower bound:** T1.1.
- **Upper bound:** acquire segment 1 lazily, then hold a hyperplane H_k ⊇ S_k for each later segment. Each change costs 1 (L2.1).

**Domain of T2.2 (counterexamples).**
- **Graphic K_4 with m = 2,** which is not hypermodular: the sequence 01, 23 | 02, 13 has OPT = 4 against a formula value of 3.
- **F₂⁴ with m = 2** (rank m + 2): OPT = 6 against 5.

**L2.3 (restriction to hyperplanes through the current span).** In the per-segment game, the online can be assumed to hold only hyperplanes containing the segment span U, at no loss. If the online places mass outside Hyp(U), the oblivious adversary can re-request elements of U before the next new element. OPT pays nothing for these, and they force that mass to pay 1 per unit. Re-entering Hyp(U) then costs at least the hit probability the mass could have gained on the next request. Lower-rank flats are dominated by hyperplanes containing them, by padding.

*Proof status:* sketch. The padding step is written out for modular N.

## 3. The dynamic packing value

Let N be modular of rank m + 1. For each flat U with r(U) < m, define:

- **Stage game.** The online chooses a distribution y on Hyp(U), and the adversary chooses an element e ∉ U. The online pays the miss mass y(Hyp(U) ∖ Hyp(U + e)).
- **Its value (LP duality).** The value is 1/κ*(N/U), where κ*(N/U) is the maximum fractional packing of cocircuits of the contraction N/U.
- **Dynamic packing value.** Set V(U) = 0 if r(U) = m, and otherwise
  V(U) = max over distributions x on E ∖ U of [ min_{H ∈ Hyp(U)} x(E ∖ H) + Σ_e x_e V(cl(U + e)) ].
- **Equivalent dual form:**
  V(U) = min over distributions y on Hyp(U) of max over e ∉ U of [ y(Hyp(U) ∖ Hyp(U + e)) + V(cl(U + e)) ].

The adversary may choose x concentrated on one element ("steering", with zero stage payoff) or spread over many ("pressure").

**T3.1 (lower bound).** R(N) ≥ 1 + max_e V(cl e).

*Proof.* The adversary draws each next element from the optimal x_U. The online's miss probability at each step is at least min_H x_U(E ∖ H), whatever it holds (L2.3). OPT pays 1 per segment (T2.2). Renewal at segment boundaries and Yao's principle finish the argument. ∎

**T3.2 (upper bound with an exact equality criterion).** Suppose optimal dual hedges y_U can be chosen monotone: y_{U'}(H) ≥ y_U(H) for every H ∈ Hyp(U') whenever U' covers U. Then R(N) ≤ 1 + max_e V(cl e). Hence equality holds.

*Proof.* Hold y_U. On request e, the mass that hits stays where it is, and monotonicity lets the missed mass be placed to reach y_{U+e} exactly. The cost per step is then the miss mass, and the total equals the dual recursion. ∎

**For projective geometries and Boolean lattices,** uniform hedges are optimal and monotone. This recovers Σ_{j=1}^{m} q^{j−1}/[j]_q (the companion paper).

**Verification (S1, S2, S3).** For every one of 61 computations on modular matroids of ranks 4 and 5 (some matroids appear in more than one table), the exact randomized ratio was computed by a linear program over the full history tree. The online strategy is allowed to depend on the whole history, and the costs are uniform-metric transport costs. It matched 1 + max V to within 4 × 10⁻¹⁶ in every case. The family covers direct sums of points, lines U_{2,ℓ} with ℓ ∈ {3, 4, 6, 8}, PG(2,2), PG(2,3), PG(3,2) and PG(4,2).

**Conjecture 3.3.** R(N) = 1 + max_e V(cl e) for every modular N of rank m + 1. Equivalently, monotone optimal hedges always exist.

**T3.4 (the static packing profile is not enough).**
- **(a) Chain sums do not equal the ratio.** In 50 of the 61 computations (all except Boolean lattices, projective geometries and a projective geometry plus a point), the exact ratio lies strictly between the minimum and the maximum over chains of 1 + Σ_i 1/κ*(N/U_i). For example, for two triangles: 1.900 < 1.96667 < 2.06667.
- **(b) Equal chain profiles, different ratios.** L_6 ⊕ PG(2,2) and U_{1,1} ⊕ L_3 ⊕ L_6 both have rank 5, with identical minimum and maximum chain sums (2.27037, 2.65825). Their exact ratios are 2.42900 and 2.41448.
- **(c) Different packing numbers, identical ratios.**
  - PG(2,2) ⊕ U_{1,1} and PG(3,2) both have ratio 2.238095, but top packing values 0.3636 and 0.5333.
  - L_3 ⊕ L_3 and U_{1,1} ⊕ U_{1,1} ⊕ L_3 both have ratio 1.96667.
  - At rank 4, every sum of a line L_ℓ with any rank-2 summand of no larger order has ratio (9q² + 10q + 3)/(2(q + 1)(2q + 1)) with q = ℓ − 1. This formula was fitted to four computed values and checked against all 14 computed rank-4 cases of this form. It is not proved.

The extra structure the ratio depends on is the dynamic order of the stage games: which contraction the adversary can steer to before applying pressure. Equivalently, it is whether optimal hedges are monotone along covers.

## 4. Direct sums: an analytical characterization

**T4.1.** Let N = t copies of PG(k − 1, q), so m + 1 = kt. Then

max(H_m, H_k^{(q)}) ≤ R(N) ≤ min(m, 1 + ln(t·[k]_q)).

For fixed q this gives R(N) = Θ(k + log t).

*Proof.*
- **Lower bound H_m:** T1.3.
- **Lower bound H_k^{(q)}.** The adversary fills t − 1 blocks completely, at no cost to OPT within the segment. The online must then hold hyperplanes that are deficient in the last block, so its game is the PG(k − 1, q) game there, with misses Σ_{j=2}^{k} q^{j−1}/[j]_q. Adding the boundary miss gives H_k^{(q)}.
- **Upper bound (uniform hedge over hyperplanes).** Write W(U) = Σ_{blocks not full} [k − u_j]_q, the number of hyperplanes through U. A request in a block of residual rank ρ misses with probability q^{ρ−1}/W, which is at most ln(W/(W − q^{ρ−1})). These terms telescope, so the cost per segment is at most 1 + ln W_0 ≤ 1 + ln(t[k]_q). ∎

**Corollary 4.2 (every intermediate regime occurs).** For any g(m) with log m ≤ g(m) ≤ m, choosing k ≈ g(m) and t = (m + 1)/k gives R = Θ(g(m)). Examples:
- k = Θ(√m) gives Θ(√m);
- k = Θ(log² m) gives Θ(log² m).

This replaces the earlier empirical fits.

**Corollary 4.3.** "Contains projective geometries of unbounded rank" does not imply linear growth. Only containing PG(m, q) itself (rank m + 1) forces it.

## 5. Graphic matroids

**T5.1 (proved earlier).** For K_n with m = n − 2, the ratio is Θ(log m), between H_m and 3 ln n + O(1). The algorithm (IRC) isolates a uniformly random component.

**Negative result N5.2 (the mechanism does not transfer).** On the star K_{1,s}, M(G) is free, so the problem is paging, with ratio H_m.
- **Why IRC fails there.** If IRC isolates the centre's component C = {c}, then F_C = E(G[C]) ∪ E(G[V ∖ C]) = ∅, which drops the entire cache. Recovering costs up to m.
- **Consequence.** IRC makes a linear number of such drops per segment in expectation, so it is not O(log m)-competitive on stars.
- **The repaired variant also fails.** Isolating only non-separating parts (at least two always exist, the leaves of a spanning tree of the quotient graph) avoids this. But a move between two such hyperplanes costs 1 + κ(G − C − C') − κ(G − C'), which is unbounded on theta graphs with many internally disjoint paths.

**Status.** O(log m) for general graphs, and for caches below corank 1, is open. The obstacle is non-hypermodularity: OPT's segment transitions, and the online's, can cost more than 1.

## 6. Representation, inference and adaptation

**T6.1 (quotient monotonicity).** Let N be a quotient of M on the same ground set. Then:
- for every sequence, OPT_N(σ) ≤ OPT_M(σ);
- every online algorithm A for CC(M, m) induces an algorithm A' for CC(N, m) with E[A'(σ)] ≤ E[A(σ)] for every σ;
- every rank-m state answers at least as many queries: |cl_N(F)| ≥ |cl_M(F)|.

*Proof.* Map each state F to cl_N(F). This has N-rank at most r_M(F) ≤ m, and hits are preserved. Each move costs at most

r_N(F') − r_N(F ∩ F') ≤ r_M(F') − r_M(F ∩ F'),

by monotonicity of cl, then the quotient inequality with A = F ∩ F' ⊆ B = F'. ∎

**Consequences for items 5 and 6.**
- **Absolute cost.** Holding semantic soundness, storage (rank), acquisition costs and the request sequence fixed, exploiting more sound closure is never worse. Optimal cost, the cost of every online algorithm, and the number of queries answerable without acquisition all weakly improve. There is no trade-off between inference and adaptation in absolute terms.
- **Relative cost goes both ways.**
  - Up: the free matroid on the points of PG(m, q) has ratio H_m, and its quotient PG(m, q) has ratio Σ q^{j−1}/[j]_q.
  - Down: the truncation of PG(m, q) to rank m is a quotient with ratio 1.
- **Free inference.** Within one ratio class, inference capacity can grow at no relative cost. PG(3,2) (15 queries) and PG(2,2) ⊕ U_{1,1} (8 queries) have equal ratios. So do L_3 ⊕ L_3 and L_3 ⊕ U_{1,1} ⊕ U_{1,1}.

**T6.2 (inferential leverage forces a foresight premium).** In a hypermodular N of rank m + 1, let

λ(U) = |E ∖ U| / max over hyperplanes H of |H ∖ U|.

Under requests uniform on E ∖ U, every online algorithm misses each new element with probability at least 1 − 1/λ(U). So R(N) ≥ 1 + E Σ_i (1 − 1/λ(U_i)).

**For PG(m, q),** λ(U) = q exactly at every rank:

([m+1]_q − [i]_q)/([m]_q − [i−1]_q) = q^i[m+1−i]_q / (q^{i−1}[m+1−i]_q).

**The law, combining T6.1 and T6.2.** Each stored dimension that multiplies the universe of answerable queries by λ forces a regret of at least 1 − 1/λ per dimension relative to the offline optimum. Yet it never raises absolute cost, by T6.1. Richer compression raises the value of foresight, not the cost of adaptation.

**Upper companion.** In the hypermodular case, the uniform hedge gives R ≤ 1 + ln(max_e #hyperplanes through e).

**T6.3 (learning the representation online is acquisition-free).** Suppose an algorithm updates its working closure along a chain of quotients M = M_0 → M_1 → ... (certifying dependencies as it goes), mapping its state F ↦ cl_{t+1}(F) at each update. Then:
- each update costs no acquisition;
- its total cost is at most that of the same algorithm run without the updates, on every sequence.

*Proof:* induction with T6.1, using that quotients compose.

The only costs of transformation are computation (rank-oracle calls) and whatever evidence is needed to certify a dependency. Neither is modelled here.

## 7. Open problems

1. Prove Conjecture 3.3, the existence of monotone optimal hedges.
2. Find the exact ratio in ambient rank greater than m + 1. The conjecture is Σ q^{j−1}/[j]_q.
3. Graphic matroids beyond K_n at corank 1.
4. A closed form for V on direct sums, and a proof of the rank-4 line formula.
5. Model the evidence cost of learning closure (T6.3) and decide whether a matching lower bound exists.
