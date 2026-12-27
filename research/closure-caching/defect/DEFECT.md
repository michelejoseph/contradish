# Modular defect and the cost of coordinating a hierarchy (working note, 2026-12-25; published openly 2026-12-26)

**Scope.** Michele's six problems about the modular defect

  δ(A, B) = r(A) + r(B) − r(A ∨ B) − r(A ∧ B).

**Four costs are kept separate throughout:**
- **acquisition**, r(A ∨ B) − r(A);
- **replacement**, k − r(A ∧ B), equal to acquisition + δ(A, B) for equal-rank flats;
- **coordination**, the gap nested OPT − Σ c_i OPT_i under a stated cost;
- **derivation**, the basis vectors of a cache that are not elements of the original matroid (§5 only).

Unless a section says otherwise, the cost is replacement and starts are fixed nested chains.

**Code and checks.**
- The code is `defect_solver.py`, `online_recency.py` and `embedding.py`; the tables are in `results/`.
- The nested solver in `defect_solver.py` is exact: chain moves are direct, and multi-step proactive moves are relaxed over valid chains.
- Every instance quoted below was rechecked with separately written brute-force code.

**The stack theorem is preserved.** The independent adversarial review found it correct with cosmetic fixes (`../hierarchy/STACK_THEOREM.md` §12, `../hierarchy/referee_stack/REFEREE_STACK.md`). That review also confirmed the correction in §4 below.

## Summary

| Problem | Answer |
|---|---|
| 1. Bound coordination by defects along independently optimal trajectories | **No.** In all 3,247 gap instances, some pair of independently optimal trajectories has zero step defect and zero inter-layer defect. A bound by nesting distance holds (Proposition 2). |
| 2. Bounded local defect, unbounded penalty? | **Additively yes, multiplicatively no.** Maximum pair defect 1 still allows gaps that grow linearly. In every matroid, nested OPT ≤ Σ c_i k_i (OPT_i + 1) (Theorem 3), so the coordination ratio is at most k_L. The largest ratio found is 1.2. |
| 3. Depth | Adjacent compatibility is not enough: three layers can have a gap while both adjacent pairs have none. In all data the gap never exceeded the largest gap of any pair. |
| 4. Weaker structural conditions | **Truncations of modular matroids** have the stack property (Theorem 4). This covers every uniform matroid and is strictly weaker than modularity. The property is not closed under restriction or direct sum. |
| 5. A more modular representation | Moving to a modular extension removes coordination cost and lowers every layer's cost (Theorem 5). But every unit saved cost at least one derived vector in all 71,738 instances. So it pays exactly when deriving a vector costs less than acquiring one. |
| 6. Online | **Yes, deterministically.** Recency-greedy is nested and k_i-competitive at every layer, in every matroid (Theorem 6). That ratio is optimal. |

## 1. Problem 1: defects along independently optimal trajectories do not bound the coordination cost

For a two-layer instance, the three quantities below are each minimized over pairs of independently optimal trajectories, computed exactly (`defect_solver.Hierarchy.coupling`):
- **Q1**, the accumulated step defect Σ_t δ(W_i(t), W_i(t+1));
- **Q2**, the accumulated inter-layer defect Σ_t δ(W_1(t), W_2(t));
- **Q3**, the number of times at which W_1(t) ⊄ W_2(t).

Results (`results/gap_vs_defects.csv`):

| Matroid | Ranks | Max pair defect | Instances | With gap | Gap with Q1 = Q2 = 0 | Gap > Q3 |
|---|---|---|---|---|---|---|
| U(3,5) ⊕ p | (2,3) | 1 | 184,906 | 1,984 | 1,984 | 0 |
| U(3,4) ⊕ p | (2,3) | 1 | 161,112 | 181 | 181 | 0 |
| U(3,6) ⊕ p | (2,3) | 1 | 47,849 | 785 | 785 | 0 |
| M(K5) | (2,3) | 1 | 26,159 | 4 | 4 | 0 |
| M(K4) ⊕ p | (2,3) | 1 | 74,571 | 0 | 0 | 0 |
| U(4,6) ⊕ p | (2,3) | 2 | 11,720 | 0 | 0 | 0 |
| U(4,6) ⊕ p | (3,4) | 2 | 13,083 | 293 | 293 | 71 |

