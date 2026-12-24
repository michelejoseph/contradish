# Attempting new mathematics: failure-generated primitives and an open-ended discovery environment

Confidential. Offline, with no model calls and no paid calls. 23–24 December 2026. Code:
- `probe/` for the failure-signature control;
- `mathenv/env.py` and `mathenv/envq.py` for the discovery environment.

Results are in `probe/results/` and `mathenv/results/`.

**What came out, in one paragraph.** The environment was given no target. It produced:
- one candidate new lemma with a checkable proof, the *conditional twin switch*;
- a set of exact equivalences it proves (for all sizes) between 2D local-constraint systems on four letters;
- five further equivalences it can prove only for heights up to 4, with modular evidence to height 7, which no mechanism here explains.

The twin switch is elementary, and related devices are classical: twin reduction for homomorphism counts, Godsil–McKay switching, state splitting. I found it in none of the literature I searched. That is not proof that it is new.

Everything on three letters was a rediscovery. Neither the environment nor I has shown a computational mechanism superior to established ones. The specific discovery step (deriving the twin-switch criterion from the structure of an unexplained coincidence) was done by me reading the failure. The environment found the anomaly, then checked and applied the criterion automatically.

---

## 1. Control: what the structure of a failure reveals about the missing primitive

**Setup.**
- States: Z₃^K. The learner holds only `eq`.
- Each task uses a concept from a family the learner lacks: sum2, diff2, and2, or2, prod2, sum3, thr3 or sum4.
- The *failure signature* consists of two things, both found by membership queries:
  - the attributes that matter, found by a junta search;
  - the outcome table over those attributes, probed on two backgrounds.

**Information content** (exact, uniform prior over families and members): of the 3 bits of uncertainty about which family is needed, the signature reveals 2.95. Arity alone reveals 1.30.
- MAP identification of the family from the signature alone is correct 98.6% of the time.
- One alias remains: prod2 with value 0 is the same function as or2 with (0, 0).
- With a catch-all family of all two-attribute tables added, the signature reveals 3.09 of 3.17 bits.

**Identification at equal budgets** (400 queries; 12 seeds × 7 families, at K = 8, 16 and 24 attributes):

| Method | Success | Queries | Family fits |
|---|---|---|---|
| failure-guided (fit families on the probed table only) | 0.96–1.00 | ≈100 | 2.5, flat in K |
| meta-search over all families and attribute sets | 0.94–0.99 | ≈36–43 | 123 at K = 8, about 2,000 at K = 24 |

At K = 24, meta-search took 1,936 fits in grammar order and 3,311 in random order.

