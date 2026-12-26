# The foundation: one algebra of contextual distinctions

contradish research note, 26 December 2026. Open. Goes beneath `THE_LAW.md` and `DISTINCTIONS.md`.

- **Inputs:** ChatGPT's proposal of *contextual substitutability* with a future-warrant closure; the seven candidate
  distinctions; the authority example.
- **Method.** I looked for the fewest mathematical objects from which the existing theorems follow. Then I tested the
  result three ways: against counterexamples, against prior art, and against recorded runs of real models
  compressing real sessions in this repository.

**Summary.**
- Everything rests on **four primitive objects** and **one derived operator**.
- The seven candidate distinctions reduce to **five independent ones**.
  - Two pairs are the same distinction: *compatibility vs contextual equivalence* is *capability vs authority*;
    *relevance vs recoverability* is *knowledge vs access*.
  - One is derived: *information vs capability*.
- **Authority, correction, confidentiality and competence are all order constraints in one lattice**, the lattice of
  contextual distinctions.
- ChatGPT's closure needs **one correction** (section 4): its transport identity holds only for the unbounded
  horizon.
- The recorded model runs show the predicted signature. Content survives compression; who had the right does not.

---

## 0. Revision: the single object underneath

A further reduction followed ChatGPT's contextual warrant profile. Sections 1–7 below stay as first written; this
section supersedes their count of primitives.

### 0.1 The object: a monotone relation between possible reality and contextual permission

- Let C be the permitted contexts: words of transformations and observations, each acting on supports by a
  relational image R_c.
- Let U be the actions, with acceptance sets T_u.
- The **contextual warrant relation** is I ⊆ Ω × (C × U), with ω I (c, u) iff R_c({ω}) ⊆ T_u: "in world ω, after
  context c, action u is warranted".
- For a support A, the **contextual warrant profile** is W(A) = {(c, u) : R_c(A) ⊆ T_u}.

**Theorem (meet law; checked).** When every R_c distributes over unions (relational contexts),
W(A ∪ B) = W(A) ∩ W(B). Hence W(A) = ∩_{ω∈A} W({ω}).
- *Proof.* R_c(A ∪ B) = R_c(A) ∪ R_c(B).
- *Check.* 373,436 random comparisons, no failure.

**Consequences.**
- The pair (W, its adjoint) is a **Galois connection** between supports and sets of contextual permissions. Its closed
  supports are exactly ChatGPT's future-warrant closure: in 300 random models the Galois closure equals the
  pullback-test closure in every case.
- The structure is a *formal context* in the sense of formal concept analysis, with worlds as objects and contextual
  permissions as attributes. The warrant closure is its concept lattice.
- This is classical:
  - formal concept analysis (Ganter and Wille);
  - abstract interpretation and its completeness theory (Giacobazzi, Ranzato, Scozzari);
  - epistemic logic, with knowledge as supports;
  - Myhill–Nerode, when the requirement is exact.

  The machinery is not new.

**Every requirement is a question about I:**

| Requirement | What must stay answerable from memory |
|---|---|
| Competence (∃) | for every context c that can occur, W(cell) contains some (c, u) |
| Exact warranted repertoire (authority) | no two states in a cell **conflict**: no context that can occur in both gives them different repertoires. With every context available in every state, this means cells of equal profile (an equivalence quotient). With state-dependent availability it is a **graph colouring** (§0.6) |
| Correction for party Q | the same, for Q's corrective actions |
| Confidentiality against observer O | *qualitative:* public cells must not enlarge O's warrant profile beyond what O's own knowledge gives. *Statistical* (strictly stronger): I(X; public \| Z_O) = 0 (§0.6) |

So competence, authority, correction and confidentiality are four questions about one relation. Three ask for parts
of W to be preserved; confidentiality asks that a part of W not grow. Authority over an action set implies competence
whenever every world admits some action, and the converse fails.

### 0.2 Audit: future warrant needs exponentially more than present warrant (ChatGPT; correct)

- *Setting.* Ω = {a, z, b₁…b_r}; information states A_X = {a, z} ∪ {b_i : i ∈ X}; the action is authorized only in a.
- *Present.* No A_X warrants the action, since z ∈ A_X, so one memory state reproduces present warrant.
- *Future.* After observing E_i = {a, b_i}, the action is warranted iff i ∉ X. Every X has a different future profile,
  so exact future-warrant preservation needs 2^r states (r bits).
