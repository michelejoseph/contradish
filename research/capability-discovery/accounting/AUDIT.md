# Expanded prior-art audit (addendum 2, section 2)

Public. Each source is classified against the four claims of the protocol: **A** discovers reusable principles; **B** they make later problem-solving cheaper; **C** they make later principle discovery cheaper; **D** this repeats with positive cumulative savings after all costs. Values are **shown**, **claimed**, **absent** or **U** (not determinable from what was read). Evidence for A or B never counts toward C or D. Cost components follow section 3 of the protocol: **Disc**overy, **Ver**ification, **Store**/retrieval, **Exec**ution, coded `reported`, `partial`, `bounded` or `not reported`.

The audit's duty was to look for precedents that would **invalidate** the gap (a source showing D with net savings identified positive). None was found. Every source found is listed, including those that were only partly read.

## Classification

| Source | A | B | C | D | Disc | Ver | Store | Exec | Baseline |
|---|---|---|---|---|---|---|---|---|---|
| OOPS (Schmidhuber 2002–2004) | shown | shown (within run) | claimed (estimated) | absent | reported | partial | partial | reported | unmatched |
| Gödel machines (Schmidhuber 2003–2006) | absent (no experiments) | absent | absent | absent | n/a | n/a | n/a | n/a | none |
| Self-referential meta learning, FME (Kirsch and Schmidhuber 2022) | U | claimed | claimed (iterations only) | absent | partial (iterations) | not reported | not reported | not reported | partly matched (hill climbing) |
| Dream decompiling (Palmarini et al. 2024) | shown | shown (vs DreamCoder) | absent | absent | bounded (per domain) | not reported | not reported | partial | matched system, same budget |
| AM (Lenat 1976–1984) | shown | U | absent | absent (stalled) | not reported | not reported | not reported | not reported | none |
| Eurisko (Lenat 1983) | shown | claimed | claimed | absent | not reported | not reported | not reported | not reported | none |
| AlphaDev (Mankowitz et al. 2023) | shown | shown (execution) | absent | absent | not reported in what was read | partial | n/a | reported | human benchmarks |
| AlphaGeometry 1 and 2 (Trinh et al. 2024; Chervonyi et al. 2025) | shown | contested | absent | absent | not reported in what was read | partial | n/a | partial | contested (see below) |
| STOP, self-taught optimizer (Zelikman et al. 2023), found by search | shown | claimed (quality at fixed budget) | absent | absent | not reported | not reported | not reported | not reported | seed improver only |
| DreamCoder (Ellis et al.), census source DC, re-analysed | shown | shown (within run, unmatched) | not shown | absent | partial / unbounded | not reported | partial | reported | within run |
| AlgoEvo (census source AGE), re-analysed | claimed | claimed (method comparison) | absent | absent | partial (evaluations, tokens) | partial | not reported | not reported | other methods, not frozen self |
| Darwin Gödel Machine (census source DGM) | shown | claimed (quality) | claimed | absent | partial | partial | not reported | not reported | ablation without self-improvement |
| EvoLib (arXiv 2605.14477), found by search | U | claimed | U | U | partial (cost breakdown table) | partial | partial | U | stated as same budgets |
| Gödel Agent (arXiv 2410.04444), found by search | U | U | U | U | U | U | U | U | not assessed |

Gödel Agent and EvoLib were found late and read only at abstract or snippet level; they are listed so that a reader can follow them up, not classified on evidence. Lilo (arXiv 2310.19791) was found but not read.

## Notes per source

