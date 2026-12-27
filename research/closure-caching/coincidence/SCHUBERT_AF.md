# Membership queries on Schubert cells: the Alon–Füredi proof, the exact residual frontier, nested caches, and the sound-recognition advice theorem (2026-12-25)

Michele Joseph (contradish research). Folder: `research/closure-caching/coincidence/`. Developed openly.

**Scope.** Earlier notes are unchanged; corrections to `HIDDEN.md` are listed in §6. The compounding and certified-construction directions stay closed.

**Labels.**
- [Proved]: a proof is given here.
- [Classical]: with a source.
- [Exact]: an exact computation, reproducible from `af_checks.py`.
- [Conjecture]; [Observed].

## 0. Results

1. **Michele's proof of the Schubert-cell law is correct.** Every step was checked, and the two key lemmas were checked exhaustively on six cells.
   - The query complexity is Q(J) = Σ_i (q^{f_i} − 1), and the decision costs Σ_{i<k} (q^{f_i} − 1).
   - **Classification:** a new application of the Alon–Füredi theorem, not a new covering theorem.
   - One correction to `HIDDEN.md`: the upper bound needs no ordering of rows. The axis queries are non-adaptive, so **adaptivity buys nothing**.
2. **The quantitative Alon–Füredi theorem gives the exact residual frontier [Proved; Exact on 9 cells].** After t queries, the worst-case number of states still consistent is exactly Alon and Füredi's minimum product m(t). The same holds for the decision. Both are attained non-adaptively.
3. **Nested caches W_1 ⊂ W_2 with both oracles.**
   - The full query complexity is additive [Proved; Exact on 7 pairs of cells].
   - **But the residual frontier is not Alon–Füredi's** [Exact counterexamples, 2 of 7 cases]. A query about W_1 can test a W_1-row only after the W_2-rows it involves are known, and this dependency costs queries at intermediate budgets.
   - A constrained-allocation formula reproduces both counterexamples [Observed]; its general form is open.
4. **The advice theorem b\*(M, α) = D(α‖V_M) (binary KL divergence) is correct [Proved].** The lower bound holds non-asymptotically.
   - **Classification:** a clean specialization of known results:
     - the lower bound is a 0/1 case of Mikkelsen's direct-product theorem for repeated games;
     - the upper bound is random covering;
     - at α = 1 it is the McEliece–Posner and Lovász product-covering theorem;
     - with V = 1/q it is q-ary string guessing and covering codes.
   - It is also the worst-case rate-distortion function for a 0/1 distortion. The closed form holds because independent reproductions are optimal there.

## 1. The Schubert-cell query law

**Setting.**
- J = (j_1 < … < j_k) is a profile relative to the standard flag of F_q^n, and f_i = j_i − i.
- N is the set of non-pivot columns below j_k, so |N| = f_k. N_i ⊆ N is the set of non-pivot columns below j_i, so |N_i| = f_i.
- Each W in the cell has unique reduced echelon rows w_i = e_{j_i} + u_i, with u_i supported on N_i.

**Lemma 1 (product structure) [Classical; Exact].** The map W ↦ (u_1, …, u_k) is a bijection from the cell onto ∏_i F_q^{N_i}.
- **Check.** All six cells tried give a full product with supports below the pivots: F_2^4 (2,4); F_2^5 (2,4,5) and (3,5); F_3^4 (2,4) and (2,3); F_2^6 (2,3,6).

**Lemma 2 (membership is one linear equation) [Proved; Exact].** For nonzero v, set a_i = v_{j_i} and let τ(v) be the restriction of v to N. Then v ∈ W if and only if:
- v vanishes on every coordinate after j_k, and
- τ(v) = Σ_i a_i u_i, with u_i padded by zeros to N.

If a = 0, v is never in W.

*Proof.* v ∈ W if and only if v = Σ c_i w_i. Comparing pivot coordinates (w_i is 1 at j_i and 0 at the other pivots) forces c_i = a_i. The remaining coordinates give the equation. ∎

**Check.** No disagreement in 5,560 (W, v) pairs over the six cells (Part A).

