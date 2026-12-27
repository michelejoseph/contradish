# Regional completeness certificates as a discovery mechanism: closure (working note, 2026-12-24; published openly 2026-12-26)

**Verdict: closed.** The closure condition holds.
- **What the certificate is.** The regional completeness certificate (L4 in `LEARNING_GEOMETRY.md`) is the rank-nullity identity applied to a matroid quotient.
- **No advantage follows.** It gives no provable algorithmic advantage over designed-query algorithms that hold the same prior knowledge.
- **The framework condition.** Its value depends entirely on the linear framework. Once that framework is in doubt, certifying the same region costs exponentially many queries. This is a known theorem.
- **No experiment was run.** Every statement below is proved here or reduced to published work.

`LEARNING_GEOMETRY.md` is unchanged. Its own section 4 already called L4 "a two-line consequence of the quotient definition".

## 1. Setting

- **The truth.** M is a binary matroid on E, with |E| = n, rank ρ, nullity ν, and cycle space Z ⊆ GF(2)^E. For X ⊆ E write Z_X = Z ∩ GF(2)^X.
- **The knowledge.** The reasoner holds observed relations R ⊆ Z, which are sound because each was observed. K is the binary matroid with cycle space R. The deficit is d = ν − dim R.
- **The queries.** A query returns r_M(X) at unit cost. The value r_K(X) = |X| − dim R_X is computed locally by Gaussian elimination.
- **The gap.** g(X) = r_K(X) − r_M(X) = dim Z_X − dim R_X. The second form is rank-nullity applied to both matroids.

## 2. The five questions

### Q1. Can the reasoner find where its understanding is incomplete without enumerating what it does not know?

Yes, and the method is classical.

**P1.**
- **One query counts the gap.** A single query on X returns g(X), the exact number of independent relations supported in X that the reasoner has not found.
- **The gap is monotone.** g is non-decreasing in X.
- **A certificate is hereditary.** g(X) = 0 implies that K and M agree on every subset of X.

*Proof.*
- **The count** is rank-nullity, as stated in §1.
- **Monotonicity.** For X ⊆ Y, the map Z_X → Z_Y / R_Y has kernel Z_X ∩ R_Y = R_X, so Z_X / R_X injects into Z_Y / R_Y.
- **Heredity** follows from monotonicity. ∎

