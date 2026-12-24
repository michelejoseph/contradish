# Search order, path structure and reversible abstraction under matched resources

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. The fifteenth note in the series. It closes the
navigation thread.

Labels:
- **[math]**: elementary argument given
- **[known]**: in the cited literature
- **[measured]**: run here, offline, on a toy model
- **[rejected]**: a claim this note gives up

## Verdict first

1. **The predictor's residual error is fully explained by ordinary causes [measured].**
   - **Structured search orders.** With primitives listed first, or the reverse, target ranks within their depth were
     far from uniform:

     | Order | Inherited targets: KS p | Novel targets: KS p |
     |---|---|---|
     | primitives first | 6 × 10⁻⁸ | 10⁻¹⁹ |
     | reversed | 5 × 10⁻⁸ | 5 × 10⁻²⁰ |

   - **Non-independent samples.** With one shuffled order per world, a small deviation remained for novel targets
     (p = 0.022). With a fresh shuffle for every task, it disappeared:

     | Targets | n | KS p |
     |---|---|---|
     | novel | 206 | 0.73 |
     | inherited | 144 | 0.66 |

     The residual came from tasks sharing one order.
   - **Path dependence.** Among novel targets with several paths, 35% of path pairs share an intermediate state.
     Counting only paths through distinct intermediates changed the fit little (p = 0.49 and 0.91). In this world, path
     dependence was not a material source of error.
   - **No new law [rejected].** Nothing is left over.
2. **Reversible abstraction converts theoretical reachability into practical discoverability only when the budget pays
   for unfolding and for deciding what to unfold [measured].** At matched storage, with unfolding charged:
   - substitutive abstraction won at low budget;
   - always unfolding one level won at middle budget;
   - an oracle that unfolds exactly what is needed solved everything from budget 3,000.

   Knowing what to unfold, not reversibility itself, is the main source of value.
3. **No apparent advantage survives conventional baselines [measured, known].**
   - Bidirectional graph search reached each vocabulary's full theoretical reach at the smallest budget tested
     (300): 0.50, 0.73 and 1.00.
   - The domain is invertible, which favours bidirectional search. Inverse semantics in program synthesis and
     hierarchical planning cover the non-invertible case (section 3).

## 1. Five properties of a target, kept apart

[measured] 3 worlds, flat inheritance of levels 1 to 3; 72 inherited and 67 novel targets.

| Property | Meaning | Inherited targets | Novel targets |
|---|---|---|---|
| **Shortest-path distance** | depth of first appearance | depth 2 in 97% | depth 2 in 81% (inherited shortcuts) |
| **Path multiplicity** | number of distinct paths at that depth | mean 1.1; several paths in 3% | mean 1.3; several in 25% |
| **Search priority** | rank within the depth, set by order | median rank 0.79 with primitives first; 0.22 reversed | median 0.10 with primitives first; 0.85 reversed |
| **Path independence** | paths through different intermediate states | not applicable (single paths) | 65% of path pairs |
| **Path dependence** | paths sharing an intermediate state | not applicable | 35% of path pairs |

**Search priority, not distance, accounted for the residual.** With primitives first, novel targets sat early in their
level (median 0.10). That was not because their paths were all primitive: only 16% were. Their first item was usually
a primitive, so the state they extend comes early.

**The predictor's assumption, stated precisely [math].** Within the shallowest depth, the target's m paths occupy
independent, uniformly random positions among that level's evaluations. That assumption holds when:
- the order is uncorrelated with the target's structure;
- tasks are sampled with independent orders.

Both conditions failed in the earlier runs, and neither failure is a mechanism.

## 2. Additive, substitutive and reversible abstraction at matched resources

**Setup [measured; toy].**
- 6 worlds, 24 level-5 targets each.
- Matched storage: 34 stored functions.
- Unfolding is charged as computation: the compositions needed to rebuild unstored parts from their definitions, with
  repeated work reused.

| Method | Budget 300 | 1,000 | 3,000 | 6,000 | 30,000 |
|---|---|---|---|---|---|
| substitutive: level-4 abstractions replace their parts | 0.11 | 0.43 | 0.51 | 0.55 | 0.73 |
| additive at matched storage: 34 functions from all levels | 0.04 | 0.10 | 0.12 | 0.15 | 0.23 |
| additive, unmatched storage: all 106 stored | 0.03 | 0.13 | 0.22 | 0.30 | 1.00 |
| reversible: always unfold one level | 0.03 | 0.25 | 0.68 | 0.74 | 0.81 |
| reversible: unfold only after failure (staged) | 0.03 | 0.22 | 0.58 | 0.69 | 0.83 |
| reversible: oracle unfolds exactly what is needed | 0.11 | 0.63 | 1.00 | 1.00 | 1.00 |
| bidirectional search over the substitutive set | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 |
| bidirectional search, reversible, unfold one level | 0.73 | 0.73 | 0.73 | 0.73 | 0.73 |
| bidirectional search over the full archive (unmatched storage) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

