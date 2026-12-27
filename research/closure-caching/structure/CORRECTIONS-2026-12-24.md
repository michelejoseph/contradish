# Corrections to STRUCTURE.md (2026-12-24)

STRUCTURE.md is left unchanged; the full treatment is in `../modular/MODULAR.md`.

**What was wrong.** In a direct sum of non-isomorphic blocks, each new segment must start in the block left deficient by the previous one. The renewal step behind T3.1 and Conjecture 3.3, which let each segment restart anywhere, is therefore invalid.

**The corrected results.**
- **Theorem D:** 1 + g ≤ R ≤ 1 + μ, where g is the stationary average of V over the block chain.
- **Theorem E:** R = 1 + g, proved in exact arithmetic for 339 configurations.

**What survives.**
- **The identity behind Conjecture 3.3,** "history-tree LP = V", is now proved for every modular matroid (MODULAR.md Theorem C), as a statement about one segment.
- **Isomorphic blocks,** PG(m, q) and Boolean matroids: unchanged.

**Specific claims.**
- **T3.4(c), PG(2,2) ⊕ U_{1,1}:** the ratio is 554/273 = 2.029304, not 47/21. It does not equal PG(3,2).
- **The S1 to S3 tables:** single-segment values, which are competitive ratios only for isomorphic-block sums.
- **The rank-4 line formula:** a single-segment value; it is the competitive ratio only for two lines with equal numbers of points.
- **L2.3:** replaced by the complete lower-bound proof of MODULAR.md Theorem A.
