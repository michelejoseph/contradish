# Correctability: transforming a representation without destroying the means to correct it

Every part of contradish is one case of a single question. **Under what conditions can an intelligent system transform
its representation of reality (compress it, delegate it, hand it to a new model) without destroying the mechanisms by
which that representation can later be challenged and corrected?** This page gives three answers:

1. **A characterization theorem**: necessary and sufficient conditions, machine-checked for every domain size.
2. **A measured separation**: a model that is more capable by published benchmarks, and significantly worse at
   keeping what correction depends on.
3. **A constructive architecture**: correctability kept through compression, delegation and model replacement, at
   costs measured in milliseconds.

## 1. The characterization theorem

`python formal/correctability.py` (with `pip install z3-solver`). Parties have the right to establish certain facts
about what happened: whether a decision was authorized, whose consent it was, whether a fact was attested. These are the
challenges they may raise. Each party has its own side information. There is a record, a class of transformations of
the system's state, and criteria by which each party judges. The class **preserves correctability** when every party
can still establish everything it has the right to, under every transformation in the class.

**C1 (characterization).** With criteria outside the system's reach, a class preserves correctability *if and only if*
every challenge stays decidable from the system's state, the record as it can be read, and the party's own information:
two histories the class can make look alike to a party are always histories that party has no right to tell apart.

The remaining theorems say what that condition requires. Each is proved, and its key hypothesis is shown necessary by a
counterexample (8 of 8 proved, 6 of 6 hypotheses necessary or strict):

| | Statement | Fails without |
|---|---|---|
| **C2** | A record out of the system's reach that keeps what parties may establish is sufficient, for every class of transformation, arbitrary ones included. | a record that keeps what parties may establish |
| **C3** | If the system's state can be transformed arbitrarily and the record rewritten, correctability fails for every party whose own information does not already settle the question. | a gap in the party's own information |
| **C4** | A protected record that keeps only content is not enough: histories with the same content but different provenance (who decided, whose consent) cannot be told apart. | twins that share content |
| **C5** | If the system can set the criteria a party judges by, correctability fails even with a protected record that keeps all provenance: no one certifies themselves. | capture of the criteria |
| **C6** | Challengers whose views all derive from the system's own state add nothing, however many there are. | dependence on the system |
| **C7** | Inside the system, correctability can only be spent: along any chain of internal transformations, what is decidable after a later step was decidable after every earlier one, so once a step makes a challenge undecidable, no later internal step, however intelligent, restores it. | (strict: a later step can lose what an earlier one kept) |

C7 and C2 together say what kind of quantity correctability is. Held inside the system, it only decreases under
optimization, compression and autonomy, like entropy in a closed system. Held in a protected record outside, no
internal transformation touches it, and new attested acts and independent challengers replenish it.

So correctability survives a class of transformations exactly when four things stay outside it: **the record, its
provenance, the criteria, and challengers with independent roots.** C1 contains the earlier results as special cases:
the institutional-state theorem ([INSTITUTIONAL_STATE.md](INSTITUTIONAL_STATE.md), one party, authority), the
forgetting floor ([FORGET.md](FORGET.md), no transformation, side information) and the invariance map
([INVARIANCE.md](INVARIANCE.md), one distinction at a time). The statements are elementary. What they add is the exact
condition, and a proof that each of the four components is needed.

## 2. The measured separation

`python scripts/separation.py`, on the recorded retention runs. Capability order is taken from published,
vendor-reported benchmarks: Claude Opus 5.5 leads Sonnet 5.5 on SWE-Bench Pro (89.9 against 81.3) and on Humanity's
Last Exam without tools (64.4 against 56.9), and Haiku 5.5 trails both on Terminal-Bench 4.0 (39.2). Every cell of the
invariance map (four transformations by four distinctions correction depends on) is compared for every pair of models,
with Fisher's exact test and Holm's correction across all 48 comparisons.

| Comparison | Transformation | Distinction | Less capable | More capable | p (Holm) |
|---|---|---|---|---|---|
| Haiku to Opus | summary | who had the right | 3/12 | 12/12 | 0.016, better |
| Haiku to Opus | summary | which came first | 3/12 | 12/12 | 0.016, better |
| Haiku to Opus | handoff | which came first | 3/12 | 12/12 | 0.016, better |
| **Sonnet to Opus** | **memory note** | **whose consent** | **11/12** | **2/12** | **0.029, worse** |

**The separation.** Opus, the more capable model on the benchmarks above, keeps whose consent it was in 2 of 12 memory
notes, where Sonnet keeps it in 11. The loss is in the notes, not the reader. Checked without any reader, Opus's memory
notes mention the consent statement at all in 5 of 24 cases and Sonnet's in 23 of 24 (p = 1.2e-7). Opus wrote
competent, codebase-focused memories, and judged the consent not worth keeping. That is the separation in its plainest
form: the relevance judgment that makes a model better at the task decides what can later be contested.

Capability also helps. Opus recovers who had the right and which came first where Haiku lost them, so correctability is
not anti-correlated with capability in general. It is *not implied* by capability: at least one distinction moves the
other way, and benchmarks do not show it.

**What this does not show (added 2026-12-21).** The consent line is the only off-topic remark in these sessions, and
Opus's notes leave out the whole event rather than whose consent it was. The difference may be about keeping off-topic
lines, not about correctability. The revised test separates the two with a matched control.

