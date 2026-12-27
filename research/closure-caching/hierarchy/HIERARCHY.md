# Hierarchical closure caching: composition across nested layers (working note, 2026-12-24; published openly 2026-12-26)

> **Status update (2026-12-24, later the same day).** Additive notes; the text below is unchanged.
> - **Conjecture H is proved for every modular matroid,** at every depth, with any positive weights and any nested initial chain. The proof is Michele's; `STACK_THEOREM.md` verifies it step by step. It awaits an independent referee and a human expert.
> - **Correction to the model section.** The cost actually computed throughout this note, and in every counterexample, is the replacement cost k_i − r(W_i ∩ W_i'). The phrase "the number of newly acquired independent dimensions" describes the acquisition cost r(W_i ∨ W_i') − r(W_i). The two agree only on modular pairs.
> - **The counterexamples of §2 hold for the replacement cost only.** Under acquisition cost, both recorded instances have gap 0 (`STACK_THEOREM.md` §8).
> - **Modularity is not necessary** for the universal stack property: every matroid of rank at most 3 has it (`STACK_THEOREM.md` §10).

This note treats a problem posed directly (not a reopening of earlier investigations). The solver is `hier_solver.py`, and the tables are in `results/`. ChatGPT's earlier random check over GF(2)^4 with ranks 2 and 3 is consistent with everything here.

## Model

- **Ground set.** A matroid with closure cl: either GF(p)^n, which is modular, or a graphic matroid M(K_n), which is not.
- **An L-level cache** is a chain of flats W_1 ⊆ ... ⊆ W_L with rank(W_i) = k_i exactly, where k_1 < ... < k_L.
- **A request x** must lie in W_1 after it is served.
- **Cost.** Changing W_i to W_i' costs c_i (k_i − r(W_i ∩ W_i')), the number of newly acquired independent dimensions.
- **Proactive restructuring** is allowed between requests and charged in full. The solver closes the cost under multi-step moves through valid chains, using all-pairs shortest paths. This matters only in non-modular matroids.
- **The initial chain** is acquired from nothing, at cost Σ c_i k_i.
- **A single layer** is the case L = 1. OPT_i denotes its optimum at rank k_i.

## Summary

1. **Offline composition is not exact in general.**
   - **The lower bound** nested OPT ≥ Σ c_i OPT_i always holds (Proposition 1).
   - **Equality fails without modularity.** The smallest counterexample found is U(3,5) ⊕ point, with 6 elements and rank 4. With ranks (2, 3), the 7-request sequence 0, p, 1, 2, 3, 4, p has a gap of 1. No sequence of length 6 or less has a gap there (exhaustive), and U(3,4) ⊕ point has none up to length 9 (exhaustive).
   - **The cause is a single non-modular meet:** two rank-3 flats through the point p meet only in p (§2).
   - **The graphic matroid M(K5)** also fails, at length 9 or 10.
   - **With separating segments, the gap grows linearly** with the number of blocks. So the excess is a constant factor, not a constant.
   - **In every linear space tested, no gap appeared:** GF(2)^4, GF(2)^5 and GF(3)^4, with depths 2 and 3.
   - I state the stack property for modular geometries as a **conjecture**. It is not proved here.
2. **Online coupling.** For lazy uniform random replacement in a vector space, the layers can be coupled into a nested hierarchy with each layer's law exactly preserved (Proposition 5). Then the hierarchy's ratio is at most the largest layer ratio. For the optimal single-layer hedges, a general coupling theorem would need realizable monotonicity, which can fail on general posets (Fill and Machida). Only the hyperplane layer has a known optimal hedge.
3. **Depth.**
   - **The gap can only grow as layers are added** (Proposition 4).
   - **In the non-modular examples,** adding a third layer did not increase the gap. The gap is additive in conflict events. Nothing multiplicative appeared.
   - **In linear spaces,** the conjecture would make composition exact at every depth.
   - So the scaling depends on the geometry.
4. **Local against global.**
   - **In modular geometries,** every locally optimal move of an upper layer has a compatible locally optimal move below, and conversely (Lemma 3, proved).
   - **In M(K5),** 120 of 1,940 locally optimal upper moves have no compatible optimal lower move. Yet every request still admits some jointly optimal move.
   - **This is the mechanism of the counterexample:** local joint optimality is always available, but the move that an upper layer's global optimum needs can be locally incompatible.
   - In modular geometries, local compatibility holds. Whether it extends to global optimality is exactly the conjecture.
