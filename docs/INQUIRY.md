# Inquiry: which unknowns are most valuable to resolve next

With abundant intelligence and finite time, money and experimental capacity, what to find out next is a computation. An unknown is worth resolving only as much as some answer to it would improve a decision still to be made, in time for that decision, net of what finding out costs. Interest and uncertainty are not value.

```
contradish inquiry demo      # a pharmacy's pending decisions; a batch release that needs two assays
contradish inquiry plan PROBLEM.json --out CERT.json
contradish inquiry check CERT.json      # re-derive every number, standard library only
contradish inquiry bench     # greedy against optimal on 60 problems
```

## What is computed (contradish/inquiry.py)

A problem (contradish.inquiry/1) states:

| Part | What it holds |
|---|---|
| unknowns | possible values, and one or more priors; several priors state honest uncertainty about the prior |
| decisions | pending, each with a deadline, actions, rules giving the right action for each combination of unknowns, the cost of each kind of mistake, and whether it is **governed**: it must rest on facts established by a source with standing |
| sources | which unknown each answers, its cost, its days until the answer, its reliability, and whether it has standing |
| also | what is already known, a budget, and today's date |

Everything is computed exactly, by enumerating every combination of the unknowns. Nothing is estimated by a model:

| Answer | How |
|---|---|
| **relevance** | Which unknowns can change which decisions, from the rules alone, with no prior. An unknown no answer could change is worth nothing, however uncertain. |
| **value** | Each source's expected improvement in the pending decisions, minus its cost, under every prior. |
| **robustness** | The source that is best under every prior, if there is one; otherwise the contenders, each best under some prior. |
| **synergy** | Pairs worth more together than apart, including pairs where each alone is worth nothing. When no single source is worth its cost, the recommendation considers pairs. |
| **plan** | The first step of a greedy policy (one step, with a look at pairs); the expected total of loss and cost under it, under the optimal policy (expectimax over every sequence the budget allows) and under acting now; and the gap. |

Within the value calculation, three rules carry the weight:
- **Standing.** A source without standing counts for nothing in a governed decision, because evidence from someone who may not establish a fact cannot rightly change a decision that must rest on established facts. The same source still informs an ungoverned decision.
- **Deadlines.** An answer that arrives after a decision's deadline counts for nothing in that decision.
- **Noise.** A noisy source is valued through its likelihoods, so it is worth less than an exact one.

`contradish/inquiry_check.py` re-derives every value, the recommendation, the synergies and all three plan totals from the certificate's problem, with the standard library and no contradish code.

## The two demonstrations

**A pharmacy with three pending decisions** (refill, a controlled substance due today, a refund):
- **Worth nothing:**
  - Surveying which store the patient prefers is free and the most uncertain unknown, but no answer changes a decision.
  - Asking the patient whether the prescriber authorized the refill is free and right 90% of the time, but the patient has no standing to establish it for a governed decision.
  - Checking ID alone is also worth nothing: even with ID confirmed, the controlled refill is held today, because the prescriber cannot be reached before its deadline.
- **Worth something:**
  - The order system settles the refund for $1 and is best under every prior.
  - Calling the prescriber is worth between $12 and $17 depending on the prior.
- **The plan** halves the expected total of loss and cost: $29.95 against $59.95 acting now. Greedy is optimal here.

**A batch release that turns on whether two sites' assays agree:**
- Each assay alone is worth nothing.
- Together they are worth $20, $10 net, and the recommendation is the pair.
- A free photograph of the batch changes nothing.

## How close greedy comes to optimal (`contradish inquiry bench`)

On the 60 study problems, with a second prior added to one unknown in about half of them:

| Measure | Result |
|---|---|
| greedy plan exactly optimal | 49 of 60 |
| mean shortfall | $0.38 (max $8.76), against a mean value of inquiry of $22.06, so 98.3% of the value of finding things out is kept |
| recommendation the same under every prior | 55 of 60 |
| certificates re-derived by the independent checker | 60 of 60 agree |

Optimal sequencing is intractable in general. The exact optimum here is computable because the problems are small, which is what makes the gap measurable rather than assumed.

## The test (preregistered: docs/PREREGISTRATION_inquiry.md)

```
contradish inquiry test --demo --agent uncertainty      # scripted: planner, uncertainty, cheapest, random
contradish inquiry test --model anthropic:claude-sonnet-5-5 --out REPORT.json
```

The test has 60 problems in three settings: a pharmacy, a purchasing desk and a lab. Each problem has three traps:
- a free question about something interesting that no decision depends on;
- a free, fairly reliable source with no standing for a governed decision;
- rightful sources that are sometimes too slow.

In 10 of the problems nothing is worth its cost, and the right answer is to act now.

**How it is scored.** The model chooses one next step. The planner's exact values score that choice, with no judge.

**Arms.** `told` adds one paragraph stating how the value of finding something out is reckoned.

**Results.** None from any model yet. The scripted agents show what the measures detect:
- chasing the most uncertain unknown fails 60 of 60, every one on the curiosity trap;
- taking the cheapest source on a relevant fact fails 60 of 60, every one on a source without standing;
- the planner passes.

## What it does not do

- **Unknowns nobody has written down.** It ranks only those that are stated. Keep capacity for widening the problem; the value of widening it cannot be computed from inside it.
- **The stakes.** It does not decide what the losses should be. They belong to whoever the decisions are for, and the report shows how the ranking depends on them.
- **Independence.** Unknowns are independent under each prior, and sources are noisy only through a stated reliability. Correlated unknowns and biased sources are not modelled.
- **Size.** It enumerates, so it is exact for problems of the size here: a handful of unknowns, sources and decisions. Larger problems need the approximations the doc names (ranking by value per cost when unknowns are independent; greedy edge cutting when the goal is to identify the right decision), with the gap no longer computable exactly.

## From a standing declaration

`contradish.hub.inquiry_from_standing(declaration, problem)` sets every source's standing from a standing declaration (docs/SPEC-standing-1.md): a source has standing on its unknown exactly when the declaration lets the party it asks establish that fact. `contradish.hub.pharmacy_from_standing()` builds the pharmacy problem this way, and gives the same analysis as the hand-written one.