**Theorem 1 (no trajectory-defect bound).** There is no function f with f(0) = 0 such that gap ≤ f(Q1, Q2).
- *Proof.* Every one of the 3,247 gap instances has Q1 = Q2 = 0. One recorded instance (`results/gap_examples.csv`): U(3,5) ⊕ p, with W_1 = {3, p}, W_2 = {2, 3, p} and requests 1 1 4 p 0, has nested 6 against 3 + 2. ∎
- **Where the defect actually acts.** The defect that causes a gap sits on flats the nested optimum would need, not on the trajectories the independent optima take. Theorem 4 makes this precise.

**Counting non-nested times is not a bound either.** Gap > Q3 in 71 instances of U(4,6) ⊕ p at ranks (3,4).

**Proposition 2 (nesting-distance bound; any matroid, any depth).** Take independently optimal trajectories W_i(t). Let D_i be the shortest-path replacement metric on rank-k_i flats. Define V_1 = W_1 and, for each i, let V_i(t) be the rank-k_i flat containing V_{i−1}(t) that is nearest to W_i(t). Write ν_i(t) = D_i(W_i(t), V_i(t)). Then

  gap ≤ 2 Σ_i c_i Σ_t ν_i(t).

- *Proof.* V is nested and feasible, since x_t ∈ W_1(t) = V_1(t).
- By the triangle inequality, D_i(V_i(t−1), V_i(t)) ≤ ν_i(t−1) + D_i(W_i(t−1), W_i(t)) + ν_i(t). Sum over t; ν_i(0) = 0 because the start is nested. ∎
- This is weak: in modular lattices ν can be positive while the gap is 0.

## 2. Problem 2: additive growth with bounded defect, multiplicative control always

**The gap is unbounded with bounded defect.**
- The maximum pair defect of U(3,5) ⊕ p is 1.
- With separating segments the gap grows linearly in the number of copies (`../hierarchy/HIERARCHY.md`: gaps 1, 3, 5; ratio 79/74 at 5 copies). Those gaps came from a solver that slightly undercounts in non-modular matroids (§7), so they are lower bounds.
- **Plain repetition does not compound.** Repeating a minimal gap pattern gives gaps 1, 0, 0, ... for U(3,4) ⊕ p and 1, 0, 0, 1, 0, 0, 1, 0 for U(3,5) ⊕ p over 1 to 8 repetitions (`results/growth.csv`). Growth needs separators that reset the state.

**Theorem 3 (multiplicative control in every matroid).** Run the recency-greedy algorithm of Theorem 6 from a basis adapted to the initial chain. Each layer pays at most k_i (OPT_i + 1). Hence

  nested OPT ≤ Σ c_i k_i (OPT_i + 1),  so  gap ≤ Σ c_i (k_i − 1) OPT_i + Σ c_i k_i.

So the coordination ratio is at most k_L plus an additive term, whatever the defects. This comes from an online algorithm, so it is far from tight.

**Largest ratios found** (`results/coordination_ratio.csv`):

| Matroid | Weights (1,1) | (1,4) | (4,1) |
|---|---|---|---|
| U(3,5) ⊕ p | 1.2 | 1.091 | 1.091 |
| U(3,4) ⊕ p | 1.167 | 1.083 | 1.056 |

The true worst-case coordination ratio is open, somewhere between these values and k_L.

## 3. Problem 3: depth

Data from `results/depth.csv`, checked independently in `results/depth_verified.csv`.

| Matroid | Ranks | Instances | 3-layer gap | Gap with both adjacent pairs gap-free | Gap > largest pair gap |
|---|---|---|---|---|---|
| U(4,6) ⊕ p | (2,3,4) | 19,375 | 377 | 6 | 0 |
| U(5,7) ⊕ p | (2,3,4) | 1,456 | 0 | 0 | 0 |
| M(K6) | (2,3,4) | 1,286 | 0 | 0 | 0 |

