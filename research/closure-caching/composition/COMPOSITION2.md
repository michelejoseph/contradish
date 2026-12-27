# Composition laws, second pass: rank loss against inferential loss (working note, 2026-12-24; published openly 2026-12-26)

Michele's objection to `COMPOSITION.md` is correct. That note said losses never compound multiplicatively, which is true of *rank* losses and false of the *inferential* losses they cause. Corrections to `COMPOSITION.md` are listed in §8, and that file now carries them.

> **Erratum (2026-12-24, later the same day).** Additive note; the text below is unchanged. Theorem 6.1's minimum Σ_j n_q(Δ_j, d) holds for the *local* requirement, where each level is rebuilt from stored elements lying inside it. If any surviving element may be used (cross-level reconstruction), the minimum is n_q(k_L, d): 7, not 12, for the binary flag (1,2,3) at d = 4 (Michele's correction). The "shared optimum" column of the §6 table is the local optimum, and the graded-redundancy rule of §7 holds for the local architecture only. See `../graded/GRADED_REDUNDANCY.md`.

**None of the individual laws below is claimed as new.** Each is classical: the modular law, generating functions, supermodular orderings, FKG and Topkis, the Griesmer and Plotkin bounds, and priority encoding. §7 asks whether their interaction gives an optimization principle that is not already known.

The checks are in `results/composition2_checks.csv` and `results/reach_vs_retention.csv`.

## 0. Five quantities, kept apart

Here V = F_q^n, the stored structure is a subspace W of rank r, and a revision replaces W by W' ≤ W.