**OOPS.** The strongest accounting precedent, and the closest to C. One run solved 30 tasks of the language 1ⁿ2ⁿ and then the Towers of Hanoi for up to 30 disks. The paper reports the total search, including every tested prefix and every failed program, as about 679 billion time steps over about four days, testing about 94 billion prefixes ([Schmidhuber 2004](https://doi.org/10.1023/B:MACH.0000015880.99707.b2)). The universal 1ⁿ2ⁿ solver, once found, solved the remaining 24 tasks of that family within about 20 ms (A and B). The "factor of 1000" speed-up of the Hanoi discovery from reusing it is **estimated** from the probability of the solver under the shifted prior, not measured. The only baseline is an unmatched run with a different instruction set that failed beyond 3 disks in about a week. So C is claimed for one transfer, not shown over two rounds. The paper's own limitations are the key negative: earlier tasks help only when related to later ones, a badly chosen curriculum can cost more than solving the final task directly, and the system does not invent its own subtasks. Theoretically, OOPS spends half its search time on extensions of the most recent solution and half on fresh programs. That bounds the price of trying reuse by a constant factor, which is a known form of insurance against reuse that does not help.

**Gödel machines.** A theoretical design that rewrites itself only after proving that the rewrite increases a utility that already counts the cost of the proof search ([Schmidhuber, arXiv 2003–2006](https://doi.org/10.48550/arXiv.cs/0309048) (not read in full)). It is a precedent for complete accounting **by construction**, but the paper reports no implementation or measurement, so it shows none of A to D empirically. It does not invalidate an empirical gap.

**Self-referential meta learning (FME).** The work by Kirsch and collaborators on self-improvement without explicit meta-optimization resolves to [Kirsch and Schmidhuber 2022](https://doi.org/10.48550/arXiv.2212.14392). On Cartpole, self-modifications are reported to improve later self-modifications, giving faster learning than tuned hill climbing; effort is counted in iterations, with no wall-clock or compute figures, and the authors call the evaluation minimalistic. This is the nearest claim to C in the meta-learning literature, but it is counted in iterations on one task, so it does not meet A (reuse on new tasks) and does not show cost.

**Dream decompiling.** The DreamDecompiler variants choose library candidates with DreamCoder's recognition model and reach higher held-out solve rates in intermediate cycles, by 13.25% at the peak in list processing ([Palmarini et al. 2024](https://doi.org/10.48550/arXiv.2306.07856)). Per-cycle compute is not reported, and the extra chunking step is not costed. Total run cost is bounded by the stated hardware and run time: about half a day per domain on one A40 GPU with 20 CPUs, over a day for two domains. B is shown against a matched system; C and D are absent.

**AM and Eurisko.** AM's ultimate limitation was, in the authors' own account, its inability to discover new, powerful, domain-specific heuristics for the fields it opened ([Lenat and Brown 1984](https://doi.org/10.1016/0004-3702(84)90016-X) (not read in full)). This is the historical precedent for discovery stalling, the opposite of D. Eurisko claimed heuristics that help discover heuristics ([Lenat 1983](https://doi.org/10.1016/s0004-3702(83)80005-8) (not read in full)), but Lenat reports that mutating heuristics directly almost always produced useless rules until a representation language for heuristics was built by hand. No costs are reported.

**AlphaDev.** It discovered faster fixed and variable sorting routines, including reusable "swap" and "copy" moves, now in LLVM libc++, up to 70% faster on short sequences ([Mankowitz et al. 2023](https://doi.org/10.1038/s41586-023-06004-9) (not read in full)). This is A and an execution-cost benefit (E). Nothing I read reports the moves being used to make a later discovery cheaper, so C and D are absent.

**AlphaGeometry.** The learned model proposes auxiliary constructions ([Trinh et al. 2024](https://doi.org/10.1038/s41586-023-06747-5) (not read in full); [Chervonyi et al. 2025](https://doi.org/10.48550/arXiv.2502.03544) (not read in full)). Its benefit over a cheap baseline is contested. Random auxiliary points with the symbolic engine, on CPUs only, solved 24 of the IMO-30 problems, matching AlphaGeometry's corrected count, and a heuristic method solved 28, under a 1.5-hour budget on a 64-core machine ([Duan et al. 2026](https://doi.org/10.18653/v1/2026.acl-long.991) (not read in full)). That is a near-matched baseline that removes the case for B on that benchmark. C and D are absent.

**STOP.** A self-taught optimizer improves its own improver; downstream performance rose over one to three rounds with GPT-4 ([Zelikman et al. 2023](https://doi.org/10.48550/arXiv.2310.02304) (not read in full)). Improvement is measured as quality at fixed budgets, not as lower cost. Costs are given only asymptotically, and with weaker models performance degraded. A is shown; B as defined here (lower cost) is only claimed; C and D are absent.

**DreamCoder, AlgoEvo, DGM.** Re-analysed in `ACCOUNTING.md`. DreamCoder's per-task gains are B within one run; the cost of its compression step is not logged, so C cannot be shown. AlgoEvo's fewer evaluations and tokens compare it with other methods, not with a frozen copy of itself, and its successive-round results are quality at a fixed budget. DGM reports quality across iterations and a total cost of about USD 22,000 per run, not a falling cost of discovery.

## Result of the search for invalidating precedents

No source shows C over two or more rounds with cost measured against a counterfactual, and none shows D. The closest are OOPS (C for one transfer, estimated, with the most complete accounting of any source), FME (C claimed in iterations on one task), and DreamCoder's released log (the wake-search cost per new library entry falls and then rises within one run, with compression unmeasured). The gap is therefore **not invalidated** by the expanded audit.

## Coverage

OOPS was read through a fetch tool's accounts of the full text, section by section. FME and dream decompiling were read through accounts of the full text. AlgoEvo's tables were read in a fetched account of the PDF. All other sources were read at abstract or summary level and are marked "(not read in full)". The search terms in protocol section 2 were run on the web; preprints from the last few weeks may be missing.