- Failure-guided search saves compute (fits) by a factor of about 800 at K = 24. It spends about 2.5 times the queries, mostly to certify that no other attribute matters.
- This is junta learning with membership queries ([Mossel, O'Donnell and Servedio](https://www.cs.columbia.edu/%7Erocco/papers/stoc03juntas.html)) followed by model selection. It is not new.

**Primitives generated directly, not chosen from a meta-grammar.** When the hidden function was outside every family (a random two-attribute table), the probed table itself became the new primitive, abstracted over which two attributes it binds. This happened in 20 of 20 seeds.
- On later tasks using the same function on other attributes, the invented primitive cut queries from 86 to 38 (success 0.99).
- On incompressible later tasks (a fresh random function each time) it was almost never reused (1%), and trying it first cost extra queries (130 against 83). So a description-length test correctly rejects keeping it.
- This is the sense in which failures *generate* primitives here. It reduces to junta learning plus DreamCoder-style abstraction over bindings.

**Where failure structure is the wrong lens.**

| Case | Failure-guided | Baseline (grammar given) |
|---|---|---|
| arity 4 | succeeds, 239 queries | 32 queries |
| arity 5 or a global sum over all 8 attributes | fails: probe tables cost 3^a | succeeds |
| a composite (missing primitive XOR an expressible one) | 0, rising to 1.0 when the expressible factor is peeled first | — |
| noise 0.05 | 0.50 with 3-vote majorities | collapses to 0.10 |

Failures carry much information about *local* missing primitives and little that is cheap about global ones.

---

## 2. The discovery environment

**Objects.** Words over q letters, and m × n arrays over q letters.
- A *law* is any set F of forbidden ordered pairs: no letter a is followed by b to its right or below it.
- Every law is enumerated. For q = 3 that is 2⁹ = 512 laws (74 orbits under letter permutations and 180° rotation). For q = 4 it is 2¹⁶ = 65,536 laws (1,740 orbits).
- Nobody chose a target.

An array avoiding F is a homomorphism from the right/down-oriented grid into the looped digraph of allowed pairs. The counts are therefore homomorphism counts, and equal counts on every grid are *homomorphism indistinguishability over oriented grids*. That framework is established ([Seppelt's thesis](https://publications.rwth-aachen.de/record/998785/files/998785.pdf); [Roberson's closure notion](https://arxiv.org/pdf/2610.07927)). For example, indistinguishability over planar graphs is quantum isomorphism ([Neuen and Seppelt 2026](https://drops.dagstuhl.de/storage/00lipics/lipics-vol380-lics2026/LIPIcs.LICS.2026.75/LIPIcs.LICS.2026.75.pdf)). I found no study of grids specifically.

**Pipeline**, with every step automatic except where marked:
1. **Generate and count.** Counts for heights m ≤ 4 or 6 and widths n ≤ 12 or 14 come from column transfer matrices, exact or modulo two primes.
2. **Regularities.** Laws in different symmetry orbits with identical count tables.
3. **Counterexample search.** Larger heights break accidental coincidences. Torus counts and counts of small non-grid patterns separate the rest.
4. **Explanation ladder.** Each rung is a checkable certificate valid for every size:
   - letter permutation and rotation;
   - periodic relabeling with period 2, 3 or 4 (a constraint search);
   - two-block sliding codes;
   - the twin switch.
   Proofs per height use the Cayley–Hamilton order bound: equal on the first d₁ + d₂ + 2 terms implies equal for every n.
5. **Representation revision.** A coincidence no rung explains is a failure. Its structure is inspected, and a new rung is added if one can be stated and checked.

## 3. Three letters: all rediscovery

**Counts.** 46 classes of word counts and 57 classes of array tables. Eight array classes join several orbits.

**Explained by periodic relabelings.** Among them is the period-3 map x ↦ x + (i + j) mod 3. It sends proper 3-colourings ("no neighbour equals itself") to "no neighbour equals itself + 1": the standard height-function trick.

**The rest are frozen laws** with polynomial or constant counts. The closed forms were found by fitting (the symbolic-regression or guessing step):

| Laws | Count |
|---|---|
| 47 and 110 | C(m+n, m) + 1 |
| 39 and 46 | 2·C(m+n, m) − 1 |
| others | m + n + 1, or constants |

I proved the first two by hand: the valid arrays are monotone staircase regions. 2·C(m+n, m) − 1 is fitted, not proved.

## 4. Four letters

**Coincidences.**
- 1,740 orbits fall into 1,412 count classes. 160 classes join several orbits, every one confirmed at heights 5 and 6.
- Periodic relabelings explain 108 merges. Period 4 resolves, among others, proper 4-colourings against "neighbour ≠ cell + c" for c = 1 and 2.
- After periods up to 3, 111 groups have unexplained parts; after period 4, 109. Eight of the 109 involve only laws in which every letter can recur, i.e. a strongly connected allowed digraph.
- After the twin switch (below), 84 remain, 5 of them strongly connected.

**The anomaly.** Three of those eight pairs (813/4457, 828/4458, 829/4459) agree on every rectangle (proved for heights ≤ 4, two-prime evidence to height 7) and on every torus tested. No letter map, periodic relabeling or two-block code connects them. The failure's structure was visible in the allowed matrices: law 813 has in-twins {2, 3}, and law 4457 has out-twins {2, 3}.

### The conditional twin switch (candidate new lemma)

**Statement.**
- Let H and H′ be looped digraphs on the same letters, and let t₁, t₂ be out-twins in both, with the same out-neighbourhoods in H and H′.
- Suppose H and H′ agree on every arc not ending in {t₁, t₂}, and the merged model (t₁, t₂ → Y) is the same for both.
- For each cell type, let w(·) be the number of twins t whose in-neighbourhood contains every predecessor present. The types are:
  - no predecessor;
  - one predecessor (left or above);
  - two predecessors (left p, above q) such that some letter d of the merged model has d → q and d → p.
- If w_H = w_H′ on all these types, then H and H′ admit the same number of homomorphisms from every oriented m × n rectangle and every oriented m × n torus.

**Proof.** Sum over merged configurations.
- Given a merged configuration, the twin identity at each Y-cell can be chosen independently: twins have identical successors, so the choice constrains only that cell's own incoming arcs. The cell contributes w(its predecessors).
- A cell with both a left and an upper neighbour has a diagonal neighbour d, which satisfies d → q and d → p in the merged model. So its type is among those listed, where the weights agree.
- Boundary cells have one or no predecessor. On a torus every cell has both predecessors and a diagonal. ∎

**What it does.**
- It explains 67 coincidences, including all three torus-equivalent anomalies. For each of those three, the switch is applied after a 180° rotation.
- **Soundness test:** I tried all 32,634 in-edge redistributions between out-twins of every orbit. The criterion accepted 285, and all 285 have equal count tables (0 mismatches).
- **The 2D feature:** the weights may differ on predecessor pairs (p, q) that have no common diagonal predecessor. That is why the equivalence holds on grids but not in general.

**Corollary: grid-indistinguishable but not planar-indistinguishable digraphs.** Laws 813 and 4457 are 4-vertex looped digraphs. They are not isomorphic, even up to reversal, and they are homomorphism-indistinguishable over all oriented rectangles and tori. Yet they differ on 3-vertex planar patterns:

| Pattern | 813 | 4457 |
|---|---|---|
| in-star | 26 | 28 |
| out-star | 30 | 26 |
| transitive triangle | 19 | 17 |

So, at least for looped digraphs and on all oriented grids, indistinguishability over grids is strictly weaker than over planar orientations, with witnesses on 4 vertices.

### Still unexplained: five candidate theorems

These pairs have strongly connected laws and equal counts on rectangles: proved for every width at heights ≤ 4, with two-prime evidence to height 7. They have *different* torus counts, so they are not conjugate (periodic-point counts are a conjugacy invariant) and no local bijection explains them. Whatever makes their rectangle counts equal must come from the boundary, globally. Small patterns separate them: transitive triangle, directed 3-cycle, and for 5605/6120 also the stars.

| Pair | Law 1 | Law 2 |
|---|---|---|
| 941 / 956 | 00 02 03 11 13 20 21 | 02 03 10 11 13 20 21 |
| 5605 / 6120 | 00 02 11 12 13 20 22 30 | 03 11 12 13 20 21 22 30 |
| 6057 / 6058 | 00 03 11 13 20 21 22 30 | 01 03 11 13 20 21 22 30 |
| 6630 / 7350 | 01 02 11 12 13 20 23 30 | 01 02 10 11 13 22 23 30 |
| 15469 / 15484 | 00 02 03 11 12 22 23 30 31 | 02 03 10 11 12 22 23 30 31 |

**Conjecture.** Each pair has equal counts on every m × n rectangle. It is proved here only for m ≤ 4, with modular evidence for m ≤ 7.

The remaining 79 unexplained groups contain laws with boundary-only or transient letters. Their counts plausibly decompose, but nothing here proves that.

## 5. Rediscovery or discovery

| Item | Verdict |
|---|---|
| Frozen staircase formulas, the 3-colouring gauge, the 4-colouring gauges, junta-based identification | Rediscovery: standard |
| Twin reduction (merging twins into weights) | Classical (Lovász); the device the lemma builds on |
| The conditional twin switch with the diagonal-realizability condition | Not found in my searches of homomorphism indistinguishability, 2D subshifts and twin switching. Elementary, could be folklore. Would need an expert's check |
| The specific 4-letter grid equivalences | Not found by web search. **OEIS could not be checked**: its search pages are blocked to my fetch tool by robots.txt. A manual OEIS search of the sequences in `mathenv/results/q4_sequences.json` is the first step before any claim |
| The five rectangle-only equivalences | Open, and the most interesting: no mechanism here explains them |

**A demonstrably superior mechanism: not shown.** On the comparisons the user asked for:
- **Coincidence detection** is what sequence-matching tools do (Superseeker, OEIS).
- **The closed forms** came from fitting, which is what symbolic regression and guessing do.
- **The proofs** use standard computational algebra.
- **The explanation ladder** is program synthesis over transformation classes.
- **No head-to-head benchmark** against Graffiti, HR, PySR, FunSearch or the Ramanujan Machine was run. None is installed, and they solve different tasks.

The one step that produced something possibly new was the *representation revision* (adding the twin switch), and it came from my reading of the failure, not from an automated generator.

## 6. What would turn this into a result

1. Search OEIS by hand for the sequences, and ask an expert in homomorphism indistinguishability or 2D symbolic dynamics whether the twin switch is known.
2. Prove or refute the five rectangle-only conjectures for all heights. A boundary-transfer argument is the likely route.
3. Run q = 5: 2²⁵ laws, about 140,000 orbits. Measure whether the ladder with the twin switch leaves a residue, and automate the step I did by hand: proposing switch-like criteria from twin structure in failures.
4. Characterize the closure: which patterns does grid indistinguishability determine?
