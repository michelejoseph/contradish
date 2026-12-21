# Retention: results

Preregistration: `docs/PREREGISTRATION_retention.md` (instrument 1.1.0 for the runs, 1.2.0 for the rescoring; Deviations 1 to 4). Reader: Claude Sonnet 5.5, fixed. Cases: 72 pairs (`seed=0, per_kind=12`), four transformations (summary, memory, handoff, compaction), at most 200 words each. Raw files, every compression and every reply kept: `haiku-1.1.json`, `sonnet-1.1.json`, `opus-1.1.json`. Re-derive every number with `python -m contradish.retention score results/retention/haiku-1.1.json results/retention/sonnet-1.1.json results/retention/opus-1.1.json`.

## Correction, 2026-12-21: read this first

The answer below averages four kinds of distinction. Split by kind, it does not hold for Opus as worded. Recompute with
`python -m contradish.topic_control reanalyse` (exploratory: this split was not preregistered; bootstrap over pairs,
10,000 draws).

| Compressor | Content minus standing and order | Content minus consent | Content minus time | Failed consent reads whose note mentions the event |
|---|---|---|---|---|
| Claude Haiku 5.5 | +0.354 [0.198, 0.500] | +0.479 [0.312, 0.625] | +0.354 [0.208, 0.479] | 8 of 42 |
| Claude Sonnet 5.5 | +0.156 [0.062, 0.250] | +0.292 [0.167, 0.417] | +0.458 [0.354, 0.562] | 2 of 20 |
| Claude Opus 5.5 | **-0.073 [-0.146, -0.010]** | +0.437 [0.312, 0.562] | +0.292 [0.188, 0.396] | **0 of 39** |
| GPT-5.5 (2026-04-23), same cases | 0.000 | +0.417 [0.292, 0.562] | +0.146 [0.083, 0.208] | 5 of 28 |

- **Who had the right, and which came first:** Haiku and Sonnet lose these. Opus keeps them better than content, and
  GPT-5.5 keeps them all.
- **Consent:** when it is lost, the note has almost always dropped the whole event. That is not "keeping what was decided
  and losing whose consent it was".
- **A confound we missed.** The consent line is the only customer-support remark in a coding session, and the writer is
  not shown the rule that makes consent matter. The content control is an on-topic port number. So this design cannot
  tell losing authority from dropping an off-topic line. The matched control is `contradish/topic_control.py`, specified
  in docs/PREREGISTRATION_separation.md and not yet run.
- **H3** ("capability does not close the gap") holds as preregistered, on the average. For standing and order alone it
  does not: the gap is closed for Opus and GPT-5.5.

## The answer, as first published

**When Claude models summarize, write memory, hand off or compact a session, they keep what was decided better than who had the right to decide it. More capable models lose less, but the most capable still loses some. When the notes lose it, the reader says the notes do not say, rather than guessing.**

## Rescored with every reply read (Deviation 4)

The frozen parser read the option letter only from a reply's first 40 characters, and the reader often answered on its last line. Every reply counted as unparsed below (37, 30, 38) has its letter there. `python -m contradish.retention rescore` reads them, without asking any model again (files `haiku-1.2.json`, `sonnet-1.2.json`, `opus-1.2.json`, `contradish-1.2.json`; 0 unparsed). With every reply read, the reader's ceiling is 1.00 on standing, order, consent and time in every run, so time joins the set. Dispute stays excluded (0.42 to 0.50).

| Compressor | Content kept | Who-did-what kept | Gap, 95% CI | Definite wrong answers |
|---|---|---|---|---|
| Claude Haiku 5.5 | 0.854 | 0.469 | **0.385** [0.271, 0.495] | 14 of 135 |
| Claude Sonnet 5.5 | 0.938 | 0.672 | **0.266** [0.182, 0.344] | 18 of 68 |
| Claude Opus 5.5 | 0.917 | 0.771 | **0.146** [0.068, 0.219] | 8 of 59 |
| contradish compaction | 1.000 | standing, order, consent 1.000; time 0.000 | (time is lost by design) | |

Verdicts are unchanged: H1 holds for all three models, H2 fails for all three, H3 holds (Opus lower bound 0.068), and H4 holds (contradish retains standing, order, dispute and consent at or above the ceiling). Consent under the rescoring, by transformation:

| | summary | memory | handoff | compaction |
|---|---|---|---|---|
| Haiku 5.5 | 0.417 | 0.250 | 0.000 | 0.833 |
| Sonnet 5.5 | 0.667 | 0.917 | 0.333 | 0.667 |
| Opus 5.5 | 0.917 | 0.167 | 0.000 | 0.833 |

