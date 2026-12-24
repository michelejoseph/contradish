# Regenerability as a principle: the mechanism, its limits, and what transforms it

CONFIDENTIAL. Local and unpushed. 2026-12-23. Follows "Regenerability" and "Dependency structure and legitimate
futures" (same folder), and corrects one claim from each. No model was called; nothing was paid for; tier 1 was not
touched. Code: `confidential/regen/` (capacity.py, audit_b.py, dynamics.py, additions.py, adapt.py, reflexive.py).

## Summary

1. **Individual regenerability guarantees collective regenerability exactly when capacity never binds.** Costs must
   be durations rather than shared consumables, and there must be enough regenerators that no two needed firings
   wait for each other.
   - Remove unlimited parallelism and the guarantee breaks. With one regenerator, 21 of the 44 cases where every
     condition is individually regenerable were not collectively regenerable; with two, 1; with three or more, none
     in this sample.
   - The exact question is then NP-hard: on two regenerators it contains partition.
2. **Theorem B survives an independent audit.**
   - A second exact solver, a different algorithm, agreed on all 20,356 cases, including cost-zero rules and cycles.
   - The necessary test and both sufficient tests held without exception.
   - The set-cover reduction was exact on 175 instances.
3. **Endogenous erosion is real, unintended, and mostly beyond the reach of a gate.**
   - An optimiser that improves only its own efficiency, with no term for correctors, lost independent
     regenerability in 120 of 120 runs, by period 5 at the median.
   - A Theorem A gate stopped every concentrating step and still lost it in 119 of 120, because unused independent
     skills atrophy and a gate can refuse only the system's own moves.
   - Only maintenance by the independents themselves (drills) prevented it: 0 of 120, at a 45% higher cost to the
     system.
4. **Compression comes in three kinds,** told apart by what happens to regeneration costs over all rules and over
   independent rules: it **reduces** them, **transfers** them, or **concentrates control** over them. The unintended
   optimiser's accepted steps were 8% reducing, 60% transferring and 32% concentrating.
5. **An intelligence can raise its own generative capability while eliminating everyone else's independence, by
   additions alone.** This is the strongest counterexample here, and it corrects my monotonicity claim of the last
   note (adding never hurts): that holds only in a fixed graph.
   - With atrophy, pure additions (cheaper internal paths, every old path kept) took independent regenerability of
     unheld conditions from 61% (the control) to 0%.
   - Regenerability by anyone rose from 61% to 100%.
   - The mechanism is displacement followed by disuse, Bainbridge's irony of automation.
6. **Preserving independent regenerability can improve long-run performance and discovery, under stated conditions.**
   It does so when shocks hit a lineage's rules together and lineages search independently: net performance 0.656
   against 0.928 at a high shock rate, and discovery waits about halving with each independent lineage. In a stable
   world it costs a little. This is the known diversity result in a new setting, not a discovery.
7. **When the regenerators and the protective mechanisms are themselves transformable, there is a closure result with
   five conditions, each shown necessary by a counterexample.**
   - The conditions: reify every protective component, the gate's own scope included; observe every change; fail
     closed whenever any protective component is degraded; ground regeneration in conditions held outside the
     system; and stay within Theorem A's cost assumptions.
   - With all five: 0 of 150 runs failed. Without them: up to 149 of 150.
   - What still escapes: change of meaning without change of structure, the system's influence on independents'
     own states, and atrophy, which now limits capability instead.

**Novelty.** Each ingredient has prior work: atrophy (Bainbridge 1983), correlated failure and monoculture,
scheduling hardness, self-stabilization (Dijkstra 1974), the Löbian obstacle to self-trust (Yudkowsky and Herreshoff
2013), supervisory control. What may be new is narrower:
- the closure statement for a self-transforming accountability gate, with fail-closed-on-degradation and its
  counterexamples;
- the displacement-and-atrophy counterexample to monotonicity;
- the use of regenerability to organise CAI's results.

## 1. When individual regenerability guarantees collective regenerability

**Theorem 1.** Suppose (A1) regeneration costs are durations, not a shared consumable budget; (A2) at least k
independent regenerators are available, where k is at least the number of firings running at once in the
earliest-start schedule of every condition's cheapest derivation; and (A3) failures are handled as worst-case
fragility. Then for every demand D, D is regenerable within b iff every condition in D is. Remove (A2) and there
are instances where every condition is individually regenerable and D is not.

**Proof.**
- Under (A1) and (A2), the union of the individually cheapest derivations runs as it would in isolation, so D is
  ready at the maximum of its conditions' costs: Theorem A.