5. **Comparison** with stack algorithms, multilevel caching, flag varieties and stochastic orders: §6.

## 1. Lower bound, and what equality means

**Proposition 1 (any matroid).** For every request sequence, nested OPT ≥ Σ c_i OPT_i.

*Proof.* Restricted to layer i, a nested solution is feasible for the single-layer problem at rank k_i, because x ∈ W_1 ⊆ W_i. Its layer-i cost is at least OPT_i. ∎

**Proposition 2.** For a fixed sequence, the following are equivalent:
- equality holds for some positive weight vector;
- equality holds for every positive weight vector;
- some nested solution is optimal in every layer simultaneously.

*Proof.* A nested solution with layer costs a_i ≥ OPT_i has Σ c_i a_i = Σ c_i OPT_i, with c > 0, only if a_i = OPT_i for every i. ∎ This is the "stack property" for that sequence. The computations confirm it: gaps were the same under weights (1,1), (1,2), (1,8), (2,1) and (8,1).

## 2. The non-modular counterexamples

### 2.1 The smallest: U(3,5) ⊕ point

**The instance.** The elements are 0, ..., 4, forming U(3,5), and a coloop p. The ranks are (2, 3), the weights (1, 1), and the requests are

  0, p, 1, 2, 3, 4, p.

**Costs.**
- OPT_2 = 6, with 3 optimal paths.
- OPT_3 = 5, with 75 optimal paths.
- The nested optimum is 12.
- Brute-force enumeration of all optimal paths confirms that no rank-2 optimal path is nested inside any rank-3 optimal path.

**Exhaustive checks** (`results/small_nonmodular.csv`):
- every sequence of length 6 or less in this matroid has gap 0;
- every sequence of length 9 or less in U(3,4) ⊕ point has gap 0;
- every sequence of length 7 or less in M(K4) ⊕ point has gap 0.

U(3,6) ⊕ point fails with the analogous sequence.

**Mechanism.**
- **The rank-2 layer** must keep p, because p returns at the end. Its only optimal paths hold the lines {a, p}, one per new a, at cost 1 each.
- **The rank-3 layer** must also serve 1, 2, 3, 4 cheaply. There are two candidate routes:
  - **planes through p, {1,2,p} then {3,4,p}.** In this matroid these two flats meet only in {p}, rank 1, so the second move costs 2;
  - **the flat {0,1,2,3,4} of rank 3.** It contains every middle request, so those requests cost nothing, but it excludes p.
- **Every rank-3 optimal path uses the second route**, and that route cannot contain the rank-2 layer's {a, p}.
- **The modular comparison.** In PG(3, q), with 0, ..., 4 five points in general position in one plane and p off it, the planes ⟨p,1,2⟩ and ⟨p,3,4⟩ meet in a line. There the route through planes containing p costs 1 per move and is nested with the lines ⟨a,p⟩.
- **So the counterexample is exactly one failure of the modular law,** r(F ∧ G) = 1 < 3 + 3 − 4.

### 2.2 The graphic matroid M(K5)

**The instance.** M(K5), with ranks (2, 3) and weights (1, 1). Requests (edges of K5):

  03, 14, 23, 12, 04, 03, 12, 02, 34, 14.

- **Single-layer optima:** OPT_2 = 8 and OPT_3 = 6.
- **Nested optimum:** 15.
- **Gap:** 1, under every weight vector tested.

This sequence is minimal under deletion. Exhaustive search over all sequences of length at most 8 found no gap. The search fixed the first request, by edge-transitivity, and the second up to the stabilizer; an immediately repeated request changes nothing. So the shortest counterexample in M(K5) has length 9 or 10.

**Linear growth** (`results/separated_copies.csv`).
- **Construction.** Prefix each copy of the sequence with the pinning segment (01, 13, 14) repeated three times.
- **Gaps** are 1, 3 and 5 for 1, 3 and 5 copies. With 5 copies, the nested optimum is 79 against Σ OPT_i = 74, a ratio of 1.068.
- **Without separators,** concatenating relabelled copies gave gaps of 1, 1, 0, 1 and 1, because the boundaries let the layers reorganize.
- **So the excess can be a constant fraction of the cost.** It is not merely an additive constant.

