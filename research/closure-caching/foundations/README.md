# Foundations: the cost of discovering structure (confidential, 2026-12-24)

This folder holds a theory of what a reasoner can and cannot accumulate when discovering and certifying structure is itself costly. Discovery, verification, storage and transformation are all charged.
- **Main text:** `FOUNDATIONS.md`.
- **Reproduction:** `python3 reproduce.py` regenerates every table in `results/` offline in about 70 seconds (numpy, pandas, scipy). A rerun from a fresh interpreter matched every table exactly.
- **Left unchanged:** `../structure/` and `../exact-ratio/PAPER.md`.

**Main results**
- **T1, nullity ceiling:** at most ν = n − ρ levels of sound structure exist.
- **T2, exact price of binary machinery:** ρν ≤ independence calls ≤ n + ρν. After that, every query needs no further calls. The ternary price is within a factor of about 1.3 (T2').
- **T3, no certified reuse without a prior:** on U_{r,n}, every distinct asked r-set needs its own call. This is the relaxation argument (Seymour; Jensen and Korte). Measured: the bound is tight, 1,575.3 calls for 1,575.3 distinct sets.
- **T4, reusable findings depend on the prior:** under the sparse-paving prior, a positive finding certifies r(n − r) other answers and a negative finding certifies none.
- **T5, invariant residue:** fundamental-circuit supports transfer across fields. Binary-then-ternary costs exactly what ternary alone costs, and the sign calls refute binary within 8 calls (mean below 2) in 60 of 60 cases.
- **T6, short-relation law:** cache value depends only on known relations of weight at most m + 1. Under uninformed discovery their expected number is A(q^d − 1)/(q^ν − 1), so marginal value compounds by the field size q and arrives late.
- **T7:** discovery order cannot reduce the total evidence below the entropy of the structure.
- **T8:** sampled refutation of a provisional prior costs about (1 − p)/p wrong answers, and all paid evidence is inherited by the fallback.

**Negative results**
- Generalizing failures into maximal nogoods loses on every instance, an instance of Minton's utility problem.
- The dynamic packing value moves against realized value (Spearman −0.65) and picks the best next discovery in 3.9% of states.

**Not claimed:** novelty for amortization, memoization, rule learning or structure learning (precedents are in §7 of `FOUNDATIONS.md`), or anything about intelligence beyond this model.
