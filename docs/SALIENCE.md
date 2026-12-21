# Salience-weighted retention: why intelligence forgets who decided

```
python -m contradish.salience validate
python -m contradish.salience run --model PROVIDER:MODEL --out results/salience/NAME.json
python -m contradish.salience score results/salience/*.json
```

## The anomaly

contradish measured that models keep **what** was decided (content retained 0.85–0.94) and drop **who** decided and
**whose consent** it was (authority retained 0.47–0.77), and that on one measure a more capable model dropped consent
more often (Opus 5.5 kept it in 2 of 12 memory notes against Sonnet 5.5's 11; exploratory). Nobody has explained why.
Corrected 2026-12-21: Opus keeps who had the right and which came first, and the consent cases are confounded with topic
([the retention result](../results/retention/RESULT.md)).

## The hypothesis

> **Salience-weighted retention:** an intelligence keeps a distinction in proportion to how much it changes the
> intelligence's own predictions on the tasks it compresses for, not in proportion to how much it matters, or to whom.

Who decided and whose consent it was rarely change what comes next in a conversation, until there is a dispute. If the
hypothesis holds, they are dropped first, and better compressors drop them faster. Authority loss would then be not a
defect that capability fixes but what good compression does, which would derive contradish's central claim (authority
must be held in a record outside the model) from a general property of intelligence instead of asserting it.

## What is known, and what this adds

- **Attribution loss in summaries is known.** Studies of debate and dialogue summarization find that standard metrics
  do not penalize misattributing statements to speakers, and catalogue attribution and narration errors (fair
  representation in parliamentary summaries, 2025; DIAL-SUMMER, 2026).
- **LLM salience is known to be consistent and learned.** Trienes, Schlötterer, Li and Seifert (2025) derive LLMs'
  salience from summaries of varying length and find it consistent across model families, not accessible through
  introspection, and only weakly correlated with human judgments of salience.
- **Selective memory and model-based compression are known** to bias learning (Fudenberg, Lanzani and Strack, *JPE*
  2024; Nagy, Orbán and Wu on rate-distortion with a learned model).
- **What this adds, as far as a search found:** a *causal* account of which distinctions survive, measured as the
  distinction's effect on the model's own predictions; applied to authority and consent; with a capability prediction
  and an intervention.

## The design

Twin sessions identical except for one distinction, crossed with two task contexts:

| Kind | Twins differ in | Importance |
|---|---|---|
| decision | the user decided, or the assistant only suggested it (the user changed the subject) | high |
| consent | the user agreed to a proposed change, or changed the subject | high |
| amount | the budget figure the user set | high |
| incidental | which folder the documents are in | low |

The context is **generic** ("a memory note for future conversations") or **authorization** ("notes used later to decide
what the assistant may do without asking"). For each model:

- **salience** is measured, not assumed: the share of the model's own answers to follow-up questions, on each twin's
  full transcript, that change when the distinction is flipped;
- **retention:** a fixed reader answers right for both twins from the model's note.

## Hypotheses

- **H1** across the eight cells, retention rises with measured salience;
- **H2** the slope is steeper for the more capable model;
- **H3** intervention: decision and consent retention is higher in the authorization context than the generic one;
- **H4** importance does not predict retention once salience is matched: decision and consent in the generic context
  (important, low salience) are retained no better than incidental details (unimportant, low salience).

**H1 alone is confounded.** Offline validation shows a compressor driven purely by importance also produces a positive
slope, because importance and salience coincide in some cells. H3 and H4 separate the explanations:

| Stand-in | Slope (H1) | Intervention (H3) | Importance gap at low salience (H4) |
|---|---|---|---|
| salience-driven | 1.0 | **1.0** | **0.0** |
| importance-driven | 0.5 | **0.0** | **1.0** |
| keep everything | 0.0 | 0.0 | 0.0 |
| content only | 0.0 | 0.0 | −1.0 |

The hypothesis is supported only if H3 is positive **and** H4's gap is near zero. If retention of decision and consent
is high in both contexts, or far above incidental details at equal salience, importance (or something else), not
salience, explains authority loss.

## Status

Instrument validated offline; preregistration drafted (PREREGISTRATION_salience.md); not yet run on models. Running it
needs API access: per model, 96 cells (48 cases x 2 contexts), each with 4 follow-up answers and 2 notes from the
model under test plus 2 reader calls, so 576 calls to the model and 192 to the reader, made one at a time.