**Embedding (Michele's step).**
- Fix an F_q-linear bijection φ: F_q^N → K = F_{q^{f_k}}, and let x_i = φ(u_i) ∈ S_i = φ(F_q^{N_i}), so |S_i| = q^{f_i}.
- Since φ is F_q-linear and a_i ∈ F_q ⊂ K, the vector equation of Lemma 2 is equivalent to the single equation Σ_i a_i x_i = φ(τ(v)) in K.
- So each useful query is the intersection of the grid S_1 × … × S_k with an affine K-hyperplane. Queries that are never true cover nothing.
- **What makes this work.** φ only needs to be F_q-linear and injective. The S_i are F_q-subspaces of K, not subfields, and Alon–Füredi allows arbitrary finite subsets.
- **The case f_k = 0.** Then every f_i = 0 and the cell is a single point.

**Theorem Q [Proved].** Q(J) = Σ_i (q^{f_i} − 1), and the decision U = W ∧ F_{j_k − 1} costs Q_dec(J) = Σ_{i<k} (q^{f_i} − 1).

*Lower bound.*
1. The adversary answers "no" whenever some candidate remains consistent with "no".
2. A forced "yes" eliminates nothing. So when one candidate p remains, the "no"-hyperplanes cover the grid except p, and none contains p.
3. Alon and Füredi's covering theorem (Theorem 6.1(c), and §1.2 over fields) gives at least Σ(|S_i| − 1) such hyperplanes.

*Decision.*
1. U determines (x_1, …, x_{k−1}), and conversely. Restrict to the subfamily with x_k fixed.
2. Each query becomes either a hyperplane in the first k − 1 coordinates or a constant.
3. A strategy for the whole cell works on the subfamily, so the same argument gives Σ_{i<k}(|S_i| − 1).

*Upper bound (correcting `HIDDEN.md`, which used an unnecessary row order).*
- The query v = e_{j_i} + τ, with τ supported on N_i, has a = e_i. By Lemma 2 it is true exactly when u_i = τ: an axis hyperplane x_i = const.
- So |S_i| − 1 such queries per row, chosen in advance, determine every row. ∎

**Consequences.**
- Hyperplanes (each f_i ≤ 1) recover Jamison's d(q − 1), and points (k = 1) recover q^d − 1.
- The arbitrary-function counterexample of `HIDDEN.md` §3 is consistent with this: those "graphs" are not K-hyperplanes.

## 2. The exact residual frontier

**Definition.** Let h_i = |S_i| and N = Σ h_i. Following Alon and Füredi, m(h; N − t) is the minimum of ∏ y_i over integers 1 ≤ y_i ≤ h_i with Σ y_i ≥ N − t. Their Lemma 2.1(a) gives it by a greedy distribution.

**Theorem R [Proved].** After t membership queries, the least achievable worst-case number of states still consistent is R\*(t) = m(h_1, …, h_k; N − t). For the decision, R\*_dec(t) = m(h_1, …, h_{k−1}; Σ_{i<k} h_i − t). Both are attained by non-adaptive axis queries.

*Proof.*
- **Lower bound.**
  1. Use the same adversary as in Theorem Q. The consistent set is the set of grid points avoided by the at most t "no"-hyperplanes, and it is not empty.
  2. Alon and Füredi's quantitative theorem (Theorem 6.1(a): a partial cover by d hyperplanes leaves at least m(·; Σ#A_i − d) points uncovered) gives at least m(N − #no) ≥ m(N − t) points.
- **Upper bound.**
  1. Put t_i = h_i − y_i axis queries on row i, where y attains the minimum.
  2. If every answer is "no", ∏ y_i candidates remain.
  3. A "yes" on row i leaves one value there, which is no worse.
- **Decision.** Restrict to x_k fixed for the lower bound, and use axis queries on rows below k for the upper bound. ∎

**Check [Exact, Part B].** On 9 cells, from F_2^4 to F_3^4 and including (3,4,5) on F_2^5 with 64 states, three columns agree at every budget: the exact minimax R(t), m(t), and the axis strategy's worst case. The decision frontier also agrees.
- Example: F_3^4 at (2,4) (grid 3 × 9): R(t) = 27, 18, 9, 8, 7, 6, 5, 4, 3, 2, 1.

**In bits.** The residual uncertainty after t queries is log_2 m(t). This gives the exact frontier of partial reconstruction and of decision recovery.
- Memory enters by shrinking the grid. Retaining r_i coordinates of row i replaces h_i by q^{f_i − r_i}, and the frontier is m on the reduced grid.
- General retained linear measurements cut the grid by an affine subspace, which is no longer a grid. That case is **open**.

## 3. Nested caches W_1 ⊂ W_2

**Lemma 3 (fibration) [Proved; Exact].**
- A nested pair with profiles J_1 ⊂ J_2 corresponds bijectively to a pair (W_2 in its cell, W_1′ in the cell of J_1′ inside F_q^{k_2}). Here J_1′ lists the positions of J_1 within J_2, and W_1 is the image of W_1′ under the echelon basis of W_2.
- So the joint fiber is the grid of W_2's rows times the grid of W_1′'s rows.
- **Check.** The size equals the product of grid sizes in all 7 cases computed (F_2^4 and F_2^5).

**Theorem N1 (additivity of full reconstruction) [Proved; Exact on 7 cases].** With membership oracles for both W_1 and W_2, the query complexity is the sum of the two cells' complexities.
- **Why.** A W_1-query asks "v ∈ W_2 and a(v) ∈ W_1′", where a(v) is v's coordinate vector on W_2's pivots. That is the intersection of a W_2-hyperplane and a W_1′-hyperplane.
- **Lower bound.** Embed both blocks F_q-linearly into one field. For a remaining point, each query set lies in a hyperplane that avoids it, so Alon–Füredi applies to the joint grid.
- **Upper bound.** Determine W_2 by axis queries, then W_1′ by axis queries built from W_2's known rows.

**The residual frontier is not Alon–Füredi's [Exact counterexamples].**

| Case | Grid sizes | Exact R(t) | Alon–Füredi m(t) |
|---|---|---|---|
| F_2^4: W_2 = (2,4), W_1 = (4) | 2, 4 \| 2 | 16, 8, **6, 4**, 2, 1 | 16, 8, **4, 3**, 2, 1 |
| F_2^5: W_2 = (2,4,5), W_1 = (4) | 2, 4, 4 \| 2 | 64, 32, **24, 16**, 8, 4, 3, 2, 1 | 64, 32, **16, 12**, 8, 4, 3, 2, 1 |

In the other 5 cases computed the two coincide. All 7, at the final budget, need exactly the full query complexity. One F_3^4 case (W_2 = (2,4), W_1 = (4), 81 pairs) did not finish within six minutes and is not counted (`--hard` retries it).

**Obstruction.**
- An axis test of a W_1′-row uses a vector inside W_2 built from specific W_2-rows. Before those rows are known, a W_1-query only rules out an intersection H_x ∩ H_y, which is much less than either factor.
- The unconditional Alon–Füredi allocation would spend queries on W_1′ early, and that is not available.

**Constrained-allocation formula [Observed: matches both counterexamples at every budget, by hand].**
- Choose which W_1′-rows to test. Each chosen row first requires the W_2-row it involves to be fully determined, at a cost of |S| − 1.
- Apply Alon–Füredi to the remaining coordinates with the remaining budget. Take the minimum over choices.
- **Example: the F_2^4 case at t = 2.**
  - Without W_1 tests the minimum is m(2, 4; 4) · 2 = 3 · 2 = 6.
  - Testing W_1 needs the size-4 row resolved first (3 queries) plus 1 more, which does not fit in t = 2.
- **Open:** a proof, and the general form when W_1′-rows depend on several W_2-rows.

**Other incidence structures.**
- **Affine subspaces.** These are linear subspaces of F_q^{n+1} not in the hyperplane at infinity, and membership of an affine point is membership of (1, p). The lower bound is unchanged (the queries form a subfamily). Whether axis queries are available depends on how the flag sits relative to infinity. **Not computed.**
- **Subspaces constrained by a fixed subspace** (containing it, or contained in it). These are intervals of the lattice, hence Grassmannians again, and the theorems transfer directly.

## 4. The sound-recognition advice theorem

**Model (from Michele's definitions).**
- **Recognition problem and hits.** F: S × X → {0, 1}, with hit set H = F^{−1}(1).
- **Strategies.** Π_M is the set of encoder-decoder pairs with at most M summaries, each sound: G(E(s), x) ≤ F(s, x).
- **Advice and guarantee.** Over T rounds, the oracle sees the whole sequence and writes bT bits. For every sequence in H^T, at least αT hits must be recognized.
- **Game value.** V_M = max_μ min_h Pr_{π∼μ}[π recognizes h].
- **Divergence.** D(a‖v) is binary KL divergence in bits.

**Theorem A [Proved].** For V_M < α ≤ 1, the optimal asymptotic advice rate is D(α‖V_M). For α ≤ V_M it is 0. The lower bound holds at every T: b ≥ D(α‖V_M).

*Lower bound.*
1. By the minimax theorem, a least-favourable ν on H has Pr_{h∼ν}[π recognizes h] ≤ V_M for every π ∈ Π_M.
2. Draw h ∼ ν^T. Fix the advice string. Whatever the algorithm does in round t, using the history, is some π_t ∈ Π_M (or a mixture), and h_t is independent of the history. So each round succeeds with conditional probability ≤ V_M.
3. The Chernoff bound for such sequences gives Pr[≥ αT successes] ≤ 2^{−T D(α‖V_M)}.
4. Every sequence must be served by some advice string, so 1 ≤ 2^{bT} · 2^{−T D(α‖V_M)}. ∎

*Upper bound.*
1. Draw 2^{bT} strategy sequences independently from μ^T, with μ optimal for the game.
2. For a fixed h ∈ H^T, the successes of one sequence are independent across rounds, each with probability ≥ V_M. A binomial tail bound gives Pr[≥ αT] ≥ (T + 1)^{−1} 2^{−T D(α‖V_M) − O(1)}.
3. A union bound over |H|^T sequences succeeds once b ≥ D(α‖V_M) + O((log T + log log |H|)/T).
4. For α ≤ V_M, polynomially many samples suffice, so the rate is 0 (but the advice is not literally zero). ∎

**Points to keep.**
- Soundness is per strategy, so wrong advice never causes a false acceptance.
- The independence of rounds is essential to the lower bound. With persistent states, the theorem does not apply as stated.

**Relation to existing theory [Classical].**
- **Mikkelsen**, "Randomization can be as helpful as a glimpse of the future in online computation" ([arXiv 1511.05886](https://arxiv.org/abs/1511.05886)): direct-product theorems for repeatable problems and repeated matrix games. The bound has the form Pr ≤ 2^{b − K·r}, with K a binary KL divergence, and the same paper notes that K_{1/q} is q-ary string guessing.
  - Theorem A's lower bound is the 0/1-payoff instance, where the Azuma step becomes an exact Chernoff bound.
  - Theorem A adds a matching upper bound for this game.
- **String guessing:** Böckenhauer, Hromkovič, Komm, Krug, Smula and Sprock ([10.1016/j.tcs.2014.06.006](https://doi.org/10.1016/j.tcs.2014.06.006)). This is the case V = 1/q, where D(α‖1/q) = (1 − h_q(1 − α)) log_2 q, the covering-code exponent. Part D checks this identity and the LP values.
- **α = 1:** D(1‖V) = log_2(1/V) = log_2 τ\*, the fractional cover number of the "recognizes" hypergraph. This is the McEliece–Posner and Lovász theorem on covering products ([10.1214/aoms/1177693169](https://doi.org/10.1214/aoms/1177693169); [10.1016/0012-365x(75)90058-8](https://doi.org/10.1016/0012-365x(75)90058-8)).
- **Rate-distortion.** Theorem A is the worst-case (all-sequence) rate-distortion function for the 0/1 distortion "not recognized", with reproduction alphabet Π_M.
  - For any test channel, I(H; Π) ≥ D(Pr_joint[rec] ‖ Pr_product[rec]) ≥ D(α‖V_M) by data processing, and independent μ-reproductions attain it.
  - So the closed form is the special feature here: independent reproductions are optimal, because of the minimax structure.

**Novelty assessment.**
- Correct, and a tidy two-sided closed form. Every ingredient is classical.
- I did not find this exact two-sided statement in the advice-complexity sources I read. Those were read at abstract and section level, and Mikkelsen's §8 was not read in full. The theorem is very likely known in some form in information theory, as a covering exponent for a 0/1 relation.
- **Do not present it as a new principle.** It is a useful unification lemma.

## 5. Prior art for §§1 to 3

- Alon and Füredi (1993), read from the PDF Michele linked. Statements used: Theorem 6.1(a) and (c), Theorem 1.1, Lemma 2.1(a). Their results are stated for grids over domains satisfying their condition, with the field case in §1.2.
- Jamison, and Brouwer and Schrijver: the hyperplane case.
- The application to membership queries on Schubert cells, the exact residual frontier and the nested counterexample were not found in the literature searched. The MathSciNet and zbMATH searches listed in `HIDDEN.md` §7 are still to be run.

## 6. Corrections to `HIDDEN.md` (that file is unchanged)

1. **§3, Conjecture Q:** now Theorem Q, proved through Michele's embedding and Alon–Füredi.
2. **§3, upper-bound proof:** no row order is needed, because axis queries are non-adaptive.
3. **§3:** "decision equality observed" is now proved.
4. **§0 item 3 and §8:** the "most promising candidate for new mathematics" is resolved. It is an application of Alon–Füredi, not a new covering theorem.
5. **§4:** the D_2 notation was binary KL divergence. Under the actual definitions the theorem holds (§4 above). The earlier point-mass counterexample addressed a different reading and does not apply.

## 7. Files

| File | Contents | sha256 |
|---|---|---|
| `af_checks.py` | Parts A to D; reads the definitions of `hidden_checks.py`; `--hard` adds the unfinished F_3^4 nested case | `1a185bbc441e3a2ffa7623b597bee809d82a372f7de40d498c6678a31f40674c` |
| `results/af_checks.csv` | output | |

It needs numpy and scipy (for the game values), runs offline, and takes about two minutes.
