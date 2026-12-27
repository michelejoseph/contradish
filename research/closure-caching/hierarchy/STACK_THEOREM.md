# The modular stack theorem for hierarchical closure caching (working note, 2026-12-24; published openly 2026-12-26)

**Status.**
- The proof is Michele's, for linear spaces and then for modular matroids.
- This note checks every step for an arbitrary modular geometric lattice and writes out the steps the sketch leaves implicit.
- I found no error. Three points needed to be stated explicitly (§2, §4, §6). None changes the argument.
- **This is one verification, by me.** Like the three-way tie proof, the theorem should go to an independent referee and a human expert before `MANUSCRIPT.md` changes. The three-way tie proof, its two referee reports and its human-review requirement are untouched.
- The code is `stack_greedy.py`; the tables are in `results/`.

**Result.** Let N be a modular matroid, with any depth L, any ranks k_1 ≤ ... ≤ k_L, any positive weights and any nested initial chain. Then for every request sequence,

  nested OPT = Σ_i c_i OPT_i.

So Conjecture H of `HIERARCHY.md` holds for every modular matroid, not only linear spaces. A nested furthest-in-future rule attains it, and is optimal in every layer at once. On the free (Boolean) matroid this is the classical fact that Belady's MIN is a stack algorithm ([Mattson et al. 1970](https://doi.org/10.1147/sj.92.0078)); §9 discusses novelty.

## 1. Setting and the four uses of modularity

- **The lattice.** L is the lattice of flats of N, a modular geometric lattice. r is rank, ∧ is intersection and ∨ is closure of the union.
- **Cost.** Moving a rank-k flat A to a rank-k flat B costs d(A,B) = k − r(A ∧ B). By the rank identity this equals the acquisition cost r(A ∨ B) − r(A). The two coincide exactly when (A, B) is a modular pair (§8).
- **The hierarchy.**
  - **State:** a chain W_1 ≤ ... ≤ W_L with r(W_i) = k_i.
  - **Service:** after request x_t is served, x_t ∈ W_1.
  - **Moves:** between requests, any sequence of chain moves is allowed, each layer charged c_i d per step.
  - **OPT_i** is the optimum of layer i alone, from W_i^0, with the constraint x_t ∈ W_i.
- **d is a metric here,** so multi-step moves never beat direct ones. By modularity, r(A ∧ C) ≥ r(A ∧ B ∧ C) ≥ r(A ∧ B) + r(B ∧ C) − k. Hence d(A,C) ≤ d(A,B) + d(B,C).

Every step below uses one of four consequences of modularity:

- **(R) Rank identity.** r(Y) + r(Z) = r(Y ∨ Z) + r(Y ∧ Z).
- **(ML) Modular law.** If X ≤ Z, then (Y ∨ X) ∧ Z = (Y ∧ Z) ∨ X.
- **(Mono) Monotone meets.** If Z ≤ Y, then r(Y ∧ F) − r(Z ∧ F) ≤ r(Y) − r(Z) for every flat F.
  - *Proof.* Z ∨ (Y ∧ F) ≤ Y. By (R) its rank is r(Z) + r(Y ∧ F) − r(Z ∧ F), and this is at most r(Y). ∎
  - In a geometric lattice, semimodularity gives only r(Z ∨ (Y ∧ F)) ≤ r(Z) + r(Y ∧ F) − r(Z ∧ F), which bounds nothing here.
- **(Sub) Subsets of adapted bases.** Let B be independent, and let B ∩ F span F. Then for every S ⊆ B, cl(S) ∧ F = cl(S ∩ F).
  - *Proof.* By (R), r(cl(S) ∧ F) = |S| + |B ∩ F| − |S ∪ (B ∩ F)| = |S ∩ F|. Also cl(S ∩ F) ≤ cl(S) ∧ F. ∎

**Contraction.** For an atom X, the interval [X, 1] is again a modular geometric lattice, with rank r − 1. Intervals of modular lattices are modular, and intervals of geometric lattices are geometric. Everything above therefore applies there.

## 2. Lemma A: two chains have a common adapted basis

