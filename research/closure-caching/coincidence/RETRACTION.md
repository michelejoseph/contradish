# Flag profiles: the stack theorem on every modular lattice, modular geometry reduced to paging, and value versus decision lifting (working note, 2026-12-25; published openly 2026-12-26)

Michele Joseph (contradish research). Folder: `research/closure-caching/coincidence/`.

**Preservation.**
- `COINCIDENCE.md`, `NOVELTY.md` and every protected file are unchanged.
- Corrections to `COINCIDENCE.md` are recorded in §9 of this note, not in that file.
- The compounding and certified-construction directions stay closed.

**Labels.** As in `COINCIDENCE.md`: [Proved], [Exact] (reproducible exact computation, `retraction_checks.py`), [Observed], [Conjecture], [Classical] or [Prior art].

## 0. Summary

1. **Item 1 (finite-length modular lattices).** The conclusion is correct. It holds in more generality than the sketch claims: requests may be arbitrary elements, not only atoms or join-irreducibles (Theorem A).
   - The proof here does not use the two-chain theorem. It uses only the modular law, Belady's exchange argument for requests of several pages, and a nesting lemma.
   - The sketch as written has two missing steps:
     - that a state maximizing every future intersection rank is optimal (a dominance lemma);
     - that the prefixes chosen separately in each layer nest.
   - Both are supplied here (Lemmas B and N).
2. **Item 2 (the Boolean counterexample).** Verified exactly: OPT_1 = 5, OPT_2 = 12, nested 18. This refutes the asymmetry suggested in `COINCIDENCE.md` §5.2 and resolves its open problem O1 (§4 below).
3. **Item 3 (the flag-to-page reduction).** Proved for every complemented modular lattice of finite length (Theorem B).
   - Complemented modular lattices of finite length are exactly the modular geometric lattices, the lattices of flats of modular matroids.
   - The reduction holds for arbitrary requests and for every movement cost that is nondecreasing in each layer's distance.
   - Consequence: whether hierarchical costs compose there depends only on the cost functions and the rank, not on q or on the geometry (Corollary B1).
   - The reduction is the classical retraction of a building onto an apartment, with its centre moving backward in time (§7).
4. **Item 4 (three properties).**
   - Exact reduction does not imply exact decomposition (proved).
   - Prefix dominance appears not to imply it either: dominance held in every tested pair under concave costs, where decomposition fails. That direction is evidence, not proof.
   - Decision-exact reduction is characterized intrinsically: it holds exactly on complemented lattices (§5).
5. **Item 5 (value versus decision).** Yes: on modular lattices that are not complemented, the profile representation preserves every optimal value under height cost, yet some optimal abstract decisions cannot be carried out (§6).
   - The extra information needed to lift a decision is either a common adapted atom basis (an apartment) or, for the truncate-and-join moves, the prefix of the future flag.
6. **Item 6.** §7 compares with building retractions, abstract interpretation, state aggregation, bisimulation and optimization-preserving quotients.
   - The ingredients are classical. The new parts are their use for hierarchical caching and the time-reversed construction of the retraction centre.

## 1. Profiles relative to a complete flag

**Setting.** L is a modular lattice of finite length n with height h. A complete flag is F = (F_0 = 0 < F_1 < … < F_n = 1) with h(F_j) = j.

**Profile.** For W ∈ L, the profile is P_F(W) = { j : W ∧ F_j ≰ F_{j−1} }.

**Lemma P [Proved].**
- (i) h(W ∧ F_j) − h(W ∧ F_{j−1}) ∈ {0, 1}, so |P_F(W)| = h(W).
- (ii) W ≤ W′ implies P_F(W) ⊆ P_F(W′).
- (iii) P_F(W ∧ W′) ⊆ P_F(W) ∩ P_F(W′). Hence h(W ∧ W′) ≤ |P_F(W) ∩ P_F(W′)|, and for h(W) = h(W′) = k, d_h(W, W′) ≥ |P_F(W′) ∖ P_F(W)|.
- (iv) If the flag passes through x (F_{h(x)} = x), then x ≤ W if and only if {1, …, h(x)} ⊆ P_F(W).

