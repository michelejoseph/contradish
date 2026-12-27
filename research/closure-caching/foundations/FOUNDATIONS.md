# What a reasoner can and cannot accumulate: the cost of discovering structure

**Working note, 2026-12-24; published openly 2026-12-26.** Michele Joseph (contradish research).
- **Companions, unchanged:** `../structure/STRUCTURE.md` and `../exact-ratio/PAPER.md`.
- **How the results were produced:** every number below comes from `reproduce.py` in this folder, which runs offline in about 70 seconds. An independent rerun from a fresh interpreter reproduced every table exactly.
- **What this is and is not:** it is a theory of one model, closure inference over matroids. It is not a theory of intelligence in general. The precedents in section 7 are strong; amortizing intellectual work is not claimed as new.

## 0. Summary

The structural treatment proved quotient monotonicity: sound dependencies, once known, never raise acquisition cost. This note prices the step it left out, which is finding and certifying those dependencies.

**What can be accumulated**
1. **Evidence never has to be paid twice.** An oracle answer is a fact about the hidden structure. It stays valid under every change of representation or hypothesis class (T5).
2. **Machinery can be bought at a known, tight price.** Under a binary prior, the whole structure costs between ρν and n + ρν independence queries, where ν = n − ρ is the nullity. After that, every closure query is free of further evidence (T2).
3. **Discoveries can compound, by a factor equal to the field size.** Under uninformed discovery, the expected number of usable short dependencies after d discoveries is A(q^d − 1)/(q^ν − 1), where q is the field size and A counts the short relations. Their value is therefore back-loaded, with ratio q per step (T6).

**What cannot be accumulated**
1. **Certified extrapolation beyond the prior.** Without a prior class that excludes the alternatives, some query families allow zero reuse: each answer needs its own oracle call (T3).
2. **More than ν levels of structure.** Every strict chain of sound refinements has length at most ν (T1).
3. **A cheaper total through clever ordering.** No ordering of discoveries makes the total evidence smaller than the entropy of the structure under the prior (T7).

**Negative results**
- Generalizing failures into maximal nogoods costs more evidence than it saves. This is an instance of Minton's utility problem.
- The dynamic cocircuit-packing value does not identify the most valuable next discovery. It moves against realized value.

**Freedom to fail, made precise.** Adopting an unproven prior gives near-zero marginal cost when it is right. Sampled refutation at check rate p bounds the expected number of wrong answers at about (1 − p)/p. Every oracle answer paid under the wrong hypothesis is inherited by the fallback.

## 1. The model, with every cost explicit

- **Hidden structure:** a matroid M on E, with |E| = n, rank ρ and nullity ν = n − ρ.
- **Prior:** the reasoner knows only that M lies in a class 𝓜.
- **Evidence:** a rank oracle (or independence oracle) answers r(Y) for any Y ⊆ E, at unit cost per call. Its answers are the only way to learn about M.
- **Queries:** a stream of closure questions "is e ∈ cl(S)?".
- **Soundness:** an answer is *certified* by a set A of oracle facts if every M' ∈ 𝓜 consistent with A gives the same answer. A policy is sound for 𝓜 if it only gives certified answers.
- **Ledger,** charged for every policy:
  - oracle calls (discovery and verification);
  - elementary operations (inference);
  - stored bits (facts, rules, representations);
  - transformation cost (recompiling a representation after a change of basis or of hypothesis class);
  - wrong answers, when a policy assumes a prior that is false.

**Two kinds of acquisition.** This model separates two things the caching model merged.
- **Instance facts:** observations of the current task, the acquisitions of closure caching.
- **Structural facts:** oracle answers about M.

Machinery is stored structural facts plus an inference procedure sound for 𝓜. Quotient monotonicity says machinery lowers instance acquisition. This note prices the machinery itself.

**Linear knowledge states, used for valuation (sections 4 and 5).** When M is represented over GF(q), let Z ⊆ GF(q)^E be its relation space, with dim Z = ν.
- A knowledge state is a subspace R ⊆ Z.
- The reasoner's matroid K_R represents element i by e_i mod R.
- K_R is sound: M is a quotient of K_R. K_0 is free, and K_Z = M.

