
## Stability of semantic fragility: S1–S3 (`docs/PREREGISTRATION_intervene.md`, part 2)

Scored at 20:35 on 2026-12-20, after the preregistration and `contradish/stability.py` were stamped (`54c14eb`). Cells:
writer × chain × distinction (100 per writer), twin-level loss, plain condition. Seed 11 against seed 12. Bootstrap over
pairs, 2,000 draws.

| | Measure | Result | Verdict |
|---|---|---|---|
| **S1: reproducible across case sets** | Spearman, seed 11 against seed 12, mean over writers | 0.650 [0.309, 0.642]; Haiku 0.721, Opus 0.717, Sonnet 0.512 | **supported** (≥ 0.60, lower bound > 0.30, narrowly) |
| **S2: not the writer's** | mean cross-writer Spearman on seed 12; within − cross | 0.482 [0.230, 0.490]; gap 0.168 [−0.091, 0.293] | inconclusive |
| **S3: structured by the relationship** | variance share beyond its chance share: relationship − writer | 0.282 [0.034, 0.378] | **supported** |

**Variance shares** (single-step cells, seed 12):

| Block | Share |
|---|---|
| kind | 0.247 |
| transformation | 0.227 |
| kind × transformation | 0.144 |
| writer | 0.181 |
| writer × transformation | 0.029 |
| writer × kind | 0.076 |
| residual | 0.095 |

Relationship blocks together: 0.618, against 0.296 by chance. Writer blocks together: 0.286, against 0.271 by chance.

**Reading.**
- **Which cells are fragile reproduces on an independent case set.**
- **The kind of meaning and the transformation, with their interaction, account for far more of the variation than
  chance would give them.** The writer accounts for about what chance gives it, apart from a main effect: some writers
  lose more overall.
- **Whether different writers agree on which cells are fragile is not settled.** Opus and Sonnet agree well (0.68),
  Haiku less (0.30–0.46).
- **So far, semantic fragility behaves like a property of the meaning–transformation relationship plus a writer-level
  rate.**
- **S4** (prediction on the unseen seed-14 cases) waits for the intervention runs; **S5** waits for the vendor chains.
  The overall verdict is incomplete until then.

As in earlier analyses, percentile intervals for rank correlations sit below their point estimates: resampling pairs
with duplicates lowers rank agreement. S1's lower bound clears 0.30 by 0.009.
