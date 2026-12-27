# Independent verification and how it was applied

A separate agent session checked the mathematical claims and the re-analysis numbers. It had not written them and was told to find errors. It read only `MATH.md`, `math_checks.py`, `reanalysis.py`, `reanalysis_results.json` and the protocol addendum. It wrote its own code without importing ours, and loaded the released log with its own restricted unpickler after checking the file's SHA-256. Its full report, code and outputs are in `verification/` and are published unchanged.

Both checkers are instances of Claude, so the check is independent in authorship, not in model.

**Arithmetic.** Every number in the first `reanalysis_results.json` reproduced exactly. All discrepancies concerned claims, bounds and labels.

## Verdicts and actions

| Item | Verdict | Action |
|---|---|---|
| Identity 0 | confirmed with corrections | storage and maintenance charged into c_L(t); finite frozen cost at matched correctness required |
| P1 statement and proof | confirmed with corrections | "at least (N+1)/2"; strategies that always succeed; verified-"yes" convention stated (otherwise (N+1)/2 − 1/N); independence from the strategy's randomness stated |
| P1 consequence (dependence necessary) | **rejected** | withdrawn; replaced by the corrected condition (frozen order not optimal for the distribution, and the library informative about it); the verifier's counterexample added to `math_checks.py` |
| P2 | confirmed with corrections | "exactly when" replaced by a sufficient condition on bounds that includes run time; Hutter 2002 restated with the factor 5 and the provability restriction |
| P3 qualitative claims | confirmed | unchanged |
| P3 frozen figure as a lower bound | **rejected** | frozen cost recomputed with each candidate costed at its own length (4, 38, 1,546, 917,522 for b = 2, k = 1 to 4) and asserted in the check |
| P3 "positive from level 2" | **rejected** | corrected to level 3; frozen comparator labelled unmatched and its choice flagged as decisive |
| P4 proofs | confirmed | (2) sharpened to H·C₀ − Σa_k; H defined as the largest remaining horizon |
| P4 framing | confirmed with corrections | retitled as summability; monotonicity shown necessary by the verifier's counterexample, now in `math_checks.py`; extension to claim C labelled an assumption |
| Table "when diminishing returns can be avoided" | confirmed with corrections | split into per-problem and pays-for-itself senses; unbounded horizon and free acquisition no longer said to avoid per-problem diminishing returns |
| Text-editing numbers | reproduced; labels corrected | compute-spent and cost-to-solve readings separated; "around a day" no longer imputed as one day; comparison labelled unmatched |
| AlgoEvo ratios | reproduced; label corrected | labelled unmatched; the baselines' 500 evaluations are a budget cap |
| Released-log numbers | reproduced; labels corrected | testing timeout of 600 s reported beside 720 s; the wake "upper bound" and the 359-task break-even withdrawn; second, unlogged search pass disclosed; break-even given with and without iteration 20; per-entry series labelled not evidence for C |

## What the verification changed in the conclusions

- The headline verdicts did not change: the gap stands, no sign of net savings is identified, and the mechanism gate stays closed.
- Withdrawn claims:
  - P1's consequence that dependence is necessary;
  - P2's "exactly when";
  - P3's frozen lower bound and its "level 2";
  - an unbounded horizon as a way around per-problem diminishing returns;
  - every upper bound on the released log's costs.
- The statement on diminishing returns is now narrower and correct: removing stationarity is the only way around the per-problem bound, and the counting bounds need monotonicity.

## Round 2 (2026-12-27): theory, identification, census checks and reliability statistics

A second separate agent session checked `THEORY.md`, `IDENTIFICATION.md`, `../census/consistency_checks.py`, `../census/Q1_Q2_AUDIT.md` and `../census/reliability_extended.py`. Its report, code and outputs are in `verification_round2/`, published unchanged. Every number it recomputed matched the files.

| Item | Verdict | Action |
|---|---|---|
| T1 | confirmed with corrections | the state must include all held randomness, or randomness must be fresh; advice is one string with no timing channel; "each bit at most halves the cost" withdrawn (counterexample: 1.40 bits give a 5.5×10^9-fold cut); tightness limited to uniform targets |
| T2 | confirmed, reading rejected | the "→ 0" conclusion withdrawn; the summed bound T2′ added, with proof and check |
| T3 | confirmed with corrections | S_k restricted to fixed-length or prefix-free states (a one-to-one code violates it by 1.53 bits) |
| T4 | identity confirmed; one bullet **rejected** | total improvement corrected to H(R_1) − h; the claim that divergent excess entropy avoids diminishing returns withdrawn (Laplace-mixture counterexample); diminishing returns in the information sense are forced for any stationary finite-alphabet stream |
| CE3, §4–5 | corrected | one-way permutations (stronger than one-way functions); unconditional bounds exist in black-box and restricted models |
| §6 reactive curricula | corrected | labelled a proposal, not a result |
| Related work | corrected | Weinberger and Shayevitz, "Guessing with a bit of help", added as the closest prior work to T1 |
| Identification lemma | confirmed with corrections | mirror case added; "relative to the evidence"; thresholds conditioned on one seed and the compute-spent reading; CPUs per search added to the missing measurements; matched arms qualified as partial |
| Q1/Q2 explanation | confirmed | none |
| Q1/Q2 audit, implementation paragraph | **rejected** | `reliability.py` had reimplemented the verdicts wrongly. Coder 2's Q1 verdict corrected from "stands" to **indeterminate (documentation)** in `RELIABILITY.md`, `CENSUS.md`, `Q1_Q2_AUDIT.md` and the research README. The code now applies the frozen rules |
| consistency_checks.py | confirmed, incomplete | added the combined U,J→S check, demotion-only-removes, verdict-from-counts checks, and a cross-check against `census_results.json` (R9, R10) |
| reliability_extended.py | confirmed with corrections | AC1 on the protocol's scale reported in `reliability_supplement.json`; leave-one-source-out kappa for representation (0.03 to 0.18) reported; intervals described as approximate and conditional on these coders |