*Proof.*
- (i) Since h is a valuation, h(W ∧ F_j) − h(W ∧ F_j ∧ F_{j−1}) = h((W ∧ F_j) ∨ F_{j−1}) − h(F_{j−1}) ≤ 1.
- (ii) If W ∧ F_j ≰ F_{j−1}, then W′ ∧ F_j ≥ W ∧ F_j is not below F_{j−1} either.
- (iii) Apply (ii) to W ∧ W′ ≤ W and W ∧ W′ ≤ W′.
- (iv) x ≤ W if and only if h(W ∧ x) = h(x), and by (i) that means all of 1, …, h(x) are jumps. ∎

**Future flags.** Let x_1, …, x_T be the requests. The flags are built backward:
- F^{(T)} is any complete flag through x_T.
- Given G = F^{(t+1)}, the flag F^{(t)} is a maximal chain from 0 to x_t followed by x_t ∨ G_1, x_t ∨ G_2, …, with repeats removed.
- This is a complete flag through x_t, because h(x_t ∨ G_j) − h(x_t ∨ G_{j−1}) = 1 − [h(x_t ∧ G_j) − h(x_t ∧ G_{j−1})].

**Lemma S (relabelling at service) [Proved].** Let x = x_t ≤ W, F = F^{(t)} and G = F^{(t+1)}. Call j an *x-position* of G when x ∧ G_j > x ∧ G_{j−1}; there are h(x) of them. Define the bijection π_t on positions:
- the p-th of positions 1, …, h(x) goes to the p-th x-position of G;
- position h(x) + r goes to the r-th position of G that is not an x-position.

Then P_G(W) = π_t(P_F(W)).

*Proof.*
1. By the modular law (x ≤ W): W ∧ (x ∨ G_j) = x ∨ (W ∧ G_j).
2. So h(W ∧ (x ∨ G_j)) = h(x) + h(W ∧ G_j) − h(x ∧ G_j).
3. At positions of G that are not x-positions, F has a step, and W's jump indicator is the same in F and in G.
4. At x-positions, F has no step, and W jumps in G because x ≤ W (Lemma P(ii) applied to x). ∎

**Consequence.** Every caching instance on L defines a **virtual paging instance**:
- pages are the positions, tracked through the bijections π_t;
- request t asks for the block of pages {1, …, h(x_t)};
- a state W corresponds to the page set P_{F^{(t)}}(W).

Lemma P(iii) and Lemma S give the **relaxation**: every schedule on L projects, layer by layer and keeping nesting (Lemma P(ii)), to a schedule of the virtual instance that is no more expensive. This holds for every cost that is nondecreasing in each layer's distance. Distances in the virtual instance are computed in the same flag F^{(t)} as the move.

## 2. Theorem A: the stack theorem on every modular lattice of finite length

**Theorem A [Proved].** Let L be a modular lattice of finite length. Then for every rank vector k_1 < … < k_m < n, all weights c_i > 0, every nested start and every sequence of requests (arbitrary elements x with h(x) ≤ k_1):

nested OPT = Σ c_i OPT_i under height cost.

The optimum is attained by the explicit nested rule

W_i ↦ x ∨ (W_i ∧ F^{(t)}_{e_i}) for every layer i with x ≰ W_i,

where e_i is the least e ≥ h(x) with h(x ∨ (W_i ∧ F_e)) = k_i.

**Lemma B (Belady for block requests) [Proved; classical argument].** In paging where each request is a set of pages that must all be present, with unit fetch cost, evicting the pages whose next request is furthest in the future is optimal.

*Proof.*
1. Make the schedule lazy (fetch only requested pages, only when requested). This does not raise its cost.
2. Suppose an optimal schedule S agrees with the furthest-in-future rule before time t, and at t evicts q where the rule evicts p, with next(q) ≤ next(p). Let S′ evict p instead and otherwise copy S.
3. Until S evicts p, or until next(q), the caches of S and S′ differ only by swapping p for q.
4. At next(q), S pays to fetch q while S′ already holds it. If S′ then needs p, it fetches p at the same unit price.
5. So cost(S′) ≤ cost(S), and induction on t finishes the proof. Requests of several pages change nothing, because p is not requested before next(q). ∎

In the virtual instance, the order of positions is the order of next request:
- every π_t keeps the relative order of the positions that are not requested;
- a requested page is put back at the position where it is next spanned.

So "evict the largest positions" is the furthest-in-future rule.

