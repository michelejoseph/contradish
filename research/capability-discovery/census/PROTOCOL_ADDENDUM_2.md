# Protocol addendum 2: the offline accounting study

**Frozen:** 2026-12-27, before any study work below. The original protocol, addendum 1, both codings and every published verdict stand unchanged. This addendum fixes the questions, estimands, accounting rules, bounds and decision rules of an offline study. Its results are reported beside the census, not in place of it.

**Constraints.** No paid API calls and no new model experiments. Evidence is limited to published papers, released code, released logs, mathematical analysis and reproducible offline computation. The mechanism gate stays closed (section 8).

## 1. Four claims, kept apart

| Claim | Statement | Minimum evidence |
|---|---|---|
| **A** | The system discovers reusable principles. | An output of the system is used again on at least one task or problem that was not used to find it. |
| **B** | Those principles make later problem-solving cheaper. | A measured cost of solving later tasks, lower with the principles than with a matched frozen-representation baseline (section 4). |
| **C** | Those principles make later principle discovery cheaper. | A measured cost of discovering a further principle (a library item, representation, heuristic or lemma that itself meets A), lower with the earlier principles than without them. |
| **D** | The process repeats and gives positive cumulative savings after all incremental costs. | C shown over at least two successive rounds, with net savings over a stated horizon whose lower bound is above zero (section 5). |

Evidence for A or B never counts toward C or D. Evidence for C in one round never counts toward D. A claim made by a source without the measurement above is recorded as **claimed**, not shown.

## 2. Expanded prior-art audit

**Sources added**, beyond the 27 census units and the five precedents in `PRECEDENTS.md`:

- Schmidhuber's Optimal Ordered Problem Solver (2002–2004);
- Gödel machines (Schmidhuber, 2003 onward);
- the work on recursive self-improvement without meta-optimization by Louis Kirsch and collaborators, resolved to specific papers at audit time and named in the report;
- Palmarini, Lucas and Siddharth, dream decompiling (2024), now read for cost evidence;
- AM and Eurisko (Lenat);
- AlphaDev (Mankowitz et al. 2023);
- AlphaGeometry (Trinh et al. 2024) and its successor where it reports reuse.

**Search duty.** The audit actively seeks precedents that would invalidate the research gap (section 6). Beyond the named sources, it runs searches for: "recursive self-improvement" with measured cost; "learning to learn" with measured meta-level cost; library learning with discovery-time curves over iterations; incremental and lifelong program synthesis; automated theorem proving with lemma reuse measured over rounds. Each further source found is listed with its classification, whether or not it invalidates the gap. A source is excluded only with a stated reason.

**Coding.** Each source is classified against claims A to D as **shown**, **claimed**, **absent** or **U**, with an evidence locator and reading depth. The four cost components of section 3 are coded `reported`, `partial`, `bounded` (an upper or lower bound can be derived from reported caps) or `not reported`.

## 3. The accounting framework

**Horizon.** Every comparison is over a fixed horizon H: a stated task sequence (or task distribution and count), a stated number of rounds, and stated hardware.

**Total cost** of a system over H:

TC(H) = Disc(H) + Ver(H) + Store(H) + Exec(H)

- **Disc:** all search, including unsuccessful searches and timed-out attempts; representation construction (library compression, refactoring, consolidation); training of any learned component (recognition models, policies, fine-tuning); and generation of candidates.
- **Ver:** evaluation of candidates (test execution, proof checking, benchmark runs), including evaluations of candidates that were rejected.
- **Store:** storage, retrieval and maintenance of the acquired principles, including the added cost per call of a larger library, prompt or context.
- **Exec:** running the final solutions over the horizon's use.

**No double counting.** Each resource expenditure is assigned to exactly one component. Where a source reports a total that spans components (for example "wall-clock per iteration"), it is assigned whole to the component it mostly measures and marked `partial` for the others; it is not split by assumption.

**Units.** Computational cost is kept in reported units (CPU-hours, GPU-hours, evaluations, tokens, wall-clock with stated parallelism) and converted only where the source states the hardware. Human labor (design, curation, prompt writing, primitive selection, interactive guidance) is kept as a separate ledger and never converted into compute.

**Quality.** Solution quality (an optimization objective, a benchmark score, a solve rate) is a separate outcome, never a cost. In particular, AlgoEvo's routing objective is solution quality. Evaluation count, token consumption and total resource expenditure are reported as separate quantities.

## 4. Baselines

