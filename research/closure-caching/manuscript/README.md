# Closure caching on modular matroids: manuscript (working note, 2026-12-24; published openly 2026-12-26)

| File | What it is |
|---|---|
| `MANUSCRIPT.md` | Rigorous manuscript for independent expert review: the clock race, forced starts, the bracket 1 + g ≤ R ≤ 1 + μ, the new non-negativity theorem (6.3), the equalizing-adversary lower bound (6.2), the two-block theorem (8.5), the necessity and equivalence theorem (8.8) and the remaining conjecture (8.1), and a statement of exactly what follows from metrical service system theory (§9) |
| `GENERALITY.md` | Assessment of whether the clock race, the tie Laplacian and the equalizing adversary extend beyond closure caching. Verdict: they are instances of the exponential Stein identity, the Williams-Daly-Zachary theorem and Yao's principle; no new consequences were found, so no claims were expanded |
| `CONTRIBUTION.md` | Contribution statement; established mathematics used versus results derived here; where the proofs are; reproducibility; limitations; remaining conjectures |
| `REVIEW_GUIDE.md` | For independent reviewers: every result classified as proved, computer-assisted, checked or conjectured; where to look hardest; reproduction commands; what the paper does not claim |
| `SIGNIFICANCE.md` | Gap assessment of the uniqueness theorem. Verdict: it is a sequential instance of the uniqueness of optimal strategies in completely mixed games (Kaplansky 1945); no new principle and no concrete gap outside closure caching |
| `CONSOLIDATION.md` | Status of every earlier claim (valid, superseded or corrected), with the manuscript statement that replaces it |
| `verify_v2.py` | Exact check of Theorem 6.3 on 327 configurations, Example 7.1 in exact arithmetic, and the floating-point search for counterexamples to Conjecture 8.1. Run `python3 verify_v2.py`; needs `../modular/dps.py`; about 15 s |
| `results/theorem63_exact.csv` | Per configuration: pair-identity error (all 0), invariant slack, minimum hedge |
| `results/conjecture81_float_search.csv` | 516 extreme configurations: spread of h, minimum hedge, minimum monotonicity margin (all positive) |

`../exact-ratio/PAPER.md` and `../structure/STRUCTURE.md` are unchanged.