## 2. Theorems

**T1 (nullity ceiling).** Let K_0, K_1, ..., K_t be sound knowledge matroids, each a proper quotient of the previous one, with M a quotient of each. Then t ≤ r(K_0) − r(M); starting from no knowledge, t ≤ ν.

*Proof.* Suppose N is a quotient of K with r(N) = r(K). For any A, the quotient inequality applied to A ⊆ E gives r_N(E) − r_N(A) ≤ r_K(E) − r_K(A), so r_N(A) ≥ r_K(A). Applied to ∅ ⊆ A it gives r_N(A) ≤ r_K(A). Hence N = K, so every proper quotient drops the rank by at least 1. ∎ (The lemma is classical; see [Oxley 2011](https://doi.org/10.1093/acprof:oso/9780198566946.001.0001) (not read in full).)

At most ν genuinely new levels of structure exist. Every later "discovery" is derivable or redundant.

**T2 (exact evidence cost of binary machinery).** Let 𝓜 be the binary matroids on E.
- **(a) Upper bound.** n + ρν independence calls certify every closure query, with no further calls ever:
  - a greedy basis B costs n calls;
  - for each e ∉ B and each b ∈ B, one call on B − b + e tests whether b lies in the fundamental circuit of e (ρ calls per element).

  Storage is ρν + n bits. Each later query costs O(ρ(|S| + 1)) word operations.
- **(b) Lower bound.** Any algorithm, deterministic or randomized (in expectation), needs at least ρν independence calls in the worst case. This holds even when a basis B_0 is announced, in which case the upper bound is exactly ρν.

*Proof of (b).*
1. For every 0/1 matrix A of size ρ × ν, the binary matroid of [I | A] has B_0 as a basis.
2. Column j's support plus j is the fundamental circuit of j with respect to B_0, a property of the matroid. So the 2^{ρν} matrices give 2^{ρν} distinct matroids.
3. Certifying every closure answer identifies M. Each call returns one bit.
4. A decision tree with 2^{ρν} leaves therefore has depth, and average depth under the uniform distribution, at least ρν. Yao's principle extends this to randomized algorithms. ∎
- **Rank oracle:** with an oracle that returns r(Y), the same count gives at least ρν / log2(ρ + 1) calls.

*Measured.* In all 40 test instances the learner used exactly n + ρν calls (`F0`). Its model equalled the truth on every one of the 2^n subsets for all 30 binary or graphic instances.

**T2' (ternary, within a constant factor).** Let 𝓜 be the ternary matroids.
- **Upper bound.** Learn the supports as in T2, then fix the signs. Scale a spanning forest of the support graph to 1. Fix each remaining nonzero entry with one call on the set of a chordless cycle. A chordless cycle is obtained by always taking next the undetermined entry whose shortest completing cycle through determined entries is shortest: any chord would give a shorter cycle for an earlier choice.
  - The cycle's submatrix has determinant ∏a ± ∏b, so the two sign choices separate zero from nonzero, and one call decides.
  - Total calls are at most n + ρν + (nonzeros − forest edges), which is at most n + 2ρν.
- **Lower bound.** Ternary matroids are uniquely representable up to row and column scaling (Brylawski and Lucas; see [Oxley 2011](https://doi.org/10.1093/acprof:oso/9780198566946.001.0001) (not read in full)). So there are at least 3^{ρν} / 2^{n−1} ternary matroids having B_0 as a basis, and the calls needed are at least ρν log2 3 − (n − 1).

*Measured.* The ternary model was exact on all 10 ternary and all 10 graphic test instances. For n = 14 and ρ = 5 the learner used 75 calls against a lower bound of 58.3.

**T3 (no certified reuse without a prior).** Let 𝓜 contain every sparse paving matroid of rank r on E; in particular, every class that contains all matroids. Let the truth be U_{r,n}. Then any sound algorithm must make a separate oracle call on every distinct r-set X that it is asked about in the form (X − x, x).

*Proof.* Declaring a single r-set X a circuit-hyperplane of U_{r,n} gives a sparse paving matroid. It differs from U_{r,n} only in r(X):
- sets smaller than r stay independent;
- every other r-set stays a basis;
- larger sets keep rank r.

The two matroids answer "x ∈ cl(X − x)?" differently. Only a call on X itself distinguishes them. ∎ This is the relaxation argument behind [Seymour 1981](https://doi.org/10.1007/BF02579179) (not read in full) and [Jensen and Korte 1982](https://doi.org/10.1137/0211014) (not read in full), restated for closure queries.

**The same argument applies to a binary truth.** Without the binary prior, each circuit-hyperplane of a binary matroid must be queried directly before its answers are certified. The binary hypothesis itself can never be certified with fewer calls than that.

*Measured (F3, three seeds, 3,000 adversarial queries each).* The number of distinct r-sets asked averaged 1,575.3.
- The lower bound equalled the distinct count in every run.
- The best prior-free policy, the rank-bound reasoner, used 2,396.0 calls.
- A reasoner with the sparse-paving prior used exactly 1,575.3. The bound is tight.

**T4 (whether a finding is reusable depends on the prior).** Under the sparse-paving prior:
- **A positive finding** (X is a circuit-hyperplane) certifies all r(n − r) adjacent r-sets as bases, because two circuit-hyperplanes share at most r − 2 elements.
- **A negative finding** (X is a basis) certifies nothing else.
- **Under the binary prior,** both kinds of answer carry one bit each. The learner of T2 consumes negative and positive answers alike.

*Measured.* On maximal sparse paving matroids, the sparse-paving reasoner answered 1,651.7 queries free from positive findings and none from negative findings. It used 631.3 calls against 2,396.0 for the best prior-free policy.

**T5 (a representation-invariant residue, and changing framework without repeating evidence).**
- **Raw facts survive any change of hypothesis.** An oracle fact (Y, r(Y)) is a fact about M under any representation or hypothesis.
- **Fundamental circuits survive a change of field.** The fundamental circuits with respect to a basis are facts about M itself, not about any field. They form the whole of binary learning and the first stage of learning over any field.
- **Switching costs nothing extra.** Moving from the binary hypothesis to the ternary one after a refutation reuses all n + ρν calls and adds only the sign calls. Those sign calls are themselves tests of the binary hypothesis: over GF(2), a chordless-cycle submatrix with all entries 1 is singular, so an independent answer refutes binary. Hence "binary first, then ternary" costs exactly as much as "ternary from the start".
- **A change of basis needs no evidence.** It is a pivot: O(ρn) field operations and no calls.

*Measured (F4, 60 non-binary ternary instances).* The binary hypothesis was refuted within the sign calls in 60 of 60. The first refuting call came at mean position 1.73 (n = 9) and 1.77 (n = 12), and never later than position 8.

**What does not transfer** is anything that was a consequence of the refuted prior: the free answers of T4 vanish when the sparse-paving prior is dropped.

**T6 (the geometry of marginal value: the short-relation law).** Fix the cache rank m in closure caching. Let Z_{≤m+1} be the nonzero relations of weight at most m + 1, and A = |Z_{≤m+1}|.

**(a) Only short relations matter.** The cost of every closure-caching algorithm with cache rank m depends on R only through R ∩ Z_{≤m+1}.

*Proof.* Take S with r_{K_R}(S) = k ≤ m and a set I ⊆ S of k elements independent modulo R.
1. Each j ∈ S − I has exactly one relation e_j − Σ_{i∈I} c_i e_i in R, of weight at most k + 1 ≤ m + 1.
2. These |S| − k relations are independent and span R ∩ GF(q)^S.
3. So R and R' = span(R ∩ Z_{≤m+1}) give the same rank to every set of rank at most m in either.
4. Hence they have the same flats of rank at most m, the same move costs and the same hit tests. ∎

*Measured.* The 67 knowledge states of the Fano plane fall into 44 classes by their set of weight-3 relations. Within every class the costs of both OPT and FIFO are identical, with a spread of exactly 0.

**(b) Under uninformed discovery, short relations accumulate geometrically.** Let R_d be a uniformly random d-dimensional subspace of Z (the first d vectors of a random basis). Then E|R_d ∩ Z_{≤m+1}| = A (q^d − 1) / (q^ν − 1), and the expected gain from step d to step d + 1 is A q^d (q − 1) / (q^ν − 1), growing by a factor of q per step.

*Proof.* A fixed nonzero vector lies in a uniformly random d-dimensional subspace with probability [ν−1 choose d−1]_q / [ν choose d]_q = (q^d − 1) / (q^ν − 1). Apply linearity of expectation. ∎

*Measured (F7).*

| d | PG(3,2): measured | PG(3,2): formula | PG(2,3): measured | PG(2,3): formula |
|---|---|---|---|---|
| 8 | 4.63 | 4.36 | 11.93 | 11.55 |
| 9 | 8.84 | 8.74 | 34.60 | 34.67 |
| 10 | 17.46 | 17.49 | 104 | 104 (all) |
| 11 | 35 (all) | 35 (all) | | |

PG(3,2) has A = 35 and ν = 11 (200 trials per step); PG(2,3) has A = 104 and ν = 10 (30 trials per step).

**(c) A long relation has no value until later discoveries supply what it lacks.** A relation of weight above m + 1 is worth exactly nothing on its own. Uninformed discovery is therefore back-loaded.

*Measured (F6, 30 random chains each, cache rank 2).*
- **First step:** worth nothing in 30 of 30 chains in both PG(3,2) and PG(2,3).
- **Mean saving per request, by step:**

  | Step | PG(3,2) | PG(2,3) |
  |---|---|---|
  | 8 | 0.0143 | 0.0295 |
  | 9 | 0.0263 | 0.0782 |
  | 10 | 0.0423 | 0.1691 |
  | 11 | 0.0788 | |

**T7 (order cannot reduce the total).** Let the structure be distributed by any prior over 𝓜. Any adaptive policy that ends with every closure answer certified needs E[calls] ≥ H(M) with an independence oracle, and E[calls] ≥ H(M) / log2(ρ + 1) with a rank oracle.

By the chain rule, compounding can move cost between early and late discoveries, but it cannot lower the total. This is standard information theory, recorded here because it bounds every "self-improving" policy in this model.

**T8 (the price of freedom to fail).** Adopt a prior that may be false, and check each answer independently with probability p at a cost of 2 calls; on any contradiction, fall back to a sound policy.
- **Wrong answers before detection:** the wrong answers given before the first checked wrong answer form a geometric count, with mean (1 − p)/p, whatever the error rate.
- **Overhead:** 2pT calls over T queries.
- **Optimal check rate:** with cost w per wrong answer, the total w(1 − p)/p + 2pT is minimized near p* = (w / 2T)^{1/2}.
- **Inherited evidence:** every oracle answer paid under the wrong hypothesis passes to the fallback.

*Measured (F1, p = 0.02, so (1 − p)/p = 49).*
- **When the prior was wrong:** 12 of 18 runs were refuted, with a mean of 54.3 wrong answers.
- **The six unrefuted runs** gave 3, 4, 11, 11, 11 and 228 wrong answers. In the run with 228, all wrong answers escaping checks has probability about 0.98^228 ≈ 1%. It is reported as observed; no cause was found.
- **When the prior was true** (binary and graphic instances): 0 wrong answers, at about 125 calls against 71 for the unchecked learner.

## 3. Matched-cost comparison (F1)

**Setup.** 1,500 closure queries; sizes |S| uniform on 1..ρ; three seeds; "uniform" and "local" (90% of elements drawn from a hot set of ρ + 2) workloads. Every policy faces the same query stream and the same oracle. Oracle calls are the main currency, and operations and bits are reported alongside. Results below are means at T = 1,500, uniform workload.

| Policy (sound for) | Binary n16 r5: calls / errors | Ternary n14 r5: calls / errors | Sparse paving n14 r5: calls / errors | Ops (binary) | Bits (binary) |
|---|---|---|---|---|---|
| Direct, no reuse (all) | 3,000 / 0 | 3,000 / 0 | 3,000 / 0 | 1,500 | 0 |
| Memo, proof cache (all) | 1,893 / 0 | 1,678 / 0 | 1,678 / 0 | 1,500 | 35,967 |
| Rank-bound reasoner (all matroids) | 1,476 / 0 | 1,215 / 0 | 1,247 / 0 | 2,038,908 | 28,050 |
| Rules: circuits and nogoods, EBL plus clause learning (all) | 949 / 0 | 941 / 0 | 1,962 / 0 | 278,673 | 26,204 |
| Same, with failures generalized to maximal nogoods | 3,434 / 0 | 3,399 / 0 | 5,788 / 0 | 145,152 | 69,246 |
| Structure learner, binary prior | **71 / 0** | 59 / 174 | 59 / 497 | 30,306 | 1,420 |
| Structure learner, ternary prior | 87 / 65 | **75 / 0** | 87 / 341 | 151,262 | 1,756 |
| Binary prior with 2% spot checks and fallback | 129 / 0 | 884 / 54 | 1,184 / 42 | 30,306 | 2,516 |

**Reading the table**
1. **With the correct prior,** the structure learner's evidence cost is a constant n + ρν, independent of the number of queries. That is about 27 times fewer calls than memoization at T = 1,500, with 25 times less storage, and the same correctness. Against direct answering it breaks even after (n + ρν)/2 queries, 36 here.
2. **With a false prior,** the same learner is cheap and wrong: 174 to 497 wrong answers out of 1,500.
3. **Prior-free policies** are sound everywhere and reuse little.
4. **Generalizing failures is a net loss** in every instance: 3.6 times the calls of plain nogoods on the binary instance.
5. **Exchange rate between calls and operations:** at a price of 10⁻² oracle calls per operation, the rank-bound reasoner's total rises from 1,476 to 21,865 call-equivalents (`F1b_ledger.csv`).

The local workload keeps every prior-based policy ahead of every prior-free one. Among the prior-free policies one ordering changes: on the ternary instance the rank-bound reasoner (391 calls) beats the rules (438). Full numbers are in `F1_policies.csv`.

**Amortization in the caching model.** In PG(3,2) with cache rank 2, full structure reduces FIFO acquisitions by 0.059 per request. Learning it costs 15 + 4 × 11 = 59 calls, so break-even comes after 59c / 0.059 requests, where c is the price of an oracle call in acquisition units: about 1,000 requests at c = 1. This is ordinary linear amortization.

## 4. The eight questions

1. **Compounding versus cumulative returns.** Both appear, under different conditions.
   - **Compounding, in a precise sense:** under uninformed discovery, the expected marginal value grows by a factor of q per step (T6b).
   - **Complementarity is the rule late in a chain.** On the Fano plane:
     - **OPT cost:** in squares of states, the share of complementary pairs of discoveries rises from 0.505 (from dimension 0) to 0.825 (dimension 1) and 0.933 (dimension 2). Substitutes fall from 0.152 to 0.067.
     - **Mean marginal OPT saving by step:** 0.0144, 0.0283, 0.0552, 0.0951.
     - **Per chain:** only 39.4% of the 315 maximal chains are non-decreasing at every step, so compounding holds on average, not chain by chain.
   - **Limits on compounding:**
     - it stops after ν steps (T1);
     - it cannot lower the total evidence (T7);
     - realized savings are linear in the number of queries served.
   - **Informed discovery removes the delay.** Targeting short relations directly avoids the back-loading, but the reasoner must already know which relations are short. That knowledge is itself structure.
2. **Discovery without the family given.** Certified dependency discovery cannot reuse evidence beyond what the matroid axioms imply (T3). The family cannot be certified with fewer calls than its relaxable sets, and is exponentially hard to recognize in general (Seymour; Jensen and Korte). A reasoner can still *hypothesize* a family cheaply and *refute* it cheaply (T5, T8).
3. **Failed computations as reusable constraints.** Whether a failure is reusable is a property of the prior, not of the failure (T4).
   - Turning failures into maximal nogoods lost in every instance.
   - A failure that refutes a whole hypothesis class is cheap (mean position below 2 among the sign calls), permanent and representation-independent.
4. **Survival under a change of framework.**
   - Raw oracle facts always survive.
   - Fundamental-circuit supports survive any change of field (T5).
   - Derived constraints survive only while the prior that produced them stands.
5. **Building more powerful inference without rebuilding.** Yes, up to the prior.
   - Quotient chains carry the state forward with no acquisition.
   - Standard representations grow by appending columns.
   - Basis changes are pivots.
   - Framework changes reuse all paid evidence.

   Beyond the prior, new evidence is unavoidable (T3).
6. **Knowledge versus machinery.** In this model the distinction is exact.
   - **Knowledge** is certified facts: monotone, permanent, framework-invariant.
   - **Machinery** is what facts plus a prior certify. The same facts give everything under the binary prior and almost nothing under "all matroids".
   - **Machinery has a price:** at least log2 |𝓜| bits of evidence in the worst case (T2, T7).
   - **Machinery is bounded:** at most ν levels (T1).
   - **Machinery cannot be certified from facts alone:** only refuted (T3).
7. **Does geometry set the marginal value?** Yes.
   - Value depends only on the short relations known (T6a).
   - Their expected growth is set by q and by A, the number of short circuits (T6b).
   - Sparse geometries, where A is small relative to q^ν, push value later.
8. **Can the dynamic packing value pick discoveries?** No. On the Fano states, across the 51 states whose successors differ:

   | Proxy (change caused by the discovery) | Picks the best next discovery | Spearman with realized saving |
   |---|---|---|
   | Dynamic packing value | 3.9% of states | −0.650 |
   | Empirical competitive ratio | never | −0.877 |
   | Largest closure of a rank-2 flat | 27.5% | 0.887 |
   | Mean closure of rank-2 flats | 39.2% | 0.864 |
   | Number of new short relations | 39.2% | 0.864 |

   - **Why the packing value fails:** it tracks the competitive ratio, which *rises* with knowledge (1.263 at no knowledge, 1.557 at full; packing value 1.833 to 1.667) while absolute cost falls (OPT 0.573 to 0.380 per request).
   - **The exact predictor is not a scalar:** it is the set of short relations a discovery adds (T6a). The packing value measures the premium on foresight, not the benefit of knowledge, consistent with `../structure/STRUCTURE.md` §6.

## 5. Freedom to fail, as computation

The principle "intelligence must be free to fail in order to improve" has a precise counterpart here.
- **Committing to a prior is what makes compounding possible.** A reasoner that never adopts an unproven prior is confined to the reuse the axioms allow, which T3 shows can be zero.
- **Adopting one is a bet that can fail.** T8 prices the failure: about (1 − p)/p wrong answers and 2pT checking calls.
- **A failed hypothesis is not merely remembered; part of it becomes structure.**
  1. Its paid evidence is inherited by the next hypothesis. Binary supports become the first stage of ternary learning at no extra cost (T5).
  2. Its refutation certificate excludes a whole class permanently, in any representation.
- **What is lost** is exactly what the refuted prior alone licensed.

**The impossibility, stated plainly.** No accumulation of facts, however large, converts into certified extrapolation unless the hypothesis class already excludes the alternatives. Failures can narrow the class; they cannot certify a class from the inside.

## 6. What is claimed and what is not

**Claimed, with proofs here; we found no prior statement, though the ingredients are standard:**
- the exact ρν evidence cost of binary machinery with a tight lower bound (T2), and the ternary bounds (T2');
- the short-relation law, with the field size q as the compounding factor (T6);
- prior-relative reuse of positive and negative findings, with the count r(n − r) (T4);
- the representation-invariant transfer from binary to ternary learning, including sign calls doubling as refutations (T5).

**Not new:**
- the nullity lemma (T1);
- the relaxation argument (T3);
- the information-theoretic total (T7);
- the geometric count of errors under sampled checking (T8);
- the utility problem of rule learning;
- no-free-lunch reasoning.

**Not claimed:**
- anything about intelligence beyond this model;
- that the toy sizes (n ≤ 16) predict larger systems;
- a genuinely new computational mechanism. The policies are instances of known methods, listed below.

## 7. Precedents (each corresponds to a policy or result above)

- **Memoization and proof caching:** [Michie 1968](https://doi.org/10.1038/218019a0) (not read in full). This is the memo policy.
- **Explanation-based learning:** [Mitchell, Keller and Kedar-Cabelli 1986](https://doi.org/10.1023/a:1022691120807) (not read in full); [DeJong and Mooney 1986](https://doi.org/10.1007/BF00114116) (not read in full). This is circuit extraction from a positive answer.
- **Its utility problem:** [Minton 1990](https://doi.org/10.1016/0004-3702%2890%2990059-9) (not read in full). This is the observed loss from generalized nogoods.
- **Clause learning:** [Marques-Silva and Sakallah 1999](https://doi.org/10.1109/12.769433) (not read in full). This is nogoods from failed queries.
- **Inductive logic programming:** [Muggleton and De Raedt 1994](https://doi.org/10.1016/0743-1066%2894%2990035-3) (not read in full).
- **Version spaces:** [Mitchell 1982](https://doi.org/10.1016/0004-3702%2882%2990040-6) (not read in full). This is the certified-answer semantics: answers agreed by every consistent hypothesis.
- **Equality saturation:** [Tate et al. 2009](https://doi.org/10.1145/1480881.1480915) (not read in full); [Willsey et al. 2021](https://doi.org/10.1145/3434304) (not read in full). This is closure of stored rules, as in forward chaining over circuits.
- **Lemma discovery by theory exploration:** [Claessen et al. 2013](https://doi.org/10.1007/978-3-642-38574-2_27) (not read in full).
- **Learned indexes:** [Kraska et al. 2018](https://doi.org/10.1145/3183713.3196909) (not read in full). This is the structure learner: a model of the data that replaces per-query lookups under a distributional prior.
- **Self-improving algorithms:** [Ailon et al. 2011](https://doi.org/10.1137/090766437) (not read in full). This is learning the input structure, then running faster.
- **Incremental computation:** [Acar, Blelloch and Harper 2006](https://doi.org/10.1145/1186632.1186634) (not read in full). This is reuse of computation across changes; compare T5.
- **No free lunch:** [Wolpert and Macready 1997](https://doi.org/10.1109/4235.585893) (not read in full). T3 is a certified, closure-specific instance.
- **Oracle complexity of matroid properties:** [Seymour 1981](https://doi.org/10.1007/BF02579179) (not read in full); [Jensen and Korte 1982](https://doi.org/10.1137/0211014) (not read in full).
- **Matroid facts used:** [Oxley 2011](https://doi.org/10.1093/acprof:oso/9780198566946.001.0001) (not read in full).

## 8. Limits

- **Small instances:** n ≤ 16 for the oracle experiments, and 7 to 15 elements for the valuations.
- **Narrow workloads:** uniform random requests; FIFO as the only online algorithm; OPT computed exactly by dynamic programming.
- **Abstract costs:** operations are counted abstractly; storage counts are approximate encodings.
- **An idealized discovery model:** "uninformed discovery" in T6b means a uniformly random subspace. Real discovery processes are biased.
- **No single-run reliability:** T8's geometric count holds in expectation, and one run (228 wrong answers) sits in the far tail.
- **Ternary bounds:** the ternary lower bound relies on unique representability, which is cited, not reproved here.
- **Earlier version:** the first runs of this study were on the VM on your Mac. They were superseded by the cloud reruns used here, whose numbers matched on every check.

## 9. Files

| File | What it is |
|---|---|
| `found_lib.py` | Matroid families, oracle, learners, all policies |
| `found_value.py` | Knowledge states K_R, OPT dynamic program, FIFO, packing proxies |
| `reproduce.py` | Regenerates every table into `results/` |
| `results/F0` | Learner exactness and call counts |
| `results/F1`, `results/F1b` | Matched-cost comparison and its ledger |
| `results/F3` | Zero-reuse bound; positive versus negative findings |
| `results/F4` | Refutation of the binary hypothesis by sign calls |
| `results/F5_*` | Fano knowledge states, edges, squares, chains, predictors |
| `results/F6` | Random chains in PG(3,2) and PG(2,3) |
| `results/F7` | Short-relation law |
| `results/key_numbers.json` | Key numbers from the rerun |