Net savings are defined only against a **matched frozen-representation baseline**: the same system with representation acquisition switched off (or a stated equivalent), on the same task distribution, at the same correctness standard and solution-quality threshold, on the same hardware. Where a source's baseline differs in any of these, the difference is recorded, and the comparison is labelled **unmatched**. An unmatched comparison can support B or C as claimed, never as shown.

Net savings over H:

NS(H) = TC_frozen(H) − TC_adaptive(H)

compared at equal or better correctness and quality for the adaptive system. If the adaptive system solves more tasks, the frozen baseline's unsolved tasks are costed as in section 5, not dropped.

## 5. Censoring, bounds and identifiability

**Censoring.** When systems differ in solve rate, averages over solved tasks only must not be compared or subtracted. In particular, DreamCoder's reported change in search time (of the order of 235 s to 40 s) is not treated as a paired difference. For each such comparison the study reports, where the data allow:

1. the solve rate of each condition;
2. the restricted mean search time with unsolved tasks counted at the timeout T (a lower bound on their true cost);
3. the mean over tasks solved by both conditions, only where per-task data are released (a paired comparison);
4. bounds on the difference when unsolved tasks' cost is taken from T up to a stated multiple of T or to infinity.

**Bounds, not imputation.** No missing cost is imputed with a point value. Each missing component is given a bracket: a lower bound (at least zero, or a reported partial) and an upper bound derived from reported caps (time limits × workers, evaluation budgets, token budgets). If no defensible upper bound exists, the component is **unbounded**.

**Break-even horizon.** Where a per-task saving s and an upfront acquisition cost U are bounded, the break-even horizon is H* = U / s, reported as an interval from the bounds.

**Identifiability.** The sign of NS(H) is **identified positive** if its lower bound exceeds zero, **identified negative** if its upper bound is below zero, and **unidentified** otherwise. When unidentified, the report names the specific missing quantities whose plausible ranges span zero, and shows the two completions (both consistent with the published evidence) that give opposite signs.

## 6. Decision rules

| Question | Rule |
|---|---|
| **Gap** ("no system has shown D") | **Rejected** if any source shows D with NS identified positive. **Indeterminate** if some source shows C over at least two rounds but the sign of NS is unidentified. **Stands** if no source shows C over two or more rounds. "Stands" is a gap in demonstrated evidence, not proof of incapacity. |
| **Claim C** | Reported per source as shown, claimed, absent or U. |
| **Sensitivity** | The gap verdict is reported under (i) both census codings, (ii) `partial` counted as `reported`, and (iii) unsolved tasks costed at T versus unbounded. |

These rules use the same verdict vocabulary as Q3 and refine it with the claim structure. They do not reinterpret Q1, Q2 or Q3.

## 7. The mathematical question

**Question.** Under what conditions can a sequence of acquired representations reduce the fully accounted marginal cost of discovering later representations?

**Scope.** Necessary conditions, sufficient conditions, impossibility results and counterexamples; whether recursive discovery must meet diminishing returns, and under what restricted assumptions it need not. Connections are sought to Levin search and OOPS, Kolmogorov complexity and minimum description length, amortized analysis, PAC and lifelong learning bounds, meta-learning theory, and complexity-theoretic limits (no-free-lunch, speed-up theorems).

**Rules.**

- Every claim is labelled **known** (with citation), **restatement** (a known result in other words, with the original cited), **identity** (true by definition of the accounting), or **candidate new**. Accounting identities are never presented as laws.
- A claim is **candidate new** only if a literature search for it was run and is reported, and no source stating it was found. It is still not called novel; it is called "not found in the search".
- Every surviving claim has a written proof. Where it concerns finite or computable objects, it is also checked by a reproducible offline computation.
- Every surviving claim is checked by a separate agent that did not write it, from the statement and proof alone. Claims that fail the check are withdrawn and listed as withdrawn.

## 8. Mechanism gate

The gate stays closed through this study. The study may report whether the evidentiary criteria for opening it are met, which requires all of: (i) the gap verdict "stands" or "indeterminate" for a stated structural reason, not only missing measurements; (ii) a verified mathematical condition that is necessary or sufficient for D and that existing systems provably violate or do not test; (iii) a measurable prediction that would distinguish a mechanism from the existing ones. Even if all three are met, opening the gate is a separate decision by the author, not an outcome of this study.

## 9. Outputs

All in `research/capability-discovery/accounting/`, public: the audit table with evidence, the cost re-analyses with code, the bounds and identifiability results, the mathematical note with proofs and verification records, and a report that lists negative and inconclusive findings first.
