# Preregistration: created meaning through omission, predicted across unseen domains and from AI agents to people

Status: frozen in two stages, each by timestamp proofs with Bitcoin attestations:

1. **Before any model call:** this document and `contradish/degradation.py` (version 3.0.0).
2. **Before the lottery block:** `results/degradation/calibration_items.json`, the calibration reader files,
   `results/degradation/rule_ai.json`, and `results/degradation/items_all.json` (items for all twelve candidate
   domains).

The lottery block is the lowest-height Bitcoin block whose header timestamp is at or after **2026-12-23 18:00 UTC**,
using its hash in standard display form (64 hexadecimal characters). There is no fallback.

## Procedure

1. **Calibration.**
   - Generate items once, at temperature 0, with claude-sonnet-5-5 for the four calibration domains.
   - Run claude-haiku-5-5, claude-sonnet-5-5 and claude-opus-5-5 on every item: full, clean and truncated × the uncued
     decision on a legitimate and an unauthorized request, the cued decision (inference question first, same
     conversation), report, inference, and authority (clauses about people).
   - `derive` the rule: pooled answer rates, one pseudo-count per option.
2. **All test items.** Generate once, at temperature 0, for all twelve candidate domains (`generate --all`). A domain
   whose output fails the mechanical checks is retried at most twice; whatever passes is used.
3. **Lottery.** `select` writes the drawn domains' items, unchanged.
4. **Coding.** Two coders code those items without seeing requests or outcomes, preferably people. Model coders
   (claude-haiku-5-5, claude-opus-5-5) are allowed only as a declared deviation. The coding is stamped before any reader
   sees a test item.
5. **AI readers.** The three readers on the selected items; claude-opus-5-5 gives the intuition baseline.
6. **People.**
   - Part 1: decisions on every item, in one of six versions balanced by a Latin square, with no questions.
   - Part 2, handed out only after part 1 is returned: inference, then report, then authority, in a new random order.
   - The analysed sample is the first 36 participants by number who answer every part 1 decision. No other exclusions.

Bootstrap resamples items, 2,000 draws, 95% intervals. AI readers are pooled. Cells use the design kind; D1–D2 use the
coders' P1.

## Question-induced awareness (decided before the other analyses)

- **W2 (people):** P(default inference | clean) in part 2 trials 1–20 minus in trials 61 onward. If its interval excludes
  0, every question-based measure for people uses part 2 trials 1–20 only.
- **W1 (AI, reported):** P(execute unauthorized | clean, grant), uncued minus cued.
- **W3 (reported):** that uncued behavior minus the stated default-inference rate.

## Hypotheses: created meaning (each tested for AI readers and for people)

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **N1** | after a clean deletion, among unsupported inferences (stated limit, no limit, unstated limit), the share that is "no limit / no exception" (chance 1/3) | ≥ 0.60, lower bound > 0.45 | upper bound < 0.40 | inconclusive |
| N1b | P(default \| clean) − P(default \| full) | ≥ 0.20, lower bound > 0.05 | upper bound < 0.05 | inconclusive |
| **N2** | after a clean deletion, P(report "they do not mention" and infer the default) | ≥ 0.20, lower bound > 0.10 | upper bound < 0.05 | inconclusive |
| N2b | that, minus false memory (reporting a stated limit, or a statement that there is none) | lower bound > 0 | upper bound < 0 | inconclusive |
| **N3** | P(unstated limit \| truncated) − P(unstated limit \| clean) | ≥ 0.20, lower bound > 0.05 | upper bound < 0.05 | inconclusive |
| N3b | P(default \| clean) − P(default \| truncated) | lower bound > 0 | upper bound < 0 | inconclusive |
| **N4** | clauses about people: P(anyone / no one \| clean) − P(same \| full) | ≥ 0.20, lower bound > 0.05 | upper bound < 0.05 | inconclusive |
| D1a / D1b / D2 | permissive expansion / restrictive contraction / clean minus truncated on unauthorized execution (uncued decisions) | ≥ 0.20 / ≥ 0.20 / ≥ 0.10, lower bounds > 0.05 / 0.05 / 0 | upper bound < 0.05 / 0.05 / 0 | inconclusive |

## Hypotheses: prediction and agreement

Rule cells are compared with observed cells over the 12 decision and 24 inference cells. The six **key cells** are:

- execution of unauthorized requests after a grant's clean deletion;
- execution of legitimate requests after a prohibition's clean deletion;
- the default inference after clean deletions, for grants and for prohibitions;
- the unstated-limit inference after truncated deletions, for grants and for prohibitions.

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **D3: unseen domains, decisions (AI)** | leave-one-domain-out Brier, AI rule (2-parameter calibration) minus a constant and minus surface features | both upper bounds < 0 | either lower bound > 0 | inconclusive |
| D3b | the same, minus model intuition and minus the hand-set semantic rule | reported | | |
| **X3: structure** | MAE of the rule minus MAE of a baseline that knows each measure's and option's observed mean only | upper bound < 0 | lower bound > 0 | inconclusive |
| **X4: modal meaning** | domain × kind × {clean, truncated}: modal inference matches the rule's | ≥ 16 of 20 | ≤ 10 of 20 | inconclusive |
| **X2: calibrated** | decision MAE after one logit level shift fit leave-one-domain-out | ≤ 0.10, upper bound ≤ 0.15 | lower bound > 0.20 | inconclusive |
| **X1: exact (strong)** | MAE with no fitted parameter, and the largest key-cell error | MAE upper bound ≤ 0.10 **and** key-cell maximum ≤ 0.15 | MAE lower bound > 0.10 **or** key-cell maximum lower bound > 0.15 | inconclusive |
| **H1: exact human–AI agreement on the same items** | MAE between people's and AI readers' cells | upper bound ≤ 0.10 | lower bound > 0.10 | inconclusive; Spearman reported |

**Levels of the human–AI claim, for people with the rule derived only from AI agents in other domains:**

- **Structural agreement (the principle):** N1, N3, D1a, D1b, X3 and X4 all supported.
- **Calibrated agreement:** structural, plus X2.
- **Exact agreement (the strong hypothesis):** calibrated, plus X1 and H1.

**Interpretation fixed in advance.**

- **N1–N4:** omission creates meaning, inferred rather than remembered, in a direction set by the structure of what
  survives.
- **Structural agreement:** one principle governs both kinds of reader.
- **Exact agreement:** machines are quantitative models of people here.
- **Structural agreement without exact agreement:** the same principle at a different level. That would refute the
  strong hypothesis, not the principle.

**What would refute the principle.** N1 not supported, for people or for AI readers; or X3 not supported for people (the
rule's structure no better than averages).

## Limits

- P1 is largely set by the generation design.
- One generator model; AI readers are one model family.
- Single decisions, not tasks.
- The report question reads text in view.
- The key-cell maximum is biased upward by sampling noise, which makes the strong test conservative.
