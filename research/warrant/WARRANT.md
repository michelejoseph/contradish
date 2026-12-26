# Warrant preservation: what a transformation must keep so that readers conclude nothing unwarranted, and what it costs to keep tracking one's own ignorance

contradish research note, 26 December 2026. Open.

- **Authors:** Michele Joseph, with ChatGPT (Theorems A–C as proposed, corrections 1–4) and Claude (silent-loss
  formulation, audit, Theorems C1–C2, D, rate functions, verification).
- **Verification:** `verify_warrant.py` (numpy and scipy; about 30 s) reproduces every number below.
- **Status:** each section says which results are proved, which are computer-checked on small cases, and which are
  known.

## 0. Summary

A transformation (a summary, a memory write, a compaction, a handoff) is **sound** for a reader when everything the
reader concludes from its output was warranted by every source that could have produced that output. Five results
follow.

1. **(Known; Theorem A)** The maximal sound interpretation is the intersection of the source warrants over the
   output's fibre. This is the certain-answers semantics of incomplete databases, and the best abstraction in
   abstract interpretation.
2. **(Known in spirit; Theorem D)** Maximal sound interpretations compose exactly. Warrant can only fall along a chain
   of transformations. Checking each step for soundness composes if and only if each step is checked against the
   *maximal sound* reading of its input, not against a reader's defaults.
3. **(Known; Theorem B)** Static uncertainty annotation (marking a superset of the omitted restrictions with at most t
   false alarms) needs exactly the covering number C(n, k+t, k) states. Its counting bound is the 1978
   approximate-membership bound. Its rate is h(p) − (p+d)·h(p/(p+d)) bits per potential restriction.
