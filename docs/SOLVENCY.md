# Epistemic solvency

> A civilization can accumulate artificial intelligence while depreciating its own capacity for intelligence. A
> civilization is not necessarily becoming more intelligent simply because it possesses more intelligence.

```
python -m contradish.solvency demo      thirty years of rising dependence: drift, a headcount floor, an independent floor
python -m contradish.solvency floor     the minimum reserve as dependence approaches its maximum
```

## Insolvency, and distance from it

A bank is insolvent when what it owes exceeds what it has. A civilization is **epistemically insolvent** in a domain
when the AI failures it is exposed to exceed what it can still detect, understand and correct without that AI. Like a
bank, it is judged against the worst plausible case, not an ordinary year: a **correlated failure** of the AI systems it
depends on (a long outage, a systematic error many systems share, a compromised model, a failed provider). Two
scenarios:

- **outage:** the AI is unavailable, and essential functions (a minimum share of normal work) must run unaided;
- **silent error:** the AI is systematically wrong, and enough independent, skilled overseers must notice.

**Distance from insolvency** is the smaller of the two margins. The **earliest warning** is the first year the distance
is still positive but its recent trend, projected five years ahead, crosses zero.

## Critical epistemic capital, not every skill

Not every lost skill is a loss: civilization handed memory to writing and arithmetic to machines, and gained. What must
not depreciate is **critical epistemic capital**: in each critical domain, the capacity to detect consequential AI
errors, understand what is at stake, run essential functions unaided, keep perspectives independent, train new experts
without the AI mediating their formation, and deliberate outside it. That is the strong-sustainability floor.

The reserve is **living**: skills decay without practice, experts retire, and they are replaced only as fast as new
ones are trained. A seed bank can store crop diversity; judgment cannot be stored that way. And independence counts as
well as number: n experts with error correlation ρ are worth n / (1 + (n − 1)ρ) independent ones, and experts trained
through the AI share its blind spots.

## The minimum rises with dependence

The reserve needed beyond daily work to run essential functions unaided (experts per 100 of normal workload):

| Dependence | Medicine (60% essential) | Infrastructure (70%) | Law (30%) | Science (20%) |
|---|---|---|---|---|
| 0.50 | 10 | 20 | 0 | 0 |
| 0.70 | 30 | 40 | 0 | 0 |
| 0.90 | 50 | 60 | 20 | 10 |
| 0.99 | 59 | 69 | 29 | 19 |

The floor does not shrink as AI takes over more. It rises: the more a civilization depends on AI, the larger the
correlated failure it is exposed to. As dependence approaches its maximum, the minimum independent capacity approaches
its highest level, not zero.

## Thirty years of rising dependence (20% to 98% of normal work)

| Domain | Drift: insolvent from (warning) | Headcount floor | Independent floor |
|---|---|---|---|
| medicine | year 11 (warning year 7) | year 13, on detection | **never** (distance 0.10) |
| infrastructure | year 7 (warning year 4) | year 9, on detection | **never** (0.10) |
| law | year 21 (warning year 17) | never | never |
| science | year 19 (warning year 16) | never | never |

- **Drift:** institutions keep only the experts daily work needs, practice is whatever the AI leaves, and new experts
  are trained through the AI. Every domain becomes insolvent, and the warning comes three to four years before the
  margin turns negative.
- **Headcount floor:** a drilled reserve big enough to run essential functions, with a 10% buffer, but half of new
  experts trained through the AI. Outages are covered; detection fails in medicine and infrastructure, where the
  reserve must grow. Growing a reserve by training it through the AI makes detection *worse*: correlated experts add
  headcount, not independence.
- **Independent floor:** the same reserve, 95% trained without the AI mediating their formation. Every domain stays
  solvent, at the cost of the reserve expert-years beyond daily need (about 1,075 in medicine and 1,350 in
  infrastructure over thirty years).

The warning in medicine under the independent floor (year 7) is a false alarm: the margin falls and settles at 0.10.
Leading indicators trade false alarms for lead time.

## What this does and does not show

- It is a model. Decay rates, training, attrition, correlation and the detection threshold are parameters. The shape is
  the finding: under drift every domain becomes insolvent; the floor rises with dependence; headcount without
  independence does not keep detection solvent.
- The measures it needs from the real world exist in contradish: capacity without the system and recovery drills
  (SOVEREIGNTY.md), corrective discrimination, Δd′ against Δc (INFLUENCE.md), error correlation (POWER.md, the
  correlated-error floor), and the count of independent experts trained against those lost.
- Accounting precedent: national accounts count output, not the stocks that produce it; wealth accounting (the 2021
  Dasgupta review of the economics of biodiversity, for natural capital) tracks the stocks. Epistemic wealth accounting
  would track critical epistemic capital the same way.