**Lemma T (truncate and join) [Proved].** Let x ≰ W, F = F^{(t)}, and e ≥ h(x). Then W′ = x ∨ (W ∧ F_e) satisfies:
- P_F(W′) = {1, …, h(x)} ∪ (P_F(W) ∩ (h(x), e]);
- d_h(W, W′) ≤ the number of pages the virtual instance fetches.

*Proof.*
1. For j ≥ h(x), x ≤ F_j, so W′ ∧ F_j = x ∨ (W ∧ F_{min(e, j)}) by the modular law.
2. Its height is h(x) + h(W ∧ F_{min(e, j)}) − h(x ∧ W), because x ∧ W ≤ W ∧ F_{min(e, j)}.
3. W ∧ W′ ≥ W ∧ F_e, which has height k − m, where m = h(x) − h(x ∧ W) is the number of missing pages. ∎

**Lemma N (nesting) [Proved].**
- *Claim.* Suppose P_1 ⊆ P_2 and layer i keeps the first k_i − h(x) + |P_i ∩ [1, h(x)]| positions of P_i. Then the kept sets are nested.
- *Proof of the claim.*
  1. Let m_i be the number of positions layer i evicts. Then m_1 ≥ m_2.
  2. Suppose a position p is kept by layer 1 but evicted by layer 2.
  3. Then P_1 has at least m_1 positions above p (layer 1 evicts its largest m_1).
  4. All of them lie in P_2, so P_2 has at least m_1 ≥ m_2 positions above p, and p cannot be among layer 2's largest m_2. ∎
- *Consequence.* Taking e_i as the largest kept position gives e_1 ≤ e_2. So x ∨ (W_1 ∧ F_{e_1}) ≤ x ∨ (W_2 ∧ F_{e_2}).
- *A layer that does not fault already contains x, and so contains the new lower layer.*

*Proof of Theorem A.*
1. By the relaxation, each OPT_i on L is at least the virtual paging optimum of layer i.
2. By Lemma B, that paging optimum is the furthest-in-future rule's cost.
3. By Lemma T, the rule is carried out on L at no greater cost, one layer at a time.
4. By Lemma N, it is carried out simultaneously in all layers, nested. It serves every request, because x ≤ W_1′.
5. So nested OPT ≤ Σ c_i OPT_i. The projection lemma gives the reverse inequality. ∎

**Exact check [Exact, Part C].** The explicit rule's cost equals Σ c_i OPT_i in every instance tried, with nesting and service asserted at every step. 150 instances per row, random weights and requests of any height ≤ k_1:
- distributive lattices: two 3-chains, a crown, a 7-element poset;
- abelian group lattices: Z4×Z4, Z4×Z2×Z2, Z8×Z2, Z9×Z3, Z4×Z4×Z2 (54 subgroups);
- GF(2)^4;
- two-layer and three-layer rank vectors.

The numbers are in `results/retraction_checks.csv`.

**On the sketch in item 1.** The two-chain theorem is a sound way to see that the relevant elements live in a distributive sublattice, but it is not needed. As written, the sketch leaves two steps unproved:
- that maximizing every future intersection rank is optimal. This is what Lemma B provides, through the relaxation;
- that prefixes chosen separately per layer nest. Lemma N shows they do when every layer uses the same order. With separately chosen prefixes they can fail to nest: D_1 = {a, b} with k_1 = 2, and D_2 = D_1 ∪ {c, d} with c and d earlier, keeps {c, d, a} at k_2 = 3, which loses b.

**Status of Conjecture C** (`COINCIDENCE.md` §6): proved, without the restriction to join-irreducible requests. So Theorem 1 of `COINCIDENCE.md` now applies to every modular lattice of finite length.

## 3. Theorem B: modular geometry is paging, for every monotone cost

**Theorem B [Proved].** Let L be a complemented modular lattice of finite length n (a modular geometric lattice). Let each layer's movement cost be any function of the vector of layer distances (d_1, …, d_m) that is nondecreasing in each coordinate. Then for every instance (arbitrary requests, nested start, weights) the following hold under the service-time convention:
- each layer optimum OPT_i equals the corresponding optimum of the virtual paging instance;
- the nested optimum equals the corresponding optimum of the virtual paging instance.

