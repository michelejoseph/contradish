# What the retraction hides: fibers, safe cores, query costs, foresight, and whether they form one theory (2026-12-25)

Michele Joseph (contradish research). Folder: `research/closure-caching/coincidence/`.

**Scope.**
- Earlier notes (`COINCIDENCE.md`, `RETRACTION.md`, `NOVELTY.md`) and the protected files are unchanged.
- The compounding and certified-construction directions stay closed.
- Developed openly, per the latest instruction.

**Labels.**
- [Proved]: a proof is given here.
- [Classical]: with a source.
- [Exact]: an exact computation, reproducible from `hidden_checks.py` and `hidden_query_checks.py`.
- [Conjecture]; [Observed].

**Setting.** As in `RETRACTION.md`:
- a k-subspace W of F_q^n is seen through its profile J = (j_1 < … < j_k) relative to a complete flag F;
- the **fiber** of J is the set of all k-subspaces with that profile (a Schubert cell);
- in echelon form adapted to F, row i of W is e_{j_i} plus free coordinates on the f_i = j_i − i non-pivot columns below j_i.

## 0. Verdict first

1. **The fiber size q^{Σ(j_i − i)} is correct and classical** (Schubert cells). The information an optimal *decision* needs depends on what the decision must name:
   - to know the optimal value: none;
   - to issue the optimal move as a command relative to the flag: none, but the command then needs the future flag, which is foresight;
   - to name the move as an explicit subspace: exactly Σ_{i<k} f_i · log_2 q bits.
2. **The safe-core claim is true, for every k and not only hyperplanes** [Proved]. It holds exactly in irreducible projective geometries, and it fails in reducible, thin and non-complemented modular lattices [Exact].
3. **The hyperplane query count d(q − 1) is correct** (a direct consequence of Jamison and of Brouwer–Schrijver). So is (d − s)(q − 1) with s retained measurements [Proved and Exact]. **It does not extend beyond hyperplanes**: for points the count is q^d − 1.
   - **New candidate law [Conjecture, upper bound proved, exact on every cell computed]:** the membership-query complexity of a Schubert cell is Σ_i (q^{f_i} − 1).
   - The decision needs only the first k − 1 rows, Σ_{i<k} (q^{f_i} − 1).
   - So decision-specific recovery saves exactly q^{f_k} − 1 queries. That is only q − 1 for hyperplanes, but exponentially many when the evicted direction has many hidden coordinates.
4. **b\*(M, α) = D_2(α‖V_M) could not be checked against its own definitions**, which are in neither the repository nor the project's documents. Under the most natural reading it fails for a point-mass target. In every reading I could make precise, the correct minimax quantity is either a Hartley (log-cardinality) term or a smooth max-entropy term, both classical. A collision-entropy (order-2) term arises only under an averaged collision criterion, where it is the classical bound of Bennett, Brassard, Crépeau and Maurer. §4 says exactly which definitions would settle it.
5. **Persistent states.** Resources act on two different unknowns, and the substitution is asymmetric [Proved].
   - Foresight (advice from an oracle that sees the future) can replace memory and recomputation, because the oracle can also describe the present.
   - Neither memory nor recomputation can replace foresight against an adversary whose histories coincide.
   - The joint trade-off is then an instance of zero-error source coding with side information (Witsenhausen; Alon and Orlitsky). I found no non-separable law beyond it.
6. **Unification.** The three phenomena are one classical principle: decision sufficiency (Bahadur 1954) plus counting, with the "burden" measured relative to an action interface.
   - The strong claim, that preserving values while discarding realizability *necessarily* transfers a burden, is false as stated: flag-relative commands carry no burden (§6).
   - What survives is interface-relative and nearly definitional.
   - **I found no support for a new general theory.** The non-classical mathematics is in specific exchange rates: the conjecture in item 3, the safe-core theorem, and Theorems A and B of `RETRACTION.md`.

## 1. Fibers, and the information an optimal decision needs

