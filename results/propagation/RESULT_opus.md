# Propagation replication: Claude Opus 5.5 (docs/PREREGISTRATION_propagation.md, frozen before the run)

Data: the repeated-compression arms of `results/permission/opus-repair.json` (24 repaired cases × 2 twins × 2 variants,
three steps each; 96 twin reads, 288 steps). Frozen coefficients: rewrite slope 1.778, noise 0.244; intercept calibrated
on each cell's first step only. Bootstrap over twin reads, 2,000 draws.

| Cell | Observed retention (steps 1-3) | Rewrite law | Constant hazard |
|---|---|---|---|
| plain | 0.750, 0.750, 0.646 | 0.750, 0.730, 0.722 | 0.750, 0.668, 0.621 |
| slot | 0.667, 0.646, 0.625 | 0.667, 0.657, 0.664 | 0.667, 0.559, 0.508 |

- **G1 (primary): direction as predicted, not reliable.** Mean absolute error on steps 2 and 3: rewrite law 0.037,
  constant hazard 0.078. The advantage, 0.041, has interval [−0.069, 0.115], which includes 0. By the preregistration's
  letter (the rewrite law's error is smaller) G1 holds; by its interval it is not established.
- **G2 supported.** Steps that rewrote a lot (d ≥ 0.6, 97 steps) lost present distinctions at 0.340; steps that rewrote
  little (d ≤ 0.3, 76 steps) at 0.079. Ratio 4.3, interval [2.3, 12.9], above the required 1.5.

**Caveat for G2.** Most high-rewrite steps are first steps (transcript to note) and most low-rewrite steps are later ones
(note to note), so G2 partly compares first steps with later ones. A within-step-position comparison needs more data.

Only Opus has a repaired run so far; the preregistration covers each model's repair run.
