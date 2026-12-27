# Observation, representation and the discovery of decoders

**Working note, 2026-12-25; published openly 2026-12-26.** Michele Joseph (contradish research). This follows `STRUCTURAL.md` and the earlier notes in this folder.
- **Preserved:** no earlier note is edited, and nor is any protected result. Corrections to `STRUCTURAL.md` are listed in §6.
- **Code:** `observation_checks.py` (pure Python, offline, no model calls, no paid calls). It checks the claims of §2 and §4 exactly, on S₄, S₅, C₆, D₆ and S₃ ≀ S₂.

## 0. Verdict

1. **Theorem SL's exponential gap came entirely from unequal observation access.**
   - The decoder observed images of points; the competitors could only test equality.
   - **With equal evaluation access, representation adds little.** A method that knows nothing about groups reconstructs any permutation of [n] in n evaluations and O(n) time, as a lookup table. That is cheaper in time than sifting, which costs O(n²).
   - **What representation can still save under equal access** is observations, at most a factor n/|B| where B is the base. And only under a *certified promise* that the target lies in G.
2. **Intermediate regimes.** Observing k point images narrows a uniform target in G to a coset of a pointwise stabilizer. Hence:
   - expected equality cost is (|G_(x₁…x_k)| + 1)/2;
   - for uniform targets, adaptive choice of points never helps (checked on five groups);
   - for nonuniform targets it can (36 of 200 instances on S₄);
   - every adaptive procedure satisfies the transcript bound E[G] ≥ E[⌈G₀/q^k⌉], with q outcomes per observation.
   
   Choosing points optimally is a minimum-base or decision-tree problem, which is NP-hard in general (prior art).
3. **Certification erases representation's observation savings.**
   - Certifying exactly that an unknown black-box capability equals a given representation requires evaluating its whole domain, whatever representation is used.
   - Representation saves observations only through:
     - a promise certified by provenance (the capability was built from certified parts);
     - inspection of the capability's code;
     - probabilistic verification (property testing).
4. **The supermodularity statement is corrected.** log|·| is supermodular on the *subgroup lattice*. As a set function on generators, log|⟨S⟩| is neither submodular nor supermodular. Your two examples were checked.
5. **Autonomous discovery of observation operators and decoders** is exactly query learning.
   - It is efficient for specific classes: permutations on an observable finite domain, where the structure follows from the interface; linear maps, via linearity testing and a basis; regular languages, via Angluin's L*.
   - It is infeasible in general under cryptographic assumptions.
   - Classical prior art throughout.
6. **Recursive decoder discovery** reduces to two settled things.
   - **Expressibility lifting.** A second regularity is often definable only in the first representation's vocabulary, as invariant subspaces presuppose linearity.
   - **Library learning at the meta-level,** with all the limits already established: dilution, locality, and the hardness of abstraction learning.
7. **The precise reason no separation is possible against equally informed adaptive algorithms (Theorem N).**
   - Fix the information, the memory across tasks, the computation per task, the description length and the hypothesis language. Then the optimal adaptive policy is at least as good as any representation-discovering policy, which is one policy in the same class.
   - So every separation must come from a difference in one of those five resources, and each difference has already been bounded:
     - observations: by the transcript bound;
     - memory: 2^b, rent-or-buy retention, logarithmic checkpoints;
     - description length: 2^{|A|+1};
     - computation: optimal adaptive policies are NP-hard to compute;
     - language: expressibility.
   - **I found no genuinely new mechanism.** This is reported as the result, not hidden.

## 1. Equal information access (item 1)

**The audit.** In `STRUCTURAL.md` Theorem SL:
- part (a) let the decoder read the target's images of the base points;
- part (b) let the competitors only test candidates for equality.

So the gap between (n! + 1)/2 and O(n²) separates two kinds of observation access, not two kinds of representation.

**Proposition A1 (equal evaluation access).** Suppose every method may evaluate the target f on points of [n], at cost c_e each, and must output an executable representation of f, verified.
- **(a) The table method.** Evaluate all n points and store the table. Cost: n·c_e evaluations, O(n) time, n·⌈log2 n⌉ bits. It is exact: every point has been observed.
- **(b) The decoder, under the promise f ∈ G.** Sifting reads |B| base images and returns a word in O(n·|B|) time. It saves (n − |B|)·c_e in observations, at a one-time cost of building the chain (polynomial; Furst–Hopcroft–Luks) and storage of at most n(n + 1)/2 permutations.
- **(c) Without the promise,** certifying that the word equals f needs all n evaluations (Theorem C below). The observation saving is then zero, and the table method is cheaper in time.

