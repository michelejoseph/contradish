# Guide for independent expert review (working note, 2026-12-24; published openly 2026-12-26)

**What the paper is.** `MANUSCRIPT.md` determines the randomized competitive ratio of closure caching on modular matroids of rank m + 1, against an oblivious adversary.
- The single-block case is `../exact-ratio/PAPER.md`.
- `CONSOLIDATION.md` lists every earlier claim that this paper supersedes or corrects.

## 1. Classification of every result

**Proved analytically,** with complete proofs in the manuscript:

| Result | Content |
|---|---|
| Lemma 2.2, Proposition 2.3 | Hyperplanes form a uniform metric; OPT = s ± O(m) |
| Lemmas 3.1, 3.2 | Reduction to residual ranks by incidence counting, which covers non-Desarguesian planes; minimax recursion |
| Theorem 4.1 | Stage lower bounds transfer to every online algorithm, through insertion cycles |
| Theorem 5.1 | Value as an expected time in a race of clocks; hedge as a last-finisher probability; equalization |
| Theorem 5.2, Corollary 5.3 | Monotone single-segment hedge; exact single-segment value with transport |
| Lemma 6.1, Theorem 6.2 | Forced starts; R ≥ 1 + g, via the equalizing adversary |
| Theorem 6.3 | The long-run hedge is a probability distribution; relative-value invariant; spread of h at most 1 |
| Theorem 6.4 | R ≤ 1 + μ unconditionally; R = 1 + g under monotonicity |
| Corollary 6.5 | Isomorphic blocks: R = 1 + V(k − e_1). This includes H_m^{(q)} on PG(m, q) and H_m on Boolean matroids |
| Proposition 6.6 | Pair identity; closed forms for two blocks |
| Example 7.1 | PG(2,2) ⊕ point: R = 554/273, by hand |
| Proposition 8.2, Lemma 8.3 | V = E[max F] − 1; tie-Laplacian form of the hedge; stage-chain inequalities |
| Theorem 8.4 | Monotonicity in the requested block, and in aggregate, for every modular N |
| **Corollary 8.5** | **Two blocks: R = 1 + g, in closed form** |
| Proposition 8.6 | Reduction of the remaining condition to one integral inequality |
| Lemma 8.7, Theorem 8.8 | Uniqueness of the optimal span-respecting policy; monotonicity is necessary and sufficient for 1 + g within that class |
| Lemma 8.9 | Hyperplane algorithms suffice, at an additive cost m |

**Computer-assisted, by exact rational arithmetic** (`../modular/modular_reproduce.py`):

| Result | Kind of check |
|---|---|
| R = 1 + g for the 249 configurations with three or more blocks that are not all isomorphic, among the 339 in `../modular/results/dps_exact_verification.csv` | Exhaustive finite check of the monotonicity hypothesis of Theorem 6.4(2), over all 217,816 transitions |
| The other 90 configurations | Now covered analytically: 11 single blocks, 78 two-block sums and 1 isomorphic three-block sum |

**Checks of proved statements** (`verify_v2.py`): the identity of Theorem 6.3, Example 7.1, and the decomposition of Proposition 8.6. These are consistency checks, not part of any proof.

**Numerical evidence only:** 516 floating-point extreme configurations without a violation of Conjecture 8.1.

**Conjectured or open:**

| Item | Statement |
|---|---|
| Conjecture 8.1 | Long-run monotonicity for three or more blocks, equivalently the inequality of Proposition 8.6(3) |
| Problem 8.10 | Whether optimal algorithms may be taken span-respecting. Theorem 8.8's necessity direction is proved only within that class |
| Problems 8.11, 8.12 | Hypermodular but non-modular matroids; ambient rank above m + 1 |

## 2. Where to look hardest

1. **Lemma 3.1.** The counting must hold for non-Desarguesian planes, and the reduction relies on it.
2. **Theorem 4.1.** The insertion-cycle argument, including what happens to zero-cost moves during a cycle.
3. **Theorem 5.2.** The hazard bound z ≤ 1 and the Grönwall step.
4. **Theorem 6.3.** That T maps the invariant set 𝓗 into itself (Lemma 6.3c), and that damped relative-value iteration converges inside 𝓗.
5. **Lemma 8.3 and Theorem 8.4.** The induction p_j ≤ q p_{j−1}; the weighted inequality and the claim that every weight used satisfies its hypothesis.
6. **Theorem 8.8, (b) ⇒ (d).** The composite adversary: conditioning on the past, and the positive frequency of j_0.
7. **Priority.**
   - The closest work found is cited in §9.
   - The claims most likely to have precedents are the clock-race form of the value and hedge, and the equalizing adversary.
   - Achlioptas, Chrobak and Noga could not be read in the original here. A reviewer should check it for the all-points case of the clock race.

## 3. Reproduction

From `research/closure-caching/`, with Python 3, numpy, pandas and scipy, offline:

    python3 modular/modular_reproduce.py     # exact tables, about 1 minute
    python3 manuscript/verify_v2.py          # identity, example and decomposition checks, about 15 seconds

## 4. What the paper does not claim

- No result beyond modular matroids (§9.1 records only the scope of the proofs).
- No new minimax, design-theoretic or discrete-choice principle. The relevant classical results are cited in §9.1, `GENERALITY.md` and `SIGNIFICANCE.md`.
- The general equality R = 1 + g, beyond two blocks, isomorphic blocks and the checked configurations, remains Conjecture 8.1.