*Proof.*
1. **Lower bound.** This is the relaxation of §1.
2. **Upper bound.**
   - At time t, take a maximal chain through the current nested states W_1 ≤ … ≤ W_m, and the flag F^{(t)}.
   - Two maximal chains of a modular geometric lattice have a common adapted set of independent atoms a_1, …, a_n [Proved elsewhere, Lemma A of `hierarchy/STACK_THEOREM.md`, stated there for modular matroids]. Here F_j = a_1 ∨ … ∨ a_j, and each W_i is the join of the a_j with j ∈ P_i.
   - For independent atoms, joins of subsets meet as their intersections (modularity). So the targets W_i′ = ∨_{j∈P_i′} a_j have profiles P_i′, are nested whenever the P_i′ are, and satisfy d_h(W_i, W_i′) = |P_i′ ∖ P_i| exactly.
3. So every move of the virtual instance lifts, at equal cost vector. ∎

**Corollary B1 (geometry does not matter) [Proved].** For complemented modular lattices L_n of rank n, and the Boolean lattice B_n:

exact decomposition holds on L_n for a cost vector φ if and only if it holds on B_n for φ.

*Proof.*
- (⇐) Every instance on L_n has the same optima as its virtual instance on B_n (Theorem B).
- (⇒) Embed a B_n instance in L_n through n independent atoms spanning the top. Their joins form a Boolean sublattice.
  - Restricting states to the sublattice shows the L_n optima are at most the B_n optima.
  - Choosing the flag completions inside the sublattice makes the virtual instance the B_n instance's own, so the L_n optima are at least the B_n optima by Theorem B.
  - The gaps are therefore equal. ∎

**Consequences.**
- The failure of rewriting (BATCHING B4; `COINCIDENCE.md` Proposition 4) is a property of the **shape** of R_q(s) = q^{k−s}[s]_q as a function of distance. The same function fails on Boolean lattices. The geometry contributes only through the formula for R_q.
- Part A's instance is the Boolean image of this: its upper cost 8 − 2^{3−s} = (4, 6, 7) is exactly R_2 at k = 3.
- **Exact check [Exact, Part B].** Geometric and virtual optima agree to 0 (per layer and nested) on GF(2)^4 and GF(2)^5, with random weights, for:
  - linear costs;
  - rewrite costs at q = 2;
  - Part A's costs;
  - a strongly concave top layer;
  - both point (dimension 1) and line (dimension 2) requests.
- **Instances with a gap [Exact, Part F, `retraction_gap_checks.py`].**
  - Part A's instance, embedded in GF(2)^5 through the standard basis, keeps its gap: OPT_1 = 5, OPT_2 = 12, nested 18, both on the geometry and on its virtual paging instance.
  - Random instances on GF(2)^4 at ranks (2, 3), kept only when they have a gap:
    - lower cost (1, 1.25): 12 instances with a gap among 130 tried, and geometric and virtual optima agree to 0 on all 12;
    - upper cost (1, 1.25, 1.5): no instance with a gap among 3,000 tried;
    - rewrite costs at q = 2: no instance with a gap among 3,000 tried. The known rewrite gaps are on GF(2)^5 and GF(3)^4 (B4).
  - By Corollary B1, the GF(2)^4 gaps imply Boolean 4 gaps for the same lower cost. The earlier Boolean 4 searches that found none used φ(2) = 1.5 and one fixed start, so they do not contradict this.
- **Not covered.** Theorem B's upper bound needs complementedness. On non-complemented modular lattices only the lower bound holds for general costs (and equality for height cost, by Theorem A). See §6.

## 4. Item 2: the upper-layer counterexample, and errata to `COINCIDENCE.md` §5.2

**The instance [Exact, Part A].**
- Boolean lattice on {0, …, 4}, ranks (2, 3), start {0,1} ⊂ {0,1,2}.
- Lower cost s; upper cost 8 − 2^{3−s} = 4, 6, 7 for s = 1, 2, 3.
- Requests 4, 3, 2, 0, 1, 0, 4.
- Result: OPT_1 = 5, OPT_2 = 12, nested OPT = 18, so the gap is 1. This agrees with the user's independent check.

