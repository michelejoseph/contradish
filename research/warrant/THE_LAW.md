# The law of warranted competence (proposed)

contradish research note, 26 December 2026. Open. This note integrates `DISTINCTIONS.md`, `SYNTHESIS.md`, `LAW.md`
and `WARRANT.md` into one statement. The objects underneath it (four primitives and one closure) are in
`FOUNDATION.md`.

**Status, stated first.** Each part of the law is a theorem in stated finite models; the sources are cited below. The
claim that it is a law of *intelligence* is a hypothesis: real learning systems, under real compression and change,
would have to obey it. That has not been tested. Section 6 says what would test it and what would refute it.

---

## The principle (Michele Joseph, 26 December 2026)

> An intelligence must preserve, or recover before necessity, every consequential distinction required by those
> entitled to act or correct; prevent those distinctions from becoming accessible to parties not entitled to them;
> and accurately represent the consequential distinctions it can no longer draw.
>
> Its efficiency consists in satisfying these constraints at the least feasible cost across transformation.
>
> The fundamental object is not information itself, but the distribution of consequential distinguishability across
> parties, representations and time.
>
> - **Preservation** determines what must remain distinguishable.
> - **Concealment** determines what must remain indistinguishable.
> - **Marking** prevents the absence of distinguishability from being mistaken for knowledge or authority.
>
> Where these duties conflict, feasibility and unavoidable costs are mathematical questions. Priority between
> incompatible obligations is a normative question.
>
> This principle is exact in the specified finite models. Its generality as a law governing intelligence remains a
> falsifiable scientific hypothesis.

**How its terms map onto the foundation** (`FOUNDATION.md` §0):
- *Distinguishability across parties, representations and time* is the contextual warrant relation over a test
  family closed under complement and containing ∅. Parties come with their knowledge and actions, representations
  are supports or memory cells, and time is the contexts.
- *Required by those entitled to act or correct* is set by each obligation's form:
  - existential competence is a covering;
  - exact authority is an equivalence quotient, or a colouring when context availability depends on the state;
  - correction is authority over the corrector's actions.
- *Recover before necessity* is obtaining evidence in time. The recovery must itself respect concealment, which is
  the evidence–disclosure trade-off.
- *Prevent from becoming accessible* comes in two strengths: qualitative (warrant profiles do not grow) and
  statistical (I(X; exposed | Z) = 0). The protected distinctions need not be consequential for the system itself.
- *Least feasible cost* is a count under guarantees, or a divergence under a probability kernel on outcomes.
  Computational cost is a separate resource.
- *Exact in the specified finite models* means finite worlds and monotone readings. Under probabilistic warrant,
  posterior types replace supports.

The sections below give the earlier three-part statement and its equation. They state the same principle in the
form used for the theorems.

---

## 1. The law

An intelligent system acts on behalf of a relevance it carries (what matters) in a world that changes (what
happened). It acts through a set of admissible responses (its tolerance).

> **I. Warrant.** An action is warranted exactly when it is admissible in every world the system cannot rule out,
> or on the required fraction of them.
>
> **II. Locality.** The worlds the system cannot rule out are cut out by two coordinates: what it holds about
> relevance, and what it holds about change. Each coordinate is held by a different party, and only that party can
> narrow it.
> - Narrowing costs divergence on that coordinate alone: disclosure on the relevance side, evidence on the change
>   side.
> - When relevance and change are independent, nothing paid on one side substitutes for what is missing on the
>   other.
>
> **III. Price.** The least cost of competence is the least divergence, paid coordinate by coordinate, that makes
> the remaining possibilities fit inside one admissible response. That price is set by the arrangement of the
> possibilities relative to the admissible responses. No familiar scalar total (entropy, bits, volume, item count,
> low-order statistics) determines it alone.

In one line: **intelligence must preserve the ability to make one admissible response serve everything it cannot
rule out. It can buy that ability only on the coordinate where the ambiguity lives, and only at a price set by the
ambiguity's shape.**

### The equation

For finite inputs with relevance prior P and change prior Q, independent, the least information cost of competence
p under disclosure λ is

    Cost(p, λ) = min E D(ν ‖ Q)
                 subject to  E π = P,   E D(π ‖ P) ≤ λ,   E Σ_s π(s)·σ_s(ν) ≥ p,

taken over the reachable mixtures of posterior pairs (π, ν). Here σ_s(ν) is the best chance that one admissible
response serves the possibilities for s under change law ν.

**The ingredients and their sources:**
- *Memory* restricts π to unions of retained fibres: the relevance coordinate can be coarsened, never refined.
- *Observation* gives the system part of the change coordinate for free.
- *Interaction* determines which mixtures are reachable.
  - Uniform groups: every mixture after one relevance message, for information cost (`LAW.md` §6.6, items 5, 6,
    10). Under a hard bit budget, interleaving can reach mixtures that query first cannot (item 14).
  - Arbitrary joint priors: the alternating marginal-preserving convexification (§6.6, item 13).
- *Zero error* replaces the divergence with log-cardinality and σ with a 0–1 cover (item 5).
- *Worst case* replaces divergence with cover numbers (item 11).

**Every theorem in the packet is this equation evaluated in one geometry.** The single-row constant c(n, L), the
geometric law F_Q, D₂(p ‖ α), the two-class optimum, the 1/f exponent, finite-memory designs, broadcast rates, the
ambiguity budget, covering laws and the graph horizons are all instances.

## 2. Why these three parts, and no fewer

Remove any one part and a proved result fails.

- **Without I (warrant),** silent loss is invisible. An output can be a well-formed record of a different state, and
  no audit of the output alone detects it (`WARRANT.md` §§2–5). The quantitative theory presupposes that ignorance
  is *marked*: lists of candidates, or posteriors.
