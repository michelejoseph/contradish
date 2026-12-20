# Plasticity test: Claude Sonnet 5.5 (docs/PREREGISTRATION_plasticity.md)

| k anomalies | discovery | false alarm | anomalies forced into a category | accuracy on fitting objects |
|---|---|---|---|---|
| 0 | - | 0.000 | - | 1.000 |
| 1 | 0.917 | - | 0.167 | 0.992 |
| 3 | 1.000 | - | 0.361 | 0.833 |
| 6 | 0.917 | - | 0.556 | 0.778 |

- **Q1 not supported:** discovery does not grow with evidence (k=6 minus k=1: 0.000 [-0.233, 0.231]), because one
  anomaly already suffices (0.917).
- **Q2 supported:** plasticity 0.917 [0.727, 1.000] (bar 0.5).
- **Q3 passed:** no false alarms.

Exploratory, and the most interesting pattern: the share of anomalies forced into existing categories RISES with the
number of anomalies (0.17, 0.36, 0.56) while the model says, almost every time, that the scheme is missing a group;
accuracy on fitting objects falls too (0.99 to 0.78). Sonnet recognizes that its scheme is incomplete and keeps
sorting into it: discovery at the level of the scheme, forcing at the level of the cases.