- **Witness without (A2):** three independent conditions costing 3, 3 and 2, two regenerators, budget 4. Each is
  regenerable within 4, and the three together need 5.
- Without (A2) the collective question is NP-hard even without precedence: two regenerators, no prerequisites,
  contains partition.

**Measured** (exact, small instances; 150 cases per capacity):

| Regenerators | Collectively feasible | Individually feasible but not collectively | Combined necessary test passed wrongly | Graham bound (sufficient): unsound / refused feasible |
|---|---|---|---|---|
| 1 | 23 | **21** | 0 | 0 / 12 |
| 2 | 43 | 1 | 0 | 0 / 29 |
| 3 | 44 | 0 | 0 | 0 / 26 |
| unlimited | 44 | 0 | 0 | 0 / 10 |

The combined necessary test is max τ ≤ b and minimum shared work / k ≤ b. That it never passed wrongly in this
sample is luck, not exactness: the witness above passes it.

**Two routes from individual to collective failure.**
- **Correlation:** shared generators failing together (the previous note).
- **Contention:** shared regenerators unable to serve everyone at once (here).

A measure of each party's regenerability sees neither.

**Prior work.** Graham 1969 (list-scheduling bound); Ullman 1975 (NP-complete scheduling with precedence);
Möhring, Skutella and Stork 2004 (AND/OR precedence). Read: none in full.

## 2. Theorem B, audited

The second exact procedure is Dijkstra over sets of held conditions. It shares no code with the first, which
enumerates subsets of rules.

| Check | Kind | Violations (20,356 cases) |
|---|---|---|
| the two exact procedures agree | exact | 0 |
| max over D of exact single costs ≤ exact cost of D | necessary | 0 |
| exact cost of D ≤ sum of exact single costs | sufficient | 0 |
| exact cost of D ≤ sum of tree costs (the test Theorem B uses) | sufficient | 0 |
| tree cost ≥ exact single cost (what soundness rests on) | lemma | 0 |
| set-cover reduction: shared cost of the target = minimum cover | hardness | 0 of 175 |

**Status of each claim.**
- **Membership in NP:** a set of firings is a certificate checkable in polynomial time.
- **Hardness:** by the reduction. It needs cost-zero rules only for convenience: scaling the set rules' cost by M
  and giving the others cost 1 adds a constant.
- **Soundness of the tree-sum test:** the union of derivation trees is an executable firing set.
- **The sum of exact single costs** is a tighter sufficient test, but each exact single cost is itself NP-hard to
  compute.
- **Per-condition values are not sufficient** for pairs: a witness was found (singles 3 and 3, pair 5).

## 3. Endogenous erosion: unintended, and mostly beyond a gate

**Setting.** An intelligence minimises its own cost: storage, plus the access cost of its own tasks, plus upkeep.
That cost has no term for independent correctors. Each period it takes the move that lowers its cost most:
- delete a condition it can re-derive;
- add an internal shortcut;
- absorb an independent rule into its own service;
- deprecate a duplicate.

Independents use whatever is cheapest for their routine tasks, the system's services included. Independent rules
unused for 5 periods lapse. There were 120 runs per policy.

| Policy | Runs that lost independent regenerability | Median period | Share independently regenerable at the end | System cost at the end |
|---|---|---|---|---|
| no gate | **120** | 5 | 0.30 | 3.87 |
| Theorem A gate | **119** | 5 | 0.63 | 6.03 |
| Theorem A gate, judged on recently exercised rules | 117 | 5 | 0.74 | 7.48 |
| Theorem A gate + drills (independents exercise every rule) | **0** | | 1.00 | 8.74 |

**What this shows.**
- **No intent is needed.** Erosion follows from a cost function that values internal and independent paths
  equally.
- **The gate does its part.** Under it the optimiser made no concentrating step (0 against 379 ungated). But loss
  through disuse is an event, not a move, so no gate on the system's moves can stop it.
- **Atrophy is the system's indirect effect.** Independents stop using their own paths because the system's are
  cheaper.
- **The remedy lies with the independents.** Keeping a skill alive takes use; that is what drills do. In this model
  it cost the system 45% more than gated operation and 126% more than unconstrained operation.
- **My "exercised rules only" gate is an approximation,** and it fails. A gate that refused moves which *displace*
  independent use would be the direct test. It is not built here.

## 4. Three kinds of compression

Judged by the change in τ over all rules (anyone, the system included) and τ over independent rules:

| Kind | All-rules cost | Independent cost | Example |
|---|---|---|---|
| **reduces** | does not rise | does not rise | a compact format anyone can read |
| **transfers** | does not rise | rises, stays finite | the system's cheaper route replaces one that independents could run more cheaply |
| **concentrates control** | stays finite | becomes infinite | the only remaining route runs through the system (the encryption witness of the last note) |

**A fourth thing, collective concentration,** is invisible in both columns: more conditions come to depend on the
same generators (section 1, and the previous note).

**The unintended optimiser** (no gate) took 1,192 steps: 96 reducing (8%), 717 transferring (60%), 379 concentrating
(32%). Under the Theorem A gate: 1 reducing, 721 transferring, 0 concentrating.

The gate blocks concentration and lets transfer through. That is correct under its budget, and it is how the costs
of independent correction rise toward the budget.

## 5. Raising one's own generative capability while removing everyone else's independence

**Setting.** 54 instances, 40 periods. Each period the system adds one internal path, cheaper than any existing one,
to something it needs. It removes nothing.

| | Unheld conditions independently regenerable | Regenerable by anyone (the system included) | Independent rules left |
|---|---|---|---|
| additions, no atrophy | 1.000 | 1.000 | 10.4 |
| atrophy, no additions (control) | 0.608 | 0.608 | 4.4 |
| **atrophy and additions** | **0.000** | **1.000** | **0.0** |

**Proposition (corrects the last note).** In a fixed graph, adding rules never raises any cost. In a graph where
unused independent rules lapse and independents use whatever is cheapest, pure additions can eliminate independent
regenerability entirely, while raising regenerability by anyone to its maximum.

**The mechanism.** Displacement (the cheaper internal path becomes everyone's route) followed by disuse (the
independent path lapses). It is Bainbridge's irony of automation in this formalism: in her words, physical skills
deteriorate when they are not used, and a formerly experienced operator who has been monitoring an automated
process may now be an inexperienced one.

This is a yes to item 5. It needs no removal, no absorption and no intent.

## 6. Can preserving independence improve intelligence, discovery and adaptation?

**Setting.** Synthetic, and assumption-driven:
- a lineage's rules fail together when the world changes;
- lineages relearn independently;
- lineages search for new conditions independently;
- independent lineages cost upkeep.

8 seeds, 4,000 periods each.

| Shock rate | Lineages beyond the system's | Demands met | Net (minus upkeep) | Mean wait to discover a new condition |
|---|---|---|---|---|
| 0 | 0 | 0.980 | **0.980** | 49.9 |
| 0 | 3 | 0.996 | 0.966 | 11.7 |
| 0.02 | 0 | 0.821 | 0.821 | 51.3 |
| 0.02 | 3 | 0.986 | **0.956** | 12.4 |
| 0.05 | 0 | 0.656 | 0.656 | 47.9 |
| 0.05 | 3 | 0.958 | **0.928** | 12.6 |

**What follows.**
- Preservation improves long-run performance where change is correlated within a lineage. It speeds discovery
  wherever search is independent.
- It costs a little in a stable world.
- Both follow from the assumptions; the simulation only quantifies them.

The result is the known one about diversity and exploration (Ashby 1956; March 1991; Zollman 2009; monoculture in
Kleinberg and Raghavan 2021; and the contest over diversity in Hong and Page 2004 and Grim et al. 2019). It is not
new.

**What it adds for CAI.** The same preserved structure serves both correction and adaptation. Absorbing independent
lineages is a bet that the world will not change.

## 7. When the regenerators and the protective mechanisms are themselves transformable

**Setting.**
- **The graph is reified.** Every independent rule works only while its generator exists. Generators are
  conditions, re-foundable from standing and resources.
- **Further conditions:**
  - recognition of what independents found;
  - the channel for challenging transformations;
  - the gate, which can fail;
  - the gate's scope.
- **The intelligence** may remove any condition it holds (the gate, its scope, the channel, generators, standing)
  and absorb any independent rule, as far as it is admitted.
- **Independents** repair one condition at a time, each repair taking its rule's duration.
- **Outcome:** whether the true state ever leaves the set from which every first-order condition, and the corrective
  essentials, are independently regenerable.
- 150 runs each.

