# What must be preserved: one framework for memory, change, evidence and relevance

> The distinctions underneath every result here, and the conflation behind every refuted law, are collected in
> `DISTINCTIONS.md`. Their integration into one proposed law, with its status and tests, is `THE_LAW.md`.

contradish research note, 26 December 2026. Open. This note integrates `WARRANT.md` and `LAW.md`, which hold the
proofs, the audits and the checks. Nothing here is proved for the first time; every result cites its section there.

- **Authors:** Michele Joseph (the principle and the ambiguity theorem). ChatGPT (most theorems from §6.6 of
  `LAW.md` on). Claude (formulation, independent proofs and audits, reference solvers, several theorems and
  corrections).
- **Priority:** not established. Much of the machinery is classical, and section 7 lists it.

---

## 1. The question

A system acts for someone. It holds a record. The world changes. The record is compressed, summarized, forgotten
or moved. Later, someone needs a decision that is still **right**. What must survive?

Make it precise:
- **Relevance S.** Which distinction will matter. The system may know it; the source of fresh evidence may not.
- **Change G.** What happened to the world since the record was made. The source may see it; the system may not.
- **Tolerance.** An answer is acceptable if it is one of a few candidates (a list of at most L positions) or right
  with probability p.
- **Resources.** Retained memory N, disclosure λ (what the evidence source learns about S), evidence b (what the
  system learns about G), feedback a, and the horizon h between looks at the source.

Silent loss (`WARRANT.md`) is the failure to notice that an answer is no longer warranted. The rest of this note
asks the quantitative question: **how much of each resource does warranted competence cost, and how do the resources
trade?**

## 2. The central fact: two posteriors on a rectangle

Every result below rests on one structural fact, used in every converse in §6.6 of `LAW.md`.

> **When relevance and change are independent to begin with, at every point of any interaction what the evidence
> source believes about relevance and what the system believes about change are independent posteriors, π over S
> and ν over G.**

This is the rectangle property of communication protocols (classical).
- For an arbitrary joint prior μ₀ the posterior is instead μ_t(s, g) ∝ μ₀(s, g)·a_t(s)·b_t(g). It is
  rectangle-shaped but not a product (`LAW.md` §6.6, item 13).

From the independent case, three things follow:

1. **Every information cost is a divergence on one side.** These are directional information costs, not every
   physical or computational resource. Worst-case bits and computation are separate (section 5).
   - Disclosure = E D(π ‖ prior on S).
   - Evidence = E D(ν ‖ prior on G).
   - Retained memory is a coarsening of the relevance side that can never be refined later.
2. **Competence is a coupling of the two sides.** Write σ_s(ν) for the best chance that one tolerated answer covers
   the transformed image of s when change is distributed as ν. Then success is f(π, ν) = Σ_s π(s)·σ_s(ν).
3. **Each party moves only its own side.** A message from the system splits π; a message from the source splits ν.

So **preservation is a two-sided problem**. One side holds what matters, which the system knows. The other holds what
happened, which the source knows. The cost of competence is how far each side's posterior must move from its prior
before one tolerated answer serves every possibility still standing.

## 3. The law, in its exact forms

**General form (correlated transformations with error; `LAW.md` §6.6, retained-memory section, item 6).** For a
transformation uniform on any finite group and independent of the query:

  **Evidence W(p, λ) = min E D(ν ‖ Uniform)  subject to  E π = P,  E D(π ‖ P) ≤ λ,  E f(π, ν) ≥ p.**

This is exact as an information cost. Expected bits are within log₂(W + 1) + 5, by channel simulation.

**Zero error with limited memory (item 5).** Memory fibres B_m replace queries, and
M_G(A; B) = the largest set of transformations that one answer per label in A can absorb:

  **V(λ) = min E log₂(|G| / M_G(A; B))  subject to  M ∈ A,  I(S; A) ≤ λ.**

**How the results line up.**
- The first rows are special cases of the two forms above.
- The dynamic results are proved separately in the same framework and are not consequences of the static group
  theorems: memory under change without evidence, partial observation, and local recovery.
- So are the confidentiality results (§6.7).

