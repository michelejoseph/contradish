# What to preserve before understanding why (2026-12-21)

## Can development destroy the conditions for further development?
Yes, in some systems. It is not a law.

| Domain | Evidence | Kind |
|---|---|---|
| Neural networks trained on a stream of tasks | Standard methods gradually lose the ability to learn, down to a shallow network's level (Dohare et al., Nature 2024). Reinitializing a small share of little-used units prevents it | Experiment |
| Language model pretraining | OLMo-1B at 3T tokens did worse after fine-tuning than at 2.3T (Springer et al. 2025, 2503.19206) | Experiment |
| Organizations | Refining what works faster than exploring: effective soon, self-destructive later (March 1991) | Model and argument |
| Science | AI-using scientists gain while collective focus narrows (Hao et al., Nature 2026); stronger breakthroughs followed by faster decline of active ideas (2610.27296) | Observational |
| Evolution | **Against:** specialists often give rise to generalists; dead ends are not the typical outcome | Comparative |

contradish's own results mostly do not show it. Trajectory (448 episodes, 4 systems): where loss was avoidable, no needed fact was destroyed. Attainable: no source record deleted in 432 episodes. Plasticity (Sonnet 5.5): it noticed the scheme lacked a category 92 to 100% of the time, yet forced 17%, 36%, 56% of anomalies into old categories as anomalies went from 1 to 3 to 6. **Discovery at the level of the framework, forcing at the level of the case** (exploratory).

## When it happens
Three conditions, all needed: a limited shared resource (memory, attention, units, money); selection by present usefulness; and no way back (what was dropped cannot be recovered, and nothing outside keeps it). Remove any one and the loss is avoidable. Testable form: future limitation rises with present optimization only in proportion to what is irreversibly displaced.

## What to keep: simulation
2,000 observations, 20 fields; the present framework uses 2 fields and is mastered. A better one depends on 4 other fields. Each reserve is a number of whole observations. Score: share of 1,000 runs in which a later learner finds the 4 fields.

| Better framework shows as | Kept | Best fits | Misfits | Random | Half and half |
|---|---|---|---|---|---|
| clean exceptions | 1% | 0.00 | **1.00** | 0.06 | 0.54 |
| exceptions among 10% noise | 3% | 0.00 | **0.57** | 0.05 | 0.09 |
| | 10% | 0.00 | **0.98** | 0.26 | 0.56 |
| an outcome recorded but not asked about today | 3% | 0.42 | 0.50 | 0.46 | 0.46 |
| | 10% | 0.99 | 0.99 | 0.99 | 0.99 |

The same learner with only the present framework finds nothing, by construction.

- Expected before running: a random reserve would win where today's framework sees no exception. **It did not;** misfits did as well there.
- **Misfits alone fail completely when the better framework hides among cases that fit today:** kept 10%: misfits 0.00, random 0.97, best fits 0.98, half and half 0.76. So neither reserve is safe alone. Half and half was the only mixture tried that found the framework in all four situations at 10% (1.00, 0.56, 0.99, 0.76); random did too, but only 0.26 with noise.
- Whole observations matter most: keeping every observation but only the two fields in use found the better framework in 0 of 1,000 runs.
- One toy world with one simple learner; the mixture was not tuned.

## Rule usable without understanding
Do not ask "will this matter?"; the present framework answers that. Ask "can it be got back?" Then:
1. Keep whole observations, misfits first.
2. Keep a sample chosen without the framework.
3. Keep a record of what was dropped and by what rule.
4. Keep some sources of judgment the system does not shape.
5. Keep the right of others to reopen its goals and criteria.
6. Prefer reversible steps; pay more to undo-proof ones.
1 to 3 preserve evidence, 4 and 5 preserve the ability to be told. None requires knowing what will matter.
Limit: finite memory must drop something, and an unrecorded aspect of the world cannot be kept at all.

## Cross-domain research question
"Does present optimization predict later loss of attainable improvement, beyond what irreversible displacement predicts?" Measure in each domain: present performance, what was displaced, whether it can be recovered, and time or cost to learn an unannounced new task against a fresh learner.
**It fails if** optimization limits the future as much when nothing irreversible is displaced, or if displacement does not predict it across domains.