**Fact F1 [Classical; Exact].** The fiber of J has q^{Σ_i (j_i − i)} elements. This is the size of a Schubert cell (e.g. Fulton, *Young Tableaux*, [10.1017/CBO9780511626241](https://doi.org/10.1017/CBO9780511626241)).
- **Check.** All 70 cells of F_2^3, F_2^4, F_2^5, F_3^3 and F_3^4 at the standard flag agree with the formula (Part A).
- **Hidden information.** It is log_2 of the fiber size, d · log_2 q bits with d = Σ f_i. The fiber is a product: row i's free coordinates range over all of F_q^{f_i}, independently of the other rows.

**Proposition H1 (what a decision needs) [Proved].** Take a fault, where the request x spans F_1 and 1 ∉ J, and take the furthest-in-future decision of `RETRACTION.md` Lemma T: keep U = W ∧ F_{j_k − 1}, then join x.
- (a) **Value:** 0 bits. The optimal cost is a function of J (Theorems A and B).
- (b) **Flag-relative command** ("intersect with F_{j_k − 1}, join x"): 0 bits about W. But the command mentions F_{j_k − 1}, which is built from future requests, so it needs foresight.
- (c) **Absolute command** (name U): necessary and sufficient zero-error information is Σ_{i<k} f_i · log_2 q bits.
  - U is spanned by rows 1 to k − 1, whose coordinates range over q^{Σ_{i<k} f_i} independent values in the fiber.
  - When all positions in J are requested again in the future, U is the only optimal kept subspace. Any other kept (k − 1)-subspace of W with the right profile must lie in W ∧ F_{j_k − 1}, which has dimension k − 1.
  - Reconstruction would need d · log_2 q bits. The decision saves f_k · log_2 q bits, the last row.

## 2. The safe core

**Theorem S [Proved].** Let L be an irreducible projective geometry of finite rank: every line has at least three points. This includes non-Desarguesian planes. Then for every complete flag F and every profile J, the meet of all elements of the fiber of J is exactly F_r, where r is the length of the initial run of J (j_i = i for i ≤ r). This holds for every k.

*Proof.*
1. Every W in the fiber contains F_r, by `RETRACTION.md` Lemma P(iv). Since L is atomistic, it suffices to show that each atom p ≤ W with p ≰ F_r is missing from some other W′ in the fiber.
2. Let j be the least position with p ≤ F_j. Then j ∈ J and j > r + 1, and position l = r + 1 is not in J.
3. Choose an atom u ≤ F_l with u ≰ F_{l−1}. Then u ≰ W, since l ∉ J. Let p′ be a third point on the line p ∨ u. Then p′ ≤ F_j and p′ ≰ F_{j−1}.
4. Choose a hyperplane W_0 of W that contains W ∧ F_{j−1} and not p (complemented intervals), and set W′ = W_0 ∨ p′.
5. W′ has the same profile as W:
   - W′ ∨ F_{j−1} = W ∨ F_{j−1}, and p′ ≰ W_0, so W′ ∧ F_{j−1} = W ∧ F_{j−1};
   - at positions m ≥ j, both W ∧ F_m and W′ ∧ F_m equal (W_0 ∧ F_m) joined with one point, by the modular law.
6. If p ≤ W′, then u ≤ p ∨ p′ ≤ W′. Since u ≤ F_{j−1}, that gives u ≤ W′ ∧ F_{j−1} = W ∧ F_{j−1} ≤ W, a contradiction. ∎

**Where it fails [Exact, Part B].**

| Lattice | Flags | Fibers | Meet ≠ F_r |
|---|---|---|---|
| PG(2,2), PG(3,2), PG(2,3), PG(3,3) | 21, 25, 25, 6 | 147, 375, 175, 90 | **0** |
| PG(1,2) ⊕ PG(1,2) | 54 | 810 | 360 |
| PG(2,2) ⊕ point | 84 | 1,260 | 504 |
| PG(1,3) ⊕ PG(1,3) | 96 | 1,440 | 640 |
| Boolean 4 (thin) | 24 | 360 | 264 |
| distributive: two 2-chains | 6 | 48 | 24 |
| modular, not complemented: Z4 × Z2; Z4 × Z4 | 5; 15 | 25; 126 | 2; 18 |

- **Why it fails.** The proof needs a third point on p ∨ u.
  - In a reducible lattice, p and u may lie in different components, and then their line has two points.
  - In thin or non-complemented lattices, fibers can be singletons.
- **Characterization.** Among complemented modular lattices of finite length, "meet of every fiber = F_r for every flag" holds if and only if L is irreducible.
  - (⇐) is Theorem S.
  - (⇒) A reducible L has a flag that runs through one component and then another. The table's failures arise exactly so (example in `results/hidden_checks.csv`).

**Reading.** From the profile alone, one can soundly certify that W contains exactly the points of F_r, which is the span of the requests up to the first gap in the future. Nothing more is certain, and every point of F_r is certain.

## 3. Membership queries: reconstruction against decision, and memory against recomputation

**Query model.** A query is "is v ∈ W?". The complexity is the worst-case number of adaptive deterministic queries until the target (W, or the decision U) is determined within the fiber. It is computed exactly by full minimax game search.

**Hyperplanes [Classical consequence; Exact].** A hyperplane fiber (one position missing) is an affine space F_q^d, and each membership query is an affine hyperplane of it.
- **Upper bound.** Test the coordinates one at a time, q − 1 values each.
- **Lower bound.** On the branch where every answer is "no", the queried hyperplanes cover all of AG(d, q) but one point. Jamison's theorem (Jamison 1977, [10.1016/0097-3165(77)90001-2](https://doi.org/10.1016/0097-3165(77)90001-2); Brouwer and Schrijver 1978, [10.1016/0097-3165(78)90013-4](https://doi.org/10.1016/0097-3165(78)90013-4)) needs d(q − 1) of them.
- **So Q = d(q − 1).** Exact on F_2^4 (d = 2, 3), F_3^3 (d = 2), F_3^4 (d = 3) and F_2^5 (d = 4).
- **With s retained independent linear measurements of the coordinates:** the fiber shrinks to an affine subspace of dimension d − s, and the same argument gives (d − s)(q − 1). Exact on six cases, three random measurement sets each, all equal to the formula.

**Points [Proved; Exact].** For k = 1, a membership query tests equality with one point, so Q = q^d − 1 (7 on F_2^4, 8 on F_3^3), not d(q − 1).

**Theorem Q (upper bound) [Proved].** For every profile, Q(J) ≤ Σ_i (q^{f_i} − 1).

*Proof.*
1. Determine the rows in order. With rows 1 to i − 1 known, a query v ∈ F_{j_i} with e_{j_i}-coefficient 1 is in W exactly when v − w_i lies in the span of the earlier rows.
2. So it tests one of the q^{f_i} classes of w_i, and q^{f_i} − 1 tests suffice for row i. ∎

**Conjecture Q (equality).** Q(J) = Σ_i (q^{f_i} − 1), and the decision U = W ∧ F_{j_k − 1} costs Σ_{i<k} (q^{f_i} − 1).

**Evidence [Exact].** Equality holds in all 22 cells where the exact game search finished (16 over F_2, 6 over F_3), for both reconstruction and decision. The hyperplane and point cells are in Part C of `hidden_checks.py`; the rest are below.
- **Not finished within the time limits, so not counted:** F_2^6 at (2,6), where only the decision part finished, at the predicted value 1; F_2^5 at (4,5); F_3^4 at (3,4). Each has a row with 3 or 4 hidden coordinates.

| Cell | f | Fiber | Reconstruction | Σ (q^{f_i} − 1) | Decision | Σ_{i<k} |
|---|---|---|---|---|---|---|
| F_2^4, (2,4) | (1,2) | 8 | 4 | 4 | 1 | 1 |
| F_2^4, (3,4) | (2,2) | 16 | 6 | 6 | 3 | 3 |
| F_2^5, (2,5) | (1,3) | 16 | 8 | 8 | 1 | 1 |
| F_2^5, (3,5) | (2,3) | 32 | 10 | 10 | 3 | 3 |
| F_2^5, (2,4,5) | (1,2,2) | 32 | 7 | 7 | 4 | 4 |
| F_2^5, (3,4,5) | (2,2,2) | 64 | 9 | 9 | 6 | 6 |
| F_3^4, (2,4) | (1,2) | 27 | 10 | 10 | 2 | 2 |
| F_2^5, (1,3,5) | (0,1,2) | 8 | 4 | 4 | 1 | 1 |
| F_2^5, (2,3,5) | (1,1,2) | 16 | 5 | 5 | 2 | 2 |
| F_2^5, (1,4,5) | (0,2,2) | 16 | 6 | 6 | 3 | 3 |
| F_2^5, (2,4) | (1,2) | 8 | 4 | 4 | 1 | 1 |
| F_3^4, (1,3) | (0,1) | 3 | 2 | 2 | 0 | 0 |
| F_3^4, (2,3) | (1,1) | 9 | 4 | 4 | 2 | 2 |
| F_2^6, (1,3,6) | (0,1,3) | 16 | 8 | 8 | 1 | 1 |
| F_2^6, (2,3,6) | (1,1,3) | 32 | 9 | 9 | 2 | 2 |
| hyperplanes and points (Part C) | | | as stated above | | | |

**The conjecture depends on linearity [Proved].**
- In the row-coordinate view, a query with top row i fixes row i's coordinates as an *affine* function of the earlier rows. Covering a grid ∏_i F_q^{f_i}, minus one point, by such "graphs" is the combinatorial core.
- With **arbitrary** functions the analogous bound is false. On F_3 × F_3, minus (0, 0), three graphs c_2 = φ(c_1) suffice, with φ_1 ≡ 1, φ_2 ≡ 2, φ_3(0) = 1 and φ_3(1) = φ_3(2) = 0. The bound Σ(|S_i| − 1) would require 4.
- With affine φ it holds there: the computed hyperplane case F_3^3, (2,3), gives 4.
- So a proof must use the affine structure, as Jamison's theorem and the Alon–Füredi grid theorem do (Alon and Füredi, [10.1006/eujc.1993.1011](https://doi.org/10.1006/eujc.1993.1011)). The grid theorem has the same shape, Σ(|S_i| − 1), for hyperplanes.
- **A proof would be a q-analogue of Jamison's theorem for Schubert cells.** It is the most promising candidate for genuinely new mathematics in this note.

**Decision against reconstruction.**
- The saving is q^{f_k} − 1. For hyperplanes f_k = 1, so the saving is q − 1 out of d(q − 1). For F_2^5, (2,5), it is 7 out of 8.
- So decision-specific recovery is substantially cheaper exactly when the direction being discarded carries many hidden coordinates.

**Memory against recomputation.**
- Retaining row i's coordinates costs f_i · log_2 q bits and saves q^{f_i} − 1 queries, if Conjecture Q holds.
- The exchange rate is not constant. For hyperplane-like rows (f_i = 1), one stored q-ary digit replaces q − 1 queries. For a row with f free coordinates, f digits replace q^f − 1 queries.
- Recomputation by membership is an exponentially worse channel than memory for "point-like" hidden directions. This is the precise sense in which the two resources are related but not interchangeable at a fixed rate.

## 4. The proposed advice law b\*(M, α) = D_2(α‖V_M)

**What I could and could not check.**
- The definitions of M, α, V_M, "sound recognition" and D_2 are not in the repository (searched for "D_2(", "sound recognition", "foresight"), not in the project's documents, and not in past chats.
- I therefore cannot confirm or refute the claim as intended. The following is what holds under the readings I could make precise.

**Reading 1: zero-error worst case.** The recognizer, holding memory M, must name the target among the candidates V_M consistent with memory. The oracle sees everything.
- The minimax advice is ⌈log_2 (largest number of distinct required answers in one memory class)⌉: a Hartley quantity, which is D_0 and D_∞, not D_2.
- This is the advice-complexity framework of Dobrev, Královič and Pardubská ([10.1051/ita/2009012](https://doi.org/10.1051/ita/2009012)) and of Böckenhauer, Komm, Královič, Královič and Mömke ([10.1007/978-3-642-10631-6_35](https://doi.org/10.1007/978-3-642-10631-6_35)).
- **Counterexample under this reading.** Take V_M uniform on four elements and α a point mass. Then D_2(α‖U_{V_M}) = log_2 4 = 2 bits. But a recognizer that knows α needs 0 bits, and a minimax recognizer over α needs 2 bits whatever α is. Neither equals D_2 as a function of α.

**Reading 2: randomized hashed advice with ε false acceptance.**
- With universal hashing of b bits, the false-accept probability is (|V_M| − 1) 2^{−b} for every α. So again the requirement is log_2 |V_M| + log_2(1/ε), a Hartley-type quantity.
- The one-shot optimum with side information is the smooth max-entropy: Renner and Wolf, [10.1007/11593447_11](https://doi.org/10.1007/11593447_11).

**Reading 3: an averaged collision criterion.** If soundness is required only on average over α, through collisions, then order-2 (collision) quantities appear naturally.
- They are the classical bounds of privacy amplification: Bennett, Brassard, Crépeau and Maurer, [10.1109/18.476316](https://doi.org/10.1109/18.476316).
- In that case the law would be a specialization of a known theorem, not a new principle.

**What would settle it:**
- the exact definition of D_2 (Rényi order 2? relative to which reference measure?);
- whether α is a distribution over targets or over memory states;
- whether soundness is per instance or on average;
- whether the minimax is over α, over requests, or both.

**Relations to neighbouring theory.**
- **Advice complexity:** the zero-error version is exactly advice complexity.
- **Rate-distortion:** the distortion here is a 0/1 soundness constraint, so the zero-error limit is a covering number, not a mutual information.
- **Covering:** §3 shows that, when the advice channel is replaced by membership queries, the relevant quantity is a covering number of Jamison type.

## 5. Persistent states: memory, foresight and recomputation together

**Theorem F (foresight cannot be bought) [Proved; Exact, Part D].** Consider a fault at W with request x ∉ W. Each of the [k]_q hyperplanes H of W is the **unique** optimal kept part for some future: the future that requests the points of H.
- So a deterministic online algorithm, which sees the same history in all these cases, needs at least log_2 [k]_q bits of advice to be optimal at that fault. Memory or membership queries cannot help, because the history is identical and queries are about W, not the future.
- **Check.** Unique optima and distinct decisions on F_2^4 with k = 2 and 3, F_3^3 with k = 2, and F_2^5 with k = 3: 3, 7, 4 and 7 decisions.
- At q = 1 this is log_2 k bits per fault, the familiar per-fault quantity in paging with advice.

**Asymmetric substitution [Proved].**
- An oracle that sees both the future and the present can replace memory and queries: it names the kept subspace absolutely. Advice ≥ log_2 N, where N is the number of distinct absolute decisions consistent with what the controller retains.
- Memory and queries can never replace the future part: Theorem F holds for every amount of memory.
- So the zero-error requirement is
  **advice ≥ max( log_2 [k]_q , log_2 N(σ) − I_queries ),**
  where σ is what is retained and I_queries is the information the queries obtain, priced by §3.
- This is zero-error source coding with side information (Witsenhausen, [10.1109/tit.1976.1055607](https://doi.org/10.1109/tit.1976.1055607); Alon and Orlitsky, [10.1109/18.532875](https://doi.org/10.1109/18.532875)), with the retained state as side information.

**Persistence.**
- After a fault with an absolute decision, the controller knows W′ = x ∨ U. If it can store the state (k(n − k) log_2 q bits suffice), later faults need only log_2 [k]_q bits of advice.
- If memory is capped below what U requires, the deficit recurs at every fault. Recovering it from the request log instead is checkpointing, a classical time-space trade-off: Hopcroft, Paul and Valiant, [10.1145/322003.322015](https://doi.org/10.1145/322003.322015); Griewank, [10.1080/10556789208805505](https://doi.org/10.1080/10556789208805505).
- The streaming analogue, where memory is bounded and recomputation means more samples, is Raz's memory-sample trade-off ([10.1145/3186563](https://doi.org/10.1145/3186563)). That is a genuinely non-separable law, but in a different model.

**Is there a sharp joint law here?** Not beyond the separable one above. The unknowns separate cleanly: the future (only advice helps) and the hidden present (any resource helps, at the exchange rates of §3).
- A non-separable law would need a model where the present hidden state predicts the future, for instance requests generated from W. Then memory of W is foresight.
- That is where to look next. It is the computational-mechanics situation, where the causal state is the minimal sufficient statistic of the past for the future (Shalizi and Crutchfield, [10.1023/A:1010388907793](https://doi.org/10.1023/A:1010388907793)).

**Soundness invariance.** By Theorem S, a controller holding only the profile can soundly certify hits exactly on F_r. Keeping soundness beyond F_r costs memory, queries or advice, in the amounts above.

## 6. Unification, and an attempt to refute it

**Three exactness notions**, for a quotient α (here, the profile map) and an action interface I:
- **value-exact:** the optimal value is a function of α;
- **decision-exact:** some optimal abstract decision lifts from every concrete state (`RETRACTION.md` §6);
- **causally exact (relative to I):** some optimal action, *as named in I*, is a function of α.

**Proposition U [Proved, elementary].** Let B_I = max over fibers of log_2 |{optimal I-actions over the fiber}|. Then any zero-error controller satisfies

retained bits + advice bits + bits obtained from queries ≥ B_I.

B_I = 0 if and only if α is causally exact for I. This is decision sufficiency (Bahadur, [10.1214/aoms/1177728715](https://doi.org/10.1214/aoms/1177728715)) combined with counting.

**Refutation of the strong form.** "Preserving optimal values while discarding realizability necessarily transfers a burden" is false.
- The furthest-in-future move "intersect with F_e, join x" is flag-relative. It needs no information about the hidden fiber coordinates. On every modular lattice it carries no present-state burden.
- Its only burden is foresight (knowing F_e), and that is present for the concrete system as well.
- In the non-complemented example of `RETRACTION.md` §6, the unrealizable abstract optimum costs nothing either: a realizable one exists and is flag-relative.

**What survives.**
- The burden depends on the interface: absolute naming costs Σ_{i<k} f_i log_2 q bits, flag-relative naming costs foresight, and executor-held state costs nothing extra.
- The resources that can pay it have different exchange rates (§3, §5).
- That is a correct, useful formulation, but it is the classical notion of a sufficient statistic for a decision, relative to an action vocabulary. It is not a new general principle.

## 7. Prior art checked

| Area | Closest results | Relation |
|---|---|---|
| Information theory | Slepian and Wolf, [10.1109/tit.1973.1055037](https://doi.org/10.1109/tit.1973.1055037); Witsenhausen; Alon and Orlitsky; Renner and Wolf; Bennett et al. | The joint memory-advice requirement (§5) and the hashed readings of §4 are instances |
| Online algorithms with advice | Dobrev, Královič, Pardubská; Böckenhauer et al. | Theorem F is a q-analogue of the per-fault paging count |
| Communication complexity | one-way communication with side information | Advice from an all-seeing oracle is a one-way message, with memory as Bob's side information |
| Computational mechanics | Shalizi and Crutchfield (causal states as minimal sufficient statistics) | Causal exactness here is the decision analogue of causal states |
| Abstract interpretation | Cousot and Cousot, [10.1145/512950.512973](https://doi.org/10.1145/512950.512973); Giacobazzi, Ranzato, Scozzari, [10.1145/333979.333989](https://doi.org/10.1145/333979.333989) | Value-, decision- and causal exactness are completeness notions for different functionals |
| State abstraction | Li, Walsh, Littman (ISAIM 2006); Givan, Dean, Greig, [10.1016/S0004-3702(02)00376-4](https://doi.org/10.1016/S0004-3702(02)00376-4) | The value/policy-preservation hierarchy there matches §6 |
| Buildings | Tits; Abramenko and Brown; Schubert cells (Fulton) | Fibers are Schubert cells (F1). The retraction is classical. Theorem S is elementary but I did not find it stated |
| Time-space trade-offs | Hopcroft, Paul, Valiant; Griewank; Raz | §5's persistence; Raz is the model of a genuinely joint law |
| Covering by hyperplanes | Jamison; Brouwer and Schrijver; Alon and Füredi | The basis of §3; Conjecture Q would be a Schubert-cell analogue |
| Statistics | Bahadur (sufficiency for decisions) | Proposition U |

Most sources were read at abstract or record level, which is enough to place them but not to rule out that Theorem S or Conjecture Q appear somewhere. The search terms to run next, by a human, in MathSciNet and zbMATH:
- "Schubert cell" with "membership" or "query";
- "covering" with "Schubert";
- "q-analogue" with "Jamison";
- "intersection of Schubert cell".

## 8. Does this support a new theory of compression-aware computation?

**Not as a general theory.** Every general statement I could make precise reduces to sufficiency, counting, zero-error coding with side information, or classical time-space trade-offs.

**What is mathematically non-trivial and not, as far as I found, already implied:**
1. **Conjecture Q.** Membership-query complexity of a Schubert cell = Σ_i (q^{f_i} − 1). Exact in every case computed. A proof needs the affine structure, since the arbitrary-function analogue fails.
2. **Theorem S**, the safe core of a fiber, with its characterization by irreducibility.
3. **Theorems A and B and Corollary B1** of `RETRACTION.md`.

**The single most valuable next step** is a proof (or refutation) of Conjecture Q. The cleanest route is probably a polynomial-method argument in the style of Alon and Füredi, applied row block by row block.

## 9. Files

| File | Contents | sha256 |
|---|---|---|
| `hidden_checks.py` | Parts A to D | `46488270a022d21afa23f333539f0c605bf622dcd7b54f969f0aeee6ad429830` |
| `hidden_query_checks.py` | further cells for Conjecture Q (exact minimax with cut-offs); reads `hidden_checks.py`; `--hard` retries the unfinished cells | `870d18f143ac987be9c324c104e4a599b20d8ccc0924d11913fa7e0a642bf514` |
| `results/hidden_checks.csv`, `results/hidden_query_checks.csv` | outputs | |

Both need only numpy and run offline. `hidden_checks.py` takes about 25 seconds, and `hidden_query_checks.py` about 10 seconds without `--hard`.

**Consistency check between the two search programs.** The plain minimax in `hidden_checks.py` and the cut-off minimax in `hidden_query_checks.py` give the same values on the four cells both computed: F_2^5 at (1,3,5), (2,3,5), (1,4,5) and (3,4,5).
