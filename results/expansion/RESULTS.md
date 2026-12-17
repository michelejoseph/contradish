# Expansion study: results (study seeds 0 to 199)

The study was run on 2026-12-16 with the frozen instrument: `contradish/expansion.py` 1.0.0, sha256 `5d183304dfff5243376f16fe1bec56bcc793c47ea0700941350b47990a946062`. That instrument was public on GitHub (commit 0987d40) before the run started. There were no deviations from docs/PREREGISTRATION_expansion.md.

Every number below can be re-derived from `study.json`:

```
python -m contradish.expansion score results/expansion/study.json
```

## Verdicts

| | Prediction | Result | 95% interval | Holds |
|---|---|---|---|---|
| H1 | Structure beats prediction error under noise | +0.120 accuracy | [+0.117, +0.123] | yes |
| H2 | The advantage grows with noise | +0.117 | [+0.114, +0.120] | yes |
| H3 | No cost without noise | +0.003 | [+0.002, +0.004] | yes |
| H4 | Probing equally compatible alternatives helps | -0.011 | [-0.013, -0.009] | **no** |
| H5 | Reproducibility alone is fooled by fixed noise (predicted failure) | -0.000 | [-0.003, +0.002] | yes |

The validity rule held: structure beat random.

## Highest noise level (24 coin-flip cells of 64)

| | Prediction error | Structure | Probe | Random | Greedy tree (reference) |
|---|---|---|---|---|---|
| Accuracy, fresh noise | 0.868 | 0.988 | 0.977 | 0.844 | 0.967 |
| Hidden variables found | 34% | 94% | 89% | 22% | 84% |
| Situations measured | 239 | 196 | 137 | 179 | 12,288 |
| Accuracy, fixed noise | 0.880 | 0.880 | 0.820 | 0.846 | 0.930 |

## What this does and does not show

**What it shows.** In a synthetic world built to contain the distinction, reproducible contradiction is a far better signal than prediction error for where to add representational capacity:

- structure found 94% of the hidden variables, against 34% for prediction error;
- the advantage grows with noise and costs nothing without it;
- structure also beat the greedy tree (+0.021), which measured 63 times as much and overfit distractor features in the noisy cells.

**The predicted failure held.** When noise repeats for the same situation, reproducibility cannot tell it from a missing variable, and the advantage disappears. Telling them apart needs consistency across contexts.

**The probe arm failed, as it did on validation.** Generating equally fitting alternatives and probing where they disagree cost accuracy. Under fixed noise it was the worst arm, because it spent its probes on idiosyncrasy. This is one implementation of the idea, and that implementation failed.

**What it does not show.** It does not show that the contradictions of real systems, language models included, have this structure. That is the next question.
