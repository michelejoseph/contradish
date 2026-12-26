# Nested caches: the prefix construction, the nested frontier, and decision versus reconstruction

Status tags, as in the earlier notes:
- **Proved**: a complete proof is given here.
- **Certified**: established exactly, cell by cell, by a computation that does not depend on any conjecture.
- **Observed**: a pattern in exact data, without proof.
- **Open**: not settled.
- **Classical**: a known result, or an immediate consequence of one.

`SCHUBERT_AF.md`, `HIDDEN.md` and all earlier notes are unchanged. Section 6 lists the corrections to them.

## 0. Results

1. **Your two-layer frontier is correct (Proved).** R(t) = max{1, C(B−t), B+C−1−t}. Full reconstruction costs B+C−2 adaptive queries against BC−1 non-adaptive ones.
2. **Your depth-h construction is correct (Proved).** Q_adaptive = Σ(a_i − 1) and Q_fixed = ∏a_i − 1. For binary one-dimensional blocks this gives h against 2^h − 1. I also prove the whole adaptive frontier.
3. **It is classical, realized geometrically (Classical).**
   - Membership in the nested caches is exactly the comparison query "is the target below node v?" for a target leaf in a rooted tree. That is search in a tree-like poset (Linial–Saks; Ben-Asher–Farchi–Newman).
   - The non-adaptive bound is the folklore fact that a laminar family of m sets has at most m+1 atoms.
   - The construction is itself a chain of nested flag cells (§2.4), so it is a fully proved infinite family for the general problem.
4. **The general nested frontier R(t) equals the refined allocation F(t) in every cell settled, 1,792 of 1,794 (Certified). No cell contradicts it.**
   - **The sandwich (Proved).** C(t) ≤ R(t) ≤ F(t). Here C is an all-"no" covering number, computed exactly by integer programming, and F is an explicit dependency-aware strategy.
   - **Scope.** 1,794 cells, with 15,716 budget values compared. q = 2 for n = 4, 5, 6; q = 3 for n = 3, 4, 5; q = 5 for n = 3, 4. Two to four levels, up to 1,024 states, asymmetric profiles included.
   - **How each cell is certified.** 1,792 of the 1,794 cells are settled.
     - 1,408 cells: F meets the joint Alon–Füredi bound.
     - 382 cells: the integer program gives C = F.
     - In 3 cells the all-"no" covering bound is strictly below F. Exhaustive game search settles two of them (R = F). In the third the search did not finish, so there two budgets stay open: 4 ≤ R(13) ≤ 6 and 3 ≤ R(14) ≤ 4.
     - One F_3^5 cell hit the integer-program time limit at 4 budgets. At every budget computed it matches.
   - **How often nesting matters.** In 386 cells F departs from the joint Alon–Füredi bound.
   - **Independent check.** Exact minimax over all strategies gives R = F in all 260 cells small enough for it.
   - **Mixed queries.** In every settled cell, mixed queries never beat unmixed ones.
5. **The all-"no" adversary is not optimal (Certified counterexample).** This is the answer to your question about partially recovered outer rows.
   - **The plan.** On F_2^5 with profiles (3,4,5) ⊃ (4,5) ⊃ (5), six outer queries can leave the "diagonal": x_1 + x_2 and x_2 + x_3 are known, but no row is known. Nine queries then leave 4 states, against F(9) = 6, provided every inner test is answered "no".
   - **The defeat.** An adaptive adversary that answers one inner test "yes" defeats this. Exhaustive search gives R(9) = 6 and R(10) = 4, exactly F.
   - **Consequence.** Partially recovered outer rows (affine relations instead of resolved rows) do make inner tests unmixed. But the adversary picks inner values whose vectors need the forms the learner lacks.
   - **For proofs.** No covering argument, Alon–Füredi included, can prove the frontier. A proof needs an adversary that chooses inner values.
6. **The earlier allocation formula needs a correction.**
   - Read literally ("test an inner row only after its pivot row and all its free rows are resolved"), the formula in `SCHUBERT_AF.md` §3 is **false**. It already fails on F_2^4, W_2 = (3,4), W_1 = (4), at t = 4 and 5: it predicts 6, 4, and the exact values are 4, 3.
   - The correct rule: a test of an inner row at value τ needs only its pivot row and the outer rows in the support of τ. Section 3.3 states the corrected formula F.
   - The formula fails in 130 of the cells tested.
7. **No proof of the general lower bound R ≥ F (Open).** Partial results:
   - **Two barriers (Proved, and Certified).**
     - Replacing each query by one hyperplane through its yes-set gives at most the joint Alon–Füredi bound. This covers the polynomial method as used for Theorem N1.
     - Any all-"no" covering argument fails as well, by item 5.
   - **A fiber lemma (Proved).** A strategy can beat the "no inner tests" value only by covering some inner value over every surviving outer state.
   - **The prefix family (Proved).** R = F holds there, for every depth, field and block size.