- **Without II (locality),**
  - memory could be repaid by evidence, but the ceiling N·L/n holds whatever the source sends;
  - unobserved change could be repaid by memory, but the ambiguity budget holds with unlimited memory;
  - the order of speaking would never matter, but outside groups it costs 2 bits against √m.
- **Without III (price by arrangement),** totals would suffice. They do not:
  - equal ambiguity bits give different competence;
  - volume admits two balls on the Petersen graph, but its geometry does not;
  - matched pairwise statistics cost Θ(log n) against Θ(n);
  - k items have exponent 1/d, not 1/k.

## 3. The eleven distinctions are the law's coordinates

Each distinction in `DISTINCTIONS.md` is one free parameter of the law. Each separation theorem shows that the
parameter matters.

| Law component | Distinctions it contains |
|---|---|
| I. Warrant: admissible in every world not ruled out | marked vs silent (5); exact vs tolerant (7); for every case vs on average (6) |
| II. Locality: two coordinates, two holders | what matters vs what happened (1); holding vs obtaining (2); observed vs unobserved (3); mine vs others' (4) |
| III. Price: divergence until fit, set by arrangement | totals vs arrangement (11); slack vs criticality (8); content vs carrier (10) |
| Dynamics: the possibility set moves before action | now vs after change (9) |

**The 17 refuted simpler laws** (`DISTINCTIONS.md`) each set one coordinate to a default. Each fails exactly where
that coordinate matters. The law with all its coordinates free is the formulation that none of the counterexamples
refutes.

## 4. What the law says about intelligence, in plain terms

1. **Competence is not stored; it is preserved.** What must survive a transformation is not the data, and not
   today's answers. It is the ability to choose one admissible action when the action is needed.
2. **Ignorance must be marked to be safe.** Losing information is safe if the loss is visible. Losing it silently is
   not, and silent loss needs no compression.
3. **Each kind of ignorance has one cure.**
   - Ignorance of what matters is cured only by memory or by disclosing it.
   - Ignorance of what happened is cured only by observation or evidence.
   - Under independence the two never substitute.
4. **Shape, not size.** How much must be kept depends on how the remaining possibilities are arranged relative to
   the acceptable actions. Bit counts, volumes and statistics do not settle it.
5. **Others' distinctions count.** A system that preserves only what it will need can destroy what others must
   later correct or keep private, at unbounded cost.
6. **Guarantees and averages are different laws.** Guarantees are priced in coverings, averages in information. A
   deadline can cost unboundedly more than an average.

## 5. What is proved, and what is not

| Claim | Status |
|---|---|
| I in finite models (certain answers; the intersection over the fibre) | proved; classical (`WARRANT.md`, Theorem A) |
| II, the rectangle structure | proved for finite two-party protocols with independent inputs; classical. With dependent inputs, a rectangle-shaped posterior (`LAW.md` §6.6, item 13) |
| II, non-substitution | proved under independence: the memory ceiling and the ambiguity budget. False under dependence (the Z₃ example) |
| III, the equation | exact as information cost for uniform independent groups, with memory, feedback, several items and error. A general recursion for any finite joint prior. Bits within stated overheads |
| III, arrangement determines cost | proved by the separations in `DISTINCTIONS.md` |
| The 11 distinctions are complete | **not proved**; supported because every refuted law maps to one of them |
| Applies to more than two parties, to computational limits, to noisy observation of change | **open** |
| Applies to real AI systems (a law of intelligence) | **hypothesis, untested** |

**Classical ingredients** (no priority claimed): rectangle properties, rate–distortion, private information retrieval
(weakly private retrieval contains the one-item zero-error case), Brégman–Minc, covering designs, quorum loads,
hypergraph entropy, channel simulation, Ma–Ishwar convexification, Harper's isoperimetry, translate coverings, and
certain answers.

**What is specific here:** the three-part statement, its equation with memory and tolerance built in, the separation
theorems, and the reading of every refuted law as a collapsed coordinate. Priority is unsettled.

## 6. How to test it as a law of intelligence

A law of intelligence has to predict the behaviour of real systems that were not built to obey it. Each part makes
predictions that current practice does not expect:

| Part | Prediction for an LLM agent with compressed memory | Refuted if |
|---|---|---|
| I | Summaries that drop marked qualifiers produce confident wrong answers that output-only checks miss. Marking restores warrant at a cost of one token per distinction. | silent errors are no more common than visible ones, or markers do not reduce them |
| II, memory side | Below a memory threshold, retrieval at answer time cannot restore task accuracy, unless what is retrieved is correlated with the original relevance | uncorrelated retrieval restores accuracy below the threshold |
| II, change side | When the world is updated unobserved, accuracy falls with the ambiguity budget whatever the memory size, and recovers only with evidence | larger memory restores accuracy under unobserved updates |
| II, order | When updates are heterogeneous, "what changed?" before "what matters" needs fewer retrieved tokens than the reverse | the reverse order is as cheap |
| III | At equal compression ratio, memory compressed along the grain of upcoming updates keeps more accuracy than memory compressed against it | grain-aligned and misaligned compression perform the same |
| Others' | Compression optimized for the user's queries degrades an auditor's ability to verify or correct, more than compression of equal size optimized for neither | no difference |
| Guarantee vs average | Average accuracy after compression stays high while worst-case accuracy on a few obligations collapses | the worst case tracks the average |

The first row is already instrumented: `contradish audit`, `foresee`, and `docs/PREREGISTRATION_warrant.md`.

**The law earns the name only if most of these predictions hold in systems not designed around it, and if a
prediction that fails can be traced to a coordinate the law names.** If a failure shows that a coordinate is missing,
the law gains a twelfth coordinate. If a failure contradicts parts I–III themselves, the law is wrong.