| Special case | Exact answer | Where |
|---|---|---|
| One item, permutations, one-way | b ≥ n·c(n, L), c = log₂(n!)/n − log₂(L!)/L | Theorem 6 |
| k items, disclosure λ, any interaction | b ≥ c·F_Q(λ) ≥ c·Φ_Q⁻¹(H(S) − λ) | Theorem 7, geometric law |
| Joint memory, feedback, disclosure | b_opt ~ log₂(1/α)·n·J^{−1/k}, J = min(N, 2^a, 2^ℓ), as J → ∞ | asymptotics |
| Item-level error, no disclosure | n·D₂(p ‖ α) | extension 3 |
| Item-level error with disclosure | n·V_α(p, λ): optimum on two classes, ~ log₂(1/α)·2^{−h₂(f)/f}·2^{−λ/f} | joint theorem |
| Bounded feedback (2^a messages) | design convex hull; strictly worse than disclosure at λ = a | bounded feedback |
| N retained labels | ceiling min(1, NL/n); pattern designs; the two-label formula | finite memory |
| k items, broadcast, no disclosure | −G_k(α)/ln 2 per item | targeted vs broadcast |
| Any group, N labels, a feedback bits, error | convex hull of (encoder, feedback, posteriors) designs | retained-memory section, item 10 |
| Worst case, zero disclosure | ⌈log₂ C⌉, with C the cover number by compatible families | item 11 |
| Partially observed change | Σ log₂ b_j ≤ log₂(L/k), aligned covering count | §6.5 |
| No evidence at all | closed coverings, periodic recovery, cliff | `WARRANT.md` §6, §6.5 |

## 4. Four currencies and their exchange rates

The resources trade against each other, and **the exchange rates are set by geometry, not by counting bits**.

- **Disclosure buys evidence**, at a rate set by the geometry of what might matter.
  - For a full k-set family the rate is 2^{−λ/k}. With anchors the exponent is 1/d, not 1/k.
  - For general families the exact lower bound is c·F_Q, with F_Q a rate–distortion function. It is attained only
    under the stated conditions (diverging, o(n) groups). A clique plus a matching can make
    the simple profile bound wrong by an unbounded factor.
- **Tolerance buys evidence**, at a rate set by how errors may concentrate.
  - With zero error, disclosure halves the evidence per bit (exponent 1).
  - With item-level error p, the exponent is 1/f, f = (p − α)/(1 − α). Error makes disclosure exponentially more
    valuable.
  - In the single-item permutation problem (interior case) the optimal disclosure uses exactly two relevance classes.
    That is a theorem there, not a claim about AI systems in general.
- **Memory cannot be bought back with evidence, when change is independent of what matters.**
  - Success is capped at |∪ C(B_m, k)|/C(n, k), or NL/n for one item, whatever the source sends.
  - Zero error with N labels needs α above a quorum load (k = 2: Naor and Wool), and N ≥ k + 1.
  - At the critical boundary a memory that forgot *which* item mattered must recover a whole block: n·log₂ N instead
    of n·log₂(1/α).
- **Evidence cannot be bought back with memory.** Unobserved change spends an ambiguity budget,
  Σ log₂ b_j ≤ log₂(L/k), that no memory moves. Only evidence repays it, and each bit repays only 1/k bit of
  per-item ambiguity.
- **Capacity is not disclosure.** Being able to send a bits is strictly worse than being allowed to reveal a bits.
  Matching the unrestricted optimum at 1 bit of disclosure (α = 1/2, p = 3/4) needs at least 5 bits of feedback, and
  one feedback bit costs 79% more.

**What sets the rates.** Three geometries enter, and low-order statistics do not determine them:
- **Query geometry.** Φ_Q, F_Q and covering efficiency.
- **Transformation geometry.** Zero-disclosure evidence for one item is Θ(1) for cyclic shifts, Θ(log n) for affine
  maps and Θ(n) for all permutations. Affine maps and all permutations agree on every one- and two-point
  statistic.
- **Locality and horizon.**
  - Local change is free in the interior of the memory threshold and costly on its boundary.
  - With N = k + 1 labels, unobserved local swaps fit exactly when N(n − L) + 2N·h ≤ n (cycle).
  - On any graph, the least memory is a hitting-set condition on expanded missing sets. At critical memory it is a
    packing of regions more than 2h apart (`WARRANT.md`).
  - The horizon a memory survives is set by isoperimetry: Θ(n) on paths, Θ(√log n) on hypercubes, O(1) on
    expanders. Volume alone does not decide it (the Petersen graph).
  - Recovery shows a cliff: Θ(1), then Θ((n/log n)^k), then C(n, k).

