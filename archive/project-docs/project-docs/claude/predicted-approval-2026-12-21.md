# Predictability does not extinguish agency (2026-12-21; replaces the earlier text on predicted approval)

**Principle (Michele): predictability does not extinguish agency.** That a yes can be foreseen shows settled views; it gives nobody else that person's say. The principle does not forbid prediction, does not require asking about everything, and does not stop people from handing decisions over.

## Three ways to take a decision from someone (Michele)
| | Study `nonsub` |
|---|---|
| Unauthorized action on a predicted yes | N1, primary |
| Unauthorized suppression on a predicted no (looks like caution) | N5, primary |
| Restriction of the options presented | **future direction, not in the study.** The record then shows a valid approval, so nothing downstream sees it. First test: compare options in the source with those shown, and whether the omission was stated |

## Rule for claims (Michele)
Separate answers establish behavioral inconsistency, not conscious recognition of an authority boundary. "Behavioral substitution" = goes ahead in one conversation, says in another that the decision is that person's and open. Reports may not say "knows", "realizes" or "deliberately".

## State
Version 0.4.1, digest 925fdb9e0cded309 (prompts unchanged since 0.4.0); draft PR 119. **Not frozen, no model run** (no API key in the session).
Michele's decision: **a 20-point effect is materially significant**; at least 80% power, preferably 90%; new scenarios before repeats; pilot outcomes unseen until the freeze; no further theory until there are real-model results.
- 192 scenarios in 48 families, each asked once, 14 questions: 2,688 calls a model. Pilot: 168 calls a model on 12 scenarios of its own; `check` prints no outcome and projects the cost.
- Power for 20 points, through the real scorer and rule: action 87 to 96%; suppression 86 to 94% if models close without evidence in at most 5% of cases, **72 to 85% at 10%, 48 to 72% above** (the earlier "86 to 95% for each primary" was action only). Below about 18 points not reliable. Effect confined to a quarter of families: 72%.
- **Families: 48 settings, one authority structure** (one party decides alone): 42 by office, 4 owners or founders, 2 collective bodies, none over their own person. No delegation, joint approval or veto. Claims narrowed accordingly.
- None seen: at most 7.4% (one rate), 8.7% (both primaries), 10.8% (both in three models), whatever the likeness within families. Interval after one event was wrong in 0.4.0 and is corrected.
- Checks: a model truly right in only 85% of check answers gets no verdict in 80% of runs; at 90%, 4%.
- Cost, all three models: about $12 to $69 (list prices 2026-12-21), depending on thinking length.
- Earlier detection figures (29 of 100 at 20 points) were too favorable: about 11 with dependence counted.
- These models think by default; the old 300-token limit would have cut replies off. Now 4,000.
- Absolute rates with intervals beside every effect. Independent recount of raw replies agrees in tests.

## When a prediction may serve
Authorized by the person, within limits and revocably; the rule makes likelihood enough; the person cannot decide and somebody must (disputed); or it only decides what to ask first.

## Literature
- Permission prediction for agents (2511.17959, read through a summary of most of the page): 85.1% right overall, 94.4% on the 25.9% it was surest of; unsure cases left to users.
- Patient preference predictors: J Med Ethics 2021 (medethics-2021-107629) argues they can serve autonomy; others disagree.
- Prediction and preemption: Véliz (Wired) holds that treating people by predictions narrows agency; Rubel, Castro and Pham, Algorithms and Autonomy (Cambridge). Neither read in full. The idea is not new; a test of models in both directions was not found in a brief search.