**Top-layer threshold [Exact, Part E].** Boolean 5, ranks (2, 3), linear lower layer, upper cost (1, a, b), exhaustive over every sequence of length ≤ 7 from the fixed start. Grid: a ∈ {1.25, 1.5, 1.75, 2}, b ∈ {1.5, …, 3} with b ≥ a.
- For a < 2 the worst gap is exactly 2 − a, whatever b is. It is attained by requests 3, 4, 2, 0, 1, 0, 3.
- For a = 2 there is no gap for any b in the grid, including b = 2 < 3 = 3φ(1).
- So on this family the upper layer composes, as far as length 7, if and only if φ(2) ≥ 2φ(1). That mirrors the lower-layer result, `COINCIDENCE.md` Proposition 6, where it is proved.
- It also shows that Corollary 3's condition at s = 3 is not necessary: φ(3) may be strongly sublinear without a gap [Observed, exhaustive to length 7 from one start].
- **Question** (not a conjecture yet). On Boolean lattices, is "φ_i(2) ≥ 2φ_i(1) at every layer" necessary and sufficient for exact decomposition? Only s = 2 has been tested to matter.

**Erratum to `COINCIDENCE.md`.**
- §5.2 reported no gap for top-layer concave costs on Boolean lattices. Those observations stand for the costs tried, φ(2) = 1.5 with φ(3) = 2.0.
- But the "asymmetry" they suggested is false, and open problem O1 is answered: upper-layer sublinearity breaks composition on Boolean lattices too, once φ(3) is small enough.
- Corollary B1 makes this inevitable. Since GF(2)^5 has a gap for a concave top layer, so does B_5 under the same cost function.

## 5. Item 4: decomposition, reduction and dominance

**Definitions**, for a lattice L, ranks and cost vector φ:
- **(ED) Exact decomposition.** nested OPT = Σ c_i OPT_i on every instance.
- **(ER) Exact representation reduction.** The profile map preserves every layer optimum and the nested optimum.
  - Value-exact: the optima are equal.
  - Decision-exact: in addition, every move of the virtual instance lifts at equal cost.
- **(PD) Prefix dominance (one layer).** If, at the same time, the sorted profile of W is componentwise at most that of W′ (W holds earlier-needed directions), then the cost-to-go from W is at most that from W′.

**Relations [Proved unless marked].**

| Statement | Status | Why |
|---|---|---|
| ER (decision-exact) holds for every monotone φ | proved on complemented modular L | Theorem B |
| ER (value-exact) holds for height cost | proved on every modular L | Theorem A |
| ER does not imply ED | proved | Part A, `COINCIDENCE.md` Proposition 6, B4: ER holds there and ED fails |
| On complemented modular L, ED depends only on (φ, n) | proved | Corollary B1 |
| PD for the cost, plus a nested rule of dominant moves, implies ED | proved for linear costs | Theorem A's proof is this argument |
| PD does not imply ED | strong evidence, not proved | Part D: PD held in every one of about 12,800 dominating pairs per cost shape in single-layer paging (n = 6, k = 3, 80 sequences of length 9), for linear, convex (1, 4, 9) and the concave shapes (1, 1.5, 1.75) and (1, 1, 1). ED fails for concave shapes (Part A, Part E, Proposition 6). So dominance within each layer is not what breaks composition: the layers' optimal **amounts of batching** conflict, while each layer still prefers earlier-needed directions. A proof of PD for concave costs would turn this into a theorem. |
| ED does not imply PD | trivial | for one layer ED is vacuous; for two or more layers, open |

**Intrinsic characterizations.**
- **Decision-exact ER, for every flag and every profile, holds if and only if L is complemented [Proved].**
  - (⇐) is Theorem B's lifting.
  - (⇒) Take any a ∈ L and a flag through a with h(a) = j. Realizing the profile {j + 1, …, n} gives an element b with b ∧ a = 0 and h(b) = n − j. Then b ∨ a = 1, so b is a complement of a.
- **ED** has an intrinsic characterization only on complemented modular lattices, where it reduces to Boolean paging with the same costs (Corollary B1). Necessary and sufficient conditions on φ are still open. The known facts:
  - Corollary 3 of `COINCIDENCE.md` gives sufficiency, φ_i(s) ≥ s φ_i(1);
  - Proposition 6 gives necessity at the lower layer;
  - Part E maps the upper layer.