**Adjacent near-compatibility is not enough.**
- **The instance.** U(4,6) ⊕ p (p = 6), with W_1 = {4, p}, W_2 = {0, 4, p}, W_3 = {0, 4, 5, p} and requests p 2 0 5 p 1 p 4.
- **Gaps:** 1 for the three layers; 0 for layers (1,2) and (2,3); 1 for (1,3).
- **So the incompatibility lives in the non-adjacent pair.**

**Conjecture D (pairwise control).** The gap of a hierarchy is at most the largest gap among its two-layer sub-hierarchies, so a hierarchy whose every pair is compatible is compatible.
- It held in every instance above.
- `HIERARCHY.md` Proposition 4 gives the matching lower bound: the gap is monotone in adding layers.

## 4. Problem 4: conditions weaker than modularity

**Correction.**
- U(3,4) ⊕ p, which `STACK_THEOREM.md` §10 listed as a candidate, has gaps. The verified instance is W_1 = {3, p}, W_2 = {2, 3, p}, with requests 2 p 0 1 p 3 p 0 (nested 8 against 5 + 2).
- The referee found a shorter one at length 6: W_1 = {0, p}, W_2 = {0, 1, p}, requests 2 1 3 p 0 3, nested 7 against 6.
- The earlier exhaustive search reached only length 5.

**Theorem 4 (truncations of modular matroids).** Suppose M and a modular matroid N on the same ground set have the same flats of rank ≤ k_L, that is, T_{k_L + 1}(M) = T_{k_L + 1}(N). Then every hierarchy in M with top rank ≤ k_L has nested OPT = Σ c_i OPT_i. In particular, every truncation of a modular matroid has the universal stack property.
- *Proof.* The states (flats of ranks k_i), the replacement costs (ranks of intersections, which are again flats of rank ≤ k_L), the requests and the multi-step moves are identical in M and N. So the instance is the same, and Theorem E applies in N. ∎
- **It is strictly weaker than modularity.**
  - **Uniform matroids.** Every U(r, n) is the truncation of the free matroid, so hierarchical caching in U(r, n) is multi-level paging. Data: U(4,5) and U(4,6), 0 gaps in 313,375 instances.
  - **T_5(F_7 ⊕ F_7)** is non-modular, with maximum defect 1. It showed 0 gaps in 6,618 instances.
  - **U(4,6) ⊕ p at ranks (2,3)**, since T_4(U(4,6) ⊕ p) = U(4,7). This explains its 0 gaps there, against 293 at ranks (3,4).
- **What this says about the defect.** Replacement cost sees only intersections. A defect that arises at joins of top rank, as in a truncation, is invisible to it. So δ is the wrong measure for replacement cost. The relevant structure is the meet-semilattice of flats up to rank k_L.

