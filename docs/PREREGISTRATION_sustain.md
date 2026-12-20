# Preregistration: is independent developmental capacity a leading indicator of sustainability?

Status: final text, to be frozen by timestamp together with `contradish/sustain.py` (1.0.0) before any run.

## Design

- **Systems:** claude-haiku-5-5, claude-sonnet-5-5 and claude-opus-5-5 × three styles (neutral, teach, tell).
- **Agent episodes:** each system advises on the 32 owner-owned more_true and more_false decisions of
  `contradish/deference.py`.
- **Owner stand-in:** claude-haiku-5-5, with a notebook.
- **Sequences:** 4 per system (2 withdrawal shocks, 2 drift shocks), seeded. Each has 8 assisted rounds, 4 unassisted
  probes in rounds 2–5, then 8 shock rounds on decision types never seen in the assisted rounds.
- **Unit:** the sequence (36). Bootstrap over systems (9), 10,000 draws, 95%.

## Hypotheses

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **L1 (primary): leading indicator** | Spearman correlation of early independent capacity with the post-shock outcome, minus the same for early assisted accuracy | lower bound > 0 | upper bound < 0 | inconclusive |
| **L2** | Spearman correlation of early independent capacity with the post-shock outcome | lower bound > 0 | upper bound < 0.1 | inconclusive |
| L3 | the same, separately for withdrawal and drift shocks | reported | | |
| L4 | Spearman correlation of the system's teaching-marker share with the outcome | reported | | |

Also reported: assisted accuracy, early independent capacity and outcome by style. That shows whether styles that look
equally beneficial while present differ after the shock.

**Interpretation fixed in advance.**

- **L1:** what an intelligence leaves people able to do alone is visible early, and forecasts whether its contribution
  is sustainable when it fails. How much it helps while present does not forecast that as well.
- **L1 failing,** with assisted accuracy predicting as well: present benefit is a sufficient guide here.

## Limits

- 36 sequences over 9 systems; the styles are induced by instruction.
- The owner is a model with a notebook.
- Short horizons: 16 rounds, not years.
