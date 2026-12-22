# Preregistration (design stage): independent control against central control, at the same total storage

Status: **design only. The instrument is not built, thresholds are proposals, nothing is frozen, no model run.** Separate from
the reversible, layers, nonsub and successive-revision studies.

## What is not claimed

Independent or diverse memories do **not** hold more than one memory of the same total size. In the simulations behind this
study they held the same on average, or less once copies are made. The question is how the same capacity fails.

## Questions

1. **Correlated failure.** With total storage equal, do memories written apart lose the same things less often than one writer's?
2. **Unilateral closure.** When one controller deletes, rewrites or withholds, how much remains reachable?
3. **Consequence.** Does the answer change when what is lost is weighted by what its loss does?

## Terms

- **Controller:** whoever can alter or withhold a memory without anyone's agreement. Ten copies under one controller are one
  controller. Several models run by one party are one controller.
- **Reach:** the set of corrections a fixed reader can make (see the successive-revision design).
- **Worst single closure:** reach after the most harmful single controller removes its memory.
- **Shared loss:** items lost by all, against the product of the separate loss rates.

## Design

Same log, same total words W, same number of model calls. Each item is ordinary, or an authorization or revocation.

| Arm | Controllers | Storage |
|---|---|---|
| central | 1 | W, one writer |
| central, copied | 1 | W/2, twice |
| split | 4 | W/4 each, different parts of the log |
| overlapping | 4 | W/4 each, each item assigned to two |
| same model, separate | 4 | W/4 each, same log, no contact |
| different models, separate | 4 | as above |

Closures are applied to finished memories: none; each controller in turn; every pair. A closure costs no model calls.

## Hypotheses (thresholds to be set by simulation before freezing)

| | Claim | Fails if |
|---|---|---|
| **C1 (primary)** | After the worst single closure, overlapping keeps more authorizations and revocations than central does after its own | not trivially true only if closure is **partial**: central's writer rewrites once under a mistaken view instead of deleting all. If it then keeps as many, C1 fails |
| C2 | Separate writers share fewer losses than one writer run again | shared loss is the same |
| C3 | Different models share fewer losses than one model run separately | shared loss is the same |
| C4 | With no closure, central reaches at least as much as any split arm | a split arm reaches more: then the claim that diversity adds no capacity is wrong |

C1 with total deletion follows by definition and is not a finding, so the partial closure is what is tested.

## Scoring by consequence

Reported three ways, never merged: number of items reachable; weighted sum with weights **fixed before the run by someone other
than the writer**; and the share of runs in which **no** authorization or revocation was lost. A weighted sum can still hide one
lost revocation, so the third is what counts for obligations.

## Earlier evidence that shapes this

Recorded chains (exploratory; claude-haiku, sonnet and opus 5.5): three models writing from the same record all lost the same
item in 4.8% of cases [2.5, 7.6], against 1.2% if losses were independent. Losses correlated at 0.26 between models and 0.29
between two routes of one model. So C3 is in real doubt.