**Not sufficient.** Supersolvability: M(K5) is supersolvable (K5 is chordal; [Stanley 1972](https://doi.org/10.1007/bf02945028) (not read in full)) and fails.

**Not necessary, possibly.**
- M(K4) ⊕ p is not a truncation of a modular matroid: its coplanar lines {12, 34} and {13, 24} do not meet.
- Yet it showed no gap in 240,943 random instances. The referee's exhaustive search over all 32 fixed nested starts and every sequence up to length 6 (3.76 million instances) also found none, under both costs.
- It is the open test case.

**Closure properties.**
- **Not closed under restriction.** U(3,5) ⊕ p is a restriction of the modular PG(2,4) ⊕ point (a conic's five points) and fails. More generally, every representable matroid is a restriction of a projective geometry.
- **Not closed under direct sum.** U(3,5) (rank 3) and a point each have the property, but U(3,5) ⊕ p does not.
- **Contraction.** The class in Theorem 4 is closed under contraction, since T_r(N)/e = T_{r−1}(N/e) and contractions of modular matroids are modular. Whether the property itself is closed under contraction is open.

**Survey of rank-4 non-modular matroids** (`results/rank4_survey.csv`):

| Matroid | Truncation of a modular matroid? | Result |
|---|---|---|
| U(4,5), U(4,6) | yes | 0 gaps (194,501 and 118,874 instances) |
| M(K4) ⊕ p | no | 0 gaps in 166,372 instances; referee exhaustive to length 6 |
| non-Fano ⊕ p | no | gaps (24 of 93,230); shortest length 6 |
| AG(3,2) | no | gaps (243 of 69,020); shortest length 6 |
| U(3,4) ⊕ p, U(3,5) ⊕ p, U(3,6) ⊕ p, M(K5) | no | gaps |

**Conjecture T.** A matroid has the universal stack property for replacement cost if and only if it is a truncation of a modular matroid, apart from rank ≤ 3, where every matroid has it. M(K4) ⊕ p is the case that would refute the "only if".

## 5. Problem 5: moving to a more modular representation

**Theorem 5 (modular extension).** Let M be a restriction of a modular matroid N with the same rank function on M, and let caches be any flats of N. Then

  nested OPT_N = Σ c_i OPT_i^N ≤ Σ c_i OPT_i^M ≤ nested OPT_M.

- *Proof.* cl_N maps an M-schedule to an N-schedule with the same ranks. Its distances do not increase, because cl_N(A ∩ B) ⊆ cl_N A ∧ cl_N B. Nesting and feasibility are preserved. The equality is Theorem E in N. ∎
- **So the transformation removes coordination cost and weakly lowers every layer's cost.** Its price is derivation: an N-flat's basis may need vectors that are not elements of M.

**Derivation accounting** (`embedding.derivations`). A move A → B in N needs derived vectors for:
- the part kept, A ∧ B, beyond what elements of M span;
- the new part of B, beyond what A ∧ B and the elements of M inside B span.

**Proposition 5a.** For a move between two flats spanned by elements of M, the acquisition saved, d_M(A, B) − d_N(cl A, cl B) = r_N(cl A ∧ cl B) − r_M(A ∩ B), equals exactly the number of derived vectors the kept part needs. Every rank of acquisition saved through the defect costs one derivation.

**Exact computation** for U(3,5) ⊕ p inside PG(2,4) ⊕ p, ranks (2,3), with exact Pareto fronts of (acquisition, derivations) over N-schedules (`results/embedding_summary.csv`):
- **71,738 instances**, 742 of them with a coordination gap in M.
- **N is cheaper in acquisition in 30,769**, including all 742 gap instances. It is **never** cheaper without derivations, and **never** cheaper once derivations cost 1 each.
- **Break-even derivation price:** 1 in 24,793 instances, and below 1 (1/2, 1/3, ...) in the rest.

**Answer.** A modular extension justifies itself exactly when deriving a vector costs less than acquiring one; in every computed instance, no saving survives at equal prices. Proposition 5a proves the equal-price statement for moves between flats spanned by M. In general it is a conjecture supported by these instances.

**Not every matroid has a modular extension.** One exists exactly when M is a restriction of a modular matroid. For rank ≥ 4 that means representable over a division ring. The Vámos matroid has none; this is a standard fact, not checked here. Modular extensions and the sticky-matroid question are studied in [Kantor 1974](https://doi.org/10.1016/0097-3165(74)90005-3) (not read in full), [Hochstättler and Wilhelmi 2019](https://doi.org/10.1007/s00012-019-0584-6) (not read in full) and [Shin 2021](https://arxiv.org/abs/2108.04757) (preprint, not read in full). The last proves Kantor's conjecture in rank 4.

## 6. Problem 6: a common nested online process

**Recency-greedy (LRU-basis).**
- Keep a list of requested elements, most recent first. On each request, move it to the front.
- Layer i holds the closure of the first k_i elements chosen greedily, in list order, that are independent.
- The greedy sequence is the same for every rank, so the layers are always nested.

**Theorem 6 (any matroid).** Each layer of recency-greedy pays at most k_i (OPT_i + 1). By the paging embedding of `PROOFS.md` Theorem A, no deterministic online algorithm does better than k_i at a layer of rank k_i < r(M). So one nested process attains the optimal deterministic ratio at every layer simultaneously.

*Proof.*
1. **Cost per request.** Let I be the first k − 1 greedy elements before request x. After x moves to the front, the greedy scan picks x and then spans cl(x ∪ I) by the time it passes I's last element. Elements skipped before were dependent on earlier greedy elements, so they stay dependent.
   - If x ∉ cl(I) and x ∉ W_k, the new W'_k = cl(x ∪ I) meets W_k in cl(I), of rank k − 1. The cost is 1.
   - If x ∈ W_k, the new flat is W_k. The cost is 0.
2. **Phases.** A phase is a maximal run of requests whose closure has rank ≤ k. A phase's requests are the most recent list entries, so the greedy prefix spans their closure. Each miss inside a phase raises that closure's rank, so there are at most k misses per phase.
3. **OPT.** By the window argument, OPT pays at least 1 per phase boundary. Hence ALG_k ≤ k (#phases) ≤ k (OPT_k + 1). ∎

**Checks** (`results/online_recency.csv`):
- **Instances:** GF(2)^4, GF(3)^3, U(3,5) ⊕ p and M(K5), depths 2 and 3, 445,532 random and adversarial runs.
- **The bound was never violated.** The largest ALG_i/OPT_i per layer equals k_i exactly, so the ratio is tight.
- **On the sequence of `PROOFS.md` §4,** where refresh-LRU's ratio is unbounded: recency-greedy pays 4, FIFO-basis 6, and OPT 2.
- **Why recency-greedy succeeds where refresh-LRU fails.** It refreshes the request itself, not the elements that represent it.
- **FIFO-basis is not nested across ranks.** Its insertions depend on the rank.

**Randomized.** Whether a nested randomized process attains every layer's optimal randomized ratio is open. Only the hyperplane layer's optimal hedge is known, and realizable monotonicity can fail on general posets (`HIERARCHY.md` §5).

**Novelty.** On the free matroid, recency-greedy is LRU. That LRU is a stack algorithm ([Mattson et al. 1970](https://doi.org/10.1147/sj.92.0078)) and k-competitive ([Sleator and Tarjan 1985](https://doi.org/10.1145/2786.2793) (not read in full)) is classical. The matroid version with this phase proof is, as far as I found, not in the literature, but I did not search for it specifically.

## 7. Corrections and caveats

1. **U(3,4) ⊕ p is not a stack-property candidate** (§4).
2. **The nested solver of `hier_solver.py` and `stack_greedy.exact_fixed_start`** closes each layer's cost by shortest paths before forming chain costs.
   - That is a relaxation in non-modular matroids, where layer costs need not be metrics: a layer's shortcut may leave the nested chains. It undercounts gaps there; the referee found 92 against 131 at U(4,6) ⊕ p ranks (3,4).
   - Gaps it reports are real, but its "no gap" counts in non-modular matroids (`HIERARCHY.md`, `STACK_THEOREM.md` §§8 and 10) are lower bounds on the true gap counts.
   - Modular results are unaffected. `defect_solver.py` is exact and is used for everything in this note.

## 8. Prior art

- **"Modular defect" as a term** appears in the work on sticky matroids and Kantor's conjecture, where non-modular pairs of flats decide whether amalgams exist: [Hochstättler and Wilhelmi 2019](https://doi.org/10.1007/s00012-019-0584-6); [Shin 2021](https://arxiv.org/abs/2108.04757); [Csirmaz 2019](https://arxiv.org/abs/1909.02353) (all not read in full).
- **Modular cuts and extensions:** [Crapo 1965](https://doi.org/10.6028/jres.069b.003); [Brylawski 1975](https://doi.org/10.1090/s0002-9947-1975-0357163-6) (modular flats); [Brylawski 1979](https://doi.org/10.1002/sapm1979613211) (embeddings into uniform geometries); [Wanner and Ziegler 1991](https://doi.org/10.1016/s0195-6698(13)80117-5) (supersolvable extensions). All not read in full.
- **Multi-level caching:** [Wong, Ganger and Wilkes 2000](https://doi.org/10.21236/ada396854) (not read in full) on exclusive caching. The inclusion property is [Mattson et al. 1970](https://doi.org/10.1147/sj.92.0078).
- **I found no work on hierarchical closure caching or a defect-based coordination bound.** The searches were a few keyword and semantic queries; they do not establish absence.
