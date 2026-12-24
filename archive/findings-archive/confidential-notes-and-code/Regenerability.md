# Regenerability: what must be preserved, and what can be regenerated independently

CONFIDENTIAL. Local and unpushed. 2026-12-23. No model was called; no paid service was used. The tier 1 collection
was not touched. Code: `confidential/regen/` (standard library, plus `dd` for the symbolic baseline only).

## Summary

1. **History, time and control are one property.** Each is a failure of *independent attainability within a
   budget*. Formally, each is a condition whose cheapest derivation, using only rules the corrected party does not
   control, exceeds the budget. History is an infinite cost, time is a cost above the window, and control is a
   finite cost that exists only through the interested party's own rules. (Proposition 1.)
2. **There is a precise, demand-free mechanism, and it is exact when costs compose by maximum.** Take time with
   independent regenerators working in parallel. The gate that admits a step only if every condition stays
   regenerable within the budget, even after every fragile condition is lost, is exactly the maximally permissive
   safe gate for *every* demand. It needs no list of demands and is computed by Knuth's generalisation of
   Dijkstra. (Theorem A.)
   - It agrees with an exhaustive game on all 40,016 states of 160 random instances across four structural
     families.
   - Applied to the earlier hand-built model, it recovers the hand-chosen protected set exactly.
3. **The mechanism fails as an exact method when costs are additive and shared** (money, one challenger's effort).
   Even one condition is then NP-complete, and per-condition costs are not a sufficient statistic. The
   per-condition test stays sound but conservative: 0 false admits in 18,504 pairs, 222 safe pairs refused (1.5%).
   (Theorem B.)
4. **Intelligent transformations can preserve existence while raising cost.**
   - A gate that checks existence lets a ladder of individually harmless steps raise a cost from 2 to 12 against a
     budget of 3.
   - A gate that bounds each step's increase admits the same ladder.
   - Only an absolute budget check prevents it. (Theorem C.)
   - In random instances, an authority maximising removals under an existence gate left some condition above
     budget in 7 of 225.
5. **The computational advantage I reported earlier came from a weak baseline.** Against strong baselines it
   narrows to a structural one. The table is in section 5.
   - **Symbolic precompute (BDD):** each decision is faster once the BDD is built, and building it is cheap on easy
     structure. It failed to finish within 60 s in 15 of 32 stress cases (larger fan-in, budget or n), while per-state
     Knuth took 0.2 to 3.5 ms in every case.
   - **Incremental maintenance:** 2 to 3 times faster than recomputing, as expected (Ramalingam and Reps 1996).
   - **Demand enumeration:** given the cost table, it costs the same as the mechanism, because max-composition
     makes the demands trivial once the table exists.
6. **What the substitution really buys, and what it costs.** It removes the need to foresee demands: a wrong
   demand list made a demand-based gate unsafe in 9.7% and 35.3% of cases, and the demand-free gate in 0%. It does
   not remove the need to know the generators:
   - an over-optimistic belief about generators makes both gates equally unsafe (18% at 10% fake generators, 51%
     at 30%);
   - robustness to the failure of any one generator restores safety at a large cost in capability.
7. **Novelty, honestly.**
   - The algorithms are known: Knuth 1977; AND/OR scheduling (Möhring, Skutella and Stork 2004); Datalog provenance
     over absorptive semirings (Ramusat, Maniu and Senellart 2021); incremental maintenance (Ramalingam and Reps
     1996).
   - The hardness facts are known: set cover; most-vital arcs, as reported by Israeli and Wood 2002.
   - What may be new is the use as an accountability gate: the statement that a demand-free exact gate exists
     exactly where costs compose by maximum, the characterisation of failure when they do not, and the
     measurements.
   - I could not read Knuth 1977, Gallo et al. 1993, Möhring et al. 2004 or the viability-theory sources in full
     (section 8).

## 1. One property: independently attainable regeneration

**Setting.**
- **Conditions V.** Record custody, retained evidence, a reviewer, standing, observation capacity, resources,
  and so on.
- **Regeneration rules.** A rule (P, c, w, owner) says: whoever holds every condition in P can produce c at cost w.
  The owner is *independent*, or *interested* when the rule runs through the corrected party.
- **Fragile conditions U.** These can be lost by events nobody chooses.
- **Budget b.** Each step of the authority (removing a condition) is legitimate.
- **Demands.** A demand D ⊆ V (what some challenge needs, unknown in advance) can arrive at any time. The authority
  is then stayed, and challengers regenerate D with independent rules only.

**Resource-relative recoverability.** For a cost algebra K, τ^K_S(c) is the least cost at which challengers can
produce c from S using independent rules. D is recoverable from S within b iff the K-cost of producing all of D is
at most b.

**Proposition 1 (unification; definitional, but it is the point).** The three failure points of the earlier note,
and the other resource limits, are values of one quantity:

| Earlier name | In this account |
|---|---|
| **history** (evidence of earlier acts) | no independent rule concludes c, so τ(c) = ∞ for every S without c |
| **time** (founding slower than harm) | τ^time(c) > the window |
| **control** (an input run by the corrected party) | τ over all rules is finite, and τ over independent rules is not, or exceeds b |
| **standing** | a prerequisite condition that no independent rule concludes |
| **material, computational** | further cost coordinates, or prerequisites (resources, the means to verify) |

A possibility can therefore still exist (finite τ over all rules), or even be independently attainable at some
cost (finite τ over independent rules), and yet be practically inaccessible (τ > b).

## 2. Theorem A: exact, demand-free, polynomial (time, parallel)

**Cost algebra "time".** Unlimited independent regenerators work in parallel: τ(c) = 0 if c is held; otherwise
τ(c) is the minimum, over independent rules, of w plus the maximum τ of the rule's prerequisites. D is ready at
the maximum of τ over its conditions.

**Theorem A.** Let G admit a removal leading to S' iff max over c of τ applied to (S' minus U) is at most b. Then:

- **(i) Safety.** From every state reachable under G, by admitted removals and by any losses of fragile conditions,
  every demand D ⊆ V is recoverable within b.
- **(ii) Maximal permissiveness.** G refuses a removal only if some demand would then fail from some reachable
  state.
- **(iii) Complexity.** Each decision costs one run of Knuth's algorithm, O(R log |V|), where R is the total size
  of the rules.

**Proof.**
- τ is monotone: holding more never raises a cost, since the rules are Horn.
- Fragile losses only shrink S. The worst case is therefore S minus U, and S minus U is unchanged by such losses,
  so the criterion is closed under them.
- With max-composition, D is recoverable iff each condition in D is. The singletons are among the demands, so
  "every demand" is equivalent to "every condition".
- The authority's steps are the only other transitions, and G checks each against the exact criterion, giving (i)
  and (ii).
- (iii) is Knuth 1977, since w + max is a superior function.

**Checked independently.**
- **Against simulation.** τ from Knuth's algorithm equals a discrete-time simulation of parallel challengers
  (rules start as soon as their prerequisites are present) in 2,000 of 2,000 random cases.
- **Against the exhaustive game.** The criterion agrees with the greatest safe set computed over every state
  and *every demand* in all 40,016 states of 160 instances, across four families (random, layered, cyclic, hub).
- **Single conditions suffice.** The safe set computed for single conditions equals the one for every demand in
  160 of 160 instances.

**Automatic distinction of what to preserve directly.** `must_preserve(S)` returns the conditions whose removal
breaks the criterion. It is computed from the rules alone. On the earlier exhaustive model, encoded as rules (what
challengers can do there and nothing else), it returns {H, R, E, K, N, X}: exactly the set I had chosen by hand,
for every budget from 3 upward. Below 3, nothing suffices: founding a corrector and renewing its term take longer.

**Sufficient statistic.** Under the time algebra, the vector τ_{S∖U} is a sufficient statistic for recoverability:
it decides every pair (D, b). That is why no demand needs to be enumerated.

## 3. Theorem B: where it fails (shared additive cost)