Monotonicity of r_K − r_M is the standard characterization of M being a quotient (strong-map image) of K ([Kung 1986](https://doi.org/10.1017/cbo9780511629563.011) (not read in full); [Oxley 2011](https://doi.org/10.1093/acprof:oso/9780198566946.001.0001), §7.3 (not read in full)). Sound linear knowledge always makes M a quotient of K. Nothing here is new.

### Q2. Can previous failures narrow the search for unknown dependencies?

Yes, by a known reduction to minimizing a monotone predicate.

**P2. Localization.**
- **The minimal set is a relation's support.** Take X with g(X) > 0. Every inclusion-minimal Y ⊆ X with g(Y) > 0 is exactly the support of a relation in Z \ R.
- **Finding it needs no knowledge of its form.** Any procedure that minimizes a monotone predicate finds such a Y.
- **Cost.**
  - One-by-one deletion: at most |X| queries.
  - Divide and conquer (QuickXplain, generalized binary splitting): O(t log(s/t)) queries, where s = |X| and t = |Y| ≤ ρ + 1.

*Proof.*
- **A missing relation exists.** g(Y) > 0 gives z ∈ Z_Y \ R_Y.
- **Its support lies in Y.** supp z ⊆ Y, and g(supp z) ≥ 1.
- **Minimality closes it.** By minimality, Y = supp z.
- **The cost** follows because g(·) > 0 is a monotone predicate. ∎

Failures enter through R, the quotient being divided out. Each stored relation removes its contribution from every later gap. That reduction is the whole mechanism by which earlier work narrows later search.

**Precedents** (all read only partly or not at all):
- **Delta debugging:** [Zeller and Hildebrandt 2002](https://doi.org/10.1109/32.988498) (not read in full).
- **QuickXplain:** Junker 2004, AAAI, no DOI (not read in full).
- **Adaptive group testing:** [Hwang 1972](https://doi.org/10.1080/01621459.1972.10481257) (not read in full); [Du and Hwang 1999](https://doi.org/10.1142/4252) (not read in full).
- **SAT:** the final conflict over assumptions in incremental solving ([Eén and Sörensson 2004](https://doi.org/10.1007/978-3-540-24605-3_37) (not read in full)), and minimal-unsatisfiable-subset extraction.

### Q3. Can regional certificates be combined to pick the most informative next experiment?

Only through the Grassmann identity. Certificates do not compose.

**P3. Junction identity.** Let X and Y be certified, so g(X) = g(Y) = 0, and hence g(X ∩ Y) = 0. Write λ_N(X, Y) = r_N(X) + r_N(Y) − r_N(X ∪ Y) − r_N(X ∩ Y). Then

  g(X ∪ Y) = λ_M(X, Y) − λ_K(X, Y) ≤ r_K(X ∪ Y) − max(r_K(X), r_K(Y)).

*Proof.*
- **The identity.** r_K and r_M agree on X, Y and X ∩ Y, so subtracting the two expansions of λ leaves g(X ∪ Y).
- **The bound.** r_M(X ∪ Y) ≥ max(r_M(X), r_M(Y)) = max(r_K(X), r_K(Y)). ∎

**Consequences.**
- **Missing structure between certified regions lies only at their junction.** Its size is bounded by a quantity computed from K alone.
- **The union is not certified.** Two certified regions do not certify their union. The smallest case: X = {a} and Y = {b}, with a ∥ b not yet observed, gives g(X ∪ Y) = 1.
- **The next query.** The bound ranks candidate unions for the next query.

**Why this gives nothing new.** Choosing queries to split the remaining hypotheses is generalized binary search, and choosing them to maximize expected information is optimal experimental design:
- [Nowak 2011](https://doi.org/10.1109/TIT.2011.2169298) (not read in full);
- [Settles 2012](https://doi.org/10.2200/S00429ED1V01Y201207AIM018) (not read in full);
- [Chaloner and Verdinelli 1995](https://doi.org/10.1214/ss/1177009939) (not read in full).

The junction bound is a cheap heuristic inside that framework, not a new selection principle.

### Q4. Can discoveries make later structural discovery cheaper?

Not under a fixed framework. This is the prior-dependence of FOUNDATIONS T3 again.

**P4. No compounding.**
- **The completions.** Let K have rank ρ + d and fix a representation of K in GF(2)^{ρ+d}. The binary quotients M of K of rank ρ correspond one to one with the d-dimensional subspaces W of GF(2)^{ρ+d}: M is the projection along W.
  - The correspondence is onto because K's columns span the space.
  - So there are [ρ+d choose d]_2 ≥ 2^{ρd} completions.
- **Each query is worth little.** Given K, each answer has at most d + 1 possible values.
- **Lower bound.** Every algorithm, adaptive or not, needs at least ρd / log₂(d + 1) queries in the worst case. Under a uniform prior on W the same bound holds in expectation.
- **No relation gets cheaper.** After j relations are found, what remains to learn is still at least ρ(d − j) bits. So the information carried by each further relation does not fall as discoveries accumulate.
- **Upper bound.** P2 finds all d relations in O(dρ log n) queries.
- **What this means.** The certificate method is within a factor O(log n · log(d + 1)) of optimal. So is any competent designed-query algorithm given the same R. No separation exists to claim.

*Proof of the lower bound.* Each answer partitions the remaining completions into at most d + 1 classes. Learning W exactly therefore needs log_{d+1} of their number of answers. ∎

**Making discovery cheaper needs a new assumption.** An example: W is invariant under a known symmetry group of K. That shrinks the hypothesis set, and each discovery reveals its whole orbit. But it is a prior, not something the reasoner learned. Learning the symmetry from data costs information of its own.

**Not claimed.** Closing the logarithmic gap is a question in counting group testing, akin to coin weighing. Generalized binary search may match the lower bound in queries, but run directly it is intractable over 2^{ρd} hypotheses.

### Q5. Can failed reasoning keep its value when its mathematical assumptions are replaced?

Partly. The answer separates three kinds of content.

| Content | Survives replacing "binary" by "any matroid"? | Why |
|---|---|---|
| Observed facts: each answer r_M(X) = k, including failures e ∉ cl(F) | Yes | They are statements about M itself. |
| Inferences valid in every matroid: circuit elimination, closure monotonicity, lifting of failures (L3) | Yes | They need only cl_K ⊆ cl_M. |
| The algebraic representation: R as GF(2) vectors, span composition (L2), the census g = dim Z_X − dim R_X, and certificates (L4) | No | They presuppose that M is binary. L7 measured the failure: false dependencies, and 1,532.7 wrong answers from certificates under a ternary truth. |

**P5a. Heredity fails outside quotients.** A smallest case:
- **The pair.** On {a, b, c, d}, let K have vectors e₁, e₂, e₁+e₂, e₁+e₂ and M have vectors e₁, e₁, e₂, e₂.
- **A weak map, not a quotient.** M is a weak-map image of K, but not a quotient.
- **The gaps.** g({a, b}) = 1, g({a, b, c}) = 0 and g(E) = 0.
- **The failure.** One query on E reports agreement, yet {a, b} is wrong.
- **Why.** K contains the relation a + b + c, which is false in M. It was hypothesized, not observed.

**P5b. Known limit: certifying a region in the general framework costs exponentially many queries.**
- **The hypothesis.** H = U_{r,s} on a region X with |X| = s > r ≥ 1.
- **The alternatives.** For each r-subset C of X, the matroid H_C is H with C made a circuit-hyperplane. It is a sparse paving matroid.
- **Only one query tells them apart.** Every query other than C returns the same rank in H and H_C.
- **So every r-subset must be queried:** at least C(s, r) queries, against one query under the binary framework.

This is the argument of [Robinson and Welsh 1980](https://doi.org/10.1017/S0305004100056498) (not read in full) and [Jensen and Korte 1982](https://doi.org/10.1137/0211014) (not read in full). It is used for recognition in [Seymour 1981](https://doi.org/10.1007/BF02579179) (not read in full).

**The distinction asked for.**
- **What survives.** Observed dependency facts survive any change of framework.
- **What does not.** Their algebraic representation, and every certificate built on it, survive only while the framework holds.
- **What a framework change costs.** It moves the price of the same completeness claim from 1 query to C(s, r).

## 3. Against the named comparison areas

| Area | Counterpart here | Advantage of certificates? |
|---|---|---|
| Optimal experimental design | Choosing g-queries to maximize expected information (P3) | None shown |
| Active learning, generalized binary search | Version space of the [ρ+d choose d]_2 completions (P4) | None. GBS may be query-optimal but is computationally infeasible over this version space. |
| Group testing | Localization of a missing relation (P2) | Same algorithm |
| Incremental SAT, final conflict, MUS extraction | g(·) > 0 as a monotone conflict predicate (P2) | Same algorithm |
| Conflict-clause learning ([Marques-Silva and Sakallah 1999](https://doi.org/10.1109/12.769433) (not read in full)) | R as learned clauses; L3 lifting as their propagation | None |
| Matroid recognition and reconstruction | One query certifies under GF(2); C(s, r) are needed in general (P5b) | Known lower bound |

## 4. What follows for the programme

- **The certificate is real but known.** It is not a new mechanism, and it buys no provable improvement over designed queries with equal prior and equal full cost.
- **Stopped.** Following the stated condition, the investigation is closed and no further synthetic experiments will be run on it.
- **Priority returns to the closure-caching paper** (`../modular/MODULAR.md`, commit c7dab9c). Its open items are:
  1. Prove that the long-run hedge W_h is monotone for every modular matroid. That would make R = 1 + g a theorem; it is now verified exactly on 339 configurations.
  2. Read in full [Achlioptas, Chrobak and Noga 2000](https://doi.org/10.1016/s0304-3975(98)00116-9) (not read in full) and [Bubeck, Coester and Rabani 2023](https://doi.org/10.1145/3564246.3585132) (not read in full). The first is the paper most likely to contain the all-points case of the clock race. No open copy was reached this session.

## Correction after review (2026-12-24)

Q4 said that a symmetry which makes discovery cheaper "is a prior, not something the reasoner learned". That is too strong. A reasoner can infer a candidate symmetry from evidence and then test it; the honest accounting is the description length of the space of candidate symmetries plus the queries needed to certify the one chosen. The no-compounding bound P4 holds for any fixed hypothesis space, including the larger space that contains the candidate symmetries. No precise unresolved problem was identified, so this was not pursued.