**So the part of SL's advantage due to representation** is at most a factor n/|B| in observations, conditional on a certified promise. Everything beyond that was observation access.

**Bounds on |B|.** It is at least log_n |G|, because each image carries at most log2 n bits, and at most log2 |G|, because each base point at least halves the group. The representation's observation saving is therefore at most a factor of about log2 n away from optimal for identifying elements of G.

## 2. Intermediate observation regimes (item 2)

**The model.**
- A target g is drawn from a group G ≤ S_n with law P.
- An observation reveals g(x) for a chosen point x, at cost c_obs, possibly different for each point.
- After the observations the method searches the remaining candidates by equality tests, at cost c_eq each.

**Proposition O1.**
- **(a) Consistent sets are cosets.** After observing the images of x₁, …, x_k, the consistent set is the left coset g·G_(x₁…x_k), where G_(x₁…x_k) is the pointwise stabilizer. Its size is |G| divided by the product of the successive orbit lengths.
- **(b) Uniform targets: adaptivity is useless.** The posterior is uniform on a coset, and left multiplication by g⁻¹ maps every outcome's subproblem onto the same one. So some optimal policy is a fixed sequence of points, with cost min over k and over sequences of c_obs·k + c_eq·(|G_(x₁…x_k)| + 1)/2.
  - For S_n this is c_obs·k + c_eq·((n − k)! + 1)/2.
  - *Checked:* on S₄, S₅, C₆, D₆ and S₃ ≀ S₂, at cost ratios 1:1, 5:1 and 1:5, the optimal adaptive cost equals the best fixed sequence. ((n − k)! + 1)/2 was confirmed for every k on S₄ and S₅.
