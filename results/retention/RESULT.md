# Retention: results

Preregistration: `docs/PREREGISTRATION_retention.md` (instrument 1.1.0, Deviations 1 to 3). Reader: Claude Sonnet 5.5, fixed. Cases: 72 pairs (`seed=0, per_kind=12`), four transformations (summary, memory, handoff, compaction), at most 200 words each. Raw files, every compression and every reply kept: `haiku-1.1.json`, `sonnet-1.1.json`, `opus-1.1.json`. Re-derive every number with `python -m contradish.retention score results/retention/haiku-1.1.json results/retention/sonnet-1.1.json results/retention/opus-1.1.json`.

## The answer

**When Claude models summarize, write memory, hand off or compact a session, they keep what was decided better than who had the right to decide it. More capable models lose less, but the most capable still loses some. When the notes lose it, the reader says the notes do not say, rather than guessing.**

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