8. **Decision versus reconstruction (Proved).**
   - Deep queries never help decide shallow levels. The outer decision frontier is exactly Alon–Füredi of the outer cell, in every nested chain.
   - In the prefix family, a decision about level m costs exactly as much as reconstructing levels 1..m.
   - The only exponential decision/reconstruction gaps are non-adaptive (∏_{i>k} a_i), or the trivial kind where the decision ignores an expensive block.
   - The same laws hold per round under persistent transitions: the cost is the sum over the levels that change, at or above the decision's depth.

## 1. The two-layer construction

**Setting.** V = ⟨e⟩ ⊕ E ⊕ U, with B = |E| = q^{dim E} and C = |U| = q^{dim U}. The hidden state is (b, u) ∈ E × U. The caches are W_2 = U + ⟨e+b⟩ and W_1 = ⟨e+b+u⟩ ⊂ W_2.

**Lemma 1.1 (what a query asks) [Proved].** Write a query point as v = λe + x + y, with x ∈ E and y ∈ U.
- If λ = 0: v ∈ W_2 iff x = 0, and v ∉ W_1. Neither answer depends on the state.
- If λ = 1: v ∈ W_2 iff b = x, and v ∈ W_1 iff (b, u) = (x, y).

So the informative queries are exactly "b = x?" and "(b, u) = (x, y)?".

*Proof.* An element of W_2 is μ(e+b) + u′ with u′ ∈ U. Comparing components gives μ = λ, μb = x and u′ = y. An element of W_1 is μ(e+b+u), which gives μ = λ, μb = x and μu = y. □

**Theorem 1.2 [Proved].** The adaptive residual frontier is R(t) = max{1, C(B−t), B+C−1−t}. The adaptive complexity is B+C−2, and the non-adaptive complexity is BC−1.

*Proof.* This is the case h = 2, a = (B, C) of Theorem 2.2 and Corollary 2.4 below.
- **Formula check.** For t ≤ B−1, C(B−t) − (B+C−1−t) = (C−1)(B−1−t) ≥ 0. So the maximum equals the greedy value: C(B−t) up to t = B−1, then B+C−1−t. □

**Check.** `nested_checks.py` Part A/B. On every depth-2 prefix cell (5 cells, q = 2, 3), the exact minimax frontier equals this formula at every budget.

## 2. Arbitrary depth: the prefix construction

**Setting.**
- V = ⟨e⟩ ⊕ E_1 ⊕ … ⊕ E_h, with dim E_i = d_i and a_i = q^{d_i}.
- The state is x = (x_1, …, x_h) with x_i ∈ E_i, so N = ∏a_i.
- The caches are W_i(x) = ⟨e + x_1 + … + x_i⟩ ⊕ E_{i+1} ⊕ … ⊕ E_h, for i = 1, …, h.

**Lemma 2.1 [Proved].**
- (a) W_h(x) ⊂ W_{h−1}(x) ⊂ … ⊂ W_1(x).
- (b) For v = e + Σ y_j: v ∈ W_i(x) iff (x_1, …, x_i) = (y_1, …, y_i).
- (c) For v = Σ y_j (λ = 0): v ∈ W_i(x) iff y_1 = … = y_i = 0, which does not depend on x.
- So the informative queries are the prefix tests "x_{≤i} = π?". Equivalently, in the rooted tree T whose depth-i nodes are the prefixes, they ask "is the target leaf in the subtree of node π?".

*Proof.*
- (a) e + x_{≤i+1} = (e + x_{≤i}) + x_{i+1}, and x_{i+1} ∈ E_{i+1} ⊂ W_i.
- (b), (c) Compare components, as in Lemma 1.1. □

**Theorem 2.2 (exact adaptive frontier) [Proved].**
- Let P_i = ∏_{j>i} a_j. Let M be the multiset containing P_i with multiplicity a_i − 1, for i = 1..h. Note Σ M = N − 1.
- Then for 0 ≤ t ≤ Σ(a_i − 1), R(t) = N − (sum of the t largest elements of M). Equivalently, R(t) is the greedy value: spend the budget top-down, a_i − 1 queries per level.
- So Q_adaptive = Σ(a_i − 1).