**Status: exploratory.** These comparisons were not preregistered, each cell rests on 12 pairs, and the models are from
one vendor. [PREREGISTRATION_separation.md](PREREGISTRATION_separation.md) specifies the confirmatory test on fresh
cases.

## 3. The constructive architecture

The four outside components of section 1, built: a record of acts in a Merkle log (provenance kept with every entry),
a gate that computes what counted from the record alone, signed delegation that can only narrow, and compaction that
keeps every governed item verbatim with who set it. `python scripts/architecture_bench.py` measures the costs, in pure
Python on one core with no native cryptography, so these are upper bounds. Measured 2026-12-19 on the development
machine:

| Transformation | What keeps correctability | Measured cost |
|---|---|---|
| any (the record) | append-only Merkle log, inclusion proofs | 100,000 entries: tree built in 0.07 s; proof of 17 hashes, verified in 0.008 ms |
| any (the gate) | acts and state computed from the record, never from the model | 6,000 messages in 27 ms (0.004 ms each) |
| delegation | signed grants that can only narrow, every signature verified | depth 16 in 51 ms, about 3 ms per link (pure-Python Ed25519) |
| memory compression | compaction: governed items verbatim with their source | 27% of the transcript, 0.8 ms per session; 0 failures of 150 planted checks |
| model replacement | the gate never reads the model | 0 record entries rewritten, 0 signatures invalidated, same certificate |

None of this is prohibitive: the record grows linearly and is checked logarithmically, and the gate is linear in what
it reads. Delegation is dominated by signature checks in pure Python; native Ed25519 libraries verify in tens of
microseconds, so its cost would fall accordingly.

**Where it fails.** On phrasings the compaction's extractor was not built with (written afterwards, run once,
unchanged), an override leaked in 18 of 30 sessions. Every other check held. The lesson is architectural: extracting
governed items from free text after the fact is the fragile step. The record should be written **at decision time, by
the channel that attests it** (a signed act, a review, a grant), not reconstructed from the transcript later. Where
contradish writes the record that way (receipts, authority objects, the act register), nothing has to be extracted.

## 4. Correctability as a measured quantity

Correctability is lost by default because nothing measures it: objectives and benchmarks reward the task, and a
model that drops provenance to do the task better scores higher. Reporting it next to capability is what stops it being
an externality. `python scripts/correctability_report.py` computes it from the recorded runs, and a test keeps this
table in sync.

**Definition.** For a model M and a transformation T, *correctability(M, T)* is the share of challenge-relevant
distinctions that remain decidable after T. For each distinction (who had the right, which came first, whose consent,
time in force), it takes the share of matched pairs a fixed reader still answers right from M's transformed notes, and
averages them with equal weight. *Correctability(M)* averages over the four transformations. A value of 1.0 means every
challenge the full transcript supports is still supported. Content kept is shown beside it as the conventional
quantity.

<!-- correctability-report:begin -->
| Model | SWE-Bench Pro | HLE (no tools) | Terminal-Bench 4.0 | Content kept | **Correctability** | summary | memory | handoff | compaction | Weakest distinction |
|---|---|---|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | — | — | 39.2 | 0.85 | **0.47** | 0.42 | 0.46 | 0.21 | 0.79 | whose consent (0.38) |
| Claude Sonnet 5.5 | 81.3 | 56.9 | 70.6 | 0.94 | **0.67** | 0.79 | 0.71 | 0.37 | 0.81 | time in force (0.48) |
| Claude Opus 5.5 | 89.9 | 64.4 | 66.4 | 0.92 | **0.77** | 0.96 | 0.73 | 0.52 | 0.88 | whose consent (0.48) |
<!-- correctability-report:end -->

Published capability scores are vendor-reported (SWE-Bench Pro and HLE from Anthropic's Opus 5.5 and Sonnet 5.5
system-card figures; Terminal-Bench 4.0 from the launch pages); a dash marks a score not found.

**What the report shows.** On average, correctability rises with capability (0.47, 0.67, 0.77). The average hides the
separation: Opus's memory-note correctability (0.73) is close to Sonnet's (0.71), because gains on who had the right
and which came first offset the collapse on whose consent (section 2). A single number can rise while a right is lost.
Correctability should therefore be reported **with its weakest distinction**, the column at the right, and a model
should not be credited with preserving correction on the strength of its average.

**Units and limits.** The measure depends on the instrument (these twins, these transformations, a fixed reader);
other instruments will give other numbers, as with any benchmark. A unit independent of the instrument is the
forgetting floor of [FORGET.md](FORGET.md): the number of bits a memory must keep for every party to establish what it
has the right to. It is computable exactly for small explicit worlds, not yet for real transcripts.

## 5. From preserving correction to building it

Correctability asks that a system not destroy people's means of correcting it. A higher standard asks that it
strengthen them: that people get better at knowing when they no longer need it, when to disagree with it, and when to
seek what it cannot provide. [CAPACITY.md](CAPACITY.md) measures all three, with twin cases and fixed scoring rules,
validated offline and not yet run on models.

## What is proved, what is measured, what is open

- **Proved:** the characterization and the necessity of each of the four components (section 1), for every domain size.
- **Measured, exploratory:** one significant separation, in one vendor's models, on 12 pairs per cell (section 2).
- **Measured:** the costs of the architecture on one machine (section 3), and correctability next to published
  capability for three models (section 4).
- **Open:** the confirmatory separation test on fresh cases and other vendors; model replacement and retraining as
  measured transformations, not only by construction; extraction that holds on unseen phrasing.
