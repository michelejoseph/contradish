# Closure caching on modular matroids (working note, 2026-12-24; published openly 2026-12-26)

This folder completes the closure-caching theory for every modular matroid of rank m + 1. The main text is `MODULAR.md`. Run `python3 modular_reproduce.py` to regenerate the tables in `results/` (offline, standard library plus pandas, about a minute). An independent rerun from a fresh interpreter reproduced the exact table.

**Results**
- **The single segment is solved.** The single-segment game with transport equals the dynamic packing value V for every modular matroid (Theorems B and C).
  - **A closed form for V:** V(x) is the expected time until one unit remains, when each block loses residual rank at rate [r]_q / q^(r-1).
  - **The optimal hedge:** its mass on a block is the probability that the block holds the last unit.
- **Conjecture 3.3 is false as a statement about the competitive ratio.** Each new segment must start in the block left deficient by the last one, so the ratio is a long-run average 1 + g.
  - **Bounds:** 1 + g ≤ R ≤ 1 + μ (Theorem D), with equality when all blocks are isomorphic.
  - **Exact value:** R = 1 + g, proved in exact arithmetic for 339 configurations (Theorem E).
  - **Counterexample:** PG(2,2) ⊕ point has R = 554/273 = 2.0293, against the conjectured 47/21 = 2.2381. A fully proved upper bound already excludes the conjecture: R ≤ 2.1024.
- **Novelty review (§8):** no exact randomized ratio for this family of metrical service systems was found. The search was not exhaustive, and the closest papers are named for full reading.

**Corrections to STRUCTURE.md:** in `../structure/CORRECTIONS-2026-12-24.md`. STRUCTURE.md and `../exact-ratio/PAPER.md` are unchanged.
