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
- **Compatibility** x ≈ y: some acceptance set, or pullback of one, contains both. Ω counts only if some action is
  admissible everywhere, such as abstaining. It is reflexive on worlds that admit some action and symmetric, but not
  transitive (a tolerance relation).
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
| Confidentiality against observer O | the public part is coarser than O's components C (join of O's partition and what O already knows) | private part = the authority partition beyond C: H(Y \| C) at the endpoint |
| Future versions of any of these | replace tests by their pullback closure, phase by phase | the phased covering laws, the cliff, the graph horizons |
| Obtaining instead of holding | refine a cell by another party's partition, paying divergence on its coordinate | the rectangle laws of `LAW.md` §6.6 |

**Two consequences, proved here and checked on 300 random instances (n ≤ 6 worlds):**
1. If every world admits some action, **authority implies competence**, and competence states ≤ authority states.
   Equality holds iff ≈ = ≡ on Ω. My check found 0 violations.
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
