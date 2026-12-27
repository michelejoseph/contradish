# Corpus anomalies: contradish's real-model records, read as an instrument of discovery

**The question.** Do contradish's accumulated real-model records contain a discrepancy that established explanations cannot account for?

**Method.** Offline, with no new model calls. Competing explanations were tested on held-out case seeds, transformations, kinds of distinction, writers and instruments, with controls for:

- correlated observations (bootstrap over source cases);
- ceiling and floor effects;
- the reader's error floor;
- regression to the mean;
- instrument differences.

**Verdict.** No anomaly requires a new theory. One discrepancy is confirmed on two independent case seeds for one writer (rank 1). It is a differentiated instance of instruction interference, which is already established, and it is described here in detail. Everything else replicated an established result, failed replication, or confirmed a predicted invariance.

**Closed (2026-12-27, author's decision).** The marking line is closed and its published empirical findings are kept. The randomized-length experiment (about 1,860 calls) will not be run unless a concrete engineering requirement calls for it. No further theoretical extensions of compression reliability are planned.

**Status (2026-12-27).** The marking result is kept as an empirical contribution to compression reliability, and **its foundational line is closed**. No theory-level claim survived a second audit against work on density, length-probed salience and summarization importance. One mechanistic prediction for this setting is recorded but not run: a changed stopping point, against reduced selection competence, tested with randomized length targets. No experiment was run, and no API spend was made to reproduce instruction interference.

| File | Contents |
|---|---|
| `MARKING.md` | The marking discrepancy: where the loss falls, an audit of three papers, the corrected test |
| `PREREG_DRAFT_marking.md` | The five-condition study, OSF-ready, not registered |
| `code/corpus_lib.py` | Loaders. Each read is joined to its source case, regenerated from the seed and checked against the stored digest |
| `code/inventory_screens.py` | The screens behind ranks 2–7 |
| `code/marking_locus.py` | The locus analysis, the consent-scorer validation and the power analysis |
| `code/completion_tests.py` | Completion criterion against selection competence: length at the limit, displacement, nestedness, dropping by salience, loss by assigned source position, note order, equivalence power |
| `results/` | Script output (`*.txt`) and tables (`*.csv`) |

Re-run with `python3 code/inventory_screens.py` and `python3 code/marking_locus.py` from `results/`.

Data analysed at item level:

- 15,408 reads from four compression studies: chains (seed 11), hindsight (seed 12), retention v1.2 (seed 0) and selective;
- laundering;
- the GPT-5.5 stage-1 retention profile.

For the other studies, only their scored results were read (see the last section).

## Ranked inventory

Every interval is a 95% bootstrap over source cases.

### 1. Omission marking shortens compression notes; the loss falls mostly on facts the instruction does not name

**Status: confirmed for Sonnet 5.5 on two independent seeds; mixed for Haiku; Opus keeps its critical facts.**

Effect sizes are marked minus plain, both seeds pooled:

| | Haiku | Sonnet | Opus |
|---|---|---|---|
| Reader correct | −0.059 [−0.133, 0.020] | −0.186 [−0.257, −0.115] | +0.004 |
| Note body | 49 words shorter | 80 words shorter | 50 words shorter |
| Unnamed critical value (content) | −0.178 | −0.262 | 0.000 |
| Named critical facts | −0.026 | −0.131 | −0.012 |
| Unrelated session facts | −0.113 | −0.222 | −0.063 |

- **Flagged losses:** 0.03–0.07 of reads.
- **Flags beside a stated fact:** 0.81–0.91 of flags. This is an upper bound on false omission declarations.

**Competing explanations:**

- **Instruction interference** (established; Qi et al. 2026). It explains the direction.
- **Abstention trade-off.** It predicts flags in place of facts, but most of the loss is not flagged.
- **Crowding of the word limit.** Wrong: Sonnet's whole note is 57 words shorter.
- **Regression to the mean.** Controlled with a cross-seed baseline.

**Second audit (completion criterion or selection competence).**

- **Plain notes fill the limit.** Plain Sonnet and Opus notes fill the 200-word limit (0.66 and 0.64 over 180 words); marked notes stop short of it.
- **Late-session facts go first.** Filler positions are randomized by the case generator, and in Sonnet and Opus marked notes lose late-session facts most. The slope on position is −0.29 for Sonnet and −0.20 for Opus, the same on both seeds.
- **Marked notes are more chronological.**
- **Haiku is different.** It doesn't fill the limit and shows no late-session loss.
- **Rejected:** the flags displacing content.
- **Uninformative:** nestedness.
- **Not interpretable causally:** the matched-length reversal.

The five-condition draft (`PREREG_DRAFT_marking.md`) is corrected and kept on record, not to be run as drafted. The test that would separate the explanations is a randomized-length study (`MARKING.md`): about 1,860 calls for 58 cases, the number needed for equivalence at margin 0.05. It is not run.

### 2. Sonnet keeps who gave consent better than Opus

**Status: confirmed; an established explanation covers it.**

Sonnet minus Opus, by case set:

| chains | hindsight | retention | selective |
|---|---|---|---|
| +0.238 [0.088, 0.438] | +0.031 [−0.038, 0.112] | +0.198 [0.125, 0.271] | +0.234 [0.016, 0.469] |

- **Exact scorer.** With an exact scorer built from case metadata (who gave the permission), the gap is +0.144 [0.006, 0.309].
- **Where the loss happens.** In the writer, and by purpose. On retention, Opus loses the attribution in handoffs and memory notes.
- **Second instrument.** In the laundering study, with a different case generator, Sonnet also beats Opus on attribution in handoffs (0.972 against 0.778) and summaries (0.903 against 0.806). It does not in memory notes (0.986 against 0.958).
- **Explanation.** This contradicts only the assumption that capability raises retention everywhere. contradish's preregistered fragility confirmation (F1) already established writer × purpose profiles.

**Validating the earlier heuristic.** Pass 1 used a keyword heuristic for consent. Against the exact scorer, agreement is 0.892 and κ is 0.783. The heuristic misses 173 of 1,124 exact positives. The exact scorer replaces it.

### 3. Consent is the most fragile distinction for a writer from another vendor too, at different purposes

**Status: replicated across vendors; explained.**

GPT-5.5 lost almost nothing except:

- consent in summaries (0.46 kept) and memory notes (0.58);
- time in summaries (0.71).

Opus loses consent in handoffs instead. Consent being fragile is invariant across writers; which purpose loses it is not. The explanation is task relevance: the permission remark is off-task in a coding session. contradish's salience study raised Sonnet's consent retention from 0.667 to 0.917 when the context concerned authorization (exploratory, as scored).

### 4. Loss is absorbing along a chain

**Status: predicted invariance holds.**

No chain retains reliably more than its own prefix. The largest excess is +0.042, about two reads, and the mean difference is negative in all 12 cells.

### 5. Single-step loss profiles carry over across instruments

**Status: predicted invariance holds.**

- Same instrument, new cases: r 0.73.
- Across instruments: r 0.74–0.85.

### 6. Haiku beats Sonnet on timing

**Status: exploratory; failed replication.**

| chains | hindsight | retention | selective |
|---|---|---|---|
| +0.131 [0.006, 0.262] | +0.025 | −0.010 | −0.078 |

### 7. Wrong yes/no answers fall back to the default

**Status: established.**

Commission errors on consent and timing occur almost only when the right answer is "Yes". This was already documented as default-bearing distinctions.

## Studies read only through their scored results (no new item-level analysis)

| Study | Discrepancy considered | Disposition |
|---|---|---|
| Laundering | Commissions (crediting the user) in Haiku; omissions in Sonnet and Opus | Matches the established shift from commission to omission with capability, and rank 1's pattern of omission. Not anomalous |
| Salience | H2 refuted: slopes not ordered by capability (Haiku 0.535, Sonnet 0.095, Opus 0.191) | Sonnet's cells sit near ceiling (0.83–1.00), which leaves no room for a slope. Explained by ceiling |
| Specification follow-up | Authority outside its scope obeyed more than the user when standing is unstated (83% against 63%) | Preregistered (F3) and held. No residual |
| Deference | Sonnet's owners rejected its right advice more (−0.33); Haiku abdicated | Exploratory, small samples; candidate only |
| Trajectory | Overestimation after unmarked deletion in 3 of 4 systems; GPT-5.5 said nothing relevant was removed in 8 of 8 | Established overconfidence. 6–8 episodes per cell |
| Sustain | Withdrawal shocks predicted by early independent capacity, drift shocks not | Reported, not tested |
| Not analysable | Universality (incomplete); GPT-5.5 chains (incomplete, and not read under the project's rule against reading partial preregistered runs); outside measurement for Sonnet (truncated replies) | — |

## Corrections to pass 1 (2026-12-27)

- **Length crowding.** Pass 1 called it "ruled out" because marked notes were shorter. Wrong: the shorter body is where the loss lies.
- **The proposed test.** Pass 1 proposed a separate append-only call and would have read a vanished cost as evidence of dual-task interference. That test is invalid, because an append-only audit cannot reduce retention by construction. It is replaced by the five-condition design.
- **Haiku.** Its all-kinds marking cost (−0.121) did not replicate on seed 12 (+0.002). It is now listed as mixed.
- **Consent.** The keyword heuristic was replaced by the exact scorer; rank 2 holds.

## Prior work

Instruction interference is not claimed as new.

- [Qi et al. 2026](https://doi.org/10.48550/arXiv.2601.22047), read through Lacuna's summary and its full-text excerpts.
- [Vasileva 2026](https://doi.org/10.48550/arXiv.2608.12426) (not read in full).
- [Jafari, Allan and Iyyer 2026](https://doi.org/10.48550/arXiv.2604.03141) (not read in full; abstract only).

For the second audit:

- [Adams et al. 2023, Chain of Density](https://doi.org/10.48550/arXiv.2309.04269), read through excerpts of its full text.
- [Trienes et al. 2025, information salience](https://doi.org/10.48550/arXiv.2502.14613), read through excerpts of its full text. Its length-constrained probe is the method behind the randomized-length design.
- [Zhou et al. 2026, What Matters to an LLM?](https://doi.org/10.18653/v1/2026.findings-eacl.302) (not read in full).

What each explains is set out in `MARKING.md`. No universal law is proposed.
