# Identical local costs, different cumulative preservation: composition laws for closure caching (working note, 2026-12-24; published openly 2026-12-26)

Starting point (not a novelty claim): for hyperplanes of a modular geometry, the common retained flat has codimension equal to the rank of the accumulated normals. Oscillating between two directions and sweeping through independent ones therefore cost the same per move but retain very different structure.

**Erratum (2026-12-24, second pass; details in COMPOSITION2.md).**
- **Compounding.** The statements below that losses never compound multiplicatively hold for **rank** losses only. **Inferential accessibility**, the share of queries that can still be answered, compounds multiplicatively whenever queries combine components or revisions are transversal. For independent components with combined queries, the retained share is exactly q^{−Σ d_i}.
- **Splitting into components.** Additive leverage under splitting holds only for queries confined to single components.
- **Large q.** H_m^{(q)} tends to m from below. It is the advantage of randomization that vanishes, not the ratio.

**Summary.** Every composition law found here is one of four known laws:
- the modular law;
- the q-integer identity [a + b] = [a] + q^a[b];
- the chain rule in the quotient geometry;
- the Plotkin averaging bound.

None of them is a product of competitive ratios, and none compounds exponentially except leverage under joins of independent structure.

**Results with standing in this model:**
- **Proposition 2.1** shows that the class of algorithms proved optimal for local costs (span-respecting ones) is unboundedly inferior once derived results depend on retained structure.
- **Theorem 1.3** characterizes modularity as "no move destroys more retained structure than it costs".
- **The common quantitative relationship asked about exists in projective geometry** and has a single source, a(r) = q^{r−1}/[r]_q. It also holds for paging, as the case q = 1.

**Statuses** are marked on each item:
- *classical:* known, cited;
- *restatement:* a known fact read in this model;
- *this model:* proved here for closure caching. I have not found it stated elsewhere, but have not searched exhaustively.

Exact checks are in `results/composition_checks.csv` and `results/pg_dependence_counts.csv`.

## 0. Setting, and four kinds of loss

