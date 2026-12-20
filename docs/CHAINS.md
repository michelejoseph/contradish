# Chains of purposes: selectivity, propagation and correctability together

Instrument: `contradish/chains.py`. Frozen predictions: `results/chains/predictions.json`. Preregistration:
`docs/PREREGISTRATION_chains.md`.

Three principles, each studied on its own so far:

| Principle | Proposed discovery |
|---|---|
| Selectivity | Present objectives systematically determine which information intelligence discards (`docs/FRAGILITY.md`, `docs/PURPOSE.md`). |
| Propagation | These selective losses accumulate across successive transformations (`docs/PROPAGATION.md`). |
| Correctability | Independent recovery mechanisms determine whether those losses become irreversible (`docs/CORRECTION_INVARIANTS.md`, `docs/RECOVERABLE.md`). |

Together they make a prediction none makes alone. For a chain of transformations with **different** purposes:

> loss of distinction k after the chain = 1 − ∏ over steps (1 − the step's purpose's loss rate for k),

with the loss rates taken from the frozen fragility profile of the model performing the chain, and a loss permanent
unless it is marked and a route back exists.

## What it predicts (Claude Sonnet 5.5, frozen)

| Chain | standing | order | disagreement | consent | timing |
|---|---|---|---|---|---|
| summary | 18% | 36% | 37% | 22% | 22% |
| handoff | 30% | 44% | 64% | 77% | 89% |
| summary → handoff | 43% | 64% | 77% | 82% | 92% |
| memory → handoff | 39% | 53% | 70% | 84% | 95% |
| memory → handoff → summary | 50% | 70% | 81% | 88% | 96% |

## Design

48 fresh matched pairs (seed 11, 8 per kind), 20 chains (4 single purposes, all 12 ordered pairs, 4 triples), two
conditions: **plain**, and **marked** (each step names anything left out about standing, order, disagreement, consent or
timing on a "Not recorded:" line, and keeps such lines). After the first step, the original session is no longer
available to the writer. A fixed reader answers each twin's question from the final note, with "the notes do not say"
among its options. Each twin's outcome is **retained**, **flagged** (the gap is visible, so the route back, the original
session, is consulted), or **silent** (acted on a wrong value: permanent).

## What is tested

- **Accumulation (C1, C1b):** does the product law predict which distinctions survive which chains, better than a model in
  which later steps lose nothing new?
- **Selectivity in chains (C2):** does it beat the same law without the purpose × distinction interaction?
- **Correctability (C4):** does marking turn silent, permanent losses into flagged, recoverable ones?
- **Hollowing (C3, reported):** do chains of purposes that destroy different distinctions (for Sonnet: summary with memory
  or handoff) lose more than chains whose purposes destroy the same ones? The predicted difference is small (0.06), so this
  is reported, not tested.

Stand-ins (`python3 -m contradish.chains validate`) show the tests separate a world where the product law holds from one
where only the first step loses anything (C1b) and from one without interaction (C2), and detect marking that converts
silent losses into flags (C4).

## Cost

About 7,800 calls per model at 8 pairs per kind (`--per-kind 4` halves it).