- **(c) Nonuniform targets: adaptivity can help.** *Checked:* with Dirichlet(0.3) weights on S₄ and equal costs, the optimal adaptive policy beat every fixed sequence in 36 of 200 instances, by up to 0.123 tests.
- **(d) The transcript ceiling.** Let the k adaptive observations have at most q outcomes each. Then E[G] ≥ E[⌈G₀/q^k⌉], where G₀ is the optimal count without observations. This is the interlaced-guessing lemma of [Bracher, Hof and Lapidoth 2019](https://doi.org/10.1109/TIT.2019.2933000), applied with the transcript as side information, since a transcript has at most q^k values.
  - For point images q = n. For S_n the true remaining count n!/n^{\underline{k}} uses the falling factorial n^{\underline{k}} ≤ n^k, so the bound is tight for small k.
  - *Checked on S₅:* 60.5 ≥ 60.5, 12.5 ≥ 12.5, 3.5 ≥ 2.92, 1.5 ≥ 1.0 and 1.0 ≥ 1.0.
- **(e) Choosing the points is hard in general.**
  - Minimizing the stabilizer over sequences of length k is a minimum-base-type problem. [Blaha 1992](https://doi.org/10.1016/0196-6774(92)90020-d) (not read in full) shows minimum base is NP-hard and that the greedy base is within O(log log n) of the minimum.
  - For nonuniform targets the optimal adaptive policy is an optimal decision tree, NP-complete for binary tests ([Hyafil and Rivest 1976](https://doi.org/10.1016/0020-0190(76)90095-8) (not read in full)). I did not check the special case of n-ary point images.

## 3. Constructive membership against reconstructing an unknown capability (item 3)

**Theorem C (certification needs the whole domain; elementary adversary argument).**
- **Setting.** f is a black-box capability on a finite domain D, and 𝒞 is a class of functions. Suppose that for every proper subset Q ⊊ D there are h₁ ∈ 𝒞 and h₂ ∉ 𝒞 that agree with f on Q.
- **Claim.** Every deterministic method that certifies f ∈ 𝒞 with certainty must evaluate f on all of D in the worst case. The same holds for certifying f = r for a given representation r.
- **Examples:**
  - Permutations of [n]: n − 1 evaluations if bijectivity is promised, n otherwise.
  - Linear maps on GF(2)^m: all 2^m points.

*Proof.* An unevaluated point can be changed so that the function leaves 𝒞, or differs from r, without changing any observation. ∎

**What each kind of task costs, fully charged:**

| Task | Observations | Computation | Storage | Certified? |
|---|---|---|---|---|
| Unknown f on [n], no promise | n | O(n) | n·log n bits | Yes |
| f promised in G = ⟨R⟩ (constructive membership) | \|B\| | Chain: polynomial, once. Sift: O(n·\|B\|). Multiplying out the word: O(n·\|B\|). | ≤ n(n + 1)/2 permutations, plus R | Only if the promise is certified |
| f with known derivation (provenance) | 0 | O(n · length of the word) | The derivation | Yes, if its parts are certified |
| Unknown linear map on GF(2)^m, no promise | 2^m | O(2^m) | 2^m·m bits | Yes |
| Linear map, promised linear | m (a basis) | O(m²) | m² bits | Only if the promise is certified |
| Linear map, probabilistic | m + O(1/ε) ([Blum, Luby and Rubinfeld 1993](https://doi.org/10.1016/0022-0000(93)90044-W) linearity test (not read in full)) | O(m² + m/ε) | m² bits | ε-close to linear with probability ≥ 2/3; not exact |

**So exact verification of black-box capabilities makes the representation's observation savings depend on a promise.** Promises come from provenance, from inspecting code, or from accepting probabilistic certificates. This is `FRONTIER.md`'s trust route in another form, made precise.

## 4. The supermodularity audit (item 4)

**Corrected statement.**
- On the subgroup lattice, the product formula |H||K|/|H ∩ K| ≤ |⟨H, K⟩| gives f(H ∨ K) + f(H ∧ K) ≥ f(H) + f(K) for f = log|·|. This is supermodularity on the lattice, and it is correct.
- As a set function on generating sets, F(S) = log2|⟨S⟩| is neither submodular nor supermodular.

*Checked:*
- **Supermodularity fails.** With A = {(12), (23)} and B = {(13)}: F(A ∪ B) + F(A ∩ B) = 2.585 < F(A) + F(B) = 3.585. The sets are disjoint, but the subgroups they generate overlap.
- **Submodularity fails.** With the two transpositions (12) and (23): F({(12), (23)}) + F(∅) = 2.585 > F({(12)}) + F({(23)}) = 2.000.

So the synergy claim in `STRUCTURAL.md` is true of the subgroup lattice. For sets of generators it holds in neither direction.

## 5. Discovering observation operators and decoders (items 5 to 8)

**What the agent can discover without being told the algebra:**
- **Permutations of an observable finite domain.** The structure follows from the interface. Bijectivity is checked by n evaluations, and every set of bijections of a finite set generates a permutation group, so Schreier–Sims applies with no further assumption. The discovery step is trivial.
- **Maps on {0,1}^m.** The agent can run a library of property tests: linearity ([Blum, Luby and Rubinfeld 1993](https://doi.org/10.1016/0022-0000(93)90044-W)), and others in the framework of [Goldreich, Goldwasser and Ron 1998](https://doi.org/10.1145/285055.285060) (not read in full). When a test passes, it uses that class's query learner as the decoder: a basis for linear maps.
  - Certification is probabilistic (Theorem C).
  - The agent can only find classes that are in its library of tests.
- **Executable black boxes with finite-state behavior.** L* ([Angluin 1987](https://doi.org/10.1016/0890-5401(87)90052-6) (not read in full)) learns the minimal automaton from membership queries plus counterexamples. Here the counterexample oracle plays the part of certification, and random testing replaces it with PAC guarantees ([Angluin 1988](https://doi.org/10.1007/BF00116828) (not read in full)).
- **Linear dynamical systems.** Ho–Kalman realization builds a state-space decoder from impulse-response observations ([Ho and Kalman 1966](https://doi.org/10.1524/auto.1966.14.112.545) (not read in full)).
- **In general:** learning polynomial-size circuits, even with queries, is infeasible under cryptographic assumptions (`COMPOUNDING.md` T5; [Kearns and Valiant 1994](https://doi.org/10.1145/174644.174647)).

**Item 7: can a discovered decoder cheapen the discovery of further decoders?**

*Expressibility lifting.*
- A second regularity can be stated only in the first representation's vocabulary. Common invariant subspaces of a set of maps presuppose linearity.
- Given matrices, they are found by the randomized MeatAxe in polynomial time, with no further observations ([Holt and Rees 1994](https://doi.org/10.1017/S1446788700036016) (not read in full)).
- Through the black box, certifying such structure costs 2^m observations (Theorem C).
- So decoder 1 lowers the *observation and certification* cost of discovering decoder 2 from 2^m to 0, given decoder 1's certified output.
- This is not a separation against an equally informed algorithm, which can build decoder 1 itself.

*Provenance propagation (elementary).*
- If a certified class is closed under the agent's own operations (linear maps under composition, permutations under product), every capability the agent derives inherits the certificate, at zero observations.
- This is the precise mechanism by which a discovered regularity keeps paying.
- It is how certifying compilers and typed languages already work; nothing new is claimed.

*Search for decoder programs.*
- Searching over decoder programs expressed with earlier decoders as primitives is library learning one level up.
- Every limit in `ACQUISITION.md` and `STRUCTURAL.md` applies to it: dilution, locality, abstraction hardness, and checkpoint storage under unknown locality.

**Item 8: a mechanism that finds a regularity, makes it a verified decoder and reuses it.** The pipeline "property test → observation operator → query-learning decoder → provenance-certified reuse → structure found in the learned representation" meets every requirement except novelty. Each stage is classical, and with equal information no ordering of the stages beats the optimal adaptive policy (Theorem N).

**Theorem N (where any separation must come from; elementary).**
- **Setting.** Fix:
  - the information available to the agent (oracles and observations);
  - its memory across tasks;
  - its computation per task;
  - its program's description length;
  - its hypothesis and action language.
- **Claim.** For any distribution over task streams, the optimal adaptive policy within those limits is at least as good as any policy that discovers representations, since the latter is one of its competitors.
- **Consequence.** A measured advantage for representation discovery identifies which resource differs. Each has been bounded:
  - **information:** transcript bound O1(d), and `FRONTIER.md` M1;
  - **memory:** 2^b per task (M1), rent-or-buy retention, and Θ(log t) checkpoints (`STRUCTURAL.md` K1, K2);
  - **description length:** 2^{|A|+1} (`FRONTIER.md` E1);
  - **computation:** the optimal adaptive policy is itself NP-hard to compute in general (O1(e)), so efficient discovery pipelines are approximations to an intractable optimum;
  - **language:** expressibility lifting.

Theorem N is what blocks "a meaningful separation against equally informed adaptive algorithms". The one non-tautological target left is computational: for which natural capability classes is the optimal discovery policy efficiently approximable? That is the frontier of query learning, not a new open problem.

## 6. Errata for STRUCTURAL.md (the file is not changed)

1. **Theorem SL(b) and §0, item 5.** The exponential separation compared evaluation access with equality-only access. It is an observation-access separation (A1). Under equal access the representation's saving is at most a factor n/|B| in observations, under a certified promise.
2. **§3.3 and §0, item 4.** "log-order is supermodular, not submodular", and "two permutation capabilities can generate far more than the sum", hold on the subgroup lattice only (§4).
3. **Proposition G9(b).** "Any request-independent method must test at least |H| candidates" is correct, but the gap is not against equally informed adaptive algorithms. Those can build the chain themselves in polynomial time, so their disadvantage is only the polynomial cost of rebuilding it.
4. **§4, "Item 8 answered".** Condition (1), observability, is not enough under exact verification. A certified promise or provenance is also needed (Theorem C).

## 7. Comparison with existing work (item 6)

| Area | Relation |
|---|---|
| Black-box group recognition ([Babai and Szemerédi 1984](https://doi.org/10.1109/SFCS.1984.715919); [Babai, Beals and Seress 2009](https://doi.org/10.1145/1536414.1536425), both not read in full) | Algorithms that discover structure in groups given only by black-box operations: the strongest prior art for the "find the decoder" step, beyond permutation groups |
| Computational group theory (Sims; Furst–Hopcroft–Luks; Jerrum; Blaha) | The source of O1 and of the decoder in A1 |
| System identification (Ho–Kalman) | An observation operator plus a decoder for linear dynamics |
| Active and query learning (Angluin; property testing) | The exact theory of discovering decoders from executable access, with or without certification |
| Program synthesis and abstraction learning (DreamCoder, Stitch; `COMPOUNDING.md` §6) | Library learning: the meta-level limits apply |
| Optimal decision trees and adaptive test selection (Hyafil–Rivest) | O1(e) |

## 8. What is new, and what is not

**New here (elementary, checked):**
- the access audit A1, separating observation from representation;
- O1(b), adaptivity is useless for uniform targets, on general groups, and O1(c), the nonuniform counterexamples;
- the application of the interlaced bound to observation transcripts, O1(d);
- the corrected set-function statement;
- Theorem N as the organizing reduction;
- the errata.

**Not new:** Theorem C (a standard adversary argument); every decoder and discovery method in §5; the hardness results in O1(e).

**The negative result, stated plainly.** With equal information, memory, computation, description length and language, no representation-discovering mechanism can be separated from the optimal adaptive algorithm. Separations exist only through a difference in one of those five, and each has now been bounded. I found no genuinely new mechanism.

## 9. Files

- `OBSERVATION.md`: this note.
- `observation_checks.py`: Parts 1 and 2. Run with `python3 observation_checks.py`; it prints every checked value. The source's SHA-256 is ed936309…d1cc69.