**Lemma A.** Let 0 = U_0 ≤ U_1 ≤ ... ≤ U_n = 1 and 0 = F_0 ≤ ... ≤ F_m = 1 be chains in a modular geometric lattice. Then there is an independent set B such that, for all i and j, B ∩ U_i ∩ F_j is a basis of U_i ∧ F_j.

*Proof (Michele's grid construction, with the implicit steps written out).*
- Set B(i,j) = ∅ when i = 0 or j = 0.
- **Induction claim.** B(i,j) is a basis of U_i ∧ F_j, containing B(i−1, j) and B(i, j−1).
- **The two sets share exactly B(i−1, j−1).**
  - Suppose e ∈ B(i−1, j) ∩ B(i, j−1). Then e ≤ U_{i−1} ∧ F_j ∧ U_i ∧ F_{j−1} = U_{i−1} ∧ F_{j−1}.
  - That flat is spanned by B(i−1, j−1) ⊆ B(i−1, j).
  - B(i−1, j) is independent, so e ∈ B(i−1, j−1).
- **The union is independent.**
  - Its closure is (U_{i−1} ∧ F_j) ∨ (U_i ∧ F_{j−1}).
  - By (R), the rank is |B(i−1,j)| + |B(i,j−1)| − |B(i−1,j−1)|, which is the size of the union.
- **Extend it** to a basis of U_i ∧ F_j. That flat contains both pieces.
- **The final set B = B(n, m) is adapted.**
  - B(i, j) ⊆ B is independent and spans U_i ∧ F_j.
  - So no other element of B lies in U_i ∧ F_j, and B ∩ U_i ∩ F_j = B(i, j). ∎

**The implicit step.** Both chains must end at the top, or at least the grid must run to a common upper bound. Otherwise the last extension step can add elements inside an earlier U_i, and the final set fails to be adapted. In the application, append 1 to both chains. `stack_greedy.py` does this, and its assertion checked independence of every union on every run.

This lemma is standard. Two chains in a modular lattice generate a distributive sublattice ([Birkhoff 1940](https://doi.org/10.1090/coll/025) (not read in full)). For vector spaces it is the adapted basis behind the Bruhat decomposition.

## 3. The rule

At request x, let X = cl(x), an atom. Work in [X, 1].
- **The two chains.**
  - U_i = W_i ∨ X, which are nested because the W_i are.
  - F_0 = X ≤ F_1 ≤ ..., the joins of X with the successive future requests, with 1 appended.
- **The basis.** Take a common adapted basis B of the two chains (Lemma A, in [X, 1]). Order it by the index of entry into F, breaking ties by one fixed total order.
- **The new layer.** W_i' = X ∨ cl(S_i), where S_i is the first k_i − 1 elements of B ∩ U_i.
- **Write a_i = [x ∉ W_i].**
  - In [X, 1], U_i has rank k_i − 1 + a_i, so S_i exists and r(W_i') = k_i.
  - On a hit (a_i = 0), S_i spans U_i = W_i, so W_i' = W_i.

**Lemma B (the rank formula).** For every j,

  r(W_i' ∧ F_j) = min(k_i, r(W_i ∧ F_j) + a_i).

*Proof.*
- By (Sub) in [X, 1], r(W_i' ∧ F_j) = 1 + |S_i ∩ F_j|.
- S_i is an initial segment, in entry order, of B ∩ U_i. So |S_i ∩ F_j| = min(k_i − 1, |B ∩ U_i ∩ F_j|).
- By Lemma A, |B ∩ U_i ∩ F_j| = r(U_i ∧ F_j) − 1.
- By (ML) with X ≤ F_j, U_i ∧ F_j = (W_i ∧ F_j) ∨ X. By (R) its rank is r(W_i ∧ F_j) + 1 − r(W_i ∧ X) = r(W_i ∧ F_j) + a_i. ∎

**The cost of the rule is exactly a_i per layer.** On a miss, W_i' ≤ U_i, which has rank k_i + 1. By (R), r(W_i ∧ W_i') ≥ 2k_i − (k_i + 1). Also W_i' ≠ W_i, since X ≤ W_i' and X ≰ W_i. So d = 1. Every feasible move pays at least a_i.

## 4. Lemma C: the truncations stay nested

**Lemma C.** S_i ⊆ S_{i+1}, so W_i' ≤ W_{i+1}'.

*Proof.*
- Since W_i ≤ W_{i+1}, x ∉ W_{i+1} implies x ∉ W_i. So a_{i+1} ≤ a_i.
- The new elements number |B ∩ U_{i+1}| − |B ∩ U_i| = (k_{i+1} − k_i) + (a_{i+1} − a_i) ≤ k_{i+1} − k_i.
- In the common order, the elements of B ∩ U_{i+1} up to the last element of S_i are S_i and some of the new elements. There are at most (k_i − 1) + (k_{i+1} − k_i) = k_{i+1} − 1 of them, so S_i lies inside the first k_{i+1} − 1, which is S_{i+1}. ∎

**The implicit step.** All layers must break ties in entry order by the same total order. With independent tie-breaking per layer, S_i can fail to be an initial segment of S_{i+1}.

## 5. Theorem D: each layer of the rule is single-layer optimal

Fix a layer and drop the index. Let A be the rule's flat, with accumulated cost C, and let B be any competitor's flat, with cost D. Write P_0 = 0 ≤ P_1 ≤ ... for the prefix joins of the remaining requests, x_{t+1}, x_{t+1} ∨ x_{t+2}, and so on.

**Invariant (ChatGPT's).** C ≤ D, and for every j, r(A ∧ P_j) − C ≥ r(B ∧ P_j) − D.

- **Initially** A = B and C = D. At the end, C ≤ D, which is the claim.

**Step.** Request x arrives. The rule pays a = [x ∉ A]. The competitor moves B → B' with X ≤ B', paying e ≥ d(B, B'). Multi-step moves are covered by the triangle inequality, and (Mono) applies along each step.

1. **Lemma M.** r(B' ∧ F) ≤ r(B ∧ F) + d(B, B') for every flat F.
   - Apply (Mono) once, with Y = B' and Z = B ∧ B'. It gives r(B' ∧ F) ≤ r(B ∧ B' ∧ F) + d(B, B').
   - Then r(B ∧ B' ∧ F) ≤ r(B ∧ F).
2. **Costs.** Take F = X = P_1. Then 1 = r(B' ∧ X) ≤ r(B ∧ X) + e ≤ (1 − a) − C + D + e, using the invariant at j = 1. So C + a ≤ D + e.
3. **Prefixes through X.** Let P = X ∨ Q, where Q is a prefix join of the requests after x.
   - If Lemma B gives r(A' ∧ P) = r(A ∧ P) + a, then r(A' ∧ P) − C − a = r(A ∧ P) − C ≥ r(B ∧ P) − D ≥ r(B' ∧ P) − D − e. The last step is Lemma M.
   - If it gives r(A' ∧ P) = k, then k − C − a ≥ r(B' ∧ P) − D − e, by step 2 and r(B' ∧ P) ≤ k.
4. **Removing the current request from the prefixes** (the step to check).
   - The new invariant must hold for Q, not X ∨ Q.
   - Both A' and B' contain X. By (ML), A' ∧ (X ∨ Q) = X ∨ (A' ∧ Q), and by (R), r(A' ∧ Q) = r(A' ∧ P) − 1 + r(X ∧ Q). The same holds for B' with the same correction r(X ∧ Q).
   - Subtracting the same quantity from both sides preserves the inequality.
   - For Q = 0 the inequality is step 2 itself. ∎

**Corollary (free start).** Suppose the initial chain is acquired from nothing, as in `HIERARCHY.md`. Take W_i^0 to be spanned by the first k_i elements of a basis adapted to the future prefixes from x_1. These flats are nested, they contain x_1, and every r(W_i^0 ∧ P_j) = min(k_i, r(P_j)) is maximal. So the invariant holds against every start, and the theorem holds for the free-start problem too.

## 6. Theorem E: the stack theorem

**Theorem E.** For every modular matroid, every depth, all ranks, positive weights, nested initial chain and request sequence, the rule is nested (Lemma C) and pays OPT_i in each layer (Theorem D). Hence

  Σ c_i OPT_i ≤ nested OPT ≤ cost of the rule = Σ c_i OPT_i.

- **The lower bound** is Proposition 1 of `HIERARCHY.md`: project a nested solution onto layer i.
- **The weights play no role.** Proposition 2 of `HIERARCHY.md` explains why: optimality holds layer by layer.

**The third implicit step.** Theorem D runs per layer with that layer's own future flag F. That flag is the same for every layer, since it depends only on x and the future requests. This is why one common basis serves all layers. A per-layer basis would also be optimal per layer, but Lemma C could then fail.

## 7. Computational checks

These test the construction itself against the exact solver, not just the equality. The exact solver is the dynamic program over nested chains in `stack_greedy.exact_fixed_start`, which reuses the costs of `hier_solver.py`. The tables are `results/stack_greedy_checks.csv` and `results/stack_greedy_nonrepresentable.csv`.

| Matroid | Modular | Ranks | Random instances | Rule ≠ exact |
|---|---|---|---|---|
| GF(2)^4 | yes | (2,3) | 120 | 0 |
| GF(3)^4 | yes | (2,3) | 120 | 0 |
| U(2,4) ⊕ F_7 | yes | (2,3), (2,4), (3,4) | 120 each | 0 |
| U(2,4) ⊕ F_7 | yes | (2,3,4) | 40 | 0 |
| F_7 ⊕ PG(2,3) | yes | (2,3), (3,4), (2,4), (2,3,5), (1,3,4) | 25 each | 0 |

- **Each instance** draws its own random nested initial chain, weights from {1, 2, 3, 7} and a sequence of 4 to 12 requests.
- **What was compared.** "Rule ≠ exact" counts instances where some layer of the rule cost more than that layer's exact optimum, or the rule's total exceeded the exact nested optimum. For F_7 ⊕ PG(2,3) the chain space is too large for the nested program, so the comparison is per layer. Per-layer equality already implies the theorem, since the rule is nested.
- **Lemma A's independence assertion** never failed.
- **A sabotaged rule fails.** Ordering the basis by latest entry instead lost to the optimum in 200 of 200 instances on GF(2)^4. So the check can detect a wrong rule.
- **Correction to my own label.** The CSV first called U(2,4) ⊕ F_7 non-representable. It is representable over GF(4), since both summands are. F_7 ⊕ PG(2,3) is the genuinely non-representable test: F_7 forces characteristic 2 and PG(2,3) forces characteristic 3. Its lattice has 448 flats and 0 non-modular pairs, checked exhaustively.

## 8. Cost definitions in the counterexamples

**All counterexamples use the same cost: the replacement cost, meet rank.** Every recorded counterexample (`HIERARCHY.md` §2, `results/`) was computed by `hier_solver.layer_dist`, which charges k − r(W ∩ W'). That is the replacement cost.

**Correction to `HIERARCHY.md`.** Its model section describes this cost as "the number of newly acquired independent dimensions". That phrase is the acquisition cost, r(W ∨ W') − r(W), and the two agree only on modular pairs. In any geometric lattice, semimodularity gives acquisition ≤ replacement, with equality exactly on modular pairs. Your original statement of the problem ("charge each layer c_i times the number of newly acquired independent dimensions") is the acquisition cost.

**Under acquisition cost, both recorded counterexamples vanish** (`results/counterexamples_both_costs.csv`, free start as in `HIERARCHY.md`):

| Instance | Replacement: nested / Σ OPT_i / gap | Acquisition: nested / Σ OPT_i / gap |
|---|---|---|
| U(3,5) ⊕ p, 0 p 1 2 3 4 p | 12 / 11 / 1 | 11 / 11 / 0 |
| M(K5), 03 14 23 12 04 03 12 02 34 14 | 15 / 14 / 1 | 13 / 13 / 0 |

- **With fixed initial chains,** U(3,5) ⊕ p under replacement cost already has a gap at length 4: requests 0, 1, 2, p from W_1 = {3, p}, W_2 = {3, 4, p}. Under acquisition cost the original sequence has no gap from any of the 40 fixed nested chains.
- **Why the counterexamples vanish.** The planes {1,2,p} and {3,4,p} cost 2 apart under replacement but 1 under acquisition. The upper layer's route through planes containing p then stops conflicting with the lower layer.
- **So the recorded counterexamples refute the stack property for the replacement-cost problem only.**
- **The acquisition-cost problem fails too, through a different instance.** A random search found one, and separate code confirmed it (`results/join_gap_verified.csv`).
  - **The instance:** U(3,5) ⊕ p, ranks (2, 3), weights (1, 1).
  - **Initial chain:** W_1 = {1, 3}, W_2 = {0, 1, 2, 3, 4}.
  - **Requests (deletion-minimal):** p 0 2 3 0 p 1 4 0 3.
  - **Under acquisition cost:** nested OPT = 11, while OPT_2 = 7 and OPT_3 = 3, so the gap is 1.
  - **Under replacement cost, the same instance has no gap:** OPT_2 = 8, OPT_3 = 3 and nested OPT = 11.
- **The two costs fail on different instances.** Acquisition cost makes disjoint lines of U(3,5), such as {0,1} and {2,3}, 1 apart, against 2 under replacement cost. The lower layer then has a cheaper route than the upper layer allows. Under replacement cost the route conflict sits in the upper layer instead (§2 of `HIERARCHY.md`).
- **Conclusion.** Neither cost definition gives the stack property outside modular matroids. Theorem E is the case where the two costs coincide.

## 9. Novelty

- **Lemma A** is standard (§2).
- **The single-layer rule** is Belady's furthest-in-future rule ([Belady 1966](https://doi.org/10.1147/sj.52.0078) (not read in full)), carried from pages to the flats of a modular lattice by Lemma A. On the free matroid, flats are subsets and d counts replaced pages, so this is paging exactly. I have not found the modular version in the literature, but this session did not search for it systematically.
- **The stack statement** on the free matroid is the classical result that MIN is a stack algorithm, with the inclusion property ([Mattson et al. 1970](https://doi.org/10.1147/sj.92.0078)). Theorem E is its extension from the Boolean lattice to modular geometric lattices, with weights and arbitrary nested starts.
- **I would present it as that extension.** It is a clean generalization whose key new ingredient is the common adapted basis. Whether it is known in the literature on caching in matroids or subspaces is for the human reviewer to settle.

## 10. Necessity, and the precise remaining conjectures

**Proposition N1 (every matroid of rank at most 3, both costs).** The universal stack property holds.
- *Proof.* Two kinds of layer decouple in every matroid.
  - A layer of rank 1 is forced: W_1 = cl(x). The nesting condition cl(x) ≤ W_2 is the same as layer 2's own feasibility.
  - A full-rank layer is constant.
- In rank ≤ 3, every hierarchy consists of such layers plus at most one other. ∎
- **So modularity is not necessary.** U(3,4) and M(K4) are non-modular and satisfy the property.
- **Nontrivial instances** need 2 ≤ k_1 and k_L ≤ r − 1, hence rank at least 4.

**Rank 4 and above.**
- **No gap was found in the non-modular matroids U(3,4) ⊕ p and M(K4) ⊕ p.**
  - U(3,4) ⊕ p: exhaustive over all 24 fixed nested initial chains and every sequence up to length 5, under both costs. Free start: up to length 9, replacement cost, from earlier.
  - M(K4) ⊕ p: free start up to length 7, from earlier; the fixed-start results are in `results/necessity_and_costs.csv`.
- U(3,4) ⊕ p has the same kind of non-modular pair as the counterexample, the planes {a,b,p} and {c,d,p} meeting in p. So a single non-modular pair of rank-k_2 flats with join of rank k_2 + 1 does not force a gap.

**Random search over non-modular matroids, both costs** (`results/join_cost_search.csv`, 75 s per row, random nested initial chains, 4 to 11 requests):

| Matroid | Ranks | Replacement: instances with a gap | Acquisition: instances with a gap |
|---|---|---|---|
| U(3,5) ⊕ p | (2,3) | 1,601 of 142,492 | 1 of 98,315 |
| U(3,6) ⊕ p | (2,3) | 1,764 of 100,003 | 0 of 39,230 |
| M(K5) | (2,3) | 11 of 61,055 | 3 of 23,397 |
| U(4,6) ⊕ p | (2,3) | 0 of 27,582 | 57 of 13,864 |
| U(4,6) ⊕ p | (3,4) | 677 of 40,497 | 0 of 14,178 |
| U(4,6) ⊕ p | (2,4) | 116 of 19,642 | 1 of 13,028 |
| U(4,6) ⊕ p | (2,3,4) | 31 of 1,746 | 10 of 1,558 |
| M(K4) ⊕ M(K4) | (2,3), (3,4), (2,4) | 0 of 1,486 / 991 / 174 | 0 of 560 / 392 / 171 |

- **The two costs fail on different rank pairs.** In U(4,6) ⊕ p, ranks (2,3) fail only under acquisition cost and ranks (3,4) only under replacement cost.
- **A shortest example under acquisition cost** came from this search: U(4,6) ⊕ p (elements 0 to 5 and p = 6), ranks (2,3), W_1 = {1, p}, W_2 = {1, 4, p}, requests 0 5 3 p 2, nested 8 against 7. It is recorded but not independently re-checked; the U(3,5) ⊕ p instance of §8 is.
- **M(K4) ⊕ M(K4)** (rank 6, non-modular) showed no gap, but its samples are small. It is a second candidate for problem 1.

**Remaining conjectures and problems.**
1. **(Replacement cost, rank ≥ 4.)** Characterize the matroids with the universal stack property. Known so far:
   - every modular matroid has it (Theorem E);
   - U(3,5) ⊕ p and M(K5) do not;
   - U(3,4) ⊕ p and M(K4) ⊕ p are candidates, with no gap within the bounds above. A proof for U(3,4) ⊕ p would show that necessity fails beyond rank 3 too.
2. **(Acquisition cost.)** The stack property fails here too, in U(3,5) ⊕ p (§8), so there is no universal theorem for this cost either. The open question is the same characterization as in problem 1, for this cost. The search over five non-modular matroids is in `results/join_cost_search.csv`.
3. **(Single layer, non-modular.)** In non-modular matroids, Lemma A can fail and the rule is undefined. Is there a single-layer offline optimum with a Belady-type description?
4. **(Online.)** The coupling question of `HIERARCHY.md` §5 for the optimal hedges is unchanged by this theorem, which is offline.
5. **(Derived operations.)** `HIERARCHY.md` §8 is unchanged. Wherever derived objects keep the closure system modular, Theorem E now applies.

## 11. Addendum: the prediction bound for hierarchies

`PROOFS.md` §5 proved, for one layer, that following the predicted optimum costs at most OPT(actual) + 4η, where η is the number of mispredicted requests. The stack theorem extends this to hierarchies, layer by layer.

**Nested follow-the-prediction (nested FTP).**
- Compute the rule's nested schedule S_1, S_2, ... on the predicted sequence p.
- At step t, move to S_t.
- If the actual request x_t is not in S_t's bottom layer, apply one step of the rule for x_t with any basis order, called a nested repair.

**Lemma R (nested repair).** In a modular lattice, for any nested chain and request x, one step of the rule with any common order gives a nested chain containing x. It costs a_i ≤ 1 in each layer. This is Lemmas B and C, which use the future order only to choose among bases.

**Theorem P.** If p differs from the actual sequence a in η positions, nested FTP costs at most OPT_i(a) + 4η in every layer i. Hence its total is at most nested OPT(a) + 4η Σ c_i, by Theorem E.

*Proof.*
1. **FTP against the predicted optimum.** A repair at step t costs at most 1 per layer. Returning to S_{t+1} from the repaired chain costs at most 1 more than d(S_t, S_{t+1}), by the triangle inequality, since d is a metric in modular lattices (§1). So FTP_i ≤ (layer-i cost of the schedule) + 2η = OPT_i(p) + 2η, because the rule's schedule is layer-optimal for p (Theorem D).
2. **The predicted optimum against the actual one.** Take a layer-i optimal schedule for a. At each mismatched position t:
   - repair it to a flat containing p_t, at cost at most 1. Some rank-k_i flat containing p_t lies within distance 1 of any rank-k_i flat;
   - return at the next step, at cost at most 1 more.
   The result is feasible for p, so OPT_i(p) ≤ OPT_i(a) + 2η. ∎

**Check** (`../graded/results/hier_predictions.csv`, against exact per-layer optima):
- GF(2)^4 with ranks (2,3), GF(3)^3 with (1,2), GF(2)^5 with (2,3,4) and GF(3)^4 with (2,3); 150 random instances each, η ≤ 4.
- No violation in 600 instances. The largest observed (FTP_i − OPT_i)/η was 3.

**Not extended.** The robust combination of `PROOFS.md` (doubling against FIFO-basis) would need a nested online algorithm with a proven ratio. The coupled random replacement of `HIERARCHY.md` Proposition 5 is the candidate, but I have not written out the combination.

## 12. Independent adversarial review, and corrections (2026-12-25)

Additive section; §§1 to 11 are unchanged.

**The review.** An independent referee wrote its own solvers and tried to break the proof. Its report and code are in `referee_stack/` (`REFEREE_STACK.md`).

**Verdict: correct with fixes.** The referee found no error in Theorem E or its proof: Lemmas A, B and C, Theorem D steps 2 to 4, the free-start corollary and Theorem P.
- **Rule against exact solver.** 3,220 random instances across 8 modular lattices, at depths 2 to 4. These include F_7 ⊕ PG(2,3) and a non-Desarguesian nearfield plane of order 9, which no division ring coordinatizes. Mismatches: 0.
- **Exhaustive runs** on small modular matroids found no gap.
- **The checks can fail.** Sabotaged rules fail, and every non-modular gap of §8 is reproduced.

**Fixes adopted:**
1. **§2, "the implicit step".**
   - *What it should have said.* The grid's final set is adapted to the two chains whatever their tops. What the application needs is that the F chain reaches the top, so that B ∩ U_i spans U_i and every element has an entry index.
   - *Where (Sub) runs.* Inside U_L, or with the U chain also topped.
   - *The code.* `stack_greedy.py` appends the top to F only. This is harmless for the reason above.
2. **§§1 and 3.** A loop request is served free and skipped; X = cl(x) is an atom only for non-loops. Also state k_1 ≥ 1.
3. **§10, Proposition N1.** Multi-step moves cannot break the decoupling in rank ≤ 3. The only non-trivial layer has rank 2, where d takes values in {0, 1, 2} and is therefore a metric.
4. **§11.** The bound 4η is attained: the referee's runs reached (FTP_i − OPT_i)/η = 4.0. So the constant cannot be improved by this analysis.

**Substantive correction to §10.**
- **U(3,4) ⊕ p is not a candidate.** Under replacement cost from fixed starts, the shortest gap has length 6: W_1 = {0, p}, W_2 = {0, 1, p}, requests 2 1 3 p 0 3, nested 7 against 6. A length-8 instance is in `../defect/results/U34p_gap_verified.csv`.
- **The sentence about non-modular pairs is withdrawn.** It said that a single non-modular pair of rank-k_2 flats with join of rank k_2 + 1 does not force a gap; it rested on U(3,4) ⊕ p.
- **No gap there under the other models.** None was found under acquisition cost up to length 7, or from a free start up to length 9.

**The solver caveat.** The nested solver of `hier_solver.py` and `stack_greedy.exact_fixed_start` closes each layer's cost before forming chain costs.
- In non-modular matroids, where a layer's cost need not be a metric, that is a relaxation. Its "no gap" counts there are lower bounds on the true gap counts; at U(4,6) ⊕ p ranks (3,4), the exact count is 131 against 92.
- Gaps it reports are real, and modular results are unaffected. `../defect/defect_solver.py` is exact.

**A positive replacement for the §10 candidates.** `../defect/DEFECT.md` Theorem 4: every truncation of a modular matroid has the universal stack property for replacement cost. This includes every uniform matroid, which is non-modular for 3 ≤ r ≤ n − 2. So modularity is sufficient but not necessary in every rank. M(K4) ⊕ p, which is not such a truncation, remains open. The referee's exhaustive search to length 6 over 3.76 million instances found no gap there.