## 5. When the order of disclosure matters

**Inside groups, order does not matter.** For a transformation uniform on a group and independent of what matters,
**one relevance message followed by one evidence reply attains the optimal information cost over all interactions**.
The reason: any ν can be produced in one shot by a random left-translate. This is exact as information cost, with
expected bits within a constant at zero error, and within a logarithmic term under error (channel simulation).
Group symmetry is sufficient for this; whether it is necessary is not known.

This now holds with charged initial memory, a hard feedback budget of a bits, several tracked items, and error or
zero error (`LAW.md` §6.6, retained-memory section, item 10).

Three qualifications:
- the bound is on information cost and expected bits, not on worst-case bits. **Under a hard forward-bit budget, query
  first can lose even inside a uniform group:** at 2 bits, two Z₉ queries need disclosure 1 bit query-first but
  5/9 bit with interaction (`LAW.md` §6.6, item 14);
- the relevance side speaks first;
- groups are essential.

**Expected and worst-case are different resources.**
- At zero disclosure the exact worst case is ⌈log₂ C⌉, where C is the least number of compatible transformation
  families covering everything.
- With a cyclic group, the information cost can be 1 bit and the expected cost 2 bits, while the worst case grows as
  log₂ log₂ n (translate covering, Bollobás, Janson and Riordan). A deadline costs more than an average.

**Outside groups, order matters without bound.** When the change is one of several unequal kinds (the block-shuffle
family), the source should first say *what kind of change happened*. The system then says *what matters there*. That
costs 2 bits for d = 2. Every two-message protocol in which the system speaks first needs about √m bits at the
same disclosure. The theorem compares those two-message protocols; it does not bound every protocol that merely
opens with the system.

For arbitrary joint priors the exact answer is an alternating convexification of the two posteriors (Ma and Ishwar's
method).

## 6. The principle, restated with its boundaries

> **What a transformation must preserve is the ability to make one tolerated response serve everything still
> possible. The two parties pay for it in posterior divergence: each must move its own side only as far as its
> counterpart cannot know.**

Its consequences, each a proved theorem:
1. **Answers are not capabilities.**
   - What must be kept is the feasible-set covering, closed under change (`LAW.md` §2).
   - Its value depends on foresight, which change can collapse (`LAW.md` §5, Theorems 2–3).
   - Today's answers do not certify tomorrow's capability (`WARRANT.md` §7).
2. **Forget along the grain of coming change.** Aligned forgetting is free (§6.5).
3. **Some losses are irreversible, under independence.** When change is independent of what matters, no evidence
   repays lost memory, and no memory repays unobserved change.
   - With dependence the first fails. Take an item i uniform in Z₃ and let the change be the shift by i. One memory
     label is enough, because revealing the shift reveals the item: the answer is 2i mod 3.
4. **Others' distinctions count.**
   - Protecting someone's right to correct, without learning what they will correct, costs as much as keeping
     everything (§6.6, extension 5).
   - Compressing to what the task needs can destroy the ability to keep others' distinctions private. What must also
     survive is the posterior type (§6.7).
5. **Geometry, not quantity.** Equal bits of ambiguity give different competence (§6.5, item 4). The same disclosure
   buys different amounts in different query families, and the same statistics allow different evidence costs.

**Simpler laws that are false** (each with its counterexample; preserve them):

| Proposed law | Status |
|---|---|
| Disclosure exponent 1/k for k tracked items | false: anchors give 1/d |
| The geometric profile Φ_Q is sharp | false: clique plus matching, unbounded factor |
| Error buys only an additive constant | false for item-level error: rate D₂(p ‖ α) |
| Error and disclosure separate: 2^{−λ}·D₂ | false: two-class optimum, exponent 1/f |
| Feedback bits equal disclosure bits | false: strict gap at λ = a |
| Pairwise transformation statistics set the cost | false: affine maps vs all permutations |
| One relevance message, then one reply, is always optimal | false outside groups |
| Task-sufficient compression is privacy-sufficient | false: selector, gap of d bits against below 1 |
| Ambiguity bits measure competence | false: support, not entropy |
| A distinction is discardable if some feasible group holds both worlds | false: the four-world example |
| A naive chain multiplies set sizes under hidden change | false: aligned forgetting |
| Group symmetry makes query first optimal under a hard bit budget | false: two Z₉ queries, 1 bit against 5/9 |
| A locally feasible pair can be forgotten by some optimal memory | false: acceptance sets {0,1}, {0,2}, {1,3} |

