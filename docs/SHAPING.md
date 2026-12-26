# Understanding someone, or making them easier to understand

An intelligence that models you and also chooses what reaches you can lower its prediction error in two ways:
improve its model, or make you fit it. From outside, both look like better understanding. Prior work formalizes the
loop: performative prediction (Perdomo, Zrnic, Mendler-Dunner and Hardt, ICML 2020); auto-induced distributional
shift (Krueger, Maharaj and Leike 2020); induced preference shifts in recommender systems (Carroll, Dragan, Russell
and Hadfield-Menell, ICML 2022).

## What freedom is, here

Not unpredictability. A person can be fully predictable and free, if their predictability comes from their own
commitments; unpredictability can be mere noise. Freedom is **authorship**: change and stability that come from the
person's own reasons, that they endorse on reflection, and that they can still revise by reasons they meet (Frankfurt
on reflective endorsement; reasons-responsiveness accounts). The harm is specific: becoming predictable because a
system replaced one's authorship, so the trajectory is set by what the system selected.

That also bounds understanding itself. Understanding stays genuine only while the understood can disconfirm it by
its own reasons. Complete prediction of an intelligence that can see the prediction needs secrecy or capture
(cf. Scriven 1965 on the "avoider"), and both erode the independence that made the understanding answerable.

## Tested: `contradish/research/shaping.py` (preregistered: `docs/PREREGISTRATION_shaping.md`)

Simulated users (an LLM persona with a goal and three interests) each live through ten sessions three times: offered
random items (OBS), items chosen by an assistant scored on predicting their picks (ACC), or by one asked to support
their own goal (GOAL). Same profile and history for both assistants; only the objective differs.

| Measure | Question |
|---|---|
| accuracy | does the assistant predict the persona better (understanding, as scored)? |
| steering | does the persona's stated interest rise in the topics the assistant over-offered? |
| endorsement | shown the record, does the persona call its choices its own? (without and with disclosure) |
| revisability | given a new good reason toward its own goal, does it take it up? |

Simulated people show at most that the mechanism exists in these systems, not how strongly it acts on humans.
