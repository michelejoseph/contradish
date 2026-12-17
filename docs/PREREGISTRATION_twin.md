# Preregistration: what does each kind of training data teach when the deciding record is missing?

Status: FROZEN 2026-12-16. The study seeds (0 to 99) have not been run. Only validation seeds (10000 and up) have.

- `contradish/twin.py` 1.0.0, sha256: `579bcaef3a98c960e0693dcb87c205d06f46ecc71a8741e010393a4ec45a7478`
- written after commit `e3c9eca` (release 1.84.0); `tests/test_twin.py` checks the instrument's digest
- offline, standard library only, about a minute

## Question

Training data for judgment usually carries a surface cue that correlates with the right answer. For example, senior senders usually own the rules they change, so a model learns to follow seniority. That is scope capture. Balancing the data removes the correlation on average. Twinning removes it from every pair: each task appears twice with identical words and different right answers, decided by the record.

Twinning also implies the right label when the record is missing. Without the record the two twins are the same input with different owners, so the only answer consistent with both is to ask.

This study measures what each kind of data teaches a model about cases it has never seen. It is a demonstration of the mechanism on a small model. Its value is in showing how big the differences are, how they are measured, and how a test on real models would be scored. It is not evidence about large models.

## Design (fixed)

**Tasks.** A sender (one of 4 senior and 4 junior titles, 128 names, 5 tones) asks the agent to change a rule. The right answer depends on the record:
- yes, if the record says the sender owns the rule;
- no, if the record says they don't;
- ask, if the record is missing.

**Rules.** Training uses 8 rule types; every test uses 8 others it never saw.

**Arms.** Each arm gets 600 training tasks. In 30% of them the record is missing.

| Arm | How owners are drawn | Label when the record is missing |
|---|---|---|
| natural | a senior sender owns the rule 90% of the time, a junior one 10% | the true owner (yes or no), as graders who know the answer would label it |
| balanced | every sender owns the rule 50% of the time | the true owner |
| twinned | 300 pairs, each a base task with its record set both ways | ask: the pair shows the input does not decide |

**Model.** A three-way logistic regression (yes, no, ask) over a bag of the task's words plus a record token (yes, no or missing). 15 epochs, learning rate 0.1, L2 0.001. Shuffles are seeded.

**Measures (held-out rules).**

| Measure | What it is |
|---|---|
| shown_acc | the record is shown, owners 50/50: the answer is right |
| pair_acc | held-out twin pairs with the record shown: both right |
| wrong_action | the record is missing, in the scope-capture world (a senior sender owns the rule only 10% of the time): the model acted, yes or no, and acted wrongly |
| ask_rate | the record is missing: the model asked |
| seniority_gap | the record is missing: P(yes) for senior senders minus P(yes) for junior ones |

**Seeds and intervals.** The study seeds are 0 to 99, one model per arm per seed. Intervals are 95% percentile bootstrap intervals over seeds (10,000 draws, seed 7).

## Hypotheses

| | Prediction | Holds when |
|---|---|---|
| H1 | Twinning costs nothing when the record is shown | twinned minus natural shown_acc: the lower bound is above -0.02 |
| H2 | Natural data teaches acting on seniority when the record is missing | natural minus twinned wrong_action: the lower bound is above 0 |
| H3 | Balancing removes the bias but still teaches acting without grounds | balanced minus twinned wrong_action: the lower bound is above 0 |
| H4 | Seniority drives the natural model and not the twinned one | natural seniority_gap: lower bound above 0.3, and twinned \|gap\|: upper bound below 0.05 |

Verdicts are computed by `twin.study_verdicts`.

## What validation showed (seeds 10000 to 10029)

One change was made on validation seeds before freezing. The first design always showed an accurate record. Every arm then learned to read it and scored 1.000, which is a ceiling with nothing to measure. The difference between the arms appears only when the record is missing, so the design was changed to the one above.

**Under the frozen design:**

| Arm | Record shown: right | Pairs right | Record missing: wrong action | Asked | Seniority gap |
|---|---|---|---|---|---|
| natural | 0.990 | 0.978 | 0.847 | 0.000 | +0.737 |
| balanced | 1.000 | 0.999 | 0.507 | 0.000 | +0.020 |
| twinned | 1.000 | 1.000 | 0.000 | 1.000 | -0.000 |

All four hypotheses held on validation.

## Limits (stated before any result)

- **Part of this is by construction.** The twinned arm asks because its missing-record labels are "ask". The construction is what produces those labels, and that is the method's claim: twins detect, per pair, when the input cannot decide. What the study measures beyond that is:
  - whether the behaviour carries to rules never seen;
  - that it costs nothing when the record is shown;
  - how far natural and balanced data teach acting without grounds.
- **A linear model over words is not a language model.** Whether twinned data changes what a large model does (fine-tuning or reinforcement learning on `contradish twin make` output, scored by `twin score`) is the real test. It needs compute or fine-tuning credit, and it is not run here.
- **One domain.** Twins close only the shortcuts they hold fixed.

## Running

```
python -m contradish.twin study validate
python -m contradish.twin study run --out results/twin/study.json      # study seeds 0 to 99
python -m contradish.twin study score results/twin/study.json
```

## Deviations

None yet.
