# Foundations: the cost of discovering structure (working note, 2026-12-24; published openly 2026-12-26)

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

## Learning the geometry of one's own knowledge (`LEARNING_GEOMETRY.md`)

**Setup.** A closure-caching reasoner is given no dependencies. It builds its geometry only from its own checks: successes become circuits, failures become exclusions.
- **Code and tables:** `geo_learn.py`, `geo_runs.py`, and `geo_reproduce.py` (about 15 minutes); tables in `results/G1` to `G6`.

**Positive results**
- **L1:** with checking, the reasoner's acquisitions equal those of a reasoner given the true geometry, from the first request.
- **L2 to L4:** learned geometry drives verification to zero through three mechanisms:
  - successes compose by span: at most ν discoveries, against one per line under chaining;
  - failures are lifted by later successes;
  - a one-call regional certificate gives an exact count of what is still missing.
- **L8:** learned geometry transfers exactly between sub-geometry and whole.

**Limits**
- **L5:** the evidence cost of each further discovery does not fall.
- **L6:** deliberate designed questions are 2 to 11 times cheaper than learning from one's own computations.
- **L7:** under a wrong prior, composition produces false omniscience (68% wrong answers). Checking 2% of its own inferences refutes the prior after about 100 requests and 12 errors, and keeps every circuit already found.

## Regional certificates: investigation closed (2026-12-24)

`CERTIFICATE_CLOSURE.md`: the regional completeness certificate (L4) is rank-nullity on a matroid quotient; localization is monotone-predicate minimization (group testing, QuickXplain); no provable advantage over designed queries with the same prior; certifying a region outside the binary framework needs C(s, r) queries (Robinson and Welsh 1980). Closed; no experiment run.

## Reusing work after its assumptions are rejected: closed (2026-12-24)

`WORK_REUSE_CLOSURE.md`: maps derivations that avoid the rejected assumption to truth-maintenance labels, derivations that use it to weakest-premise extraction (explanation-based generalization, interpolation), reuse across frameworks to theory interpretations and proof repair, computational reuse to self-adjusting computation, and work done before any assumption is chosen to knowledge compilation; distinguishes stable-meaning observations from framework-laden ones. No precise unresolved problem found; closed, no experiment.
