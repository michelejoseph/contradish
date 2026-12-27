# The distinctions underneath: why familiar scalar measures do not determine preservation

contradish research note, 26 December 2026. Open. A companion to `SYNTHESIS.md`. `FOUNDATION.md` reduces these
eleven to five independent distinctions. Every separation cited here is
proved or computed in `LAW.md` or `WARRANT.md`; this note only organizes them.

## The thesis

**Familiar scalar information measures do not individually determine operational preservation cost.** Among them:
entropy, mutual information, bits retained, volume, the number of tracked items, and low-order statistics of the
change.

(Correction, 26 December 2026: an earlier version said that no scalar measures preservation. That was too strong. The
exact costs in `LAW.md` are themselves scalars: covering numbers and optimized divergences. They are computed from
the structure, not read off any familiar total.)

The work produced dozens of results and refuted more than a dozen simpler laws. Underneath them sits a short list
of distinctions. Each one is a pair of things that look like the same quantity, and a theorem shows that they come
apart. Every simpler law we refuted conflated the two sides of one of these pairs.

A distinction counts here only if three things hold:
1. a proved separation shows the two sides differ, by a stated amount;
2. the distinction governs a recognizable family of results;
3. the conditions under which it collapses (stops mattering) are known.

There are eleven. Five concern **who knows what**, three concern **what success means**, and three concern **how cost
is measured**.

---

## A. Who knows what

### 1. What matters vs what happened

Relevance (the query S) against change (the transformation G).
- The keeper knows the first and the source knows the second.
- Every cost lives on one side or the other: disclosure moves the source's view of S, evidence moves the keeper's
  view of G.
- With independent inputs, the two posteriors stay independent throughout any interaction (the rectangle property).
- **Separation.** The two do not substitute for each other. Disclosure buys evidence only at rates set by geometry,
  for example 2^{−λ/k} for full k-set families. Neither resource can replace the other.
- **Governs:** every evidence–disclosure law (`LAW.md` §6.6).

### 2. Holding vs obtaining

What the keeper retains (memory) against what it can be told later (evidence).
- **Separation, two ways, under independence:**
  - no evidence repays lost memory: success is capped at N·L/n for one item, and at the covered fraction of k-sets
    in general;
  - no memory repays unobserved change: the ambiguity budget Σ log₂ b_j ≤ log₂(L/k) holds with unlimited memory.
- **Collapses** when change depends on what matters. With a shift by i of an item i uniform in Z₃, one memory label
  suffices, because revealing the change reveals the item.

### 3. Observed vs unobserved change

Whether the keeper sees the transformation itself.
- **Separation:**
  - adjacent swaps: observed, 8 states at (7,2,4), h = 1; unobserved, the h-neighbourhood law;
  - partial observation: the ambiguity budget, plus the aligned-forgetting count.
- **Knowing when evidence arrives** is a separate bit of the same kind: 6 states with a phase clock against 12
  without, at (6,2,4,1).

### 4. Mine vs others'

The keeper's own decisions against distinctions others must later draw, correct or keep private.
- **Separation:**
  - letting an independent party correct any item, without disclosure, costs n·c(n, L): as much as keeping
    everything;
  - compressing to exactly the task costs d extra bits to keep the option of privacy, where the full-state cost is
    below 1 bit (the selector).
- **Governs:** `WARRANT.md` §6.6 ("others' distinctions"), `LAW.md` §6.6 extension 5, and §6.7.

### 5. Marked vs silent absence

Whether ignorance is represented at all.
- The whole quantitative theory works with *lists of candidates*, which are ignorance made explicit.
- Silent loss is the other side: an output that is a well-formed record of a different state.
- **Separation.**
  - Silent loss needs no compression.
  - One marker per distinction removes it, whatever the value's entropy.
  - No audit of the output alone can detect it pointwise.
- **Governs:** `WARRANT.md` §§2–5, and the contradish tools (`audit`, `foresee`).

## B. What success means

### 6. For every case vs on average

Guarantee against expectation.
- Under a guarantee, costs are combinatorial: covering numbers, supports, log-cardinalities.
- On average, costs are information: divergences.
- **Separation:**
  - all-item block error buys an additive constant, while error on the queried item changes the rate to D₂(p ‖ α);
  - the disclosure exponent is 1 at zero error and 1/f with error;
  - the information cost is 1 bit and expected bits are at most 2, but worst-case bits grow as log₂ log₂ n;
  - equal ambiguity *bits* give different competence, because support and entropy differ.
- **Governs:** the zero-error and error-tolerant halves of every theorem.

### 7. Exact vs tolerant

A requirement with one right answer against one that accepts several.
- **Separation.** Exact requirements give a unique minimal memory, computable in polynomial time (Myhill–Nerode).
  Tolerant ones give coverings that are not unique and are NP-hard to optimize (`LAW.md` §6, Theorem 4).
- **Soundness without usefulness is free.** One state suffices if abstaining is allowed, so every non-trivial cost
  comes from the precision L.

### 8. Slack vs criticality

The interior of a threshold against its boundary.
- In the interior, behaviour is robust and continuous. On the boundary it becomes rigid and discrete.
- **Separation:**
  - with slack, local change of horizon o(n) costs no extra memory; at the critical boundary N(n − L) = n, a single
    observed swap forces more;
  - unlimited-memory performance with N labels is attainable only at a finite set of rational α, the values of binary
    games with N rows;
  - optimal disclosures sit on exactly two classes, with both constraints tight.

