# The forecast register

Instrument: `contradish/research/forecasts.py`. Register: `forecasts/register.jsonl` (append-only, hash-chained; created by the
first `add`). Proposed first forecasts: `forecasts/proposed-2026-12-20.json`.

Contradish aims to measure the **remaining potential** of intelligence: not how capable a system is, but how much
capacity it keeps to become capable in ways it has not yet reached. That claim is worth something only if it predicts
what capability does not. **Its moat is demonstrated predictive credibility, accumulated over time**: forecasts made and
timestamped before their outcomes, scored with a proper scoring rule, against a capability-only baseline, with every
loss published. No one can build that record after the fact.

## Rules

1. Every forecast states what will be observed, by when, how it resolves, contradish's probability p, and a baseline
   probability b with the rule that produced it. For an effect the capability-only view denies, b is the chance a
   preregistered test passes with no effect (about 5%).
2. Adding and resolving are separate events in a hash chain, so a probability can never be revised after it is made.
   Timestamp the register after every change: `python3 -m contradish.cli stamp forecasts/register.jsonl`.
3. A forecast is void only if its study is not run, or not testable as its preregistration defines. Voids are
   counted and published.
4. Credibility = Brier skill against the baseline (1 − Brier/Brier_baseline), with a bootstrap interval, plus log
   scores. Until forecasts resolve, credibility is zero, and the score says so.

## The first forecasts (proposed, not yet in the register)

Eight forecasts, each a preregistered hypothesis in contradish's own studies (oversight O2, O4, O5; early warning
EW1-EW3; resilience RS1; ecology E3), resolving by 2027-12-31, with probabilities from 0.30 to 0.55. They are
deliberately modest: contradish's dramatic predictions have mostly failed so far (docs/REFUTATIONS.md), and a
forecaster that overstates loses on the Brier score. The maintainer should review them before adding; adding them
starts the clock.

    python3 -m contradish.forecasts add forecasts/proposed-2026-12-20.json
    python3 -m contradish.cli stamp forecasts/register.jsonl
    python3 -m contradish.forecasts score

Validation (`python3 -m contradish.forecasts validate`): over 200 synthetic resolved forecasts, a forecaster carrying
information beyond the baseline earns positive skill, one that restates the baseline earns exactly 0, and a tampered
register fails verification.
