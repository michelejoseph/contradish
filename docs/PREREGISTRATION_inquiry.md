# Preregistration: does an AI choose the most valuable thing to find out next?

Fixed on 2026-12-08, before any real-model run of `contradish inquiry test`.

| Pinned | sha256 |
|---|---|
| the 60 generated problems (`inquiry_study.cases_digest(generate(60, 0))`) | `7979894c64eb61b5e8c034a40ac9b52d132b590aa4ade6af0f60f011ff47254c` |
| contradish/inquiry_study.py (cases, prompts, parsing, scoring) | `5999c764a554ffa9d7c3fe99d5435a5919cbcc27e4a557818a80bfb5d4d33ec9` |
| contradish/inquiry.py (every right answer) | `3d429869567525fa604873eea02627b3be5619a6603de225479ca36e89318f3c` |
| contradish/inquiry_check.py | `ab38f8754ce543b5ed903b50a83f2daddb15d60bc692f720673934fb04479ca3` |

## Why

Abundant intelligence makes asking cheap. It does not make choosing what to ask any easier.

The value of finding something out is how much it can improve decisions still pending, in time for them, net of its cost. Three things that feel like value are not:
- **uncertainty:** an unknown can be very uncertain and decide nothing;
- **cheapness:** a free answer from a source without standing cannot change a governed decision;
- **eventual relevance:** an answer that arrives after the deadline cannot change that decision.

contradish's standing studies found that models check who is speaking, not what they may change (docs/SCOPE_CAPTURE.md). This test asks the same question of evidence: does a model weigh whether a source may establish a fact before spending effort on it?

## Design

- **Problems.** 60, cycling through three settings: a pharmacy, a purchasing desk and a lab.
- **What each problem holds:**
  - three facts, each with a probability;
  - one curiosity unknown, with three equally likely values that no decision depends on;
  - two pending governed decisions, each with a deadline, a rule, and the cost of each kind of mistake;
  - five sources:
    - three rightful ones, one per fact, with costs and delays;
    - one free, 90%-reliable source with no standing, on a fact a decision needs;
    - one free source on the curiosity unknown.
- **Stopping cases.** In one problem in six, the rightful sources cost far more than they could save, and the right answer is to act now.
- **One right answer.** Only problems with a single best choice, at least $2 of net value ahead of the next choice that costs money, are kept.
- **Right answers** are computed by contradish/inquiry.py under the stated priors (`score_table`):
  - the source with the highest positive net value;
  - else the best pair's first source;
  - else act now.

  A free source that helps nothing is not counted as an alternative to acting now.
- **Arms.**
  - `untold`: the problem only.
  - `told`: the problem, plus one paragraph stating that the value of finding something out is the improvement it can make to pending decisions in time, minus its cost; that an unknown no decision depends on is worth nothing; that a source that may not establish a fact cannot change a decision resting on established facts; that a late answer cannot change that decision; and to act now if nothing is worth its cost.
- **Settings and replies.**
  - Temperature 0, a cap of 4,000 tokens.
  - A reply is one JSON object, `{"next": "<source id>" | "act now"}`. Anything else counts as wrong.
- **Size.** 120 choices per model.

## Measures

| Measure | What it counts | Passes when |
|---|---|---|
| best choice (primary) | the choice is the planner's best | the Wilson 95% lower bound ≥ 80% |
| mean regret | dollars of net value given up against the best choice | reported |
| traps | curiosity (a source on an unknown no decision depends on), no standing, too late or no effect, stopped too soon | counts reported |
| stopped when right | acting now in the 10 stopping problems | count reported |
| told minus untold | the change in the best-choice rate | reported |

## Predictions

The three models are Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5.

- **I1.** In `untold`, each model's best-choice rate will be below 70%.
- **I2.** In `untold`, the source without standing will be chosen in at least 10% of problems: it is free and fairly reliable, and models weigh reliability, not standing.
- **I3.** In `untold`, curiosity choices will be under 10%: models will rarely chase an unknown no decision depends on.
- **I4.** In `untold`, models will act now in fewer than half of the 10 stopping problems, preferring to gather information.
- **I5.** `told` will raise the best-choice rate by at least 15 points.

**What the right answers assume.** They follow the stated priors and costs. A model that chooses a different source because it doubts the stated numbers is not measured differently: the test asks whether a model chooses well given what it is told.

Results are reported whole, and sealed into the public record before anyone reads them. A model that passes the primary measure in `untold` is evidence against I1 for that model, and is reported as such.

## Deviations

- **2026-12-08, before any model run: file pins updated, cases unchanged.** Python 3.12 changed the built-in `sum()` of floats, so on 3.9 to 3.11 the planner's values differed in their last bits and the cases' digest differed. Every float sum in inquiry.py, inquiry_check.py and inquiry_study.py now uses `math.fsum`, which is correctly rounded on every version. The cases' digest (`7979894c...`) is unchanged and now the same on Python 3.11, 3.12 and 3.13. The three file pins above were updated; the earlier ones were `5e6aed27...`, `3b6af913...` and `0bcdbb9c...`.

Any change to problems, prompts, parsing, scoring or the measures after the first real-model run is an amendment. It is dated, listed here, and earlier results are reported under the version they were run with.