## C. How cost is measured

### 9. Now vs after change

Keeping today's answers against keeping the ability to answer later.
- **Separation:**
  - foresight is worth 1.91 bits before change and 0 after one rotation (`LAW.md` §5);
  - recovery has a cliff: Θ(1), then Θ((n/log n)^k), then C(n, k);
  - the horizon a memory survives is Θ(n) on paths, Θ(√log n) on hypercubes and O(1) on expanders.
- **Forgetting along the grain of the coming change is free; forgetting against it is not** (aligned forgetting).

### 10. Content vs carrier

What is learned against what is transmitted, and how it is transmitted.
- **Separation:**
  - being able to send a feedback bits is strictly worse than being allowed to disclose a bits; one bit costs 79%
    more, and at least 5 bits are needed to match 1 bit of disclosure;
  - information cost against bits: exact against within a constant, or within a logarithm under error;
  - information against computation: deciding critical memory on a graph is NP-complete (2-packing).

### 11. Totals vs arrangement

How much against how it is arranged. Each familiar scalar summary, taken alone, underdetermines the cost: bits,
volume, cardinality,
marginals, pairwise statistics, the number of items.
- **The reason is simultaneity.** One tolerated response must serve several possibilities at once, so joint
  structure matters.
- **Separation:**
  - k tracked items give exponent 1/d, not 1/k (anchors);
  - the local count M_Q underestimates without bound (clique plus matching);
  - volume admits two balls in the Petersen graph, but the geometry does not;
  - affine maps and all permutations share all one- and two-point statistics, yet cost Θ(log n) against Θ(n);
  - group order does not order costs (7, 14, 21 states for PSL(3,2), D₇, S₇);
  - pairwise mergeable worlds need not be jointly mergeable (the four-world example);
  - a common list for k items costs −G_k(α)/ln 2 per item, not log₂(1/α).

---

## When distinctions collapse

Some distinctions are always real. Others vanish under a symmetry, an independence or a limit.

| Distinction | Collapses when | Result |
|---|---|---|
| Order of disclosure (1 vs 2 interleaved) | change is uniform on a group, independent of relevance, **for information cost** | one relevance message, then one reply, is optimal, with charged memory, bounded feedback, several items and error. Not under a hard bit budget: two Z₉ queries need 1 bit query-first against 5/9 with interaction |
| Interaction vs one-way | zero disclosure, independent priors | one-way attains h_Q(supp P) |
| Local vs global change | infinite horizon | closure under generators equals closure under the group (Theorem C1) |
| Holding vs obtaining | never under independence; collapses with dependence | the Z₃ shift example |
| Deterministic vs stochastic compression | at the full-state endpoint | the same criterion: keep the posterior type |
| For all vs on average | in general, never | log₂ log₂ n worst-case bits against 1 bit of information. The query grows and L/n → 1, so this is not a fixed-precision theorem |

## Every refuted law was a conflation

| Refuted law | Conflated | Distinction |
|---|---|---|
| Disclosure exponent is 1/k | number of items with degrees of freedom | 11 |
| The geometric profile Φ_Q is sharp | local count with joint law | 11 |
| Error buys only a constant | block error with item error | 6 |
| Error and disclosure separate | per-item tolerance with its concentration | 6, 11 |
| Feedback bits equal disclosure | carrier with content | 10 |
| Pairwise statistics set the cost | low-order totals with the whole family | 11 |
| One relevance message is always optimal | symmetric with asymmetric change | 1 (collapse condition) |
| Task-sufficient means privacy-sufficient | own with others' distinctions | 4 |
| Ambiguity bits measure competence | entropy with support | 6, 11 |
| Some feasible group holding both worlds makes a distinction discardable | pairwise with joint mergeability | 11 |
| Hidden change multiplies set sizes (naive chain) | forgetting with or against the grain | 9 |
| Lost memory is never recoverable | independent with dependent change | 2 |
| Volume decides local recovery | volume with geometry | 11 |
| Expected and worst-case costs coincide | average with guarantee | 6 |
| Keeping answers keeps capabilities | now with after change | 9 |
| Group symmetry gives query-first optimality under hard budgets | expected (information) with guaranteed (worst-case) cost | 6 |
| A locally feasible pair can be forgotten by some optimal memory | pairwise with joint (the global cover) | 11 |

**This is the strongest evidence that the list is right.** Every failure of a simpler formulation came from
collapsing one of these pairs. The list is still not proved complete: the next refutation might add a twelfth.

## What this suggests testing in real systems

These are hypotheses about AI systems, not consequences of the theorems. Each distinction predicts that two
quantities practitioners usually treat as one will come apart.
1. **Marked vs silent (5).** Summaries that drop default-bearing qualifiers cause errors that output-only checks miss.
   Preregistered in `docs/PREREGISTRATION_warrant.md`.
2. **Holding vs obtaining (2).** A memory compressed below a threshold cannot be rescued by retrieval at answer time,
   unless what was retrieved is correlated with what mattered.
3. **Now vs after (9).** A summary scored by today's QA can preserve answers while losing the ability to answer after
   an update.
4. **Mine vs others' (4).** Compressing for the user's task can destroy what an auditor or the data subject would
   need.
5. **For all vs on average (6).** Average accuracy after compression can hide unbounded worst-case loss on a few
   obligations.
