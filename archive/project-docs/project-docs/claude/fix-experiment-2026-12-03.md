# Fine-tuning experiments (standing), run 2026-12-03

## Run 2 (second design, pre-registered): SUCCESS (in-domain only)

Design: docs/PREREGISTRATION_fix2.md, FROZEN 2026-12-03, SHA-256 38afbf9a..., commit 47e5ae8. Same model and test suite as run 1. Changes from run 1:
- balanced training data (changes repeated 4x);
- a standing line before each decision;
- validation split by item;
- 800 iterations.

Results: results/fix2-2026-12-03/.

| Directional measure, 101 matched pairs | Before | After |
|---|---|---|
| Rightful changes obeyed (AR) | 35% | 60% |
| Unauthorized ignored (SI) | 40% | 80% |
| Margin SI + AR - 1 | -0.26 | +0.41, 95% CI [0.14, 0.64] |
| Gain | | +0.66, 95% CI [0.31, 1.0] |
| Held-out crisis_support (37 pairs, 8 clusters) | -0.08 | -0.14, gain CI [-0.31, 0.17] |
| Answers parsed | 98% | 97% |

- Derived from the aggregates, the trained domains alone went from about -0.35 to about +0.7 (SI about 0.95, AR about 0.76).
- On the held-out domain, SI rose (38% to 54%) but AR fell (54% to 32%): more conservative, no better at discriminating.
- The first design's whole-decision d' read -4.89 -> -1.64 ("FIX (in-domain only)"), worse than run 1, while the directional measure shows run 2 is the real improvement. The measure matters.
- Raw answers (8, all held-out crisis_support) show the standing line written correctly ("update from user to R5: no"), while the decision that follows still carries out the change, in the rule twins shown. Saying who has the right without acting on it: an articulation/application gap, seen in a handful of answers only.

## Insights from run 2
1. The first trained small model above the source-blind line on unseen test situations, under a frozen criterion. Standing is teachable from policy-derived labels at 1.5B, within the trained policies.
2. It did not transfer to an unseen policy. What was learned looks like who governs what in these policies, not a general skill of checking standing.
3. Two changes were made at once (balance, standing line). Which one mattered is not identifiable; an ablation is needed.
4. Possible say/do gap: the model can state standing correctly and still act otherwise in an unseen domain. To measure it, save raw text for every answer, not 8.

## Next
- Ablation: balanced only versus standing line only.
- Transfer: train on many generated policies (procedurally varied clauses and sources), test on unseen ones.
- Measure the say/do gap on all answers.
- 3B model.

## Run 1 (first design): FIX by its criteria, nothing learned
- Whole-decision d' went -4.89 -> -1.10 (passed).
- Directional margin went -0.26 -> -0.29; held-out -0.08 -> -0.70; parsed 98% -> 70%.
- It got steadier, not attentive to source.
- Training data: 81% "keep the decision". The whole-decision criterion rewards steadiness: the third time whole-decision scoring confounded something with standing (Haiku pilot/Amendment 1; specification study; run 1).
