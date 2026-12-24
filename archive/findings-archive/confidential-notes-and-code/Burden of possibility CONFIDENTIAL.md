# The burden of possibility: navigating accumulated capability

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. The twelfth note in the series.

Labels:
- **[math]**: elementary argument given
- **[known]**: in the cited literature
- **[measured]**: run here, offline, on a toy model
- **[proposed]**: a hypothesis
- **[rejected]**: a claim this note gives up

## Verdict first

1. **The burden is real [measured].** Under flat inheritance with a fixed search budget, the usable vocabulary grew
   from 34 to about 110 items while success at combining inherited items fell from 1.00 to 0 by generation 8. The
   number of available possibilities and the ability to use them moved in opposite directions.
2. **The deeper shared structure exists, and existing theory captures it [rejected as novel].** The utility problem,
   combinatorial explosion, choice overload and the burden of knowledge are all dilution of prior mass under a search
   order:
   - The cost of finding a solution is about the inverse of the probability that the search order assigns to it.
     Universal search makes this precise ([Levin 1973](https://openalex.org/W7248960631) (not read in full);
     [Schmidhuber 2004](https://doi.org/10.1023/b:mach.0000015880.99707.b2) (not read in full)).
   - Guessing theory bounds it by the entropy of what is needed given what is known
     ([Massey 1994](https://doi.org/10.1109/isit.1994.394764) (not read in full);
     [Arikan 1996](https://doi.org/10.1109/18.481781) (not read in full)).
   - Counting how much of each search order's enumeration the budget covers predicted success at combining inherited
     items with r = 0.987 and mean absolute error 0.031, across 8 organizations, 8 generations and 3 worlds.
3. **What preserves cumulative advancement without proportional search growth [measured]:**
   - **Context-dependent activation** (routing to a domain): generation-8 success 0.28, against 0 for flat.
   - **A portfolio of independently maintained indexes** that always reserves budget for the base layer: 0.18 at
     generation 8, and full discovery of previously unrecognized possibilities (1.00 in every generation).
   - **Hierarchy by level, recency retrieval, pruning and reversible archiving** did not survive past generation 7.
4. **The index is the inheritance [measured].** When the domain index was not passed on, routing fell exactly to flat
   performance. The portfolio fell below flat (0.43 against 0.53 average), because the budget it reserves for indexes
   it no longer has is wasted.
5. **No novel falsifiable prediction survives [rejected].**

## 1. Six properties, kept apart

| Property | Meaning | In the model |
|---|---|---|
| **Preservation** | the item still exists | all organizations except irreversible pruning |
| **Accessibility** | its definition can be reached | archive or index |
| **Composability** | it can be combined with others | depth-2 compositions |
| **Navigability** | the useful combination can be located within budget | success on inherited tasks |
| **Revisability** | the organization can be changed later | not tested |
| **Generativity** | previously unrecognized possibilities can still be found | success on new three-primitive tasks |

Three quantities the brief asked to separate:
- **number of available possibilities:** vocabulary size, squared for pairs;
- **cost of locating useful ones:** evaluations used;
- **ability to discover unrecognized ones:** success on new tasks.

They come apart. Under flat inheritance, available pairs rose from 1,156 to about 12,500 while navigability fell to 0.

## 2. The model

**World [measured; toy].**
- Permutations on 64 values; 10 primitives.
- 4 domains.
- 8 levels. Each level adds 6 concepts per domain, each composed of a previous-level concept from its domain and a
  lower-level concept, taken from the same domain 80% of the time.
- 8 previously unrecognized tasks per generation: random compositions of three primitives.

**Each generation:**
- a recipient with 6,000 evaluations per task must form the level's 24 concepts;
- it inherits what earlier generations formed, organized one of 8 ways;
- 3 worlds.

**Success at combining inherited items:**

| Organization | g3 | g4 | g5 | g6 | g7 | g8 |
|---|---|---|---|---|---|---|
| flat cumulative | 1.00 | 0.74 | 0.39 | 0.10 | 0.01 | 0 |
| pruned to last two levels (irreversible) | 1.00 | 0.82 | 0.44 | 0.18 | 0.06 | 0 |
| recency retrieval, then archive (reversible) | 0.86 | 0.72 | 0.54 | 0.31 | 0.06 | 0 |
| hierarchical deepening by level | 0.97 | 0.76 | 0.46 | 0.24 | 0.03 | 0 |
| mixture of experts: route to domain | 0.92 | 0.81 | 0.71 | 0.54 | 0.43 | 0.28 |
| same, index not passed on | 1.00 | 0.74 | 0.39 | 0.10 | 0.01 | 0 |
| independent indexes, portfolio | 0.90 | 0.79 | 0.67 | 0.49 | 0.38 | 0.18 |
| same, index not passed on | 0.62 | 0.49 | 0.26 | 0.08 | 0 | 0 |

**Discovery of previously unrecognized possibilities, mean over generations:**
- portfolio: 1.00 (with or without the index);
- routing: 0.76, falling to 0.38 by g8;
- flat: 0.62;
- hierarchical: 0.69;
- pruned: 0.64;
- archive: 0.66.

**Reading:**
- **Routing navigates best and discovers worse.** Its vocabulary is narrowed to the domain, which helps inherited tasks
  and hides the cross-domain and primitive-level routes that new tasks need.
- **The portfolio trades some navigation for full discovery.**
- **Reversible archiving cost nothing measurable** compared with irreversible pruning: 0.561 against 0.562 average.
  Its benefit would show only in tasks needing pruned items, which were rare here. Extinguishing past distinctions
  had no measurable cost in this world. That is a property of this world, not a general result.
- **New tasks were often reachable through inherited shortcuts.** In 46% of new tasks, the target equalled one
  inherited concept or a pair involving one. So accumulated concepts sometimes made "unrecognized" possibilities
  cheaper, not dearer.

## 3. Does conventional theory account for the results?

**Prediction [math].** Each organization runs one or more breadth-first phases over an alphabet of size A with budget
b. A target needing a specific pair is found with probability about min(1, (b − A)/A²), if both items are in the
alphabet, and 0 otherwise. Phases combine as 1 − Π(1 − pᵢ).

**Measured agreement:**
- **Inherited tasks:** r = 0.987, mean absolute error 0.031.
- **New tasks:** r = 0.869, mean absolute error 0.119, with exact shortcut counting.
- **A bug, kept on record.** A second version of the inherited-task predictor wrongly treated every target not found
  at depth 1 or 2 as reachable at depth 3. That gave r = 0.667. The correct predictor is the first one.

**Consequence [rejected].** These results are what prior-mass accounting predicts. The organizations differ only in
how they place prior mass on the needed items:
- routing places it by context;
- the portfolio places it by several independent guesses at once;
- hierarchy places it by level;
- pruning removes mass from items no longer likely to be needed.

This is standard in:
- universal search and incremental problem solving (Levin; Schmidhuber's Optimal Ordered Problem Solver);
- algorithm portfolios ([Gomes and Selman 2001](https://doi.org/10.1016/s0004-3702(00)00081-3) (not read in full);
  [Huberman 1997](https://doi.org/10.1126/science.275.5296.51) (not read in full));
- iterative deepening ([Korf 1985](https://doi.org/10.1016/0004-3702(85)90084-0) (not read in full));
- options and hierarchical planning ([Sutton 1999](https://doi.org/10.1016/s0004-3702(99)00052-1) (not read in
  full); [Erol 1994](https://openalex.org/W2100988719) (not read in full));
- mixture of experts and retrieval ([Shazeer 2017](https://doi.org/10.48550/arxiv.1701.06538);
  [Fedus 2021](https://doi.org/10.48550/arxiv.2101.03961); [Lewis 2020](https://doi.org/10.48550/arxiv.2005.11401);
  all not read in full);
- memory that tracks the environment's need probabilities
  ([Anderson and Schooler 1991](https://doi.org/10.1111/j.1467-9280.1991.tb00174.x) (not read in full)).

**The human phenomena fit the same accounting:**
- choice overload ([Iyengar and Lepper 2000](https://doi.org/10.1037/0022-3514.79.6.995) (not read in full));
  a meta-analysis found its average effect near zero, with moderators
  ([Scheibehenne 2010](https://doi.org/10.1086/651235) (not read in full));
- the burden of knowledge ([Jones 2008](https://doi.org/10.1111/j.1467-937x.2008.00531.x) (not read in full)).

**The one structural claim that might have been new.** The benefit of any organization is bounded by how much the
available context tells you about which items are needed. That is a direct consequence of the guessing inequalities.

## 4. The brief's specific questions

- **Can an intelligence reorganize its inherited search space without extinguishing future distinctions?** Yes, by
  archiving rather than deleting, and by keeping the base layer always reachable. The portfolio did both. Irreversible
  pruning extinguishes items; here that cost nothing, but only because few later tasks needed them.
- **Without making itself the exclusive interpreter?** Only if the index travels with the achievements. In the model,
  the index was each concept's domain, recorded when the concept was formed: that is, provenance. With it, weaker
  successors navigated well; without it, the best organizations collapsed to flat or worse. An opaque router held by
  one party would make that party the exclusive interpreter.
- **Can more intelligence reduce the burden for weaker successors?** Yes, through the index it leaves behind, not
  through its achievements. Successors with the same budget gained 0.18 (routing, average 0.71 against 0.53) from
  inheriting the index.
- **Revisiting CAI.** Information and computational accessibility must stay separate here:
  - Adding inherited concepts adds no information, since every concept is derivable from the primitives. It raises
    accessibility for tasks that use them and lowers it for everything else.
  - An index adds a little information about the past (provenance) and changes accessibility greatly.
  - Pruning removes accessibility. It removes information only if a definition is lost.
  - CAI should treat these as three separate transformations: of information, of accessibility, and of the index that
    maps context to accessibility.

## Negative results, kept

1. No novel prediction; prior-mass accounting predicts the navigation results with r = 0.987.
2. Hierarchical deepening, recency retrieval and pruning all collapsed by generation 7 to 8.
3. Without the index, the portfolio did worse than flat.
4. Reversible archiving showed no measurable advantage here.
5. A predictor bug in the rerun, corrected; the original predictor stands.
6. Revisability was not tested.

Sources (not web results):
- Measured: Claude Science runs on the linked computer:
  - `run_4yb3ryfevqsnh6nrjz7yz6rx4k`, writing `navigation.json`;
  - `run_cwyzeca8jys3v47eejx8tq2afq`, writing `navigation_v2.json`.
- Notes 10 and 11.

Coverage:
- All papers are marked "not read in full"; claims about them come from abstracts and standard summaries.
- DOIs were matched through OpenAlex. Levin 1973 and Erol 1994 have no DOI and link to OpenAlex.
- Simon's "The Architecture of Complexity" did not match in OpenAlex and is not cited.