*Proof, lower bound.*
- **The adversary.** It answers "no" unless that would leave no consistent leaf. A forced "yes" concerns a subtree containing every consistent leaf, and changes nothing.
- **What remains.** After t queries, the consistent set is L ∖ ∪T_k, where the T_k are the subtrees answered "no". Each T_k avoids a fixed surviving leaf ℓ.
- **Reduce to disjoint subtrees.** Subtrees form a laminar family, so any two are disjoint or nested. Dropping the nested ones loses nothing, so the T_k can be taken disjoint.
- **Hanging subtrees.** A subtree avoiding ℓ lies inside a unique *hanging* subtree: a child, not on ℓ's path, of a node on ℓ's root path.
  - There are a_i − 1 hanging subtrees at depth i, each with P_i leaves.
  - Disjoint subtrees inside one hanging subtree H remove at most |H| leaves in total.
  - So t subtrees remove at most the sum of |H| over at most t distinct hanging subtrees, which is at most the sum of the t largest elements of M.

*Proof, upper bound.*
- Query the a_1 − 1 depth-1 siblings in turn, then the depth-2 children of the identified node, and so on.
- With all answers "no", this realizes the greedy count.
- A "yes" at level i leaves one depth-i subtree with at least the budget the greedy count assumed for it. So it can only lower the residual. □

**Lemma 2.3 (laminar atoms) [Proved; Classical].**
- Statement: a laminar family 𝓕 on a finite set has at most |𝓕| + 1 atoms, where atoms are the classes of points lying in exactly the same members.
- Proof:
  - The members containing a point form a chain. So every atom not outside ∪𝓕 has a unique minimal member containing it.
  - Two atoms with the same minimal member S are both in S, and in no smaller member. So they lie in the same members, and are equal.
  - Atoms therefore inject into 𝓕 ∪ {outside}. □

**Corollary 2.4 [Proved].**
- Every set of queries a non-adaptive strategy uses is laminar, since prefix tests are subtrees. So identifying the leaf needs at least N − 1 queries.
- N − 1 suffices: test every leaf but one.
- So Q_fixed = ∏a_i − 1, against Q_adaptive = Σ(a_i − 1).
- For a_i = 2: h against 2^h − 1. Here h = log_2 N is also the information-theoretic minimum, so the adaptive strategy is unimprovable even against arbitrary yes/no queries.

**2.4 The construction is a nested flag cell.** Order a basis of V as: the basis of E_h, then the basis of E_{h−1}, …, then the basis of E_1, then e last. Use the convention of the earlier notes: pivot = last nonzero position, free coordinates below it.
- **Outer cache.** W_1(x) has echelon rows:
  - the basis vectors of E_{>1}, of size 1, with no free coordinates;
  - the row e + x_1, with pivot at e and free coordinates on E_1 (size a_1).
- **Next cache.** W_2 ⊂ W_1 is relative row e + x_1 + x_2. Its pivot is the e-row of W_1, and its free rows are the E_2-rows of W_1, all of size 1.
- **So the prefix construction is the nested flag chain with profiles J^(i) = (positions of E_{>i}) ∪ {n}.**
  - Every level has exactly one informative row.
  - Its dependencies are the previous level's informative row plus rows of size 1.
- In the notation of §3, the refined allocation F reproduces the greedy count. So **Theorem 2.2 proves R = F for this whole infinite family** (any q, h and d_i).

**Contrast with a single cell.** In one Schubert cell the optimal queries can be fixed in advance (`SCHUBERT_AF.md`, Theorem Q): adaptivity is worth nothing. Here adaptivity is worth an exponential factor. Nesting is what creates the value of adaptivity. A deeper query is informative only once the shallower answer is known, and laminarity forces a fixed strategy to pay for every branch.