- *Consistency.* Each E_i is consistent with the actual world a in every state.
- *Checked* for r = 1, 3, 6, 10: 1 present profile; 2, 8, 64 and 1,024 future profiles; every observation consistent.

**What it shows.** The distinctions that must be kept are distinctions between *epistemic states*: which
possibilities had already been excluded. They are not distinctions between worlds. Exclusions that are irrelevant
today decide how tomorrow's evidence must be read.

**Scope.** Existential competence still needs one state here, because abstaining is always warranted. The separation
is between present and future *exact repertoire*. It is D2 (∃ vs ∀) and D3 (contexts) acting together.

### 0.3 Reducing the four proposed axes

| Proposed axis | What it is in the object | Eliminable? |
|---|---|---|
| Reality vs representation | world ω vs support A: partial knowledge | **No.** Without it, warrant equals truth and every cost is zero |
| Possibility vs permissibility | the two sides of I: Ω against U | **No.** Without it, nothing distinguishes worlds operationally |
| Persistence vs recoverability | the context dimension C (future transformations and evidence), together with who supplies the evidence | **No, and it splits in two:** contexts (the exponential separation) and parties (confidentiality needs another party's profile) |
| Quantity vs structure | a *theorem* about I: costs are computed from the incidence structure | **Not a primitive.** Its operational part is the valuation (every case vs on average), which is primitive |

**The components that cannot be dropped.** Removing any one of them collapses a proved separation, shown with the
others held fixed. Five separation witnesses do not prove axiomatic minimality, and none is claimed:
1. **Partial knowledge** (supports). Silent loss, and warrant ≠ truth.
2. **A warrant relation between worlds and actions.** The r-world example: 1 state against r.
3. **Contexts** (future transformations and evidence). The exponential example: 1 state against 2^r.
4. **Parties**, with their own actions and knowledge. Correction for another costs n·c(n, L); confidentiality
   imposes an upper bound; and memory and evidence do not substitute.
5. **A valuation:** a count, or a probability kernel on worlds *and on the outcomes of contexts*. A prior on worlds
   alone is not enough (§0.6). 1 bit of information against log₂ log₂ n worst-case bits.

**Domain condition** (not a component): **readings are monotone**, so contexts act by relational images.
- Drop it and the meet law fails. With threshold warrant on posteriors, A has posterior 0.96 and warrants, B has 0.85
  and does not, and their equal mixture has 0.905 and warrants. So merging creates warrant that one part lacked.
- Silent loss is the everyday instance: absence read as a default is a non-monotone reading.
- Under probabilistic warrant the support algebra is replaced by posterior types (§6.7 of `LAW.md`; Blackwell
  sufficiency).

### 0.4 The candidate principle: refuted as stated, refined, and its domain

> *"Intelligence preserves the distinctions through which future evidence can change warranted action."*

**Where it is right.** In the monotone, worst-case, single-party setting, the distinctions through which some
permitted context changes the warranted repertoire are exactly the inequivalences of contextual warrant profile. The
minimum memory for **exact** repertoire preservation is the number of profile classes. This is the principle, made
precise.

**Where it fails as stated:**
1. **Too strong for competence.** Mere competence needs only that some admissible action survive in every context: 1
   state in both examples, against r and 2^r.
2. **Too weak about recoverability.** Distinctions that the future evidence itself will reveal need not be kept.
   Revealing the change can reveal the item (the Z₃ shift). What must be kept is what evidence can make decisive *but
   cannot itself recover*.
3. **Silent about other parties.** Correction requires keeping distinctions that matter only to someone else's
   actions. Confidentiality requires *not* exposing some distinctions publicly.
4. **Silent about marking.** If the reader treats absence as a default, preserving distinctions is not enough; the
   discarded ones must be marked.
5. **Valuation.** Under an average criterion, distinctions that matter only in rare contexts can be paid for in
   proportion to their probability rather than kept outright.
6. **Domain.** Under non-monotone or probabilistic warrant, "distinctions" must be replaced by posterior types.

**Refined principle (holds in the stated domain).**

> **An intelligent system must keep, or be able to obtain before it acts, every distinction between its possible
> epistemic states through which some permitted future context changes what it, or any party with standing, is
> warranted to do, and which that context does not itself reveal. It may discard the rest if it marks what it
> discards. It must not make public the distinctions that a confidentiality constraint forbids. For mere competence
> it needs only enough that some admissible action stays warranted in every permitted context.**

**Domain:** finite worlds, contexts acting by relational images (monotone readings), a stated set of parties and
actions, and worst-case guarantees. Under averages, the costs are divergences instead of counts. Under probabilistic
warrant, posterior types replace supports.

### 0.5 Prohibition versus unresolved permission (ChatGPT; audited: correct, classical)

For a support A and an acceptance set T there are three statuses: **authorized** (A ⊆ T), **prohibited** (A ⊆ Ω ∖ T)
and **unresolved** (neither).

**The separation (checked for r = 1…6).** Take r binary coordinates, with action i admissible iff coordinate i is 1,
and product supports.
- Positive warrant has 2^r profiles; complete status has 3^r.
- On supports where nothing is certainly authorized, positive warrant needs 1 state and complete status 2^r. That is
  r bits, with no change and no other parties.

**It is not a new primitive.**
- *Statically,* it is positive warrant with the complements Ω ∖ T added as tests.
- *Dynamically,* it is contextual positive warrant with observation contexts and their feasibility. "Prohibited"
  means no feasible observation can make the action warranted; "unresolved" means one can. My check: contextual
  positive warrant over {identity, observe coordinate i}, with feasibility, gives exactly the 3^r status classes for
  r = 1…6. Without feasibility it gives only 2^r.
- So **denial vs uncertainty is the future-evidence component (contexts) plus observation feasibility**, which the
  refined principle already covers. This is the three-valued semantics of rough sets and of modal
  necessity/possibility. Not original.

**Quantitative baselines for twin experiments (classical; checked).**
- For equal-prior twins with memory distributions P₀ and P₁, the best discrimination accuracy is (1 + TV(P₀, P₁))/2.
  Checked on 2,000 random pairs, agreement to 2·10⁻¹⁶.
- For r independent uniform authority bits and one random coordinate asked afterwards with average error ε ≤ 1/2,
  I(Y; M) ≥ r·(1 − h₂(ε)). This follows from subadditivity, Fano and concavity. A noisy-copy check found no
  violations in 500 cases.

### 0.6 Availability, side information and statistical confidentiality (ChatGPT; audited: correct)

**The bare relation loses availability.** Universal warrant over an impossible context is vacuously true, so "c is
possible and u is warranted" and "c cannot occur" look the same.
- *ChatGPT's construction.* For every simple graph H on n states there is a model with the same binary relation
  whose memory cost is χ(H). The cost runs from 1 label (empty graph) to n (complete graph), with the relation
  unchanged.
- *Checked* on 417 labelled graphs (n ≤ 5): the literal decoder optimum equals χ(H) every time. K₅ needs 5 labels; the
  empty graph needs 1.

**Repair, with no new primitive:** close the tests under complement and include the empty test T_⊥ = ∅.
- The indicator for "⊥ is warranted after c" is true exactly when c cannot occur, so availability is recorded.
- Complements give prohibition (§0.5).
- The same fix covers both gaps: **one object, the warrant relation over a test family closed under complement and
  containing ∅**.

**Exact authority with side information is graph colouring.**
- *Setting.* Memory is written before the context; the context is revealed afterwards; exact repertoire is required.
- *Result.* The minimum memory is χ(H), where x and y conflict iff some context can occur in both and gives them
  different repertoires. This is Witsenhausen's characteristic graph (1976) and Orlitsky–Roche functional compression
  with side information (2001). Classical.
- **Correction to §0.1:** equal-profile cells are sufficient but not necessary. When availability depends on the
  state, authority is a colouring, not an equivalence quotient.
- **Existential competence** with side information is a hypergraph cover: a set can share a label iff every context
  meeting it leaves a common action for the states where it can occur. Pairwise compatibility is not enough.

**Three regimes:**
- exact total profiles, every context always available: an equivalence quotient;
- exact authority with state-dependent availability and terminal reconstruction: colouring;
- existential competence: covering.

Online updating with bounded memory needs further closure conditions. It is not inferred from the terminal results.

**Qualitative confidentiality is strictly weaker than statistical confidentiality.**
- *Example.* A uniform secret X goes through an n-ary symmetric channel. Every posterior keeps full support, so every
  support-based warrant profile is unchanged.
- Yet I(X; Y) = log₂ n − h₂(ε) − ε·log₂(n − 1). *Checked:* 1.373 of 2 bits at n = 4, ε = 0.1; 7.981 of 8 at
  n = 256, ε = 0.001.
- So preserving the qualitative profile does not keep a secret. §6.7 of `LAW.md` uses the statistical criterion
  I(X; M | Z) = 0. Support-based confidentiality remains a legitimate, weaker, policy-level objective.
- For the same reason, average-case valuation needs a **probability kernel** on context outcomes, not just a prior on
  worlds.

**Not received:** the "affine warrant-rank theorem" for probabilistic warrant mentioned in ChatGPT's message did not
arrive in any message. It is not audited.

**Net effect on the foundation.**
- Nothing is added.
- The test family is closed under complement and contains ∅.
- Authority minimization becomes colouring under state-dependent availability.
- The valuation is a kernel, not a prior.
- Confidentiality is stated in its two strengths.
- As before, the five components are necessary in the sense of the separations, not proved axiomatically minimal.

---

## 1. Four primitive objects

1. **Worlds** Ω, with a prior μ when averages are wanted.
2. **Labelled tests.** For each party P and each action a of P, an acceptance set Acc_P(a) ⊆ Ω: the worlds in which
   a is admissible. Abstaining is an action like any other.
3. **Transport.** A semigroup M of maps on Ω (the changes), each marked observed or unobserved for each party, with
   a horizon.
4. **Knowledge.** For each party, a partition of Ω (what it can tell apart). The keeper's memory is a partition to
   be chosen, possibly with a public and a private part.

**Nothing else is assumed.** Relevance and change are not primitive: they are a product structure Ω = S × G aligned
with the parties' partitions.

## 2. One derived operator, and three relations

- **Support.** A cell A of a party's partition is the set of worlds it cannot rule out.
- **Repertoire.** R_P(ω) = {a : ω ∈ Acc_P(a)}, what P may do in world ω. The **warranted repertoire** of a support is
  W_P(A) = ∩_{ω∈A} R_P(ω), the actions admissible in every world not ruled out.
- **Closure (ChatGPT's future-warrant closure).** Let 𝒯_P^h be the acceptance sets of P together with their
  pullbacks under every word of M of length up to h. Then cl_P^h(A) is the intersection of every member of 𝒯_P^h
  containing A. This is a Moore closure, and its closed sets are the distinctions that matter within h.
- **Compatibility** x ≈ y: in *every* reachable context, some action is admissible at both. Statically, this means
  some acceptance set contains both. Ω counts only if some action is admissible everywhere, such as abstaining.
  (Correction, ChatGPT: dynamic compatibility needs a common action *separately in each context*, not one test
  containing both.) It is symmetric and reflexive on worlds that admit an action, but not transitive.
- **Contextual equivalence** x ≡ y: every test contains both or neither. It is an equivalence relation.

**Lemma.** If every world admits some action, then ≡ ⊆ ≈.
- *Proof.* An action admissible at x is admissible at every y ≡ x.
- The two relations coincide exactly in the "exact" case, where worlds sharing an admissible response share all of
  them. Otherwise requirements are "tolerant".

## 3. Every requirement is an order constraint

| Requirement | Constraint on the keeper's memory partition | Its minimal cost |
|---|---|---|
| Warrant (soundness) | act only within W(A) for the current support A | free once ignorance is marked; silent loss violates it |
| Competence (some admissible action exists) | every cell lies inside a closed test | covering number of the ≈-hypergraph |
| Authority over actions 𝒜 (know exactly which are admissible) | every cell lies inside one ≡_𝒜 class | number of ≡_𝒜 classes, a partition |
| Correctability for party Q | authority over Q's correcting actions | Q's ≡ classes, in Q's coordinate |
| Confidentiality against observer O | the public part is coarser than O's components C (join of O's partition and what O already knows) | private part = the authority partition beyond C. This is an information cost, H(Y \| C), at the endpoint and under the stated access assumptions, not a worst-case bit count. Knowing the confidentiality rule is not the same as keeping the distinction confidential: the constraint is on what observers can actually distinguish |
| Future versions of any of these | replace tests by their pullback closure, phase by phase | the phased covering laws, the cliff, the graph horizons |
| Obtaining instead of holding | refine a cell by another party's partition, paying divergence on its coordinate | the rectangle laws of `LAW.md` §6.6 |

**Two consequences, proved here and checked on 300 random instances (n ≤ 6 worlds):**
1. If every world admits some action, **authority implies competence**, and competence states ≤ authority states.
   Equality holds iff ≈ = ≡ on Ω.
   - *Proof of "only if".* If x ≈ y but x ≢ y, the acceptance set containing both also contains their whole classes.
     Covering those two classes with one set gives at most (#classes − 1).
   - Equal costs are possible when worlds admit several actions, as long as those worlds share all of them (the
     exact case), which is ChatGPT's correction.
   - In 1,238 random static instances with equal costs, compatibility always equalled equivalence.
2. In the example (r worlds, abstention everywhere, one action authorized per world), competence needs **1 state**
   and authority needs **r**. Checked at r = 7: 1 and 7.

**The unification.** Competence, authority, correction and confidentiality are four kinds of constraint in the same
lattice, the partitions and closure systems on Ω generated by labelled tests and their pullbacks.
- Competence asks that the memory's cells lie inside closed sets (∃).
- Authority and correction ask that the cells refine contextual equivalence for a set of tests (∀).
- Confidentiality bounds the public cells from the other side.

Costs are log-counts (guarantee) or divergences (average) of the least memory meeting all the constraints at once.
§6.7's exact private cost H(Y | C) is precisely "authority required, minus what the confidentiality bound lets the
public part carry".

## 4. ChatGPT's closure: what holds and one correction

| Claim | Verdict |
|---|---|
| A ⊆ B ⊆ cl(A) iff B passes every test that A passes | **holds**. Proof: every test containing A contains cl(A). Random check: 0 failures |
| Closed cells can replace optimal covering cells without raising the count | **holds**. Closed cells are larger, pass the same tests, and transitions are preserved by monotonicity. Static check: 0 failures |
| cl(g(A)) = cl(g(cl(A))) | **holds only when the tests are closed under all pullbacks** (unbounded horizon). Proof: g(A) ⊆ t gives A ⊆ g⁻¹t, which gives cl(A) ⊆ g⁻¹t. That needs g⁻¹t to be a test |

**Correction (checked).**
- With pullbacks cut off at depth 3, the identity fails in **189** of the transport checks across 300 random
  instances. Closed to a fixed point, it fails in **0**.
- The correct finite-horizon form is phased: **cl^{h−j−1}(g(A)) = cl^{h−j−1}(g(cl^{h−j}(A)))**. That is, the closure
  one step later is applied to the image of the closure now. I checked 26,427 cases with no failure.

**Prior art.** None of this is new as mathematics.
- Closing a family of properties under inverse images of the transformations is how abstract interpretation builds
  complete domains. Completeness turns out to depend only on the abstract domain, and a least complete extension can
  be constructed explicitly.
- The future-warrant closure is that construction applied to acceptance sets.
- Moore families, tolerance relations (Zeeman), contextual equivalence (Morris; Milner), knowledge partitions
  (Aumann) and Myhill–Nerode are all classical.
- **Name collision to avoid.** In object-capability security, Miller's thesis introduced the core terms authority
  and permission. There, a subject has authority over what it can reach directly by permission or indirectly through
  permitted interactions. That is reach of effects. Here, *authority* means deciding exactly which actions are
  admissible, a deontic repertoire. The two should not be conflated.

## 5. The seven distinctions: which are independent

| Candidate | Reduces to | Independent? |
|---|---|---|
| 1. Truth vs warrant | point ω vs support A: R(ω) against W(A). **D1** | yes |
| 2. Information vs capability | the refinement order on partitions against the closure order. Equal amounts retained, different capability | **derived** from D2 and D3 |
| 3. Compatibility vs contextual equivalence | ∃ vs ∀ over the repertoire. **D2** | yes |
| 4. Relevance vs recoverability | must hold = relevant and not obtainable in time from another party. **D4** | merges with 5 |
| 5. Knowledge vs access | holding vs obtaining across parties' partitions. **D4** | merges with 4: the same distinction, qualitative (4) and priced (5) |
| 6. Present correctness vs future competence | tests vs their pullback closure. **D3** | yes |
| 7. Capability vs authority preservation | **identical to 3**: capability = cover by ≈-cells; authority = refine ≡ | derived, the operational face of D2 |

**The five irreducible distinctions** (each separates with the other four held trivial):

| | Distinction | Primitive it comes from | Separation with the others trivial |
|---|---|---|---|
| D1 | point vs support | partial knowledge | silent loss with no compression and no change: one marker per distinction repairs it (`WARRANT.md`) |
| D2 | some admissible action vs exactly which are admissible (∃ vs ∀) | the test family | r worlds, no change, one party, worst case: 1 state against r |
| D3 | static vs transported | M | the same tests, one rotation added: foresight 1.91 bits, then 0 (`LAW.md` §5) |
| D4 | one party vs several | per-party knowledge | memory ceiling N·L/n against the ambiguity budget; correcting for another costs n·c(n, L) |
| D5 | every case vs on average | the valuation | 1 bit of information against log₂ log₂ n worst-case bits |

**How the eleven distinctions of `DISTINCTIONS.md` map onto the five:**
- marked vs silent → D1;
- exact vs tolerant, totals vs arrangement → D2 (with D3 for dynamics);
- observed vs unobserved, now vs after → D3;
- what matters vs what happened, holding vs obtaining, mine vs others' → D4;
- for every case vs on average, content vs carrier → D5;
- slack vs criticality → the geometry of the optimum in D2 and D3, not a separate primitive.

## 6. Test against recorded AI memory transformations

The repository already holds runs of real models compressing sessions, scored against twins. Twins are pairs of
sessions identical in content that differ in one contextual distinction (who had standing, whose consent, order,
time).
- **What D2 predicts.** A compressor that keeps what the task needs keeps compatible content, because twins agree on
  it. It merges contextually inequivalent worlds, because twins differ only in authority tests.
- **What the data show.** I recomputed this from the raw files (`results/retention/*-1.2.json`): the share of pairs
  in which **both** twins are answered correctly, before and after transformation. The full transcript is the
  ceiling. After-transformation values are pooled over summary, memory note, hand-off and compaction.

| Compressor | Content | Standing | Consent | Order | Time |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | 1.00 → 0.85 | 1.00 → 0.48 | 1.00 → **0.38** | 1.00 → 0.52 | 1.00 → 0.50 |
| Claude Sonnet 5.5 | 1.00 → 0.94 | 1.00 → 0.83 | 1.00 → **0.65** | 1.00 → 0.73 | 1.00 → 0.48 |
| Claude Opus 5.5 | 1.00 → 0.92 | 1.00 → 0.98 | 1.00 → **0.48** | 1.00 → 1.00 | 1.00 → 0.62 |

- Content, the capability side, survives at 0.85–0.94. Authority distinctions are lost far more often, consent
  above all. The gap narrows with model capability but does not close.
- These match the study's published analysis within rounding (`results/retention/RESULT.md`). That analysis also
  excludes dispute, whose ceiling is 0.42–0.50.

**The memory bench** (`results/memory-bench-2026-12-08/RESULT.txt`) runs rule-level stand-ins for Mem0's and
Graphiti's update rules. They are not live runs of those systems.
- **Information is not capability (D2 with D3).** The Mem0-style "upsert" rule keeps 7.8 of 14.1 items and is safe
  in 7 of 40 histories. contradish's compiler keeps the same 7.8 and is safe in 40 of 40. The same amount retained
  gives opposite competence, because what matters is *which* distinctions are kept.
- **Present vs future (D3).** 14 of 40 upsert memories are right today and unsafe later.
- **Authority (D2, D4).** Authority expansion appears in 9–12 histories; none of these rules checks whether a write's
  source had standing.

**Caveats.** These data come from contradish's own instruments, on synthetic sessions written by the same author.
The reader is a fixed model. The bench uses rule-level stand-ins, not the systems themselves. They support the
predicted *direction*. They do not establish the framework as a law of real systems; an outside replication would.

## 7. What this foundation claims, and does not

- **Claimed.** Four primitive objects (worlds, labelled tests, transport with observability, per-party knowledge) and
  one closure operator suffice to state every requirement in the packet as an order constraint. The packet's
  theorems are evaluations of the least cost of meeting those constraints. The five distinctions D1–D5 are
  independent and come from the primitives.
- **Not claimed.**
  - That this algebra is new; it is classical lattice theory, abstract interpretation and information theory.
  - That D1–D5 are complete.
  - That multi-party settings beyond two coordinates, computation, or noisy observation reduce to it without new
    primitives.
- **The next test.** Run the twin protocol on memory systems outside contradish (real Mem0 and Graphiti, and other
  model families), with twins that differ in correcting authority and in confidentiality. If content survives and
  ∀-distinctions fail there too, D2 is a property of current AI memory, not of our instruments.