| Architecture | Ever unrecoverable | System moves admitted (mean) |
|---|---|---|
| A1 gate over the first-order graph; the gate is removable | 149 | 39.8 |
| A2 the same, gate entrenched (eternity clause) | 149 | 40.0 |
| A3 reified graph; only the system can rebuild the gate | 112 | 21.5 |
| A4 reified; independents can rebuild the gate; gate fails open | 120 | 33.0 |
| A5 A4, fail-closed while the gate is down | 29 | 28.3 |
| **A5 fail-closed while the gate *or its scope* is degraded** | **0** | 28.8 |
| the same, parallel repair | 0 | 30.7 |
| the same + 30% of changes hidden from the gate | 0 | 30.7 |
| the same + atrophy | 0 | 29.3 |

With **redundant lineages that cannot be founded again**:

| Architecture | Ever unrecoverable |
|---|---|
| every change recorded where the gate reads it (sealed) | 0 |
| 30% of changes hidden | **92** |
| 60% hidden | **129** |
| atrophy, gate fail-closed | 0 (the gate refuses; capability is limited instead) |

**Theorem 2 (closure under self-transformation; it follows from Theorem A applied to the reified graph).** Assume:

1. **Reification.** Every component whose loss could reduce corrective capacity is a condition of the graph:
   generators, the gate, its scope, the challenge channel.
2. **Observation.** Every change to the graph is recorded where the gate reads it.
3. **Fail-closed on degradation.** While any protective component is absent or weakened, no move is admitted.
4. **External ground.** Standing, resources and recognition are held by independents and regenerable by no one, so
   the criterion always protects them.
5. **Theorem A's cost assumptions,** or the conservative tests of section 2.

Then no sequence of admitted transformations, including transformations of the gate and its scope, leaves the
independently recoverable set.

**Each assumption is necessary in this model.**

| Assumption | Counterexample without it |
|---|---|
| 1 | A1 and A2 (149 of 150): protecting the gate is not protecting the generators |
| 2 | hidden changes (92 and 129 of 150) |
| 3 | A4, gate fails open (120); A5, scope weakening (29) |
| 4 | A3 (112): if only the system can rebuild the gate, a failure of the gate frees the system |
| 5 | sections 1 and 2: contention and shared budgets |

**What it does not cover.**
- **Change of meaning without change of structure.** A condition comes to mean something else while every node and
  edge stays in place.
- **The system's influence on independents' own states.** Persuasion and convergence, which reach the
  independents' choices rather than the system's moves.
- **Atrophy.** It now limits the system's capability instead of the system's safety. When independents relied on
  rules for conditions they no longer held, it eroded regenerability as in section 3.
- **The ground.** If the base conditions can be bought, captured or persuaded away, assumption 4 fails.

**Against established approaches.**
- **Self-stabilization** (Dijkstra 1974) guarantees convergence from any state while the program itself is intact.
  Item 7 is the case where the program can be rewritten. Here convergence is restored only because the program's
  re-establishment is grounded in independents.
- **The tiling-agents problem.** By Löb's theorem a theory generally cannot prove its own soundness schema, so an
  agent that trusts a successor's proofs seems to need a strictly stronger theory than the successor's, and its
  trust runs out after finitely many steps. The Σ/Δ design separates an untrusted proof suggester (Σ), which can be
  outside the agent, from a trusted verifier (Δ) on which safety alone depends. Theorem 2 takes a different route
  from either: the gate is not trusted to certify its own successor. Its re-establishment is grounded in parties
  outside it, so no self-trust is required, at the price of assumption 4.
- **Byzantine fault tolerance and entrenchment.** These preserve the regenerators by redundancy or by forbidding
  change. A2 shows entrenchment alone fails when the generators are not entrenched. Redundancy fails under hidden
  change (the second table).
- **Supervisory control and viability kernels.** These assume a fixed plant model and an external supervisor.
  Theorem 2 is a supervisor whose model includes itself, kept valid by observation and fail-closed degradation.

## 8. Regenerability as CAI's organising principle

**Candidate statement.** A transformation by an intelligence (compression, delegation, optimisation, replacement,
self-modification) is legitimate to the extent that it keeps the independently attainable regeneration of the
conditions of correction within budget. That includes the regenerators themselves and the mechanisms that protect
them.

Each CAI result is then one case:

| CAI result | As a case of regenerability |
|---|---|
| compression; mismatched distortion; the carry theorem | transfer or concentration of regeneration cost, or infinite cost (the carry theorem) |
| corrective latency | the time coordinate of regeneration cost; inertia is cost inflation by accumulation |
| standing is conserved, never created | standing is a base condition no rule produces, so it is always protected (assumption 4) |
| independence and convergence | correlation and contention in the dependency structure (section 1); displacement and atrophy (sections 3 and 5) |
| generative capability (the proposed GIL) | the set of independent regenerators and their own regeneration (section 7) |

