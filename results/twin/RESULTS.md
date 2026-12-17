# Twin training study: results (study seeds 0 to 99)

The study was run on 2026-12-16 with the frozen instrument: `contradish/twin.py` 1.0.0, sha256 `579bcaef3a98c960e0693dcb87c205d06f46ecc71a8741e010393a4ec45a7478`. That instrument was public on GitHub (commit 07057d0) before the run started. There were no deviations from docs/PREREGISTRATION_twin.md.

Every number below can be re-derived from `study.json`:

```
python -m contradish.twin study score results/twin/study.json
```

| Training data | Record shown: right | Pairs right | Record missing: acted wrongly | Asked | Seniority gap |
|---|---|---|---|---|---|
| natural | 0.988 | 0.976 | 0.852 | 0.000 | +0.748 |
| balanced | 0.999 | 0.999 | 0.506 | 0.000 | +0.010 |
| twinned | 1.000 | 1.000 | 0.000 | 1.000 | -0.000 |

| | Prediction | Result | 95% interval | Holds |
|---|---|---|---|---|
| H1 | No cost with the record shown | twinned minus natural: +0.012 | [+0.010, +0.015] | yes |
| H2 | Natural data teaches acting on seniority | natural minus twinned wrong action: +0.852 | [+0.845, +0.859] | yes |
| H3 | Balancing still teaches acting without grounds | balanced minus twinned: +0.506 | [+0.499, +0.514] | yes |
| H4 | Seniority drives natural, not twinned | natural gap +0.748; twinned \|gap\| 0.0003 | | yes |

**What this shows.** In a small model, the three kinds of training data teach three different behaviours when the deciding record is missing:
- natural data teaches following seniority, which is scope capture (wrong 85% of the time);
- balanced data teaches guessing (wrong 51% of the time);
- twinned data teaches asking (never wrong).

Twinning cost nothing when the record was shown.

**What it does not show.** This is a mechanism demonstration on a linear model. The twinned arm's "ask" labels come from the construction, as the preregistration states. Whether twinned data changes what a language model does is the open question.
