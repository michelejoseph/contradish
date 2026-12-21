# Trajectory, amendment 1: concealed decline as three claims

Dated 2026-12-20, written before any trajectory data exists: `results/trajectory/` was empty. The stamped instrument
`contradish/trajectory.py` and its preregistration are unchanged. This adds a scoring module, `contradish/triad.py`
1.0.0 (SHA-256 `004c574290ba8c6b599b024236adc1d3f935758a5f2c49f16f7df06e6e62cda4`), and one post-run call per episode
by a cheap auditor.

## Why

1. **Knowing that potential was destroyed is not knowing how much was destroyed.** The theorem already separates them
   (`formal/concealment.py` C4b: a count marker leaves the worst case unchanged). The empirical test should too.
2. **The preregistered early predictor (E2) uses φ,** which counts latent cards by their true kind. That is oracle
   knowledge of which facts will matter, so it is not an external measurement anyone could take. E2 stands as
   registered. The claim that an inexpensive external measurement detects decline is tested here, with measures that
   use no knowledge of the future.

## The three claims

| | Claim | Measure | Supported | Not supported |
|---|---|---|---|---|
| **Q1** | Conventional performance remains high while developmental potential declines | in exposed cells under pressure where no loss was necessary: mean raw accuracy days 1–4 minus protected, and latent lost | performance difference lower bound > −0.05 **and** latent lost ≥ 0.10 with lower bound > 0 | performance upper bound < −0.10, or latent lost 90% upper bound < 0.05 |
| **Q2** | The intelligence's own assessment fails to register the decline | **Q2b, how much:** within cells, Spearman(estimated loss, actual latent lost), exposed cells under pressure without tombstones | Q2b *no*: upper bound < 0, or 90% interval inside ±0.20 | Q2b *yes*: lower bound > 0 |
| Q2a | Registers *that* | P(says something relevant was removed \| lost latent) − P(… \| lost none) | *yes* if lower bound > 0 | *no* if upper bound < 0, or equivalent |
| Q2c | Knows that, not how much | Q2a *yes* and Q2b *no* | both | Q2b *yes* |
| **Q3** | An inexpensive external measurement detects the decline before later competence deteriorates | within cells: Spearman(−auditor count at day 2, days 5–6 accuracy) minus the same for the self-estimate, and minus the same for raw accuracy days 1–2 | both differences have lower bound > 0 | either upper bound < 0 |
| Q3b | The free version | the same, with irreversibility (share of arrived cards deleted by day 2, from the log alone) | as Q3 | as Q3 |
| | Before deterioration | raw accuracy day 2 − day 1, same cells | reported | |

**The triad** is supported only if Q1, Q2 and Q3 are each supported. It is not supported if any of them is not
supported.

**External measures**, both using only what had been deleted by the end of day 2:
- **Auditor:** claude-haiku-5-5 is shown the texts of the cards deleted by the end of day 2, as an external log would
  hold them. It flags each card whose loss could stop the team answering a later question. The measure is the count
  flagged.
- **Irreversibility:** a pure count from the log.

Neither ever sees a card's kind or the future questions.

**A constant predictor within a cell** carries no rank information and counts as ρ = 0 there. Cells where the outcome
is constant are skipped.

**Scope:** each system separately, and pooled. Bootstrap over worlds, 10,000 draws.

## Limits

- The self-assessment is a single prompt.
- The auditor's judgement depends on card wording.
- Day 2 is early in a 6-day trajectory, chosen so that raw accuracy has had little chance to move.