4. **(New as stated, elementary; Theorems C, C1, C2)** If the restrictions can be moved after compression, and the
   memory must stay sound without going back to the source, the minimum number of memory states is exactly the minimum
   size of a covering that is closed under the possible updates up to inclusion. For a permutation group G, this equals
   the minimum **G-invariant covering design**. Consequences:
   - **Symmetric group:** min_{k≤u≤k+t} C(n,u) states (ChatGPT's Theorem C). When 2k + t ≤ n, the false-alarm
     allowance is **worthless**: the memory must store the omitted set exactly, and (p+d)·h(p/(p+d)) bits per item of
     static saving are lost.
   - **Structure, not size:** the cost depends on the group's structure. The Fano plane's automorphism group (order
     168, transitive on pairs) costs 7 states, the dihedral group (order 14) costs 14, and the symmetric group costs 21.
   - **Unobserved updates:** if the memory is not told which update happened and G is transitive, no sound annotation
     below the whole set exists.
   - **Recovery:** going back to the source after every single update sometimes restores part of the static saving
     and sometimes none of it.
5. **(Framing, possibly new; section 2)** Silent loss, meaning certainty that the source does not warrant, is an
   interpretation failure, not an information failure. It is predictable from linguistic form: marked values whose
   unmarked alternative is expressed by absence. It is detectable statistically but not pointwise from the output. And
   it can always be converted into visible loss at a cost independent of what was lost. **Keeping that conversion alive
   under change is what Theorems C–C2 price.**

## 1. Definitions

- C : X → Y is a transformation (deterministic here; randomized by the support of the channel).
- F_y = C⁻¹(y) is the fibre of y.
- W(x) is the set of conclusions warranted by source x.
- I(y) is the set of conclusions a reader licenses from y.
- **Sound at y:** I(y) ⊆ W(x) for every x ∈ F_y.
- **Unwarranted certainty (silent loss):** I(y) ⊄ ∩_{x∈F_y} W(x).
- **Lost warranted certainty (over-abstention):** ∩_{x∈F_y} W(x) ⊄ I(y).

## 2. Silent loss, restated with ChatGPT's four corrections

The first version of this note (`research/what-must-be-preserved/README.md`) overstated four points. Each is
corrected here.

**2.1 A well-formed alternative record is not required.** That version said that, for a reader who presumes the
record is complete, loss is silent iff the output equals the complete record of another state. That is a sufficient
condition for one kind of reader. In general, a reader applies **per-attribute defaults** to records that are visibly
incomplete. ("Load tests run on staging-2" lacks its setter, yet the reader still reads it as having no time limit.)
**General condition:** silent loss on distinction k at y iff the reader's k-conclusion at y lies outside
∩_{x∈F_y} W(x).
- **Markedness corollary (restated).** A reader with default d_k for an absent expression of k loses k silently
  exactly at outputs whose fibre contains a source with k ≠ d_k. Deleting the expression of a marked value (one whose
  unmarked alternative is expressed by absence) produces such outputs.
- **Predicted silent kinds:** time limits, scopes, conditions, hedges, exceptions, negation, provisional status.
- **Predicted visible kinds:** distinctions with no unmarked value (who set it, which came first).

**2.2 Knowing about the transformation does not guarantee sound interpretation.** That version said correctly
specified readers never lose silently. Correct specification means the reader's belief is the true posterior: full
support on every source in the fibre, and the true likelihood. Being aware that a summary is lossy is weaker.
- A reader can know a summary drops limits and still apply the "no limit" default.
- A reader can know the channel exactly and hold a dogmatic prior that excludes some sources.

Either way the reader is unsound. **Revised Proposition 1:** a reader whose belief at y puts positive mass on every
x ∈ F_y never asserts with certainty a conclusion outside ∩ W(x). Awareness is necessary for this, not sufficient.

**2.3 Auditing the output alone is statistically possible, though never pointwise.** That version said output-only
auditing is at chance on colliding pairs. That is true **pointwise**: two histories with the same output get the same
score. But the risk P(silent | y) = π{x ∈ F_y : the reader's conclusion ∉ W(x)} / π(F_y) varies with y, and an auditor
who knows the base rates can rank outputs by it. The best output-only auditor's AUC equals the AUC of that Bayes risk,
above 0.5 in general and below the input-aware auditor. **Input-aware foresight** can observe directly whether a
marked value was present and whether its expression was deleted.

**2.4 Abstention is free but useless; useful certainty under bounded memory costs.** Silence can always be avoided by
asserting nothing. The real question is the cost of staying sound **while keeping warranted certainty**, which is
sections 4–5. The marker bound in the first version (one marker per dropped distinction) assumed the memory knows
exactly which were dropped. Theorems B and C price the general case.

**2.5 Proposition 6 (awareness of ignorance does not persist).** A gap marker is itself a marked value: its unmarked
alternative, absence, reads as "nothing missing". So a later transformation that deletes markers as freely as other
content brings back silent loss, even when each step would be sound if read correctly. contradish's chains data agree:
writers told to keep "Not recorded:" lines did not significantly reduce silent loss (C4: −0.05 [−0.12, 0.02]). Static
awareness does not compose unless markers are protected (Theorem D), and under movement its cost is Theorem C's.

## 3. Theorem A: warrant preservation (audited: correct; known)

**Statement.** Universal soundness holds iff I(y) ⊆ ∩_{x∈F_y} W(x) for every y. The intersection
I*(y) = ∩_{x∈F_y} W(x) is the maximal sound interpretation.

**Proof.** Soundness at every x is ∀y ∀x∈F_y: I(y) ⊆ W(x), which is I(y) ⊆ ∩ W(x). For y outside the image, the
fibre is empty, the intersection is everything, and the condition is vacuous. ∎

**Established connections:**
- **Certain answers** (Imieliński and Lipski 1984; Libkin 2011): the answers true in every complete database an
  incomplete database represents.
- **Abstract interpretation** (Cousot and Cousot 1977): the best abstraction.
- **Epistemic logic:** knowledge as truth in every world consistent with an observation.
- **Perfect selective classification** (El-Yaniv and Wiener 2010): predict only where the whole version space agrees.

**Verdict:** not new. Its use here is as the common reference against which silent loss and over-abstention are both
measured.

## 4. Theorem D: composition and monotonicity (proved; known in spirit)

**Statement.** For C₁ : X → Y and C₂ : Y → Z,
I*_{C₂∘C₁}(z) = ∩_{y ∈ C₂⁻¹(z)} I*_{C₁}(y).

**Proof.** The fibre of z under C₂∘C₁ is the union of the C₁-fibres of the y in C₂⁻¹(z), and an intersection over a
union is the intersection of the intersections. ∎

**Corollaries:**
1. **Monotonicity (a warrant data-processing inequality).** I*_{C₂∘C₁}(C₂(y)) ⊆ I*_{C₁}(y). Warrant never increases
   along a chain. It is conserved iff C₂ never merges outputs with different maximal sound interpretations.
2. **Step-wise checking composes iff it is against the maximal sound reading.** If each step k satisfies
   I_k ⊆ ∩ over its fibre of I*_{k−1}, the whole chain is sound, by the statement. If a step is checked against a
   reader's default reading of its input instead, the chain can be unsound with every step "passing". Example: step 2
   faithfully preserves a summary that step 1 had already stripped of a time limit, and a default reader of step 1's
   output ascribes "no limit". Step 2 passes against that reading, but the chain asserts what the source did not
   warrant.

**Verdict:** the composition law is the composition of Galois connections, standard in abstract interpretation. There
is **no conservation theorem** beyond monotonicity: warrant is not a conserved quantity, it only decreases. The
operational content is corollary 2. Auditing compaction step by step against the previous summary is unsound unless
the audit uses the maximal sound reading.

## 5. Theorem B: static uncertainty annotation (audited: correct; known)

**Setting.**
- n potential restrictions, of which exactly k were omitted (the set S, unknown to the reader).
- An annotation U must satisfy S ⊆ U and |U| ≤ k + t.

**Statement.** The minimum number of annotation states is the covering number C(n, k+t, k). The fixed-length bit
requirement is ⌈log₂ C(n, k+t, k)⌉ ≥ ⌈log₂[C(n,k)/C(k+t,k)]⌉.

**Proof.** A family of annotations is valid iff every k-set lies in one of them, which is the definition of a covering
design. Blocks can be taken of size exactly k+t. Each block covers C(k+t, k) k-sets, which gives the bound. ∎

**Check:** C(7,3,2) = 7, the Fano plane (exact integer program).

**Rate (one-sided rate-distortion).**
- Source: i.i.d. Bernoulli(p) omission indicators.
- Distortion: no false negatives, and a false-positive density of at most d.
- Result: R(d) = h(p) − (p+d)·h(p/(p+d)) bits per potential restriction, for 0 ≤ d ≤ 1−p.

*Derivation:* the constraint forces P(Ŝ=1 | S=1) = 1. I(S; Ŝ) = h(p) − P(Ŝ=1)·h(p/(p+d)) falls as d rises, so the
false-positive constraint binds. Rödl's theorem makes the counting bound tight asymptotically, and at n = 10⁶ the
formula matches the exact count to five decimals (`verify_warrant.py`).

**Verdict:** not new. The counting bound is the approximate-membership lower bound of Carter, Floyd, Gill, Markowsky
and Wegman (1978), and the exact value is a covering number (Rödl 1985 for its asymptotics). What is new is reading an
uncertainty annotation as an approximate-membership structure for one's own omissions.

## 6. Theorems C, C1, C2: dynamic uncertainty annotation (audited, generalized, computer-checked)

**Setting.** After compression, the omitted set moves: S ↦ h(S) for an update h from a known family M. The memory is
told h, moves to a new state that depends only on (state, h), and must stay sound with |U| ≤ B (B = k + t), with no
recovery from the source. Initial omission sets range over a family 𝒮₀ (all k-sets by default; correlated restrictions
give a smaller 𝒮₀).

**Theorem C1 (general union-preserving updates; proved).** Let M be any family of maps on subsets with
h(∪𝒜) = ∪_{A∈𝒜} h(A). Examples: images under permutations, or any maps of the restriction set; known insertions
S ↦ S ∪ {i}; known deletions S ↦ S \ {i}, which are irreversible updates. The minimum number of memory states equals
the minimum size of a family 𝒫 of blocks, each of size ≤ B, such that:
- **(covering)** every S ∈ 𝒮₀ lies in some block;
- **(closure up to inclusion)** for every P ∈ 𝒫 and h ∈ M, some Q ∈ 𝒫 contains h(P).

*Proof.*
- **Upper bound:** use the blocks as states, encode S as a block containing it, and on update h move from P to a block
  containing h(P). Soundness is preserved because h(S) ⊆ h(P), since h preserves unions and hence inclusion.
- **Lower bound:** for each reachable state m, let A(m) be the set of current omission sets compatible with reaching
  m, and P(m) = ∪A(m). Soundness forces P(m) ⊆ U(m), so |P(m)| ≤ B. Initial encodings give covering. If m moves to m′
  under h, then A(m′) ⊇ h(A(m)), so P(m′) ⊇ h(P(m)). Hence {P(m)} is a valid family of at most as many members as there
  are states. ∎

**Theorem C2 (permutation groups; proved).** If M is a permutation group G, the minimum equals the minimum size of a
**G-invariant** covering design with block sizes in [k, k+t].

*Proof.* An invariant covering is closed up to inclusion. Conversely, take a valid 𝒫. Call P ∈ 𝒫 **G-maximal** if
every Q ∈ 𝒫 containing some gP has |Q| = |P|, which forces Q = gP. Closure then puts the whole orbit of a G-maximal
block inside 𝒫. Starting from any block and moving to a strictly larger block containing a translate must stop within
B steps, at a G-maximal R with R ⊇ hP for some h ∈ G. So the union 𝒫* of the orbits of the G-maximal blocks is a
G-invariant subfamily of 𝒫. It covers, because S ⊆ P ⊆ h⁻¹R ∈ 𝒫*. ∎ (Exact integer programs agree in 157 of 157
small cases across trivial, cyclic, dihedral, point-stabilizer and symmetric groups.)

**Theorem C (ChatGPT; audited: correct).** For G = S_n the orbits are all u-subsets, so the minimum is
min_{k≤u≤k+t} C(n,u). ChatGPT's proof (a maximal compatible family is mapped onto a compatible family, maximality
forces equality, the translates of its union give every u-subset) is the special case of C1's lower bound. Achievability
is as stated. (Exact integer programs agree in 75 of 75 cases with n ≤ 7. For n = 7, k = 2, t = 1: 7 states static,
21 dynamic.)

**Corollaries (proved; checked):**
1. **The false-alarm allowance is worthless when 2k + t ≤ n.** C(n,u) is unimodal, so the minimum is at u = k: the
   memory must store S exactly. The dynamic rate is min(h(p), h(p+d)). When 2p + d ≤ 1 the entire static saving,
   (p+d)·h(p/(p+d)) bits per potential restriction, is lost: 0.10 bits at p = d = 0.05, and 0.49 at p = 0.2, d = 0.3.
2. **Cost follows structure, not group size or transitivity.** For n = 7, k = 2, t = 1:

   | Group | Order | States |
   |---|---|---|
   | trivial | 1 | 7 |
   | Z₇ | 7 | 7 |
   | D₇ | 14 | 14 |
   | PSL(3,2) | 168 | 7 |
   | S₇ | 5040 | 21 |

   PSL(3,2) is transitive on pairs yet costs nothing extra, because the Fano plane is invariant under it. Movement is
   free exactly when some optimal static covering is invariant under the movements. For n = 8, k = 2, t = 1: trivial
   11, Z₈ 12, D₈ 20. No optimal covering is cyclic.
3. **Unobserved change destroys tracking.** If the memory is not told which update occurred, U must contain h(S) for
   every possible h. For a transitive group and S non-empty, that is the whole set. So no sound annotation smaller than
   "everything may be missing" exists. **Remaining aware of one's ignorance under change requires observing the
   change.**
4. **Recovery.** If the source may be consulted after every update (sound at encoding and after one update), the
   minimum lies between static and fully dynamic, and can equal either:

   | Case | Static | One step | No recovery |
   |---|---|---|---|
   | S₇, n=7, k=2, t=1 | 7 | 21 | 21 |
   | S₇, n=7, k=2, t=2 | 5 | 14 | 21 |
   | S₆, n=6, k=2, t=2 | 3 | 12 | 15 |

   So a single unrecoverable relabelling can erase the whole static saving.

**Verdict on novelty.** The general characterization reduces the problem to G-invariant (or inclusion-closed)
covering designs, which are studied objects. The reduction, the S_n closed form and the corollaries look elementary and
may be unpublished in this form.
- **Nearest prior work:** dynamic approximate membership (Lovett and Porat 2010; Pagh, Segev and Wieder 2013;
  Kuszmaul and Walzer 2024; Kuszmaul, Liang and Zhou 2025). It separates static from dynamic filters under insertions
  and deletions, not under relabelling.
- **This search found** no treatment of sound approximate set annotations under group actions or union-preserving
  updates.
- **What would be genuinely new mathematics:**
  - the exact recovery-budget trade-off (layered coverings: one-step minima are computed above; r steps are open);
  - the minimum for non-group update monoids, where the reduction to invariant coverings can fail;
  - closed forms for natural groups (cyclic, affine, PGL) in terms of known designs;
  - lower bounds that combine C2 with randomized memories.

## 7. A rule for discarding information

*Information may be irreversibly discarded only if its loss creates no unwarranted conclusions and destroys no
required future capability.*

- **The first half is checkable.** Against Theorem A, a discard is safe for a reader iff the reader's conclusions stay
  inside the new fibre's intersection. It can always be met by marking what was discarded, and Theorems B–C price how
  much marking costs when the memory must also stay useful.
- **The second half cannot be certified when future needs are unknown:** answers do not certify capability.
- **Three operational rules follow:**
  1. **Discard freely, but mark what you discard,** and protect the marks (Proposition 6, Theorem D).
  2. **Never discard the last copy** of what an entitled party may need to correct or reconstruct (a view complement,
     in Bancilhon and Spyratos's sense).
  3. **Discard irreversibly only what no specified future use depends on.**
- **One tension:** a privacy or minimization obligation can require irreversible deletion. The deletion must then
  still be marked.

## 8. Prospective tests

These are in `docs/PREREGISTRATION_warrant.md` (draft, unstamped). Each measures **both** error types: unwarranted
certainty, and lost warranted certainty (over-abstention).

| Test | Prediction fixed in advance |
|---|---|
| W1: markedness | Among lost distinctions, the silent share is ≥ 0.30 for each of hedge, scope restriction, exception, negation, provisional status and condition, and ≤ 0.10 for setter, order and which-of-two |
| W2: output-only versus input-aware audit | Both above 0.5. Input-aware above output-only by ≥ 0.10 AUC on marked deletions. Output-only within 0.05 of the Bayes-risk ranker's AUC |
| W3: input-placed markers | Silent share ≤ 0.02 at ≤ 5% added length, with over-abstention no worse than plain by more than 0.05 |
| W4: markers persist only if protected | Across five plain compactions after one protected step, marker survival falls and the silent share returns toward plain. Re-protection from the source at each step prevents this |
| W5: step-wise audit composes only against the maximal reading | A chain audited step by step against each previous summary passes every step yet ends unsound at a rate ≥ 0.10. An audit against the source does not |

## 9. What remains to be done

- Expert review of sections 3–6, especially whether Theorems C1–C2 and their corollaries appear in the literature on
  covering designs or dynamic filters.
- A full search of formal pragmatics (exhaustivity, omission implicature) for section 2's markedness account.
- Running W1–W5 (the instruments exist in contradish: chains, hindsight, `foresee`).

## References

- Bancilhon, F., and Spyratos, N. (1981). Update semantics of relational views. ACM TODS 6(4).
- Bergemann, D., and Morris, S. (2016). Bayes correlated equilibrium and the comparison of information structures in
  games. Theoretical Economics 11.
- Blackwell, D. (1953). Equivalent comparisons of experiments. Annals of Mathematical Statistics 24.
- Carter, L., Floyd, R., Gill, J., Markowsky, G., and Wegman, M. (1978). Exact and approximate membership testers.
  STOC.
- Cousot, P., and Cousot, R. (1977). Abstract interpretation. POPL.
- El-Yaniv, R., and Wiener, Y. (2010). On the foundations of noise-free selective classification. JMLR 11.
- Esponda, I., and Pouzo, D. (2016). Berk–Nash equilibrium. Econometrica 84.
- Foster, J. N., Greenwald, M., Moore, J., Pierce, B., and Schmitt, A. (2007). Combinators for bidirectional tree
  transformations. ACM TOPLAS.
- Green, T. J., Karvounarakis, G., and Tannen, V. (2007). Provenance semirings. PODS.
- Heegard, C., and Berger, T. (1985). Rate distortion when side information may be absent. IEEE Trans. Inf. Theory 31.
- Imieliński, T., and Lipski, W. (1984). Incomplete information in relational databases. JACM 31(4).
- Kuszmaul, W., and Walzer, S. (2024). Space lower bounds for dynamic filters and value-dynamic retrieval.
- Kuszmaul, W., Liang, J., and Zhou, R. (2025). Fingerprint filters are optimal. arXiv 2510.18129.
- Lehrer, E., Rosenberg, D., and Shmaya, E. (2013). Garbling of signals and outcome equivalence. GEB 81.
- Libkin, L. (2011). Incomplete information and certain answers in general data models. PODS.
- Lovett, S., and Porat, E. (2010). A lower bound for dynamic approximate membership data structures. FOCS.
- Nash, A., Segoufin, L., and Vianu, V. (2010). Views and queries: determinacy and rewriting. ACM TODS 35(3).
- Pagh, R., Segev, G., and Wieder, U. (2013). How to approximate a set without knowing its size in advance. FOCS.
- Peters, U., and Chin-Yee, B. (2025). Generalization bias in large language model summarization of scientific
  research. Royal Society Open Science 12.
- Reiter, R. (1978). On closed world data bases. In Logic and Data Bases.
- Rödl, V. (1985). On a packing and covering problem. European Journal of Combinatorics 6.
- Zerhoudi, S., Mitrović, J., and Granitzer, M. (2026). The compaction cliff in long-running AI agent memory. arXiv
  2608.22752.