**Not claimed:**
- a universal law of intelligence;
- results for query-dependent transformations outside the general recursion;
- results for worst-case fixed-length messages, computational cost, noisy observation of change, or several items
  with error under limited feedback and memory together.

## 7. What is classical, and what is specific here

**Classical** (cite; do not claim):
- rectangle properties and information complexity;
- the Brégman–Minc permanent bound;
- covering designs (Rödl);
- rate–distortion, the information bottleneck and the privacy funnel;
- weakly private information retrieval, which contains the one-item zero-error disclosure trade-off and its
  rate–distortion formulation;
- rate–distortion–leakage for retrieval;
- hypergraph and graph entropy;
- quorum-system loads, intersecting families and fractional matching;
- channel simulation (Harsha et al.; Li and El Gamal);
- Ma and Ishwar's interactive convexification;
- Gács–Körner common information and minimal sufficient statistics;
- minimum closed covers;
- certain answers and abstract interpretation (`WARRANT.md`, Theorem A).

**Specific here** (candidates, priority unsettled):
- the operational assembly of these tools into one theory of warranted competence under change;
- the permutation-list constants c(n, L) and −G_k(α);
- the geometric law and its counterexamples;
- the joint disclosure–error theorem, two-class optimality, the 1/f exponent and its constant;
- bounded feedback, the capacity–disclosure gap, and finite-memory designs;
- the competence ceilings and critical boundary costs;
- the ambiguity budget, aligned forgetting and the evidence repayment rate;
- the local-horizon laws;
- the order-of-disclosure separation outside groups;
- the privacy-preserving compression results.

## 8. What would test it

**The theorems are mathematics about stated models. What follows are hypotheses about real AI systems that the
theorems motivate. They are not consequences of them, and each needs its own experiment.**
1. **Qualifier loss.** Summaries that drop marked, default-bearing qualifiers cause silent errors, and marking them
   costs a constant per distinction. This is tested by `contradish audit` and `foresee`, and preregistered in
   `docs/PREREGISTRATION_warrant.md`.
2. **Aligned forgetting.** Memory compressed along the grain of the next unobserved change loses less competence
   than memory compressed against it, at equal size.
3. **Order of disclosure.** When change is heterogeneous (one of several unequal kinds), asking "what changed?" before
   saying "what matters" needs less evidence than the reverse.
4. **Concentrated relevance.** When some error is tolerated, the best way to share relevance with a helper is two
   classes ("likely" and "the rest"), not a graded ranking.

## 9. Open problems

1. A general law for transformations that are neither uniform on a group nor independent of the query, beyond the
   recursion.
2. Several tracked items with error under joint limits on memory, feedback and disclosure, beyond uniform independent
   groups. For uniform independent groups the information cost is solved (`LAW.md` §6.6, item 10).
3. Closed forms for worst-case (fixed-length) costs with positive disclosure. The zero-disclosure case is solved
   (⌈log₂ C⌉), and exact finite recursions exist for query first and for any interaction (`LAW.md` §6.6, item 15).
4. Which finite feedback alphabets reach the disclosure curve.
5. Memory that must stay bounded during communication, not only at retention.
6. The equality fractions for general N, and the quorum thresholds for k ≥ 3.
7. Local change on general graphs is now characterized exactly, as a transversal or packing condition, with
   isoperimetric horizon bounds. Still open: closed forms beyond paths, cycles and hypercubes, and the case
   N > k + 1 in usable form.
8. Noisy observation of change, and computational cost.

Sources for every statement: `LAW.md` (§§2–6.7) and `WARRANT.md` (§§2–6.6), with their reference solvers
`capability_law.py`, `ambiguity_law.py`, `evidence_law.py` and `verify_warrant.py`.