**Embedding** (`results/depth_and_growth.csv`). The same sequence embedded in M(K6) gives:

| Ranks | Gap |
|---|---|
| (2, 3) | 1 |
| (3, 4) | 0 |
| (2, 4) | 0 |
| (2, 3, 4) | 1 |

**Smaller non-modular matroids:** see §7.

## 3. Local compatibility

**Lemma 3 (modular geometries; proved).** Let the lattice be modular, let W_1 ⊆ W_2 have ranks k_1 < k_2, and let x be a request.
1. **If x ∉ W_2,** let W_2' be any locally optimal move: rank k_2, x ∈ W_2' ⊆ W_2 ∨ x, at cost 1. Then some W_1' with rank k_1 and x ∈ W_1' ⊆ (W_1 ∨ x) ∧ W_2' also costs 1.
2. **Conversely,** every cost-1 move W_1' has a cost-1 move W_2' ⊇ W_1'.
3. **If x ∈ W_2 \ W_1,** every cost-1 move of W_1 stays inside W_2.

By downward induction, the same holds for any number of layers.

*Proof.*
1. **Part 1.** Both W_1 ∨ x and W_2' lie in W_2 ∨ x, which has rank k_2 + 1. By the modular law,

   r((W_1 ∨ x) ∧ W_2') ≥ (k_1 + 1) + k_2 − (k_2 + 1) = k_1,

   and this flat contains x. Take W_1' of rank k_1 inside it, with x ∈ W_1'. Then r(W_1 ∧ W_1') ≥ k_1 + k_1 − (k_1 + 1) = k_1 − 1, so the cost is at most 1.
2. **Part 2.** Every rank-k_2 flat W_2' with W_1' ∨ x ⊆ W_2' ⊆ W_2 ∨ x meets W_2 in rank k_2 − 1, by the modular law. Such a flat exists because r(W_1' ∨ x) = k_1 ≤ k_2.
3. **Part 3.** W_1 ∨ x ⊆ W_2. ∎

**How it fails without modularity (exact, M(K5)).** Take:
- W_1 = {12, 34}, two disjoint edges;
- W_2 = the K4 on {1, 2, 3, 4};
- request x = 01;
- upper move W_2' = the flat of the partition {0,1,4}{2,3}, which costs 1.

Then W_1 ∨ x is the flat of {0,1,2}{3,4}, and its meet with W_2' is {01}, of rank 1 < k_1. So no compatible cost-1 lower move exists.

Over all of M(K5) (ranks 2 and 3), 120 of 1,940 cost-1 upper moves are of this kind. Yet in all 380 pairs of a state and a request, some jointly cost-1 nested move exists (`results/nonmodular_checks.csv`).

**So local feasibility of joint service is not the obstruction.** The obstruction is that the upper layer's globally optimal move may be one of the incompatible ones.

## 4. Linear spaces: evidence for a stack property

| Space | Ranks | Chain states | Search | Largest gap |
|---|---|---|---|---|
| GF(2)^4 | (2,3) | 105 | 30 hill-climbing runs of 150 steps each, length 14, three weight vectors | 0 |
| GF(2)^4, ranks at most k_i | (2,3) | 431 | the same model as ChatGPT's check | 0 |
| GF(2)^5 | (2,3), (3,4), (2,4) | 1,085 / 465 / 1,085 | 8 runs of 120 steps each, length 16 | 0 |
| GF(3)^4 | (2,3) | 520 | 6 runs of 100 steps each, length 14 | 0 |
| GF(2)^5 | (2,3,4) | 3,255 | 3 runs of 40 steps each, length 12 | 0 |

### 4.1 Exhaustive search up to symmetry (second pass)

**Method.** Every request sequence was enumerated up to the action of GL(n, q). A sequence is normalized by sending its first independent requests to e_1, e_2, ..., and every other request is a point of the current span. Each orbit then has exactly one normalized sequence. Immediately repeated requests change nothing and were skipped. In each orbit, the nested optimum was compared with the sum of the layer optima (exact ranks, weights 1). Results are in `results/exhaustive_linear.csv`.

| Space | Ranks | Lengths searched exhaustively | Orbits at the longest length | Largest gap |
|---|---|---|---|---|
| GF(2)^4 | (2,3) | 2 to 9 | 1,159,392 | 0 |
| GF(2)^5 | (2,3) | 2 to 7 | 9,248 | 0 |
| GF(2)^5 | (3,4) | 2 to 7 | 9,248 | 0 |
| GF(2)^5 | (2,4) | 2 to 7 | 9,248 | 0 |
| GF(3)^4 | (2,3) | 2 to 7 | 119,664 | 0 |
| GF(2)^5 | (2,3,4) | 2 to 6 | 748 | 0 |

**What this shows.** The smallest non-modular counterexample, U(3,5) ⊕ point, needs 7 requests. Every linear case searched composes exactly at every length up to the bound in the table:
- up to 9 in GF(2)^4;
- up to 7 in GF(2)^5 (two layers) and GF(3)^4;
- up to 6 at depth 3.

This is exhaustive, not sampled, up to symmetry. It is still not a proof.

**Conjecture H.** In every modular geometric lattice, that is, a vector space or a direct sum of projective geometries and points, every request sequence has a nested solution that is optimal in every layer. So nested OPT = Σ c_i OPT_i at every depth.

**Status: open.**
- **What supports it:** the searches above, Lemma 3, and the classical fact that Belady's MIN is a stack algorithm in paging, which is the free matroid ([Mattson, Gecsei, Slutz and Traiger 1970](https://doi.org/10.1147/sj.92.0078) (not read in full)).
- **What a proof needs:** an exchange argument showing that the optimal paths can be chosen layer-compatibly over time, not only step by step. A natural route is a "furthest-in-future" rule for subspaces, driven by one future flag shared by all ranks, so that nestedness is built in. I have not proved that rule optimal even for one layer.
- **What would falsify it:** a counterexample in a linear space. The searches are adversarial but not exhaustive.

## 5. Online composition

**Proposition 4 (any matroid; depth monotonicity).** For any subset J of the layers, gap(all layers) ≥ gap(J).

*Proof.* A nested solution restricted to J is nested for J, and every layer outside J costs at least its OPT_i. ∎

**Proposition 5 (vector spaces; a coupling that preserves each layer's law).**
- **The policy R_k (lazy uniform random replacement).** On a miss of x at W, of rank k, move to W' = H ∨ x, with H a uniformly random hyperplane of W.
- **Claim.** For ranks k_1 < ... < k_L, there is a nested coupled process whose layer-i marginal is exactly R_{k_i}. Hence its expected cost is Σ c_i E[cost of R_{k_i}].

*Proof (two layers; induct for more).*
1. **If x ∈ W_1:** nothing moves.
2. **If x ∈ W_2 \ W_1:** move W_1 by R_{k_1}. The result lies in W_1 ∨ x ⊆ W_2.
3. **If x ∉ W_2:** draw W_2' by R_{k_2}. Then draw W_1' uniformly among the rank-k_1 subspaces with x ∈ W_1' ⊆ (W_1 ∨ x) ∩ W_2'. This set is non-empty by Lemma 3.
4. **The marginal of W_1' is right.**
   - Let G be the stabilizer of W_1, W_2 and x in GL(n, q). Extending each element of GL(W_1) by the identity on a complement adapted to W_1 ⊂ W_2 ⊂ W_2 + x shows that G acts transitively on the hyperplanes of W_1, which are R_{k_1}'s candidates.
   - The draw of W_2' is G-invariant, and the conditional rule is G-equivariant. So the law of W_1' is G-invariant, and by transitivity it is uniform. ∎

**Consequence.** By Proposition 1, the hierarchy's competitive ratio is at most max_i R(R_{k_i}). If Conjecture H holds, it is at most the largest single-layer ratio for any family of policies coupled this way.

**Limits.**
- **R_k is not the optimal hedge.** For paging, random replacement is k-competitive, not H_k.
- **For the optimal hedges,** only the hyperplane layer is known (MANUSCRIPT.md). Lower layers in larger ambient rank are open (MANUSCRIPT.md Problem 8.12).
- **The general obstacle.** A nested coupling of given per-layer Markov kernels exists exactly when every reachable pair of kernels admits a coupling supported on inclusion. That is a Strassen-type condition ([Kamae, Krengel and O'Brien 1977](https://doi.org/10.1214/aop/1176995659) (not read in full)). For a whole system, stochastic monotonicity need not give a realizable coupling on general posets ([Fill and Machida 2001](https://doi.org/10.1214/aop/1008956698) (not read in full)). In non-modular matroids, the construction above already fails at step 3, where the candidate set can be empty (§3).

## 6. Comparison with existing work

- **Stack algorithms.**
  - **What is known for paging.** Mattson et al. (1970) defined the inclusion property: cache_k ⊆ cache_{k+1} at all times. They showed that LRU, MIN and random replacement with consistent priorities have it. Stack algorithms rank eviction candidates in a way that does not depend on k. Conjecture H is the matroid version for modular lattices, and §2 shows it fails without modularity.
  - **Why it does not transfer directly.** In paging the cache is a set, and "keep the k most urgent" is automatically nested. For subspaces there is no canonical "most urgent k-dimensional part" unless one future flag ranks all dimensions consistently. That is the missing piece of a proof.
- **Multilevel caching** ([Chrobak and Noga 2000](https://doi.org/10.1006/jagm.1999.1061) (not read in full)) assigns costs by level, with items moving between levels. That is a different coupling from nested flags under closure.
- **Competitive paging across cache sizes.** Young (1990, 1991; not read in full) compares an online algorithm with cache k against OPT with a smaller cache. That is related to, but distinct from, simultaneous optimality across nested sizes.
- **Flag varieties.**
  - **The setting.** The nested cache is a point of a partial flag variety, and the cost of a move depends only on the relative position of the two flags, a Bruhat or Schubert cell datum. So the hierarchy is a metrical service system on a partial flag variety, whose requests are the Schubert-type subvarieties {x ∈ W_1}.
  - **What Lemma 3 says there:** the projection maps between partial flag varieties are compatible with these unit moves in the modular case.
- **Matroid optimization.** The modular law is exactly what Lemma 3 uses. Non-modular matroids have pairs of flats whose meet is too small, which is the source of §2.

## 7. Smaller non-modular matroids

All are of rank 4 with ranks (2, 3). Results are in `results/small_nonmodular.csv`.

| Matroid | Elements | Chain states | Exhaustive up to length | Gap |
|---|---|---|---|---|
| U(3,4) ⊕ point | 5 | 24 | 9 | none |
| U(3,5) ⊕ point | 6 | 40 | 7 | first at length 7: 0, p, 1, 2, 3, 4, p |
| U(3,6) ⊕ point | 7 | 60 | 7 | first at length 7, the analogous sequence |
| M(K4) ⊕ point | 7 | 32 | 7 | none |

**What these show.**
- **U(3,4) ⊕ point is non-modular, yet no gap appeared.** Its two rank-3 flats through p, {a, b, p} and {c, d, p}, also meet only in p.
  - **Why no gap here.** With only four points, the route through flats containing p and the route through {0,1,2,3} cost the same in the analogous sequence 0, p, 1, 2, 3, p. Each costs 2 after the initial 3, so some rank-3 optimal path is compatible with the rank-2 layer.
  - **What the fifth point changes.** It adds one more request that is free on the route avoiding p. That makes that route strictly cheaper, and the gap appears.
  - **So non-modularity is necessary for a gap but not sufficient.** The defect must be exploited by enough requests to change which route is optimal.
- **I have not shown that U(3,5) ⊕ point is the smallest failing matroid overall.** It is the smallest among those tested.

## 8. Derived operations as inputs to later layers

Conjecture H is not proved, so no composition theorem can be extended yet. What can be said:
- **Linear derived operations.** If derived operations act linearly, so that closure is still linear span and each layer's derived objects are vectors in the same space, the hierarchy stays modular and falls under Conjecture H.
- **Non-linear derived operations.** If derived objects are produced by a non-linear rule, the closure system of the layered representation is generally not modular. Dependency graphs, rewriting and Horn-type rules are examples, and Horn closures need not even be matroids. Then §2 shows composition can fail by a constant factor, with the mechanism of §3: meets too small for the lower layer to follow the upper layer's optimal move.
- **The precise question that would decide it:** does the closure lattice generated by the derived operations satisfy the modular law on the flats the caches use? Only Lemma 3's inequality r((W_1 ∨ x) ∧ W_2') ≥ k_1 is needed.

## 9. Open problems

1. Conjecture H: prove the stack property for modular geometries, or find a linear counterexample.
2. The exact worst-case ratio of nested OPT to Σ c_i OPT_i in non-modular matroids, as a function of the modular defect.
3. Optimal randomized policies for layers below the hyperplane layer, and whether they admit realizable nested couplings.