- **PD** is classical for linear paging costs (it is the content of Belady's argument). For other shapes see Part D.

## 6. Item 5: preserving optimal values without preserving optimal decisions

**Answer: yes [Proved].** The smallest example:
- *Lattice.* L = down-sets of the poset {a < b, c}. It is distributive, hence modular, but not complemented.
- *Elements.* ∅, {a}, {c}, {a,b}, {a,c}, {a,b,c}. Take one layer at k = 2, the state W = {a, b}, and the request x = {c}.
- *Flag.* ∅ < {c} < {a, c} < {a, b, c}. Then P(W) = {2, 3}, and the request block is {1}.
- *Abstract optima.* The paging relaxation has two optimal moves of cost 1: evict 3, giving {1, 2}, or evict 2, giving {1, 3}.
- *Realizability.*
  - {1, 2} is realized by {a, c}. This is the truncate-and-join move of Lemma T.
  - No element of height 2 has profile {1, 3}: the only candidates are {a, b}, with profile {2, 3}, and {a, c}, with profile {1, 2}.
- *Conclusion.* The representation is value-exact (Theorem A: the optima agree) but not decision-exact. An optimal abstract decision can have no concrete realization.

**What must be added to lift an abstract optimum [Proved].**
- In general modular lattices, the future flag's prefix F_e together with the request. This lifts exactly the truncate-and-join moves (Lemma T), which include the furthest-in-future rule. So the optimal *value*, and *one* optimal policy, lift. Arbitrary optimal abstract policies need not.
- In complemented modular lattices, a common adapted atom basis of the current nested chain and the future flag: n atoms, which in building language is an apartment containing both. With it, every abstract move lifts (Theorem B).
- In both cases the lifting data depends on the whole future request sequence, through the backward construction of F^{(t)}. The representation hides this dependence. That is why an abstract optimum computed from profiles alone does not say which concrete subspace to move to.

**General statement.** Call an abstraction α, from concrete states to abstract states, *value-exact* if V* = V*_α ∘ α, and *decision-exact* if from every concrete state every abstract transition is realized at equal cost.
- In this problem, value-exactness holds on every modular lattice under height cost.
- Decision-exactness holds exactly on the complemented ones.
- The gap between the two is measured by the profiles that no element realizes, the empty "Schubert cells" of a non-complemented modular lattice.

## 7. Item 6: comparison before any novelty claim

| Area | Classical content | Relation |
|---|---|---|
| **Buildings and retractions** (Tits, *Buildings of Spherical Type and Finite BN-Pairs*, [10.1007/978-3-540-38349-9](https://doi.org/10.1007/978-3-540-38349-9); Abramenko and Brown, *Buildings*, [10.1007/978-0-387-78835-7](https://doi.org/10.1007/978-0-387-78835-7)) | Any two chambers lie in a common apartment. The retraction ρ_{Σ,C} onto an apartment centred at a chamber C fixes Σ, preserves Weyl distance from C, and does not increase distances. Projective spaces and planes give buildings of type A. | In the complemented case, the profile map is the retraction centred at the future flag. Lemma P(iii) is its distance non-increase, and Theorem B's lifting is the common-apartment axiom. Paging is caching in the thin building (one apartment). **These ingredients are classical, not ours.** Ours: centring the retraction at the *future* flag, building it backward in time (Lemma S), and using it to transport Belady and Mattson to hierarchical caching. |
| **Jordan–Hölder in modular lattices** (Birkhoff, [10.1090/coll/025](https://doi.org/10.1090/coll/025)) | Positions of an element relative to a maximal chain; two chains generate a distributive sublattice | Lemma P is a form of this. The non-complemented case of Theorem A rests on it, not on buildings. |
| **Abstract interpretation** (Cousot and Cousot, [10.1145/512950.512973](https://doi.org/10.1145/512950.512973); Giacobazzi, Ranzato, Scozzari, [10.1145/333979.333989](https://doi.org/10.1145/333979.333989)) | Galois connections; completeness of an abstraction for a function | Value-exactness is completeness for the optimal-value functional. Decision-exactness asks for every abstract transition to be realized concretely, which is closer to forward completeness of the transition relation. §6 is an instance where the first holds and the second fails. |
| **State aggregation in dynamic programming** (Bertsekas and Castañon, [10.1109/9.24227](https://doi.org/10.1109/9.24227); Li, Walsh, Littman, "Towards a unified theory of state abstraction for MDPs", ISAIM 2006) | Aggregations that preserve optimal values versus those that preserve optimal policies | Our profile map is an exact aggregation of a deterministic control problem. It preserves values on all modular lattices, and preserves actions (every abstract action lifts) exactly on complemented ones. That distinction is standard in that literature. Our instance of it is new as far as we know. |
| **Behavioral equivalence** (Larsen and Skou, [10.1016/0890-5401(91)90030-6](https://doi.org/10.1016/0890-5401(91)90030-6); Givan, Dean, Greig, [10.1016/S0004-3702(02)00376-4](https://doi.org/10.1016/S0004-3702(02)00376-4)) | Bisimulation, and MDP model minimization by stochastic bisimulation | On complemented lattices the concrete and virtual systems simulate each other with costs: a cost bisimulation, relative to a time-varying flag. On non-complemented ones, only the concrete-to-abstract direction holds. |
| **Optimization-preserving quotients** (symmetry reduction in DP, lumpability) | Quotients by symmetry groups or lumpable partitions preserve optima | Profiles are not orbits of a fixed symmetry group: the flag, and so the partition, changes every step. The quotient is exact only along the request sequence. |
| **Stack algorithms** (Mattson et al., [10.1147/sj.92.0078](https://doi.org/10.1147/sj.92.0078); Belady, [10.1147/sj.52.0078](https://doi.org/10.1147/sj.52.0078)) | Unit-cost paging optima nest across capacities | Theorem A is Mattson's theorem transported by Lemma S and Lemma T. Lemma B is Belady's argument with block requests. |

## 8. Consequences for Tier A and for review

- **A3 (the modular stack theorem) now has a second, independent proof.** That is good for review: two proofs by different routes, one through Lemma A and (R), (ML), (Mono), (Sub), and one through profiles.
- **But A3's novelty must be re-assessed downward.** On modular matroids it is Mattson's theorem transported by a building retraction centred at the future flag. A reviewer should judge whether that transport is a contribution in itself. The **statement** for all modular lattices of finite length with arbitrary requests (Theorem A) is stronger than A3 and was not found in the literature, but it rests on the same transport.
- **Theorem B and Corollary B1 are the most useful new structural results this round.** Hierarchical composition in modular geometry is a property of the cost functions alone.
- **A reading of A1 [Observation, not a theorem].** The retraction centre is built from the future, so an online algorithm cannot compute it. That is consistent with offline optima reducing to paging (Theorem B) while the online ratios differ (H_m^{(q)} against H_m). It may be worth one sentence in Paper 1. It does not explain the size of the difference.
- **Review order (unchanged at the top).**
  1. A2′ (three-way tie; human review required before `MANUSCRIPT.md` changes).
  2. A3, together with Theorem A here, as its alternative proof.
  3. A1.
  4. This note: Lemmas S, T and N; the claim "complemented ⇔ decision-exact".
- `NOVELTY.md`'s search list should gain **buildings and retractions**, and **Schubert cells and relative position**, before submission (recorded here; `NOVELTY.md` is unchanged).

## 9. Errata recorded for `COINCIDENCE.md` (that file is unchanged)

1. **§6, Conjecture C:** proved, for arbitrary element requests (Theorem A). The "obstacle" paragraph is superseded.
2. **§5.2 and §9 O1:** the Boolean top-layer "asymmetry" is false (Part A, Part E, Corollary B1).
3. **§7 table:** the "(a) modular" column is now a theorem for height cost on every modular lattice. On complemented ones the whole question reduces to (b), through Corollary B1.
4. **§0 mechanism:** still correct as a description of the cost shape. Corollary B1 sharpens it: the geometry plays no role beyond fixing the formula for the rewrite cost.

## 10. Files

| File | Contents | sha256 |
|---|---|---|
| `retraction_checks.py` | Parts A to E | `527f643614e4584e265cb505105200f84be4d97c8274659100496c862a620fcb` |
| `results/retraction_checks.csv` | its output | |
| `retraction_gap_checks.py` | Part F; reads the definitions of `retraction_checks.py` | `ae446a048ffa313e377eb9d591bb455a41aa902359c7cc0a359611917fa1539b` |
| `results/retraction_gap_checks.csv` | its output | |

Both need only numpy and run offline: about 5 minutes and 1 minute respectively.

**One bug found and fixed during this work.** The first version of `page_opt` took the number of positions from the number of flags, not from a flag's length. It failed loudly (a KeyError) and was fixed before any result here was recorded.