**The basic objects.**
- **A cache trajectory** is a sequence of flats F_0, F_1, ... of rank at most m in a matroid N of rank m + 1.
- **Move cost:** c(F → F') = r(F') − r(F ∩ F').
- **The retained flat over a window** [s, t] is R_{s,t} = F_s ∩ ... ∩ F_t.

**Model D, closure caching with derivations.**
- A derived object d has a support S_d (a flat) and a re-derivation cost κ_d.
- d is *valid* at time t if S_d ⊆ F_τ for every τ since d was last paid for. Equivalently, S_d ⊆ R_{τ_d, t}.
- A request for d is free when d is valid. Otherwise it costs κ_d and requires S_d ⊆ F_t at that moment.

**Four kinds of loss** must be kept apart:
1. **Irreversible information loss.** This is impossible in closure caching, because every element can be fetched again. It arises only when a source is consumed, such as one-shot evidence. Nothing below concerns it.
2. **Temporary inaccessibility.** x ∉ F_t. Restoring it costs rank, at least 1.
3. **Computational rebuilding.** A derived object becomes invalid when its support leaves some F_τ. Restoring it costs κ_d plus re-acquiring S_d.
4. **Loss of independent correction.** The number of pairwise disjoint subsets of the stored set A that each derive x drops. With one derivation left, x can still be used but no longer cross-checked. With none, it falls under kind 2 or 3.

Kinds 2 and 3 are priced by the move cost and by κ. Kind 4 is not priced by either: it changes no current cost. It shows up only as a reduced ability to survive or detect later loss (§5).

## 1. Retention over a window

**Proposition 1.1 (composition law of retained structure; restatement of the modular law).** Let N be modular and let codim = (m + 1) − r. For flats X and Y,

  codim(X ∧ Y) = codim X + codim Y − codim(X ∨ Y).

Apply this to R_1 = R_{W_1} and R_2 = R_{W_2} for two windows. The retained structure of the union window loses codim R_1 + codim R_2 − codim(R_1 ∨ R_2). So window losses compose as follows:
- **Additively** exactly when R_1 ∨ R_2 = E, that is, when the two windows' normal sets are skew.
- **Sub-additively** otherwise.
- **As the maximum** when one retained flat contains the other.
- **Never super-additively**, and the total saturates at m + 1.

In multi-block modular N, the law holds block by block: a hyperplane is deficient in exactly one block.

**Proposition 1.2 (identical costs, range of retention; elementary).** In a modular N, any two distinct hyperplanes meet in codimension 2, so every move between them costs 1. Take a trajectory H_0, ..., H_T with T moves, so cost T. Its loss of retained structure relative to H_0, codim R_{0,T} − 1, can be any value between 1 and min(T, m).
- **The lower end** is reached by oscillating between two hyperplanes.
- **The upper end** is reached by sweeping through independent normals.

**Theorem 1.3 (modularity is exactly "retained structure never loses more than a move costs"; a restatement of a standard characterization).** A geometric lattice is modular if and only if, for all flats R ≤ H and every flat H',

  r(R) − r(R ∧ H') ≤ r(H) − r(H ∧ H').

*Proof.*
- **If modular:** r(R) − r(R ∧ H') = r(R ∨ H') − r(H') ≤ r(H ∨ H') − r(H') = r(H) − r(H ∧ H').
- **If not modular:** take a pair X, Y with r(X) + r(Y) > r(X ∨ Y) + r(X ∧ Y). Set R = X, H = X ∨ Y and H' = Y. Then H ∧ H' = Y, and the inequality fails. ∎

**Corollary 1.4.**
- **In a modular N,** along a trajectory of hyperplanes, the cumulative loss of any retained flat is at most the cumulative move cost. The step-wise version is Theorem 1.3 with R = R_{s,t} ⊆ H = F_t. Equality holds exactly when every move brings a normal independent of the earlier ones.
- **In non-modular matroids, a cheap move can destroy more retained structure than it costs.** In U_{3,4} ⊕ point, with cache rank 3, take H = {1,2,3,4}, H' = {3,4,p} and R = {1,2}. The move costs 1, and R loses rank 2 (checked exactly). This hidden loss is invisible to every cost-based analysis. It is a concrete instance of what Problem 8.11 (hypermodular matroids) would have to handle.

## 2. Question 1: locally optimal is globally inferior once derivations depend on retained structure

**Proposition 2.1 (this model).** Let N = PG(m, q) with m ≥ 2, take κ > 0, and work in Model D. Call an algorithm *span-respecting on element requests* if, whenever it serves an element request, it holds a hyperplane containing the closure U of the current segment's element requests. It may leave temporarily to serve a derived request. Then:
- **Lower bound for these algorithms.** There are request sequences on which every such algorithm pays at least (m − 1)κ per segment.
- **Upper bound for OPT.** OPT pays at most m per segment, plus κ once.

So their ratio is at least (m − 1)κ/m − o(1), unbounded in κ. Theorem 8.8 shows that within span-respecting algorithms ratio 1 + g is attainable, and it is attained by the clock-race algorithm. So the class that is optimal for local costs is the wrong class here.

*Proof.*
1. **The sequence.** Fix a flat S of rank m − 1 and a derived object d with S_d = S. Each round requests a new element e_t, then d. The elements are chosen as follows:
   - the first element of every segment lies outside both S and the previous segment's hyperplane;
   - each later e_t lies outside both the current segment closure U and S ∨ e_{t−1}. This is possible because two proper flats never cover PG(m, q), since [m + 1]_q > 2[m]_q.
2. **From the second round of each segment on,** U contains e_1 and some e_t ∉ S ∨ e_1. So U ∨ S = E, and no hyperplane contains both U and S.
3. **The online algorithm pays κ on each such round.** At each element request, a span-respecting algorithm therefore does not hold S, so d is invalid at the next d request and costs κ.
4. **This happens on m − 1 rounds per segment.** A segment has m element requests before U becomes a hyperplane.
5. **OPT** holds S ∨ e_t at round t. Moving from S ∨ e_{t−1} to S ∨ e_t costs exactly 1, since the two meet in S, of rank m − 1. S stays cached throughout, so d is paid once. ∎

**What this says.** The failure is not a tie-break. It is the commitment to keep every element requested in the segment, which Theorem 8.8 proves necessary for local optimality, colliding with a derivation whose support is not in that span. The cost of the collision is additive, κ per round. It is not a product of ratios. The best ratio in Model D is open (§9).

## 3. Question 3: identical information, performance and cost, different future capacity

**Proposition 3.1 (elementary).** Consider closure caching without derivations, and two trajectories with the same request history, the same final flat F_T and the same accumulated cost. For every future request sequence they have identical optimal future cost. The cost-to-go depends only on the current flat.

**Proposition 3.2 (this model).** In Model D, the cost-to-go also depends on the set of valid derived objects, {d : S_d ⊆ R_{τ_d, T}}. Take these two trajectories in PG(m, q), each with T moves, where 3 ≤ T ≤ m + 1, and each ending at H_0:
- one oscillating H_0, H_1, H_0, ...;
- one sweeping H_0, H_1, ..., H_{T−1}, H_0 through T hyperplanes with independent normals.

They have the same cost T, the same final flat and the same element requests served. Their retained flats R_{0,T} have rank m − 1 and m + 1 − T respectively. So the supports retained from time 0 contain [m − 1]_q points against [m + 1 − T]_q.

Each later request for an object derived at time 0, whose support lies in the first retained flat and not the second, costs the second system κ and the first nothing.

**Answer.** Yes, provably different future capacities exist. But this holds only because "current information" left out provenance. Once validity (equivalently, the retained windows) is counted as state, the two systems are in different states. Developmental capacity is then a state variable that cost and present performance do not reveal.

## 4. Question 2: one quantity behind leverage, revision, robustness and the competitive ratio

Let F be a flat of rank r in a projective geometry over F_q, and let a(r) = q^{r−1}/[r]_q = 1/β(r).

1. **Revision loss.** For any basis B of F and any e ∈ B, the points of F derivable without e form the hyperplane cl(B − e). So exactly q^{r−1} points depend on e, a fraction a(r). *(Elementary; checked exactly for q = 2 with r ≤ 5, q = 3 with r ≤ 4, and q = 5 with r ≤ 3.)*
2. **Miss probability.** a(r) is the manuscript's a_b(r): the factor in each new element's miss probability under the equalizing adversary (Theorem 6.2). *(Restatement.)*
3. **Robustness per stored element.** Let A be a multiset of n points spanning F, that is, a projective [n, r, d]_q code. It tolerates the deletion of any d − 1 points without losing any derivable point, where d = min over hyperplanes H of F of |A \ H|.
   - **The bound.** Averaging over the [r]_q hyperplanes, each point lies outside q^{r−1} of them, so d ≤ n·a(r). This is the Plotkin bound for linear codes.
   - **Equality** holds exactly for equidistant codes, such as repeated simplex codes. The Griesmer bound ([Griesmer 1960](https://doi.org/10.1147/rd.45.0532) (not read in full)) refines it.
   - *(Classical; checked exhaustively on all 2,794 binary codes of rank 2 or 3 and length at most 7.)*
4. **The competitive ratio.** H_m^{(q)} = Σ_{j ≤ m} a(j), from PAPER.md. *(Restatement.)*
5. **Leverage under joins:** |cl(F ∪ G)| = [r(F) + r(G) − r(F ∧ G)]_q = [r(F)]_q + q^{r(F)}[r(G) − r(F ∧ G)]_q. *(Classical identity.)*

**Why one number.** All five count points off a hyperplane, and the collineation group of PG acts transitively on flags.

**The case q = 1 is paging.** With [j]_1 = j, everything carries over:
- a(j) = 1/j, and H_m = Σ 1/j;
- each basis element supports only itself;
- t copies of a basis have robustness t at storage tr, so Plotkin's bound is attained.

The relationship therefore spans the free matroid and every projective geometry. Theorem 1.3 shows it breaks in non-modular geometries.

**The composition laws that follow:**
- **Leverage compounds:** by the factor q^{(new independent rank)} under joins, and only for independent rank.
- **Costs add:** verification is the size of a basis, and revision is a rank change.
- **Fragility does not dilute:** a(r) ≥ (q − 1)/q at every size. This is a consequence of the five facts above and not separately classical, as far as I know.
- **The ratio adds over ranks,** Σ a(j). As q → ∞, a(j) → 1 and H_m^{(q)} → m **from below**; m is the deterministic ratio. *(Corrected, see COMPOSITION2.md §3.)* What vanishes in high-leverage geometries is the *advantage* of randomization, m − H_m^{(q)} = Σ_{j≥2} [j−1]_q/[j]_q, which is about (m − 1)/q.

**Proposition 4.6 (survival of nested derivations under the symmetric hedge; chain rule in the quotient).** Under the clock-race hedge, which is uniform over the hyperplanes containing U, a support S survives a move with probability

  σ(S | U) = [m + 1 − r(U ∨ S)]_q / [m + 1 − r(U)]_q.

For nested supports S_1 and S_2, σ(S_1 ∨ S_2) = σ(S_1) · σ(S_2 relative to S_1). The second factor is computed in the quotient geometry, with ambient rank reduced by r(S_1). So:
- **Survival decays roughly as q^{−(support rank)}.**
- **For skew supports** it is slightly sub-multiplicative. For example in PG(3,2), 1/5 < (7/15)².
- **For overlapping supports** it is super-multiplicative. For example 1/15 > (1/5)² for two rank-2 supports meeting in a point.

Recursive derivation therefore compounds risk through the rank of its *joint* support, not through the number of levels. *(Checked exactly in PG(3,2), PG(4,2) and PG(3,3).)*

## 5. Question 4: independent derivation pathways against maximal immediate reach

**Proposition 5.1 (expected reach of an irredundant basis; elementary).** Let n basis elements each survive independently with probability s. The expected number of derivable points is

  E[[Bin(n, s)]_q] = ((1 + (q − 1)s)^n − 1)/(q − 1).

This is checked exactly. Any storage of n elements with rank r < n derives at most [r]_q points.

**Consequence.** Under independent random loss, redundancy at rate r/n can beat the full-rank basis of equal storage in expected reach only if

  (1 + (q − 1)s)^n < q^r, that is, s < s* = (q^{r/n} − 1)/(q − 1).

At rate 1/2, s* = √2 − 1 ≈ 0.414 for q = 2, and ≈ 0.366 for q = 3. This is a necessary condition, because it compares against the code's best case.

**Proposition 5.2 (leverage × robustness ≤ q^{r−1}; a restatement of the Plotkin bound).** Write λ = [r]_q/n for leverage per stored element and k = d for robustness. Then d ≤ n a(r) gives λ · k ≤ q^{r−1}, with equality for equidistant codes. A basis has λ = [r]_q/r and k = 1. Storing all [r]_q points has λ = 1 and k = q^{r−1}.

**Answer.**
- **Preserving independent pathways pays off in long-run savings** when loss is adversarial or correlated: one adversarial deletion from a basis removes a fraction a(r) ≥ (q − 1)/q of the reach. It also pays when correctness must be checked (kind 4 of §0).
- **It does not pay in expected reach under independent loss** unless survival is below the threshold s*.
- **Robustness has a price:** it trades against leverage at the fixed exchange rate q^{r−1}.

## 6. Question 5: recursive compression without proportionate dependence

**Proposition 6.1 (universal, any matroid; elementary).** Let B be an irredundant basis of F, with |B| = r, and let supp_B(f) be the unique minimal subset of B that spans f. Then

  Σ_{e ∈ B} dep(e) = Σ_{f ∈ F} |supp_B(f)| ≥ |F|.

So some stored element has at least λ = |F|/r dependents, where λ is the leverage per stored element. In PG, every basis element has q^{r−1} = λ · r · a(r) of them.

**Proposition 6.2 (elementary).** e ∈ supp_B(f) only if e and f lie in the same connected component of M|F, because the fundamental circuit lies in one component.
- **Direct sums isolate dependence** and make leverage additive, Σ_b [r_b]_q, **but only for queries confined to single components** (matroid direct sum). *(Corrected, see COMPOSITION2.md §1.)* If queries may combine components (vector-space direct sum), leverage is q^{Σ r_b}, which is multiplicative, and accessibility losses multiply too.
- **A connected projective block compounds leverage** and makes dependence a constant fraction.

**Corollary 6.3 (dependence on earlier abstractions grows with what is built on them).** If G ⊇ F in PG, every basis element of F extends to a basis of G and supports q^{r(G)−1} points of G. This is a fraction a(r(G)) ≥ (q − 1)/q of everything built later.

**Answer.** With irredundant storage, no architecture achieves leverage λ without some element having at least λ dependents (Proposition 6.1). There are exactly two ways out, and each has an exact price:
- **Redundancy,** with leverage times robustness at most q^{r−1} (Proposition 5.2).
- **Decomposition into components,** which turns compounding leverage into additive leverage **for queries confined to single components** (Proposition 6.2). For combined queries it does not; see COMPOSITION2.md §1.

"Without accumulating proportionate dependence" is therefore achievable only by giving up proportionate leverage.

## 7. When compounding occurs: the composition laws

| Quantity | Composition law | Compounds? |
|---|---|---|
| Retained structure over windows | modular law: codim(X ∧ Y) = codim X + codim Y − codim(X ∨ Y) | additive only for skew windows; never super-additive (modular N) |
| Loss against cost per move | ≤ 1 per unit cost in modular N (Theorem 1.3); can exceed it in non-modular N | hidden excess only without modularity |
| Leverage under joins | [a + b]_q = [a]_q + q^a[b]_q | multiplicatively in q^{new independent rank}; not at all for q = 1 |
| Fragility per revision | a(r) ∈ [(q − 1)/q, 1] | stays constant; does not dilute with size |
| Survival of nested derivations | chain rule in the quotient geometry | about q^{−rank of the joint support}; sub-multiplicative for skew, super-multiplicative for overlapping |
| Leverage with robustness | λ k ≤ q^{r−1} (Plotkin) | a fixed exchange rate |
| Randomized ratio | Σ_j a(j) | additive over ranks |
| Local optimality with dependence (Model D) | an additive κ per round | unbounded gap; not a product of ratios |

## 8. Comparison with existing work

None of these was read in full for this note.

- **Dependency-aware caching.**
  - Online tree caching ([Bienkowski, Marcinkowski, Pacut, Schmid and Spyra 2017](https://doi.org/10.1145/3087556.3087558)) requires a cached node's subtree to be cached. Its ratio is O(h(T) · k_ALG/(k_ALG − k_OPT + 1)), so dependency depth enters linearly, not as a power.
  - Dependency-aware online caching ([arXiv 2401.17146](https://arxiv.org/abs/2401.17146)) extends this to more general dependency graphs.
  - **How Model D differs:** dependence is through a matroid closure, and validity needs the support to stay cached continuously. Proposition 2.1 is the closure-caching analogue of the known fact that dependency-oblivious caching is unboundedly bad.
- **Incremental computation and dynamic algorithms.**
  - Bounded incremental computation measures cost by the size of the affected set ([Ramalingam and Reps 1996](https://doi.org/10.1016/0304-3975(95)00079-8)). dep(e) is the affected set for deleting e, and Proposition 6.1 is a lower bound on the total affected.
  - Self-adjusting computation ([Acar, Blelloch and Harper 2006](https://doi.org/10.1145/1186632.1186634)) and build systems ([Mokhov, Mitchell and Peyton Jones 2018](https://doi.org/10.1145/3236774)) track dependency graphs to rebuild only what changed. That is kind 3 of §0.
- **Truth maintenance.** JTMS ([Doyle 1979](https://doi.org/10.1016/0004-3702(79)90008-0)) and ATMS ([de Kleer 1986](https://doi.org/10.1016/0004-3702(86)90080-9)) record multiple justifications, or minimal assumption sets, per node. Those are the independent derivation pathways of kind 4. The ATMS label is the object whose minimum hitting set gives robustness.
- **Coding theory.** Plotkin, Griesmer and simplex codes give the exact robustness–storage trade-off (Proposition 5.2).
- **Online optimization.** The metrical task system framing is in MANUSCRIPT.md §9. The additivity of the ratio over ranks, Σ a(j), is specific to the clock-race structure.

## 9. What is new, what is not, and what is open

- **Not new:**
  - the modular law, Theorem 1.3 as a lattice fact, the q-identities, Plotkin and Griesmer, and Propositions 3.1, 5.1 and 6.1–6.2;
  - the starting observation.
- **New in this model** (to my knowledge, without an exhaustive search):
  - Proposition 2.1, an unbounded gap for the class Theorem 8.8 proves locally optimal;
  - Corollary 1.4 as a statement about caching;
  - the chain rule of Proposition 4.6 for the clock-race hedge;
  - the identification, as one quantity, of revision fragility, miss probability, Plotkin robustness and the per-rank ratio increment, for q ≥ 1 including paging;
  - the threshold s*.

  These are modest. They are consequences of classical facts, read in a model where they had not been put together.
- **Open problems:**
  1. **The exact ratio in Model D for PG(m, q).** Does the support-aware rule "hold S ∨ U when possible" attain 1 + g + O(1/κ)? Where is the lower bound?
  2. **Non-modular hidden loss.** In hypermodular matroids (Problem 8.11), what is the largest ratio of retained loss to move cost?
  3. **Dynamic maintenance of a Plotkin-optimal redundant store** under requests: is it competitive?
