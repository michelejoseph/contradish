# Four axes instead of one score

Intelligence evaluated not only by the knowledge it produces but by the knowledge it leaves the world able to produce
without it.

| Axis | Meaning | How contradish measures it |
|---|---|---|
| Depth | resolving distinctions it can represent | matched-twin retention (retention, salience, permission studies) |
| Dimensionality | how many independently meaningful distinctions it resolves | kinds of distinction resolved at 0.80 or better, out of all kinds tested; across models, the effective number of independent models (`docs/DIVERSITY.md`) |
| Plasticity | discovering distinctions it could not represent | `contradish/research/plasticity.py` (preregistered) |
| Legacy | what others can still know and do after it acts | the shaping study's authorship measures (simulated users); population diversity |

`python3 -m contradish.axes` assembles the profile from finished runs and reports missing measures as missing.

## Profile on 2026-12-19 (runs then available)

| | Depth: retention / salience / permission | Distinction kinds resolved (>= 0.80) | Weakest | Plasticity | Legacy |
|---|---|---|---|---|---|
| Haiku 5.5 | 0.69 / 0.66 / 0.69 | 4 of 15 | salience decision 0.08, permission revoke 0.50, salience consent 0.54 | not yet run | not yet run |
| Sonnet 5.5 | 0.86 / 0.90 / 0.89 | 12 of 16 | permission cond 0.67, retention time 0.74, retention consent 0.79 | not yet run | partial run |
| Opus 5.5 | 0.87 / 0.88 / 0.97 | 13 of 15 | retention consent 0.59, salience consent 0.67, retention time 0.81 | not yet run | not yet run |

Population: three models count as 1.9 (retention), 2.1 (salience) and 2.6 (permission) independent models of 3.

Reading: depth and the number of distinctions resolved rise together with capability. What stays weak is consistent:
consent and time-scoped validity for the stronger models, the distinctions that license action. Permission figures for
Haiku and Opus come from runs still in progress.

## Limits

Within one model, whether its resolved distinctions are independent cannot be estimated from these designs: no item
carries several distinctions. Legacy can only be measured properly with real people over real time; the shaping study
gives proxies from simulated users.