**Theoretical reach:** substitutive 0.49; unfolded one level 0.71; full archive 1.00.

**Found when theoretically reachable:**

| Method | 300 | 1,000 | 3,000 | 6,000 | 30,000 |
|---|---|---|---|---|---|
| substitutive | 0.21 | 0.86 | 1.00 | 1.00 | 1.00 |
| reversible, always unfold | 0.04 | 0.32 | 0.93 | 1.00 | 1.00 |
| reversible, staged | 0.04 | 0.30 | 0.77 | 0.93 | 1.00 |

**Reading:**
- **Theoretical against practical.** At low budgets, reversibility preserves only theoretical reach: unfolding and the
  larger search cost more than the budget. From budget 3,000 it preserves practical discoverability as well.
- **Additive at matched storage is worst.** Storing a sample of everything keeps few of the parts a given target
  needs.
- **The decision of when to unfold is the bottleneck.** The oracle and the best fixed policy differed by up to 0.38
  (budget 1,000). Unfolding only after failure was worse than always unfolding at middle budgets, because it spent
  half the budget first.
- **This is the time-space trade-off** between storing results and recomputing them from definitions.

## 3. Conventional baselines and the novelty check

| Apparent effect | Conventional account |
|---|---|
| Rank within depth set by order | the enumeration order of breadth-first and bottom-up synthesis; Levin search is cost under a prior (note 12) |
| Store definitions, recompute on demand | memoization and the time-space trade-off ([Michie 1968](https://doi.org/10.1038/218019a0); [Bennett 1989](https://doi.org/10.1137/0218053); [Bennett 1973](https://doi.org/10.1147/rd.176.0525); all not read in full) |
| Unfold abstractions only when needed | refinement in abstraction hierarchies ([Sacerdoti 1974](https://doi.org/10.1016/0004-3702(74)90026-5); [Knoblock 1994](https://doi.org/10.1016/0004-3702(94)90069-8); [Holte 1996](https://openalex.org/W128952136); all not read in full); HTN planning (note 12) |
| Reach equals theoretical reach at tiny budget | bidirectional search ([Pohl 1971](https://openalex.org/W7248925810) (not read in full)); in non-invertible domains, top-down synthesis with inverse semantics ([Polozov and Gulwani 2015](https://doi.org/10.1145/2814270.2814310) (not read in full)) |
| Deduplicated enumeration | observational equivalence in enumerative synthesis ([Udupa 2013](https://doi.org/10.1145/2491956.2462174); [Alur 2013](https://doi.org/10.1109/fmcad.2013.6679385); both not read in full) |

**Verdict [rejected].** Every effect has a conventional account, and the residual is explained. The navigation thread
closes with no novelty claim.

## Negative results, kept

1. The uniform-rank assumption fails under structured orders; the predictor is valid only for unstructured orders with
   independent sampling.
2. The earlier "shuffled" residual was a sampling artifact: tasks shared one order.
3. Reversible abstraction lost to substitutive abstraction at low budget.
4. Staged unfolding lost to always unfolding at middle budgets.
5. Bidirectional search dominates everything in this invertible domain, which flatters it compared with typical
   synthesis domains.
6. The first run's summary failed for lack of SciPy on that computer. The saved results were summarized afterwards
   with a hand-written Kolmogorov-Smirnov test (asymptotic p-values).

Sources (not web results):
- Measured: Claude Science runs on the linked computer:
  - `run_jw4gvzsyzt729fggxvtzjgq1n1`, writing `ranks_and_reversibility.json`;
  - `run_n135w8v4z9ys1nas6tqcqx4dhh`, writing `ranks_summary.json`;
  - `run_541xr2e7v7h18xr1w32axdhqa3`, writing `rank_independent_shuffles.json`.
- Notes 12 and 14.

Coverage:
- All papers are marked "not read in full"; claims come from abstracts and standard summaries.
- DOIs were matched through OpenAlex. Pohl 1971 and Holte 1996 have no DOI and link to OpenAlex.
- The Michie match was likely, not exact; title, author and year agree.