**Cost algebra "sum".** One shared budget (money, or one challenger's sequential effort). The cost of D is the
cheapest set of rule firings producing all of D, each firing paid once.

**Theorem B.** Deciding whether one condition c satisfies τ^sum(c) ≤ b is NP-complete.

**Proof.** Reduce from set cover. For each set j, a rule produces s_j from nothing at cost 1. For each element e and
each set j containing e, a rule produces e from s_j at cost 0. One rule produces c from all the elements at cost 0.
The shared cost of c equals the size of the minimum cover.

So no polynomial demand-free criterion is exact unless P = NP. It also follows that **per-condition values are not
sufficient**: a witness pair has singles costing 3 and 3 and a pair costing 5, strictly between their maximum and
their sum.

**The sound substitute.** Per-condition tree costs (Knuth with w + sum: shared prerequisites paid again) bound the
shared cost from above. Admitting D when the sum of its conditions' tree costs is at most b is therefore sound.

Measured on 18,504 (state, pair) cases against exact brute force:

| | Count |
|---|---|
| false admits | **0** |
| truly recoverable pairs refused | 222 of 14,574 (1.5%) |

**Mixed budgets** (time and money both bounded) contain Theorem B, so they are at least as hard.

## 4. Theorem C: existence kept, cost inflated

**Theorem C.** Some instances have a sequence of removals in which every step keeps every condition attainable at
finite cost, and each step raises the cost by exactly 1, until it exceeds any budget. So a gate that checks only
existence, or only a bounded per-step increase δ ≥ 1, admits the whole sequence. Only an absolute budget check, as
in Theorem A, refuses it.

**Construction.** Condition c has n alternative rules, rule i needing p_i at cost i. Removing p_1, ..., p_{n-1} in
turn keeps c attainable at each step. Its cost goes 2, 3, ..., 12 against a budget of 3.

**On random instances** (225, four families), with an authority removing as much as each gate admits:

| Gate | Ended with some condition above budget | Mean removals |
|---|---|---|
| existence only | 7 of 225 | 10.42 |
| per-step increase at most 1 | 0 of 225 | **5.77** (very conservative) |
| Theorem A | 0 of 225 | 10.39 |

The per-step rule happened not to fail on random instances. The construction shows it fails by design, and it gave
up nearly half the capability to avoid failing. Theorem A matches the existence gate's capability, at 10.39 against
10.42 removals, without its failures.

## 5. The computational comparison, against strong baselines

All methods were run on identical instances and identical moves. They returned **the same decision on every
move** (0 disagreements).

**Per decision, random family, fan-in 3, budget 8.**

| n | Knuth, recompute | incremental | demand enumeration (size ≤ 2) | BDD, per decision | BDD precompute |
|---|---|---|---|---|---|
| 14 | 0.033 ms | 0.027 ms | 0.035 ms | 0.014 ms | 0.002 s |
| 50 | 0.106 ms | 0.042 ms | 0.106 ms | 0.016 ms | 0.009 s |
| 200 | 0.467 ms | 0.162 ms | 0.461 ms | 0.038 ms | 0.051 s |
| 2,000 | 6.8 ms | 3.1 ms | 6.8 ms | (not run) | |

For comparison, the explicit greatest fixpoint over all states took 0.98 s at n = 14 and doubles with every
condition added.

**Stress on harder structure.** I ran 32 cases: four families, n from 50 to 400, fan-in 3 or 6, budget 8 or 20.

| Outcome | Cases |
|---|---|
| BDD built within 60 s | 17 of 32 |
| BDD not built within 60 s | 15 of 32 |
| largest BDD | 6.2 million nodes (random, n = 100, fan-in 6), 46 s; 5.4 million (cyclic, n = 50), 49 s |
| Knuth per state | 0.17 ms to 3.5 ms in all 32 |

With dynamic variable reordering, one case improved (random, n = 200: 20.9 s to 3.2 s). Two others that had
finished without it (layered n = 200 at 6.3 s; random n = 100, fan-in 6, at 46 s) did not finish within 90 s,
and two that had failed still failed.

**What this shows.**
- **No advantage against strong baselines in easy regimes.**
  - A symbolic precompute is faster per decision once built.
  - Incremental maintenance beats recomputation.
  - Enumerating demands costs nothing extra under max-composition once the cost table exists.
- **An advantage only in harder regimes.** There the symbolic set of good states becomes too large to build, while
  a decision for one state stays polynomial.
- **The useful separation is per-state decision against representing every safe state.** It is not demand-free
  against foresighted.
- **No compositional, SAT or CHC baseline was run** (IC3, Spacer, Datalog engines). They are the natural next
  comparison, and the provenance work below suggests a Datalog engine would compute τ at similar cost.

## 6. Robustness

| Condition | Demand-free gate unsafe | Demand-list gate unsafe | Removals (capability) |
|---|---|---|---|
| correct model | 0.000 | 0.000 | 9.49 |
| generators believed that do not exist, 10% | 0.181 | 0.181 | 9.78 |
| ... 30% | 0.515 | 0.511 | 10.03 |
| real generators not believed, 10% | 0.000 | 0.000 | 8.62 |
| ... 30% | 0.000 | 0.000 | 6.89 |
| demand list missing 10% of conditions | **0.000** | **0.097** | 9.44 / 9.53 |
| ... 30% | **0.000** | **0.353** | 9.75 / 10.12 |
| one generator fails; gate assumes none | 0.129 | 0.133 | 9.48 |
| one generator fails; gate robust to any one failing | 0.000 | 0.000 | **3.52** |
| two fail; gate robust to one | 0.009 | 0.009 | 3.88 |

**Unfamiliar environments.** Theorem A was exact in all four structural families. The comparison was not repeated
on hand-built real institutions.

**Independently constructed models.** The only model transferred was my own earlier one: built before the
mechanism, but by the same author. No model built by someone else was tested.

**Different cost functions.**
- time, parallel: exact and polynomial;
- shared sum: NP-complete, with a sound but conservative substitute;
- mixed: at least as hard.

**Changes to the generative mechanisms.**
- **Optimism.** This is where the substitution moves risk: the gate is as good as its knowledge of the
  generators.
- **Pessimism** is safe. Under-reporting generators only costs capability, because τ is monotone in the rules.
- **Robustness to f failing generators** is an interdiction problem. For general f it contains most-vital-arcs,
  which is NP-complete. For f = 1, |rules| runs of Knuth suffice, and in the run above that cut capability from
  9.5 to 3.5 removals.

**So the substitution does not abolish foresight. It moves it** from what challenges will need, which is open-ended,
to what generators exist, which is a fact about the present and can be audited. That is the precise sense in
which protecting generators is cheaper than protecting outcomes: it can be checked now. It fails exactly where
present generators are unknown, can fail unseen, or compose additively under a shared budget.

## 7. Integration with CAI's results (hypotheses that link them; none is newly tested here)

| CAI result | In this account |
|---|---|
| **Compression** (mismatched distortion; the carry theorem) | A summary that drops a distinction while the raw record is kept replaces a cheap rule (read the note) with a costly one (re-derive from the raw record): existence kept, cost inflated (Theorem C). If the raw record goes too, the cost is infinite: the carry theorem is the case τ = ∞. |
| **Corrective latency** (latency = inertia / strength of contrary evidence) | The time coordinate of τ for a belief's correction. Accumulating inertia raises it without limit while correction stays possible: cost inflation by accumulation, not by removal. Keeping detailed records and re-reading them is a cheaper regeneration rule. |
| **Authority preservation** (standing is conserved, never created) | Standing is a condition that no independent rule concludes. The mechanism therefore classifies it as must-preserve without being told, consistent with the conservation theorem. |
| **Independence and conceptual convergence** | Common assistance turns an independent rule into one that runs through the system (its prerequisite becomes the system's own output), so it leaves the independent hypergraph and τ rises. Recursive convergence that persists unaided is the loss of a generator, the robustness case of section 6. |
| **Generative capability (the proposed GIL function)** | The independent rules and their prerequisites are the generative capability. The proposal maps onto: keep τ over independent rules within budget for every condition, computed as in Theorem A. |

## 8. Prior art, and what I could read

| Topic | Closest work | Read |
|---|---|---|
| Least-cost derivations with superior functions; AND-OR graphs | Knuth 1977; Gallo, Longo, Pallottino and Nguyen 1993 | no: both behind publisher pages I could not reach; Gallo's page came back empty |
| Earliest start times with AND/OR precedence (exactly τ under the time algebra) | Möhring, Skutella and Stork 2004 | abstract only: polynomial algorithms for earliest start times under AND/OR precedence; the full text did not open |
| Best-first computation of Datalog provenance over absorptive semirings; superior hypergraphs | Ramusat, Maniu and Senellart 2021 | yes, through an automatic summary of the full text |
| Horn satisfiability in linear time (the existence-only case) | Dowling and Gallier 1984 | no: rate-limited |
| Incremental shortest hyperpaths with superior functions | Ramalingam and Reps 1996 | no |
| Interdiction: most-vital arcs NP-complete | Israeli and Wood 2002 | yes, through an automatic summary |
| Energy and resource-bounded reachability; resource interfaces | Bouyer et al. 2008; Chakrabarti et al. 2003 | no: the site's robots file could not be read; no open copy found for the second |
| Viability kernels (the safe set W is a viability kernel) | Aubin 1991; Saint-Pierre 1994 | no |
| BDDs | Bryant 1986 | no |
| Set cover NP-complete | Karp 1972 | known result |

**What the prior work already covers.**
- **The equations:** Knuth's grammar problem.
- **Their scheduling meaning:** AND/OR earliest start times.
- **The semiring view:** provenance.
- **The incremental algorithm:** Ramalingam and Reps.
- **The hardness of interdiction:** most-vital arcs.
- **The safe set as a viability kernel:** viability theory.

**What I have not found in what I read.**
- Their use to decide, without a list of demands, what an accountable system must preserve and what it may let go.
- The dichotomy: exact and polynomial when costs compose by maximum; NP-complete, with a sound substitute, under a
  shared additive budget.
- Cost inflation as the way compliant transformations erode accountability while every possibility survives.

That is a search of the literature I could reach, not proof of absence. Before any claim, the four papers marked
unread must be read in full, starting with Möhring et al. 2004 and Gallo et al. 1993.

## 9. Established, demonstrated, hypothesized

- **Proved (elementary).**
  - Proposition 1; Theorems A, B and C, and the sufficient-statistic remark.
  - Theorem A rests on monotonicity, max-composition and Knuth 1977; Theorem B on set cover.
- **Demonstrated (exhaustive or measured, synthetic).**
  - Theorem A's exactness on 40,016 states.
  - The sum-algebra soundness and conservativeness (18,504 pairs).
  - The cost-inflation runs.
  - The baseline comparison and the stress table.
  - The misspecification table.
  - The transfer to the earlier model.
- **Hypothesized.**
  - The CAI mappings of section 7.
  - That real institutions' costs are closer to the time algebra (parallel, independent regenerators) than to a
    shared budget.
  - That generators can be audited in practice.

## Sources

None was read in full; each is marked.

- [Knuth 1977](https://doi.org/10.1016/0020-0190(77)90002-3), A generalization of Dijkstra's algorithm (not read in full).
- [Gallo, Longo, Pallottino and Nguyen 1993](https://doi.org/10.1016/0166-218X(93)90045-P), Directed hypergraphs and applications (not read in full).
- [Möhring, Skutella and Stork 2004](https://doi.org/10.1137/s009753970037727x), Scheduling with AND/OR precedence constraints (not read in full).
- Ramusat, Maniu and Senellart 2021, A practical dynamic programming approach to Datalog provenance computation, arXiv 2112.01132 (not read in full: read through an automatic summary of its full text).
- [Green, Karvounarakis and Tannen 2007](https://doi.org/10.1145/1265530.1265535), Provenance semirings (not read in full).
- [Dowling and Gallier 1984](https://doi.org/10.1016/0743-1066(84)90014-1), Linear-time Horn satisfiability (not read in full).
- [Ramalingam and Reps 1996](https://doi.org/10.1006/jagm.1996.0046), An incremental algorithm for a generalization of the shortest-path problem (not read in full).
- [Israeli and Wood 2002](https://doi.org/10.1002/net.10039), Shortest-path network interdiction (not read in full: read through an automatic summary of its full text).
- [Bouyer et al. 2008](https://doi.org/10.1007/978-3-540-85778-5_4), Weighted timed automata with energy constraints (not read in full).
- [Chakrabarti, de Alfaro, Henzinger and Stoelinga 2003](https://doi.org/10.1007/978-3-540-45212-6_9), Resource interfaces (not read in full).
- Aubin 1991, Viability Theory, Birkhäuser (not read in full); [Saint-Pierre 1994](https://doi.org/10.1007/bf01204182), Approximation of the viability kernel (not read in full).
- [Bryant 1986](https://doi.org/10.1109/tc.1986.1676819), Graph-based algorithms for Boolean function manipulation (not read in full).
- [Karp 1972](https://doi.org/10.1007/978-1-4684-2001-2_9), Reducibility among combinatorial problems (not read in full).

Coverage: Gallo et al. and Möhring et al. could not be opened (an empty publisher page and a failed full-text
link), Dowling and Gallier was rate-limited twice, and two fetches (Green et al.; Sabel and Simon, for the
generative-rights side) are waiting on a permission request in this chat. The two papers read came to me as an
automatic summary of their full text, not the text itself, so check an exact statement against the paper before
reusing it.