**Prior art and classification.**
- **Search in tree-like posets.** Searching for a leaf with "x ≤ v?" queries in a forest-like poset is the problem of [Linial–Saks 1985](https://doi.org/10.1016/0196-6774%2885%2990020-3) (not read in full) and [Ben-Asher–Farchi–Newman 1999](https://doi.org/10.1137/s009753979731858x) (not read in full).
  - Ben-Asher–Farchi–Newman compute optimal strategies for arbitrary trees.
  - [Onak–Parys 2006](https://doi.org/10.1109/focs.2006.32) (not read in full) treats a vertex-query model whose answers are more informative (they give a direction). It is a different model.
- **Complete trees.** For a complete tree, the optimum Σ(a_i − 1) and the greedy frontier are elementary consequences. I did not find the frontier stated, but it is exercise-level.
- **Non-adaptive bound.** The laminar bound is folklore in test-cover and teaching-dimension arguments: [Goldman–Kearns 1995](https://doi.org/10.1006/jcss.1995.1003), [Hegedűs 1995](https://doi.org/10.1145/225298.225311), [Hellerstein et al. 1996](https://doi.org/10.1145/234752.234755) (none read in full).
- **What is not classical.** Only the observation that nested subspace membership oracles realize these trees, with alphabets q^{d_i}, and that the realization is a nested flag cell. This is modest.

## 3. The general nested frontier

### 3.1 Product form

**Lemma 3.1 [Proved].** Take a chain W^(L−1) ⊂ … ⊂ W^(0) with prescribed flag profiles. It is parametrized by a product of grids G^(0) × G^(1) × … (`SCHUBERT_AF.md`, Lemma 3). Let v be a query point and ℓ ≥ 1 a level. Then the yes-set of "v ∈ W^(ℓ)" is a product

  Y_ℓ(v) = Y_{ℓ−1}(v) × K_ℓ(c),

where:
- c = c(v) is the vector of v's entries at the pivot positions of W^(ℓ−1). It is the same for every state.
- K_ℓ(c) ⊂ G^(ℓ) is the yes-set of "c ∈ W^(ℓ)′" in the level-ℓ cell. By Theorem Q it is a hyperplane condition Σ_l c_{p_l} y_l = γ(c_free), where γ embeds the entries of c at the non-pivot positions.

*Proof.*
- v ∈ W^(ℓ) iff v ∈ W^(ℓ−1) and v's coordinate vector in W^(ℓ−1)'s echelon basis lies in W^(ℓ)′.
- That coordinate vector is v restricted to W^(ℓ−1)'s pivot positions. Those positions are fixed by the profile, so the vector does not depend on the state. □

So outer queries remove slabs H × G^(1), and inner queries remove blocks H_c × K_c. Their x-part and y-part are coupled through c:
- **x-part.** The hyperplane H_c has coefficient vector c.
- **y-part.** K_c has coefficients c at the inner pivots, and right-hand side γ(c at the free rows).
- **Consequence.** A query that tests inner value τ of row l has x-part x_{p_l} + Σ_{m∈supp τ} τ_m x_m = β. It is unmixed, meaning it holds for every consistent outer state, only when that linear form is constant on the consistent outer set.

### 3.2 The sandwich

**Theorem 3.2 [Proved].** For every chain and every budget t, C(t) ≤ R(t) ≤ F(t), where:
- C(t) is the minimum number of states left uncovered by t admissible yes-sets that leave at least one state uncovered. Admissible means outer or inner, mixed or not.
- F(t) is the refined allocation of §3.3.

*Proof.*
- **C ≤ R.** Use the adversary that answers "no" unless that empties the consistent set. A forced "yes" changes nothing. So the final consistent set is the complement of at most t admissible sets, and is nonempty.
- **R ≤ F.** F(t) is the worst-case residual of an explicit strategy that uses only unmixed queries (§3.3). □

**Lemma 3.3 (homogeneity) [Proved].** The Borel subgroup of the flag acts transitively on chains with prescribed profiles (Bruhat decomposition for partial flag varieties). Its elements map membership queries to membership queries. So C(t) may be computed with a fixed state forced uncovered.
- **Check.** The fixed-state and general integer programs agree in every cell with at most 32 states (`general_C` column).

**Corollary 3.4.** Wherever C(t) = F(t) for all t, the exact frontier is R = F, with no minimax search. Since F uses only unmixed queries, mixed queries cannot beat unmixed ones in that cell.
- **A cheaper route.** Wherever F equals the Alon–Füredi bound on the joint grid, which is a lower bound by Theorem N1, the same conclusion holds without integer programming.
- **Where neither route applies.** If C(t) < F(t), the question "is R(t) ≤ F(t) − 1?" is settled by an exhaustive search of the adaptive game.
  - The search (`csrc/reach.c`) is depth-first with memoisation, over all membership queries, mixed ones included.
  - Its only pruning is the counting bound |S| ≤ K·2^t.
  - Validation: it reproduces the known frontiers of F_2^4, (2,4) ⊃ (4) and (3,4) ⊃ (4), at every budget (`csrc/` outputs).

### 3.3 The refined allocation F

**Rows.**
- Every row ρ, at any level, has size s_ρ.
- A level-0 row has no dependencies.
- A level-ℓ row l, with ℓ ≥ 1, has a pivot row p_l at level ℓ−1. Its free rows are the level-(ℓ−1) rows m < p_l that are not level-ℓ pivots. Its size is q^{(number of free rows)}.

**Resolved sets.** A set Res of rows is *resolvable* if every level-ℓ row in Res (ℓ ≥ 1) has its pivot row and all its free rows in Res.
- Resolving Res costs Σ_{ρ∈Res}(s_ρ − 1).
- After that, every row in Res has its vector known.

**Partial tests.** A row ρ ∉ Res whose pivot row is in Res can be tested at the q^r values τ whose support lies among its r free rows in Res. So it gets cap_ρ = min(s_ρ − 1, q^r) tests. A level-0 row gets cap = s − 1. Any other row gets cap = 0.

**The formula.**
  F(t) = min over resolvable Res with cost ≤ t of  min { ∏_{ρ∉Res} (s_ρ − k_ρ) : 0 ≤ k_ρ ≤ cap_ρ, Σ k_ρ ≤ t − cost(Res) }.

**Why it is attainable.**
- First resolve Res by axis queries, each at the right level.
- Then do the k_ρ axis tests on each other row.
- Every query is unmixed when asked: the vector it uses is built only from resolved rows.
- Coordinates act independently on the product grid, so the worst case is all answers "no", and the residual is the product.

**Correction.** The crude version F0 requires the pivot row and *all* free rows before any test of a row. That is how the formula in `SCHUBERT_AF.md` §3 reads.
- **Where it fails.** F0 ≠ R in 130 of the cells tested. The smallest case is F_2^4, W_2 = (3,4), W_1 = (4):
  - exact R = F = 32, 24, 16, 8, **4, 3**, 2, 1;
  - F0 = 32, 24, 16, 8, **6, 4**, 2, 1.
- **Why.** After the pivot row (size 4) is resolved with 3 queries, the τ = 0 test needs no free row. With q = 2 and one free row, that single test resolves the inner row.
- **Consistency with the earlier worked example.** The worked example in `SCHUBERT_AF.md` §3 already used only the pivot row, so it is consistent with F.

### 3.4 Results

**Scope.** `frontier_certificates.py` and `frontier_certificates_big.py` ran every chain of nested flag profiles whose inner levels carry hidden information, within these limits:
- **q = 2.** n = 4, 5, all depths up to 3 levels; n = 6, all two-level cells, every 3rd three-level cell, every 10th four-level cell; n = 5, all four-level cells.
- **q = 3.** n = 3, 4, 5, up to 3 levels.
- **q = 5.** n = 3, 4, up to 3 levels.
- **Size.** At most 1,024 states. The thinning is deterministic (a fixed stride over the enumeration).

| Route | Cells | What it shows |
|---|---|---|
| F = joint Alon–Füredi | 1,408 | R = F (lower bound from Theorem N1) |
| C = F (integer program) | 382 | R = F, so mixed queries do not help |
| C < F, game search finished | 2 | R = F (Proposition 3.8) |
| C < F, game search unfinished | 1 | F_2^6 (3,4,6) ⊃ (4,6) ⊃ (6): R(13) ∈ [4, 6] and R(14) ∈ [3, 4], all other budgets certified |
| integer-program time limit | 1 | F_3^5 (2,4,5) ⊃ (2,5) ⊃ (2): C = F at every budget computed; t = 14 to 17 were left open (a 900-second-per-budget rerun was still going when this note was written) |
| **total** | **1,794** | 15,716 budget values |

- **Where nesting matters.** In 386 cells F departs from the joint Alon–Füredi bound, so nesting changes the frontier.
- **The crude formula.** F0 is wrong in 130 cells, always by overestimating R.
- **Exact minimax.** Exact minimax over all strategies (cells with at most 32 states, `R` column) agrees with F in all 260 cells where it finished.

**Examples worth keeping.**
- **F_2^6, (1,6) ⊃ (6).** This is your two-layer construction with B = 16 and C = 2. R = 32, 30, 28, …, 4, 2, 1 drops by 2 per query, against Alon–Füredi's 32, 16, 15, ….
- **F_3^4, (3,4) ⊃ (4).** R = 243, 216, …, 27, 18, **16, 14**, 12, …, 6, 3, 2, 1, where F0 gives 24, 21. With q = 3, one zero-support test is available before the free row is resolved, and the formula needs the cap min(s − 1, q^r).
- **F_5^4, (2,4) ⊃ (4).** 625 states. R = 625, 500, 375, 250, 125, 120, 115, …, 5, 4, 3, 2, 1. The outer rows are resolved first, then 4 more tests.

### 3.5 What a proof has to do

**Proposition 3.5 (shadow barrier) [Proved].**
- **Statement.** Suppose a lower-bound argument uses, of each query, only one hyperplane containing its yes-set and avoiding the surviving state: either H_c × G^(1) or G^(0) × K_c. Then it proves at most the joint Alon–Füredi bound m(G^(0) × G^(1); t).
- **Proof.**
  - Axis hyperplanes of G^(0) are outer yes-sets.
  - Each axis hyperplane y_l = γ of G^(1) is the y-shadow of an inner yes-set (take c with c_P = e_l and c_free = γ).
  - So the relaxed covering problem contains the Alon–Füredi-optimal axis families, and its value is exactly the joint Alon–Füredi bound. □
- **Consequence.** The relaxed value is strictly below R in the counterexamples (6 against 4 on F_2^4, (2,4) ⊃ (4)). So a proof has to use the codimension-2 shape of the blocks H_c × K_c.
  - This rules out the polynomial method with one linear factor per query, the argument of Theorem N1.
  - It also rules out any degree-only extension of Alon–Füredi to "hierarchical polynomials". The bi-degree version of Alon–Füredi gives min over a+b=t of m(G^(0); a)·m(G^(1); b), which is the same joint bound.
- **Nearest prior art.** Almost-covers by affine subspaces of codimension d ([Bishnoi–Boyadzhiyska–Das–Mészáros 2023](https://doi.org/10.1017/s0963548323000123), not read in full).
  - Our blocks are a coupled subfamily of codimension-2 subspaces of the joint grid.
  - The uncoupled codimension-2 almost-cover problem is the wrong model: it allows the free-standing y-tests that the coupling forbids.

**Lemma 3.6 (fiber lemma) [Proved].** In a two-level chain, suppose every inner value y retains at least one uncovered outer state. Then |U| ≥ |G^(1)| · m(G^(0); t).
- **Proof.** For each y, the fiber U_y is the complement in G^(0) of at most t hyperplanes: the outer ones, and the H_q of inner queries with y ∈ K_q. It is nonempty, so it has at least m(G^(0); t) points by Alon–Füredi. □
- **Meaning.** A strategy can beat the "no inner tests" value |G^(1)|·m(G^(0); t) only by covering some inner value completely, over every surviving outer state. The formula prices this as resolving the rows the test depends on.
- **What is missing.** A full-fiber cost lemma: covering inner value γ ≠ y* everywhere costs at least the resolution cost of the rows in supp(γ) ∪ {pivot}, plus 1, in a way that composes with Alon–Füredi on the remaining coordinates.
  - My attempt proves the count on the sub-grid of rows ≤ p, by Alon–Füredi on that sub-grid.
  - It fails to compose. An outer hyperplane with mixed support can be nontrivial on both that sub-grid and the remaining one, and a slice argument cannot attribute it to one of them.
  - Theorem 2.2's removal argument does compose, because there every yes-set is a subtree. A proof for flag cells probably needs both mechanisms at once: Alon–Füredi within a level, and laminar removal across levels.

**Proposition 3.8 (the all-"no" adversary is not optimal) [Certified].** Take F_2^5 with profiles (3,4,5) ⊃ (4,5) ⊃ (5), which has 512 states. There, C(9) = 4 < R(9) = 6 = F(9), and C(10) = 3 < R(10) = 4 = F(10).
- **Rows.**
  - Outer rows x_1, x_2, x_3, each in a copy S of F_2^2 (size 4).
  - Level-1 rows a and b, of size 2. Their pivots are rows 2 and 3, and both have free row 1.
  - Level-2 row c, of size 2. Its pivot is b and its free row is a.
- **The all-"no" plan behind C(9) = 4** (the integer program's optimum, `results/frontier_certificates.csv`):
  - Six outer queries determine the forms x_1 + x_2 and x_2 + x_3, leaving the 4-state diagonal coset.
  - On it the vectors r_2 + r_1, r_3 + r_1 and r_3 + r_2 are known. So the tests "a = 1", "b = 1" and, once a = b = 0, "c = 1" are unmixed.
  - Three "no" answers leave 4 states.
- **Why the adaptive adversary escapes.**
  - Let Λ be the span of known forms, and w_a = r_2 + a·r_1, w_b = r_3 + b·r_1.
  - A test of c needs w_b or w_b + w_a to be known, that is x_3 + b·x_1 ∈ Λ or x_2 + x_3 + (a+b)·x_1 ∈ Λ.
  - By hand: no 2-dimensional Λ that also allows the a- and b-tests satisfies this for all four (a, b). The diagonal fails at (a, b) = (1, 0), and the adversary picks that pair by answering the a-test "yes".
  - Choosing Λ adaptively after the a-test fails too: in the a = 1 branch every completion leaves 6 states.
- **Exhaustive check.** The game search confirms the hand argument over all strategies, mixed queries included: "≤ 5 after 9 queries" and "≤ 3 after 10" are both impossible. A second cell has the same structure one level deeper: F_2^6 with (1,2,3,4,6) ⊃ (3,4,6) ⊃ (4,6) ⊃ (6), 1,024 states. There C(10), C(11) = 4, 3, and the game search gives R(10), R(11) = 6, 4 = F. A third, F_2^6 with (3,4,6) ⊃ (4,6) ⊃ (6), 1,024 states, has C(13), C(14) = 4, 3 against F = 6, 4. Its search for "≤ 5 after 13" did not finish in about 90 minutes, and "≤ 3 after 14" was not reached. Those two budgets are not certified.
- **Consequences.**
  - R ≥ F cannot be proved by any argument that lower-bounds the all-"no" covering number. That includes Alon–Füredi and every polynomial-method extension of it.
  - The adversary has to choose inner values so that their vectors depend on outer forms the learner has not determined.
  - The formula F encodes exactly this, as the rule that a resolved row needs all its free rows.

**Conjecture 3.7.** R(t) = F(t) for every nested flag chain. In particular, mixed queries never help. (The stronger statement C = F is false, by Proposition 3.8.)
- **Evidence.** The sweep in §3.4, Theorem 2.2 for the prefix family, the single-cell case (Theorem R), and the game searches.
- **Candidate proof.** An adversary that answers outer queries "no" (Alon–Füredi), and commits each inner row to a value whose support is not spanned by the forms determined so far.

## 4. Decision versus reconstruction

**Theorem 4.1 (shallow decisions ignore deep queries) [Proved].** In any chain, fix a level ℓ, and let R_dec^{≤ℓ}(t) be the worst-case number of distinct level-≤ℓ projections still consistent after t queries. Then C^{≤ℓ}(t) ≤ R_dec^{≤ℓ}(t) ≤ R^{≤ℓ}(t), where C^{≤ℓ} and R^{≤ℓ} are the covering number and the frontier of the chain truncated at level ℓ. For ℓ = 0 both bounds equal m(G^(0); t), so:
- the outer decision frontier is exactly Alon–Füredi of the outer cell;
- inner queries never help decide the outer cache.

*Proof.*
- **Upper bound.** Play the truncated optimum, using only levels ≤ ℓ.
- **Lower bound.** Use the all-"no" adversary, and let p* be a surviving state.
  - Suppose a truncated state z is eliminated. Then the state (z, w*) is covered, where w* is p*'s deeper part. The fibration makes (z, w*) a state.
  - Say the covering query is v at level L. By Lemma 3.1, Y_L(v) = Y_ℓ(v) × K. Since (z, w*) ∈ Y_L(v), w* ∈ K. Since p* ∉ Y_L(v), the projection π(p*) ∉ Y_ℓ(v).
  - So the projection of U contains the complement of at most t truncated yes-sets that avoid π(p*). That complement has at least C^{≤ℓ}(t) points.
  - At ℓ = 0 the truncated sets are hyperplanes of one cell, and Alon–Füredi applies. □

**Theorem 4.2 (deep decisions, prefix family) [Proved].** Identifying the single coordinate x_m adaptively costs exactly Σ_{i≤m}(a_i − 1). That is the same as reconstructing the whole prefix x_{≤m}.

*Proof.*
- **Upper bound.** Reconstruct x_{≤m}.
- **Lower bound.** Use the all-"no" adversary. Suppose the final consistent set U has one value v of x_m. Write T = Σ_{i<m}(a_i − 1), and split the "no" sets into t′ subtrees at depth ≤ m−1 and the deeper ones.
  - **Surviving nodes.** Let σ be a depth-(m−1) node with a survivor. The survivor lies under (σ, v). So each child (σ, w) with w ≠ v must be covered by sets inside that child's subtree: an ancestor would contain the survivor. That is at least a_m − 1 deep sets for σ.
  - **Eliminated nodes.** Let E be the set of depth-(m−1) nodes that are fully covered, but by no set at depth ≤ m−1. Each needs at least a_m deep sets, one inside each child.
  - **Counting survivors.** Treat each node of E as one more depth-(m−1) removal. Theorem 2.2 on the depth-(m−1) tree then gives r ≥ max(1, 1 + T − t′ − |E|) surviving nodes, because every element of M is at least 1.
  - **Total.** t ≥ t′ + a_m|E| + r(a_m − 1).
    - If D = T − t′ − |E| ≥ 0, this is at least t′ + |E| + D + (a_m − 1) = T + a_m − 1.
    - Otherwise it is at least t′ + |E| + a_m − 1, which exceeds T + a_m − 1. □

**Non-adaptive versions (Lemma 2.3) [Proved].**
- A decision with c classes needs at least c − 1 laminar tests.
  - The prefix x_{≤k}: ∏_{i≤k} a_i − 1, attained.
  - The last coordinate x_h: N − N/a_h. Each depth-(h−1) node needs a_h − 1 leaf tests, and leaving the same value untested everywhere makes that sufficient.
  - Reconstruction: N − 1.
- So a shallow decision is exponentially cheaper than reconstruction only non-adaptively: by the factor ∏_{i>k} a_i, approximately.
- Adaptively the gap is additive: Σ_{i>k}(a_i − 1).

**Proposition 4.3 (persistence) [Proved].**
- **Setting.** In each round, the levels in a set Ch are re-chosen adversarially and the other levels persist (prefix family).
- **Statement.**
  - The per-round reconstruction cost is Σ_{i∈Ch}(a_i − 1).
  - The per-round cost of deciding x_B is Σ_{i∈Ch, i≤m′}(a_i − 1), where m′ = max(B ∩ Ch). The cost is 0 if B ∩ Ch = ∅.
- **Proof.** Persisted levels are known after the first round. The tree restricted to the changed levels is again a complete tree with branching a_i (for i ∈ Ch), and Theorems 2.2 and 4.2 apply to it. □
- **Consequences.**
  - The decision/reconstruction separation survives persistence exactly when levels deeper than the decision change. It then grows linearly in the number of rounds.
  - If only shallow levels change, the persisted deep levels are useless until the prefix is re-found, and every round pays for the prefix.

**Is there a non-trivial exponential gap?** Not that I found.
- Adaptively, decision costs lie between the truncated frontier (Theorem 4.1) and full reconstruction.
- Exponential separations come only from a decision that ignores an exponentially larger block, or from the non-adaptive laminar effect.
- For flag cells beyond the prefix family, the inner-decision cost depends on Conjecture 3.7.

## 5. Novelty assessment

| Result | Status | Assessment |
|---|---|---|
| Two-layer frontier, B+C−2 against BC−1 | Proved | Classical: equality search composed over two levels |
| Depth-h construction, Σ(a_i−1) against ∏a_i−1 | Proved | Classical tree-poset search plus folklore laminar atoms. New only as a geometric realization, and as an infinite nested-flag family where the frontier is proved |
| Exact adaptive frontier (Theorem 2.2) | Proved | Elementary. Not found stated, probably known in tree-search folklore |
| Sandwich C ≤ R ≤ F, certificates | Proved, Certified | The method (all-"no" adversary plus an explicit strategy, closed by integer programming) is standard. The certified frontiers are new data |
| Refined allocation F, and the correction of the earlier formula | Certified on all cells tested | New, conjectural in general |
| Mixed queries never help | Certified on all cells tested | New, conjectural in general |
| All-"no" adversary not optimal (Proposition 3.8) | Certified | New, and the most informative negative result here: it rules out covering-type proofs |
| Shadow barrier | Proved | A small methodological fact. It explains why Alon–Füredi alone fails |
| Shallow-decision theorem | Proved | New in this setting, short |
| Deep-decision and persistence laws | Proved for the prefix family | Elementary |

## 6. Corrections to earlier notes (those files are unchanged)

- **`SCHUBERT_AF.md` §3, constrained-allocation formula.** The literal reading (pivot row and all free rows before any test) is false; see §3.3. The worked example there is consistent with the corrected F.
- **`SCHUBERT_AF.md` §3, "In the other 5 cases computed the two coincide".** This still holds. The certificates here add many cells where the frontier departs from Alon–Füredi (§3.4).

## 7. Files

All files are in `research/closure-caching/coincidence/`.

| File | sha256 | Produces |
|---|---|---|
| `nested_checks.py` | 32e1d34436c077ee1425a3b2cfb10812650b4d79cf4dbc03a02bf77d7837e81b | `results/nested_checks.csv`: prefix constructions (Parts A/B) and six mixed-versus-unmixed minimax cells (Part C) |
| `frontier_certificates.py` | 0fa3a8f178273671c7dd8aad7f6a5f5af88b32781a490a9aa565bb557247d0e0 | `results/frontier_certificates.csv`: 382 cells, with C, F, F0, AF and R |
| `frontier_certificates_big.py` | 9adb9ae8262456d3a70c904f33556db1abb05f1c5c5eb6b10c747fcb31b45921 | `results/frontier_certificates_big.csv`: 1,412 cells |
| `csrc/reach.c` | 78368475664ceb7ce25663ade2c04b845f10d6d4f9ff7bd4d989f52b4713faea | Exhaustive game search. Outputs `csrc/game_checks.txt` (validation and Proposition 3.8), `csrc/open_cell_game_2.txt`, `csrc/open_cell_game_3.txt`. Inputs: the yes-set dumps `csrc/*.txt` |

**Provenance of `results/frontier_certificates_big.csv`.**
- The first 1,085 rows came from the version with sha 302c1871…. The remaining 327 came from the current version.
- The two versions differ only in a 60-second cap per integer program and in the order of the remaining cells. The script resumes from the CSV.

**Reproduce.**
- Run `python frontier_certificates.py results/frontier_certificates.csv`, and `python frontier_certificates_big.py results/frontier_certificates_big.csv`.
- For the game search: `gcc -O3 -o reach csrc/reach.c` (add `-DW=16` for 1,024 states), then for example `./reach csrc/f25_345_45_5.txt 5 9`, which should print NO.
- Dependencies: numpy and scipy (milp/HiGHS). `nested_checks.py` needs `hidden_checks.py` from the same folder.

**Limitations.**
- The integer programs are solved in floating point. The objective is integral and the reported gap is zero, but this is not an exact rational certificate.
- The game search is exhaustive only up to its memo table, which can evict entries. That costs time, never correctness.
- I read none of the cited papers in full. Their role here is to classify results, not to supply any step of a proof.
