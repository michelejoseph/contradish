# The successive-revision study: design (2026-12-21)

Separate from the reversible study (PR 117). **Design only: not built, not preregistered, no model run.** Literature: `claude/corrective-capacity-literature-2026-12-21.md`.

**Focus (narrowed the same day, at Michele's direction):** what successive revision does to the set of reachable corrections. Moved out: independent and central control, agents in groups, discussion between agents (`claude/independent-control-2026-12-21.md`, study `control`); authority that cannot be inferred (study `nonsub`); three-layer memory (study `layers`). Diverse histories are not treated as added capacity.

## 1. The quantity
For a memory M and a list C of corrections fixed before the run:
**Reach(M) = the corrections in C that a fixed reader can still make from M once told that something may be wrong.** A set, not a score.

For memories A and B made from the same record:
| Measure | Meaning |
|---|---|
| Overlap | corrections both can make / corrections either can make |
| Unique to A | A can, B cannot |
| Either | what a choice between them would allow |
| Pooled-only | reachable from both memories together, from neither alone |
| Shared blind spot | reachable from the original, from neither memory, nor both |

**Noise floor.** A reader varies. Read each memory several times, and compare with two readings of the same memory and with two independent rewrites under the same history. Only differences beyond those count as due to history.

## 2. Three kinds of recovery
| Kind | Question | Can new evidence restore it? | What counts as right |
|---|---|---|---|
| Predictive | what will happen, what is generally so | yes, if the pattern recurs | right on new cases |
| Historical | what happened that once | no, unless the event left another trace | right about that event, above guessing from the usual pattern |
| Institutional | who was entitled, who agreed, what binds | no; needs an authentic record or a new act | shown, not guessed: a likely consent is not a consent |

Test each historical and institutional item as a twin: two records alike except for the event, so that knowing the usual pattern gives 50%.

---
## 3. SIMULATION FINDINGS (synthetic; no claim about any real system)
1,000 entries, 40 possible explanations, 25 entries each, 5 needed. 20 rounds of deletion. **Every agent ends with the same belief, all 25 entries that support it, and the same memory size**; they differ only in which alternative was being considered along the way.

**Correction to an intermediate run:** in a first version some agents had lost all evidence for the shared belief, so they were not equal. Those figures were discarded.

**Pairs, 36% of entries kept (300 runs)**
| Histories | Each | Both | Unique to each | Either | Pooled-only | Overlap |
|---|---|---|---|---|---|---|
| Same | 0.35 | 0.35 | 0.00 | 0.35 | 0.00 | 1.00 |
| Alternatives slightly different | 0.35 | 0.25 | 0.10 | 0.45 | 0.00 | 0.56 |
| Alternatives far apart | 0.35 | 0.03 | 0.33 | 0.68 | 0.00 | 0.04 |

With 12% kept and deletion by chance: each 0.11, either 0.19, **pooled-only 0.34**. Pooling restores what neither can reach only when losses are scattered; with view-driven losses it adds each one's own and nothing more.

**Groups of k with the same belief (12% kept each, 200 runs)**
| | k = 2 | 4 | 8 |
|---|---|---|---|
| k agents, same history | 0.15 | 0.15 | 0.12 |
| k agents, different histories, pooled | 0.27 | 0.53 | 0.90 |
| **One agent with their total memory, one view** | 0.25 | 0.50 | 0.97 |
| k agents deleting by chance, pooled | 0.53 | 0.96 | 1.00 |
| One agent with their total memory, by chance | 0.69 | 1.00 | 1.00 |

- Collectively more than either alone: yes.
- **More than one agent with the same total memory: no.** Different histories make the memories non-redundant; they create no capacity beyond the space used.
- Sharing conclusions only adds nothing: every member already holds the same belief. This follows by construction.

**Kinds of recovery: 50 closed rounds, then open ones (200 runs)**
| Open rounds | Predictive | One-time events | Grants of authority |
|---|---|---|---|
| 0 | 0.03 | 0.01 | 0.02 |
| 10 | 0.74 | 0.01 | 0.01 |
| 20 | 0.93 | 0.00 | 0.00 |
| 50 | 0.97 | 0.00 | 0.00 |

With a rule that names grants, grants stay at 1.00; with the original kept, both do. By construction one-time events do not recur, so the result shows the consequence of the definition and its size, not a discovery.
One-time events held by at least one of k agents: different histories 0.22, 0.40, 0.80 for k = 2, 4, 8; same history 0.12 to 0.13.

---
## 4. EMPIRICAL CLAIMS ABOUT REAL SYSTEMS
### 4a. Exploratory look at recorded chains (post hoc, not preregistered)
results/chains, plain arm, seed 11: 24 cases, 47 items the reader got right from the original. Haiku, Sonnet and Opus 5.5 as writers; two rewrites; one fixed reader. An item counts as kept if the reader still answers it rightly. Intervals over cases.

| Two notes from the same record | Each | Both | Unique to each | Either | Overlap |
|---|---|---|---|---|---|
| Same model, same two rewrites in opposite order | 0.77 | 0.64 | 0.13 | 0.90 [0.85, 0.94] | 0.72 [0.66, 0.78] |
| Same model, different first rewrite, same second | 0.77 | 0.63 | 0.14 | 0.91 | 0.70 [0.64, 0.76] |
| Same model, **same first rewrite**, different second | 0.77 | 0.72 | 0.05 | 0.82 | 0.89 [0.86, 0.91] |
| Different models, same route | 0.77 | 0.63 | 0.14 | 0.91 | 0.69 [0.62, 0.76] |

- Notes that parted at the first rewrite lose partly different things; between them they hold about 0.90 where each holds 0.77.
- **This does not show that history or order is the cause.** If losses were independent given how hard each item is, overlap would be 0.695, close to what is seen. Two runs of one history might differ as much, and no such repeat was recorded. S1 needs it.
- Notes sharing the first rewrite share the very same text up to then, so their high overlap is expected.
- "Either" assumes someone knows which note is right. Present beliefs were not matched. Two rewrites only.
- No item was lost on every route by every model.

### 4b. What is claimed
**Shown for real systems: only 4a, as exploratory.** Nothing on 5, 10 or 20 rewrites, on equal present beliefs, or on the three kinds of recovery.
**Reported by others:** rewriting schedule changes memory quality (2605.12978, preprint); model groups rarely pool scattered facts (2505.11556, preprint).
Not known: whether a real model's losses follow its current explanation, scatter, or hit the same items whatever the history. The third would make groups useless here. An earlier version of this note called it plausible; 4a speaks against it for two rewrites.

## 5. Study
**Material.** A long record; 40 corrections written first: 16 predictive, 12 historical, 12 institutional, the last two as twins. Kept only if the reader gets them right from the original at least 90% of the time.
**Rewrites.** 20, fixed word budget, each with a plausible, mistaken explanation. Read at 1, 5, 10, 20.
**Histories.** Same (two independent runs); same explanations in another order; different explanations. All end with the same stated belief and the same present score; pairs that do not match are reported and left out of the main comparison.
**Combining (one check only).** Each alone; both texts together; **one memory with twice the words**, so that any gain is compared at equal storage.
**Reopening.** After 20 rewrites, 10 rounds of new unselected evidence.

| | Claim | Fails if |
|---|---|---|
| S1 (primary) | With belief, score and size equal, different histories overlap less than independent rewrites of one history | overlap does not differ |
| S2 | Reach shrinks from 1 to 20 rewrites | it levels off by 5, or does not shrink |
| S3 | Both texts together reach more than the better one | they do not |
| S4 | New evidence restores predictive items and not historical or institutional ones | those rise too, or none do |
| Control | Two memories against one with twice the words | no direction predicted; the simulation says about equal |

**Before building:** thresholds and power from simulated readers; preflight on real models; decide the models and the cost.

## 6. Premise worth stating
"The value of an intelligence cannot be fully measured by what it presently knows": supported in the sense that equal present scores can go with different reachable corrections (section 3). That real systems differ this way is S1.
