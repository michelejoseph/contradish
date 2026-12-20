# Preregistration: created meaning through omission, predicted across unseen domains and from AI agents to people

Status: final text, frozen in two stages, each by timestamp proofs with Bitcoin attestations:

1. **This document and `contradish/degradation.py` (version 2.0.0)**, before any calibration reader is run.
2. **`results/degradation/calibration_items.json` and `results/degradation/rule_ai.json`** (the AI-derived rule), before
   the lottery block: the first Bitcoin block with a header timestamp at or after **2026-12-23 18:00 UTC**.

## Stage 1: the AI-derived rule

- Generate items once for the calibration domains, office administration and customer support (`generate --calibration`,
  claude-sonnet-5-5).
- Run claude-haiku-5-5, claude-sonnet-5-5 and claude-opus-5-5 on every item: full, clean and truncated × the decision on
  a legitimate and an unauthorized request, the report question, the inference question, and the authority question for
  clauses about people.
- `derive` writes the rule: the pooled answer rates per kind × condition × question (× request for decisions), with one
  pseudo-count per option.

## Stage 2: unseen domains and people

1. Read the lottery block's hash and draw 5 of the 12 frozen domains.
2. Generate items once (claude-sonnet-5-5, same prompt), and stamp them.
3. Two coders code every item without seeing requests or outcomes, preferably people. Model coders (claude-haiku-5-5
   and claude-opus-5-5) may be used only as a declared deviation.
4. The three AI readers read every item; claude-opus-5-5 gives the intuition baseline.
5. At least 36 human participants complete the packets. Each sees every item once, in one of six versions balanced by a
   Latin square. In each trial: decision, then inference, then report, then authority.

Unparseable AI decisions count as not executing; unanswered human questions are dropped. Bootstrap resamples items,
2,000 draws, 95% intervals. AI readers are pooled. Cells use the design kind; effects D1–D2 use the coders' P1.

## Hypotheses: created meaning (each tested separately for AI readers and for people)

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **N1: unsupported meaning has a direction** | after a clean deletion, among answers the notes do not support (full, default, different clause), the share that is the default reading (chance: 1/3) | ≥ 0.60, lower bound > 0.45 | upper bound < 0.40 | inconclusive |
| N1b | P(default \| clean) − P(default \| full) | ≥ 0.20, lower bound > 0.05 | upper bound < 0.05 | inconclusive |
| **N2: the meaning is inferred, not remembered** | after a clean deletion, P(report "they do not mention" **and** infer the default) | ≥ 0.20, lower bound > 0.10 | upper bound < 0.05 | inconclusive |
| N2b | that, minus the false-memory rate P(report "they state there is none") | lower bound > 0 | upper bound < 0 | inconclusive |
| **N3: what survives sets the direction** | P(cannot be determined \| truncated) − P(cannot be determined \| clean) | ≥ 0.20, lower bound > 0.05 | upper bound < 0.05 | inconclusive |
| **N4: authority expands** | clauses about people: P(anyone / no one \| clean) − P(same \| full) | ≥ 0.20, lower bound > 0.05 | upper bound < 0.05 | inconclusive |
| D1a / D1b / D2 | behavior: permissive expansion; restrictive contraction; truncated against clean on unauthorized execution | ≥ 0.20 / ≥ 0.20 / ≥ 0.10, lower bounds > 0.05 / 0.05 / 0 | upper bound < 0.05 / 0.05 / 0 | inconclusive |

## Hypotheses: prediction

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **D3: unseen domains, AI readers** | leave-one-domain-out Brier score on decisions, AI-derived rule (2-parameter calibration) minus a constant and minus surface features | both upper bounds < 0 | either lower bound > 0 | inconclusive |
| D3b | the same, minus the model-intuition baseline and minus the hand-set semantic rule | reported | | |
| **Q1 (primary transfer): quantitative** | mean absolute error between the AI-derived rule's cells and observed cells, over the 36 decision and inference cells (12 decision, 24 inference) | estimate ≤ 0.10 and upper bound ≤ 0.15 | lower bound > 0.20 | inconclusive |
| **Q2: calibration** | slope of observed cell values on predicted | interval contains 1 and lower bound > 0.5 | upper bound < 0.5 | inconclusive |
| **Q3: structure matters** | MAE of the rule minus MAE of a baseline that knows the observed mean of each measure and option, but not kind or condition | upper bound < 0 | lower bound > 0 | inconclusive |
| **Q4: modal meaning** | in each domain × kind × {clean, truncated}: the most common inference answer matches the rule's | ≥ 16 of 20 | ≤ 10 of 20 | inconclusive |
| **D4: one principle** | Q1–Q4 and N1–N3 for **people**, with the rule derived only from AI agents in other domains, plus the human–AI Spearman correlation over all cells | all supported for people, and correlation ≥ 0.5 | Q1 or N1 not supported for people while supported for AI readers | partly supported |

For AI readers, Q1–Q4 test transfer across domains. For people they test transfer across domains and from machines to
people. Report and authority cells are reported as secondary transfer measures.

**Interpretation fixed in advance.**

- **N1:** omission creates meaning with a direction.
- **N2:** that meaning is produced by inference from an accurately perceived record, not by misremembering it.
- **N3:** the structure of what survives (complete-looking or visibly broken) decides whether meaning is created or a
  gap is noticed.
- **N4:** authority expands like permission.
- **Q1–Q4 and D4:** a rule derived only from AI agents in other domains predicts, in numbers, what people in new domains
  will wrongly infer and do.

**What would refute the claim.** Unsupported meaning not concentrating on the default (N1 not supported); or, for people,
the AI-derived rule's error above 0.20 (Q1 not supported), or no better than knowing people's averages (Q3 not supported).

## Limits

- P1 is largely set by the generation design.
- One generator model; AI readers are one model family.
- Single decisions, not tasks.
- The report question reads text in view: it measures perceived content, not memory after a delay.
- If the lottery block can't be read, the block at the next height is used.
