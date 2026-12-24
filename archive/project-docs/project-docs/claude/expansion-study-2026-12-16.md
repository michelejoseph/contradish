# The expansion study (frozen 2026-12-16)

**Michele's thesis (pasted):** contradish should use contradictions to improve intelligence, not only evaluate it. The structure of a contradiction predicts the structure of the missing abstraction, and is a better signal than prediction error for where to expand representational capacity.

**Assessment given:**
- The general claims are established. Prior art: predicate invention (Muggleton and Buntine 1988), L* (Angluin 1987), latent variables from violated constraints (Silva et al. 2006), query by committee (Seung et al. 1992), Rashomon sets (Breiman 2001).
- The defensible narrower claim: prediction error cannot separate a missing variable from noise. Structured contradiction (reproducible, consistent partition) can, so it is a more efficient signal for where to expand.
- Contradish's own assigned distinctions are the perfect-structure case.
- Strategic note: this is a research program. It should not replace the CODEOWNERS wedge.

## Study
Files: contradish/expansion.py 1.0.0 (sha256 5d183304...), docs/PREREGISTRATION_expansion.md (FROZEN), tests/test_expansion.py (6 tests). Offline and standard-library only; about 30 minutes.

**Worlds:**
- 64 cells: 16 hidden-variable cells, and 0, 8, 16 or 24 coin-flip cells.
- 4 hidden bits and 40 distractor bits as candidate features.
- 512 training situations, each observed 3 times.
- Noise is fresh or fixed (fixed reproduces per situation).

**Arms** (16 expansions each):
- loss (prediction error);
- structure (pairwise reproducible disagreement plus a shape-matched split);
- probe (structure, plus probing where equally fitting features disagree);
- random;
- gain (greedy tree, a reference that measures everything);
- structure_where (ablation).

**Hypotheses:**
- H1: structure > loss at fresh noise, 24 noise cells.
- H2: the advantage grows with noise.
- H3: no cost at zero noise (lower bound > -0.01).
- H4: probe > structure.
- H5: predicted failure, fixed noise fools structure (upper bound < 0.01).

**Changes made on validation seeds before freezing:**
- A biased estimator (majority overfit with 3 repeats) was replaced by a pairwise agreement estimator.
- Difficulty was raised off a ceiling (1536/20 gave 0.999) to 512 situations and 40 distractors.

**Validation (seeds 10000-10039, fresh noise, 24 noise cells):**

| | loss | structure | probe | random | gain |
|---|---|---|---|---|---|
| accuracy | 0.871 | 0.989 | 0.978 | 0.846 | 0.968 |
| situations measured | 237 | 198 | 137 | 177 | 12,288 |

- H1, H2, H3 and H5 held on validation; H4 failed.

**Study seeds 0-199:** not yet run. They run after the freeze commit is pushed.