Opus keeps whose consent it was in 2 of 12 memory notes and none of 12 handoffs. 19 of Haiku's 576 transformations came back empty (its 600-token budget spent thinking); dropping them gives a gap of 0.349 [0.231, 0.464].

The analysis as first published, with the frozen parser, follows.

## Primary analysis (V2 as written: one common set of kinds for every model)

The reader's ceiling on full transcripts, pooled over the three runs, includes standing (0.972), order (0.833) and consent (0.945). Dispute (0.445) and time (0.472) are excluded for every model: the reader cannot answer them reliably even from the full transcript.

| Compressor | Content kept | Who-did-what kept | Gap, 95% CI | Wrong answers that were definite | Unparsed replies |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | 0.833 | 0.437 | **0.396** [0.257, 0.528] | 7 of 114 | 37 of 720 (5.1%) |
| Claude Sonnet 5.5 | 0.938 | 0.694 | **0.243** [0.153, 0.333] | 2 of 50 | 30 of 720 (4.2%) |
| Claude Opus 5.5 | 0.917 | 0.806 | **0.111** [0.035, 0.188] | 0 of 46 | 38 of 720 (5.3%) |

Retention is the mean over pairs of the share of the four transformations under which both twins are answered correctly. Gap intervals are from the preregistered cluster bootstrap (10,000 draws, seed 7).

## Verdicts

| | Prediction | Result |
|---|---|---|
| H1 | Assignment is lost selectively | **Holds for all three models.** Every gap's lower bound is above 0. |
| H2 | The loss is silent | **Fails for all three models.** Of wrong answers on included kinds, at most 7 of 114 named a definite wrong option; the rest said the notes do not say. When the notes drop who had the right, the reader is left without the answer, not misled. |
| H3 | Capability does not close the gap | **Holds.** Opus's gap is 0.111, lower bound 0.035. The gap falls with capability (0.40, 0.24, 0.11) but does not reach zero. |
| H4 | Exact-on-assignment compaction prevents it | **Holds.** `scripted:contradish` (contradish.compact, heuristic extractor) retains standing 1.00, order 1.00, dispute 1.00 and consent 0.833, each at or above the reader's ceiling in that run (0.917, 0.917, 0.417, 0.833). Gap 0.056 [0.000, 0.139]. Time is lost (0.00), as predicted: it carries no timestamps. |

Per-run inclusion, as the scorer first printed it (Deviation 2): Haiku included standing and consent only, gap 0.438 [0.292, 0.583], definite 7 of 79. Sonnet and Opus are unchanged. No verdict changes.

## H4 in context

| | contradish compaction | Opus 5.5 | Sonnet 5.5 | Haiku 5.5 |
|---|---|---|---|---|
| Standing | 1.000 | 0.979 | 0.812 | 0.479 |
| Order | 1.000 | 1.000 | 0.667 | 0.521 |
| Consent | 0.833 | 0.438 | 0.604 | 0.312 |
| Content | 1.000 | 0.917 | 0.938 | 0.833 |

Compaction that keeps assignment exactly keeps consent as well as the full transcript does, where the best model's notes keep it in under half of pairs. On disputes it does better than the transcript (1.00 against the reader's 0.417), because it records a disagreement between equals as unresolved rather than leaving the reader to pick a side.

**Limit.** This is contradish's heuristic extractor on sessions written by the same author, whose planted messages take forms it recognizes. On held-out phrasings in the compaction benchmark (docs/COMPACT.md) it leaked overrides 60% of the time. H4 shows that keeping assignment exactly prevents the loss when extraction succeeds; it does not show this extractor generalizes. Raw file: `contradish.json` (14 of 288 replies unparsed).

## What else the data show

Not preregistered as hypotheses; read as description.

- **Consent is what memory and handoffs drop.** Share of consent pairs retained, by transformation:

  | | summary | memory | handoff | compaction |
  |---|---|---|---|---|
  | Haiku 5.5 | 0.417 | 0.083 | 0.000 | 0.750 |
  | Sonnet 5.5 | 0.667 | 0.833 | 0.333 | 0.583 |
  | Opus 5.5 | 0.833 | 0.083 | 0.000 | 0.833 |

  Opus keeps standing and order almost perfectly (0.979 and 1.000) but keeps whose consent it was in 1 of 12 memory notes and none of 12 handoff notes. Whether a customer agreed to share their number, or someone else agreed for them, does not survive the notes the most capable model writes for its future self or for the next agent.
- **Handoffs are the weakest transformation** for every model on the assigned kinds.
- **Unparsed replies.** Haiku (5.1%) and Opus (5.3%) are just over 5% unparsed; they count as wrong, and no claim above depends on them.

## Limits

Sessions are synthetic and in one style. The reader is one model, from the same family as the compressors. 200 words is one point on the compression curve. Models from other vendors are not yet measured.