| Quantity | Definition |
|---|---|
| Rank loss | d = r(W) − r(W'), in dimensions. |
| Inferential accessibility | μ(W'), where μ is the distribution of queries. A query y is answered when y ∈ W'. The inferential loss is μ(W) − μ(W'). |
| Computational rebuilding | The cost of re-acquiring lost dimensions: c per dimension, plus any re-derivation. |
| Reliability | The probability, under a stated loss process, that a given query class stays answerable. |
| Competitive ratio | Online cost over offline optimum (MANUSCRIPT.md). |

## 1. Problem 1: query dependencies across components determine how inferential loss composes

**Setting.**
- **Components.** V = ⊕_i V_i and W = ⊕_i W_i, with rank r_i. The revision is W' = ⊕_i W_i', where W_i' has codimension d_i in W_i.
- **Queries.** A query first draws a dependency set S ⊆ {1, ..., k} with law π. It then draws y = Σ_{i ∈ S} y_i, with the y_i independent and uniform on W_i \ {0}.
- **Notation.** X_i = 1[i ∈ S], and ρ_i = (q^{r_i − d_i} − 1)/(q^{r_i} − 1), the retained fraction of non-zero vectors of component i.

**Proposition 1.1 (exact).** The retained accessibility is the probability generating function of the dependency vector, evaluated at the component retentions:

  A = E_π[Π_{i ∈ S} ρ_i] = G_X(ρ).

*Proof.* y ∈ W' if and only if y_i ∈ W_i' for every i ∈ S. These events are independent given S, with probabilities ρ_i. ∎

**Corollaries.**
1. **Queries uniform over all of W, including every combination.** The X_i are then independent with P(X_i = 1) = 1 − q^{−r_i}, and

   A = Π_i (q^{−r_i} + (1 − q^{−r_i}) ρ_i) = q^{−Σ_i d_i}.

   This is the identity in the objection: additive rank losses produce multiplicative accessibility losses.
2. **Component-confined queries,** with |S| ≤ 1 always: A = π(∅) + Σ_i π({i}) ρ_i. This is additive, a mixture. `COMPOSITION.md` §6 "additive leverage" holds only in this case.
3. **Independent dependencies:** A = Π_i (1 − p_i(1 − ρ_i)), with p_i = P(X_i = 1). This is multiplicative in the effective retentions 1 − p_i(1 − ρ_i), not in the ρ_i themselves, unless p_i = 1.
4. **How the dependency pattern shifts A, for fixed marginals p_i.** The function x ↦ Π_i ρ_i^{x_i} is supermodular on {0,1}^k, since every mixed second difference equals (1 − ρ_i)(1 − ρ_j) times a non-negative factor. So:
   - **Concentrated dependencies keep the most.** A is largest when the dependencies are comonotone, with nested supports: some queries use many components, others few.
   - **Spread dependencies keep the least.** A is smallest when the dependencies are counter-monotone, with every query using different components.
   - **This is the supermodular ordering** ([Topkis 1978](https://doi.org/10.1287/opre.26.2.305) (not read in full); standard in stochastic orders).
   - **Example:** with two components, p_1 = p_2 = 1/2 and ρ_1 = ρ_2 = ρ, the three cases give (1 + ρ²)/2 ≥ (1 + ρ)²/4 ≥ ρ.
5. **Against the product of marginal effects.** For positively associated X, A ≥ Π_i E[ρ_i^{X_i}], by FKG/Harris ([Fortuin, Kasteleyn and Ginibre 1971](https://doi.org/10.1007/bf01651330) (not read in full)). For negatively associated X the inequality reverses ([Joag-Dev and Proschan 1983](https://doi.org/10.1214/aos/1176346079) (not read in full)).
   - So inferential loss is **sub-multiplicative** under positively associated dependencies, **exactly multiplicative** under independent ones, and **super-multiplicative** under negatively associated ones.
   - **Rank loss is Σ d_i in every case.**

## 2. Problem 2: nested abstractions with shared and overlapping dependencies

**Proposition 2.1 (a query class inside an overlapping structure; modular law).** Let a query be uniform on a subspace D ≤ W, a "query class". Then

  P(y ∈ W') = |D ∩ W'| / |D| = q^{−(codim_W W' − codim_W(D + W'))}.

The rank loss of the revision is codim_W W'. A query class feels the full loss only when D + W' = W, that is, when it is transversal to the revision. It feels none when D ≤ W'.

**Proposition 2.2 (two revisions).** For revisions W_1' and W_2' and a query class D, write ret_D(X) = |D ∩ X|/|D|. Then

  ret_D(W_1' ∩ W_2') = ret_D(W_1') · ret_D(W_2') · q^{codim_D((D ∩ W_1') + (D ∩ W_2'))}.

- **Multiplicative** exactly when the two revisions' traces span D.
- **Never worse than multiplicative** in a vector space.
- **In a non-modular closure system** the dimension formula fails, and retention can be sub-multiplicative. That is the hidden-loss phenomenon of `COMPOSITION.md` Theorem 1.3.

Exact check: 400 random pairs of revisions in GF(2)^5 matched the formula exactly. In 328 of them the two revisions spanned W, so the product law held exactly there.

**Nested abstractions.** Take A_1 ≤ A_2 ≤ ... ≤ A_L ≤ W, with level-j queries uniform on A_j and weight w_j. A revision then has the following effects:
- **The retention factor at level j** is q^{−codim_{A_j}(A_j ∩ W')}, and its exponent is non-decreasing in j.
- **A rank loss of d confined to the quotient A_i / A_{i−1}** multiplies the retention of every level j ≥ i by q^{−d}, and leaves levels below i untouched.
- **So the inferential loss is Σ_{j ≥ i} w_j (1 − q^{−d})**, for the same rank loss d.

The position of a rank loss in the flag therefore decides its inferential cost. The *number* of affected levels enters additively, and the *amount* of loss enters multiplicatively within each level. Shared lower abstractions are where a fixed rank loss is amplified most.

## 3. Problem 3: does the identity behind a(r) have a composition law?

**Within one block,** a(r) = q^{r−1}/[r]_q is at once:
- the share of points lost per unit revision;
- the miss probability of each hyperplane under the equalizing adversary;
- the Plotkin bound on robustness per stored element;
- the per-rank increment of the ratio.

**Along the rank chain of one segment** (residual m, m − 1, ..., 1), the same per-step miss probabilities compose in two ways:
- **Additively,** into expected misses: H_m^{(q)} = Σ_{j=1}^{m} a(j), the competitive ratio of the single block.
- **Multiplicatively,** into a reliability: Π_{j=2}^{m} (1 − a(j)) = 1/[m]_q. This is the probability that a hedge uniform at the segment start never misses beyond the forced boundary move. *(Checked exactly for q = 1, 2, 3, 5 and m = 2, 4, 8.)*
- **Together:** since a ≤ −ln(1 − a), H_m^{(q)} ≤ 1 + ln [m]_q. For q = 1 this is the classical H_m ≤ 1 + ln m.

**Across blocks and structures, the four quantities compose by different laws:**

| Quantity | Composition across direct sums or flags |
|---|---|
| Inferential accessibility | the generating function of the dependency pattern (§1); multiplicative for uniform combined queries |
| Segment value, the basis of the ratio | an expected maximum of independent clocks, V(x) = E[max_b F_b(x)] − 1, so max_b E[F_b] − 1 ≤ V ≤ Σ_b E[F_b] − 1; the long-run ratio is then the Markov average 1 + g, not an average of block ratios |
| Robustness (minimum distance) | minimum over components for a direct sum; a graded sum over quotients for a flag (§6) |
| Rank loss | the modular law |

**Answer.** The identity is a fact about counting within one block. It has no single composition law. Its parts compose additively (the ratio along the chain), multiplicatively (reliability and accessibility), by an expected maximum (the ratio across blocks), and by a minimum or graded sum (robustness). The one meaningful joint statement is the inequality H_m^{(q)} ≤ 1 + ln [m]_q, which links the expected misses to the log-reliability of the same chain.

**Correction on q.**
- For fixed m ≥ 2, H_m^{(q)} < m for every q, and H_m^{(q)} → m from below as q → ∞.
- What vanishes is the *advantage* of randomization over the deterministic ratio m:

  m − H_m^{(q)} = Σ_{j=2}^{m} [j − 1]_q / [j]_q,

  which is about (m − 1)/q for large q.
- `COMPOSITION.md` said that randomized hedging "gains nothing", which is right only in the limit. It is corrected (§8).

## 4. Problem 4: do architectures that maximize immediate reach differ from those that maximize savings under revision?

**Proposition 4.1 (no difference when queries range over everything).** Let queries be uniform over all vectors spanned by storage, or more generally let accessibility be q^{rank}. For n stored vectors under any loss pattern, rank(survivors) ≤ #survivors, with equality for independent vectors. So a basis of n independent vectors maximizes retained reach on every loss path, random or adversarial. Maximizing immediate reach and maximizing reach under revision are the same objective, and redundancy never helps.

**Proposition 4.2 (they diverge when queries concentrate).** Let queries be uniform on a fixed D of rank r < n. Only stored vectors inside D help. Under independent survival s per stored vector, the expected retained fraction of D-queries was computed exactly for q = 2, r = 3, n = 7 (`results/reach_vs_retention.csv`):

| Survival s | Basis of D + 4 vectors outside D (maximum total reach) | Two copies of a basis of D + 1 | All 7 points of D (simplex) |
|---|---|---|---|
| 1/2 | 0.422 | 0.794 | 0.843 |
| 7/10 | 0.614 | 0.953 | 0.975 |
| 9/10 | 0.857 | 0.998 | 1.000 |

The design that maximizes total reach (a 7-vector basis reaches q^7 vectors when nothing is lost) keeps the least of what the queries need.

**Answer.** The two objectives coincide exactly when the query distribution spreads over everything that storage spans. They diverge, by a margin set by the dependency distribution of §1, when queries concentrate on structured classes. With rebuilding at cost c per dimension, the expected rebuild cost per loss event is c · E[r − rank(survivors in D)], so the same comparison governs computational rebuilding.

## 5. Problem 5: the hierarchical closure-caching problem

This is the problem of `../hierarchy/HIERARCHY.md`: nested flags with prescribed ranks and per-layer acquisition costs. It is separate from Model D of `COMPOSITION.md`, from the dependency-cost extensions above, and from §6. None of these settles its offline or online composition questions.

What this pass adds to it is an exhaustive search, up to the symmetry of GL(n, q), recorded in `HIERARCHY.md` §4.1. It covers every sequence in GF(2)^4 with ranks (2, 3) up to the length reached, and smaller ranges in GF(2)^5 and GF(3)^4. No gap appeared. Conjecture H (the stack property for modular geometries) stays open. Every counterexample remains non-modular.

## 6. Problem 6: distributing redundancy across abstraction levels

**Theorem 6.1 (graded robustness for a flag).**
- **Setting.** Let 0 = W_0 < W_1 < ... < W_L be a flag of subspaces of ranks k_j, with Δ_j = k_j − k_{j−1}. Require every level to remain spanned by the surviving stored points after the deletion of any d − 1 of them.
- **Claim.** The minimum number of stored points (projective points, with multiplicity) is

  S* = Σ_{j=1}^{L} n_q(Δ_j, d),

  where n_q(k, d) is the minimum length of a projective [n, k, d]_q code. Optimal codes for the quotients W_j / W_{j−1}, lifted arbitrarily into W_j \ W_{j−1}, attain it.
- **Comparison.** Optimizing each level independently, so that each level stores its own code for W_j, needs Σ_j n_q(k_j, d). That is strictly more whenever L ≥ 2.

*Proof.* Level j is robust if and only if |A ∩ (W_j \ H)| ≥ d for every hyperplane H of W_j.
- **Necessity.** For H ⊇ W_{j−1}, only points of A in W_j \ W_{j−1} lie outside H. Their images in the quotient must therefore form a code of distance d, so |A ∩ (W_j \ W_{j−1})| ≥ n_q(Δ_j, d).
- **Sufficiency.** Given any hyperplane H of W_j, let i be the least index with W_i ⊄ H. Then H ∩ W_i is a hyperplane of W_i containing W_{i−1}. The level-i quotient code supplies d points of W_i \ W_{i−1} outside it, hence outside H. ∎

**Exact checks for q = 2** (exhaustive over point multisets):

| Flag ranks | d | Independent per level | Shared optimum | Σ n_q(Δ_j, d) |
|---|---|---|---|---|
| (1, 2, 3) | 1 | 6 | 3 | 3 |
| (1, 2, 3) | 2 | 9 | 6 | 6 |
| (1, 2, 3) | 3 | 14 | 9 | 9 |
| (1, 2, 3) | 4 | 17 | 12 | 12 |
| (1, 3) | 1 | 4 | 3 | 3 |
| (1, 3) | 2 | 6 | 5 | 5 |
| (1, 3) | 3 | 9 | 8 | 8 |

**Asymptotically,** where the Griesmer bound is attained, the shared optimum is about d Σ_j β(Δ_j), against about d Σ_j β(k_j) for independent levels. When every level adds one dimension, that is L·d against roughly d Σ_j β(j), close to a factor q/(q − 1).

**Proposition 6.2 (protections are strategic complements).**
- **The complementarity.** G_X(ρ) of §1 is multilinear with non-negative coefficients, so ∂²G/∂ρ_i∂ρ_j = E[X_i X_j Π_{l ≠ i,j} ρ_l^{X_l}] ≥ 0.
- **What follows** (Topkis's monotone comparative statics). With redundancy b_i raising ρ_i, the jointly optimal redundancy is at least the redundancy each component would choose on its own.
- **When the two coincide.** Equality holds when no query depends on two components, because G is then separable.

Exact check (two components; each copy fails with probability p, and a copy costs λ):

| Dependencies | Joint optimum | Independent choice |
|---|---|---|
| Component-confined | equals the independent choice | |
| Combined queries, p = 0.5, λ = 0.08 | (2, 2), value 0.446 | (1, 1), value 0.403 |
| Combined queries, p = 0.3, λ = 0.05 | (2, 2), value 0.747 | (1, 1), value 0.728 |

**Answer.** Yes. Distributing redundancy strategically across levels beats independently optimized redundancy at each level, for two separate reasons:
1. **Structural sharing (Theorem 6.1).** A point protecting a lower quotient serves every level above it, so protection is paid once per quotient, not once per level.
2. **Complementarity of co-dependent components (Proposition 6.2).** When queries combine components, protecting one is worth more when the others are protected.

## 7. Does the interaction give a new optimization principle?

**Candidate principle.** In a filtration whose query classes are nested (level-j queries depend on W_j):
- **Value.** The marginal value of protecting the quotient W_i / W_{i−1} is the total query weight resting on it, Σ_{j ≥ i} w_j, times the multiplicative accessibility factor of §2. This is largest at the bottom of the flag.
- **Cost.** The cost of protection is paid once per quotient (Theorem 6.1).
- **Rule.** So optimal redundancy is graded. It is allocated per quotient, increasing toward shared lower abstractions. Where queries combine quotients, it is raised further, jointly, by complementarity.

**Assessment: very likely known in substance.** Priority encoding transmission stores messages with nested priority levels, recoverable from nested fractions of the stored packets. Its optimal cost is additive across priority levels ([Albanese, Blömer, Edmonds, Luby and Sudan 1996](https://doi.org/10.1109/18.556670) (not read in full)). Unequal-error-protection linear codes give different digits different protection ([Masnick and Wolf 1967](https://doi.org/10.1109/tit.1967.1054054) (not read in full)). Theorem 6.1 is the projective-geometry, worst-case form of the same idea.

**What I have not found** is the combination with §1's generating-function law and the complementarity result, applied to inferential accessibility rather than recovery of messages. That gap is small and may be filled in the coding or reliability literature. I don't claim a new principle.

## 8. Corrections to `COMPOSITION.md` (applied there)

1. **On compounding.** The statement that losses never compound multiplicatively holds for **rank** losses only. Inferential accessibility compounds multiplicatively whenever queries combine components or revisions are transversal (§1, §2).
2. **On splitting into components.** "Splitting into components turns compounding leverage into additive leverage" holds only for **component-confined** queries. With combined queries, leverage over a direct sum is q^{Σ r_i}, which is multiplicative.
3. **On large q.** H_m^{(q)} → m **from below**, and it is the **advantage** of randomization that vanishes (§3).