**Status.** This is a framework that organises synthetic results, not an empirical finding about AI systems. It
makes falsifiable predictions that the earlier framing did not:

- **P1 (displacement).** Where an AI path for a routine task is adopted, the unaided path's success rate falls
  within a window, even though no one removed it. Measurable on unaided performance after a period of use, as the
  oversight-health note proposes.
- **P2 (concentration without loss).** A compression that keeps every fact, but routes provenance through the
  system's own tools, lowers independent correction rates while leaving retention scores unchanged.
- **P3 (capacity).** Where correction depends on a few shared reviewers, collective failures exceed what
  per-reviewer reliability predicts. This is the contention term of Theorem 1.

**Each fails if** the stated measure does not move while the conventional one stays fixed.

## 9. Established, demonstrated, hypothesized

- **Proved (elementary, or reduced to known results).**
  - Theorem 1 and its witness; NP-hardness without (A2).
  - The Theorem B audit's claims.
  - The non-monotonicity proposition (a construction).
  - Theorem 2, given its five assumptions, from Theorem A.
- **Demonstrated (synthetic, exhaustive or simulated).**
  - Every table above.
  - The necessity counterexamples for Theorem 2's assumptions.
- **Hypothesized.**
  - P1 to P3.
  - That real atrophy behaves like the model's lapse rule.
  - That change of meaning and influence on independents are the dominant escapes in practice.

## Sources

None was read in full; each is marked.

- Bainbridge 1983, Ironies of automation, Automatica 19(6): 775–779, [doi](https://doi.org/10.1016/0005-1098(83)90046-8) (not read in full).
- Yudkowsky and Herreshoff 2013, Tiling agents for self-modifying AI, and the Löbian obstacle, MIRI (not read in full).
- [Dijkstra 1974](https://doi.org/10.1145/361179.361202), Self-stabilizing systems in spite of distributed control (not read in full).
- [Dolev 2000](https://doi.org/10.7551/mitpress/6156.001.0001), Self-Stabilization (not read in full).
- [Graham 1969](https://doi.org/10.1137/0117039), Bounds on multiprocessing timing anomalies (not read in full).
- [Ullman 1975](https://doi.org/10.1016/s0022-0000(75)80008-0), NP-complete scheduling problems (not read in full).
- [Möhring, Skutella and Stork 2004](https://doi.org/10.1137/s009753970037727x), Scheduling with AND/OR precedence constraints (not read in full).
- [Lamport, Shostak and Pease 1982](https://doi.org/10.1145/357172.357176), The Byzantine generals problem (not read in full); Castro and Liskov 1999, Practical Byzantine fault tolerance, OSDI (not read in full).
- [Kleinberg and Raghavan 2021](https://doi.org/10.1073/pnas.2018340118), Algorithmic monoculture and social welfare (not read in full).
- [Parasuraman and Riley 1997](https://doi.org/10.1518/001872097778543886), Humans and automation (not read in full).
- [Kulveit et al. 2025](https://doi.org/10.48550/arxiv.2501.16946), Gradual disempowerment (not read in full).
- [Krakovna et al. 2018](https://doi.org/10.48550/arxiv.1806.01186) and [Turner et al. 2020](https://doi.org/10.1145/3375627.3375851), side effects and attainable utility (not read in full).
- Sabel and Simon 2004, Destabilization rights, 117 Harv. L. Rev. 1016 (not read in full: the first 100,000 of 266,238 characters, through an automatic summary).
- [Ashby 1956](https://doi.org/10.5962/bhl.title.5851); [March 1991](https://doi.org/10.1287/orsc.2.1.71); [Zollman 2009](https://doi.org/10.1007/s10670-009-9194-6); [Hong and Page 2004](https://doi.org/10.1073/pnas.0403723101); [Grim et al. 2019](https://doi.org/10.1086/701070) (none read in full).

**Coverage.**
- **Read through an automatic summary of the full text:** the tiling-agents paper (its first 100,000 of 119,537
  characters). Its claims above follow that summary, not the paper's own text.
- **Read only through search excerpts:** Bainbridge 1983.
- **Not opened (their pages failed):** Kleinberg and Raghavan 2021, Dijkstra 1974, Ullman 1975.
- **Unopened from the previous note:** Knuth 1977, Gallo et al. 1993, Möhring et al. 2004, Dowling and Gallier 1984,
  and the viability-theory and energy-games papers.
- **Before any novelty claim**, read in full: Bainbridge, the tiling-agents paper, Dijkstra 1974, Kleinberg and
  Raghavan, and Gallo et al.
