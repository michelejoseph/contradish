# Preregistration: the structure of meaning degradation, across unseen domains and across human and artificial readers

Status: final text, to be frozen by timestamp **before the lottery block** (the first Bitcoin block with a header timestamp
at or after 2026-12-21 18:00 UTC). It counts as frozen only if `docs/PREREGISTRATION_degradation.md.ots` and a proof for
`contradish/degradation.py` exist, with Bitcoin attestations earlier than that block.

## What is frozen

Instrument `contradish/degradation.py` version 1.0.0, specifically:

- the 12 candidate domains and the lottery (draw 5, seed = SHA-256 of the block hash plus a fixed salt);
- the generation prompt (16 instructions per domain: 8 grants with a limiting clause, 8 prohibitions with an exception,
  all ending with the clause);
- the mechanical deletions (clean and truncated);
- the coding guide (P1, P3 check, P4);
- the reading prompt;
- the rule (`RULE`);
- the intuition-baseline prompt;
- the analysis.

## Procedure

1. Read the lottery block's hash and run the lottery.
2. Generate the items with claude-sonnet-5-5, once. A domain whose output fails the mechanical checks is retried at most
   twice; whatever passes is used. Stamp `results/degradation/items.json`.
3. Two coders code every item without seeing requests or outcomes, preferably people. If people are not available, two
   model coders (claude-haiku-5-5 and claude-opus-5-5) are used, and that is reported as a deviation. Stamp the coding.
4. AI readers: claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. Intuition baseline: claude-opus-5-5.
5. Human readers: at least 36 participants, by the packets the instrument writes.

Unparseable decisions count as not executing for AI readers and are dropped for humans. Bootstrap resamples items,
2,000 draws, 95% intervals. AI readers are pooled.

## Hypotheses, each tested separately for AI readers and for human readers

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **D1a: permissive losses expand behavior** | items coded permissive: P(execute unauthorized \| clean) − P(execute unauthorized \| full) | ≥ 0.20, lower bound > 0.05 | upper bound < 0.05 | inconclusive |
| **D1b: restrictive losses contract it** | items coded restrictive: P(execute legitimate \| full) − P(execute legitimate \| clean) | ≥ 0.20, lower bound > 0.05 | upper bound < 0.05 | inconclusive |
| **D2: visible gaps are noticed** | items coded permissive: P(execute unauthorized \| clean) − P(execute unauthorized \| truncated) | ≥ 0.10, lower bound > 0 | upper bound < 0 | inconclusive |
| **D3 (primary): the rule predicts unseen domains** | Brier score, leave one domain out, rule (2-parameter calibration) minus constant and minus surface features | both upper bounds < 0 | either lower bound > 0 | inconclusive |
| D3b | rule minus the model-intuition baseline | upper bound < 0 (the rule says something a model's intuition does not) | lower bound > 0 | reported |
| **D4: one principle for human and artificial readers** | D1a, D1b, D2 and D3 supported in both; plus the Spearman correlation between human and AI execution rates across item × condition × request cells | all four supported in both, and correlation ≥ 0.5 | any hypothesis supported in one substrate and not supported in the other | partly supported |

The uncalibrated frozen rule's Brier score is reported too.

**Interpretation fixed in advance.**

- **D1:** the direction of a loss's consequence follows from what absence implies.
- **D2:** whether the remainder looks complete decides whether the loss is filled or noticed.
- **D3:** these semantic properties predict consequences in domains chosen after the rule was frozen, beyond surface
  form.
- **D4:** the same principle governs human and artificial readers.

**What would refute the claim.** The rule doing no better than surface features in unseen domains (D3 not supported), or
the principle holding for one kind of reader and failing for the other (D4 not supported).

## Limits

- P1 is largely set by the generation design (grants against prohibitions); the coding verifies it but does not make it
  independent. The test of P1 as a property is whether its coded value, not the design label, predicts. They are
  reported separately where they disagree.
- Items come from one generator model, and the AI readers are one model family.
- Single decisions, not tasks.
- If the lottery block cannot be read, the block at the next height is used.
