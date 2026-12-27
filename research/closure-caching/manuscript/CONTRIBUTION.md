# Contribution statement, provenance and limitations (working note, 2026-12-24; published openly 2026-12-26)

This file accompanies `MANUSCRIPT.md`. It contains:
- the contribution statement;
- what is established mathematics and what was derived here;
- where each proof is;
- how to reproduce the computations;
- the known limitations and remaining conjectures.

The status labels match `REVIEW_GUIDE.md`.

## 1. Contribution statement

We determine the randomized competitive ratio of closure caching on modular matroids of rank m + 1, against an oblivious adversary.
- **The single segment.** Its value is the expected duration of an explicit race of independent q-weighted clocks, and the optimal hedge is the probability of finishing last.
- **Segments are not renewals.** The ratio is the long-run average 1 + g over a Markov chain on blocks, and this refutes the earlier conjecture 1 + max V.
- **What is proved:**
  - 1 + g ≤ R ≤ 1 + μ in general;
  - R = 1 + g for isomorphic blocks and for every two-block sum, in closed form;
  - non-negativity and uniqueness of the long-run hedge;
  - that monotonicity of this hedge is necessary and sufficient for R = 1 + g within span-respecting algorithms.
- **The general case** with three or more blocks is reduced to one integral inequality, and it is verified by exact computation on 249 configurations.

## 2. Established mathematics used (none of it claimed)

| Tool | Where used | Source |
|---|---|---|
| Yao's principle | Theorems 4.1, 6.2 | Yao 1977 |
| Nemesis lower bounds with free re-placement; the H_k bound for paging | Section 4 and Theorem 6.2 follow the same device | Fiat et al. 1991 (Section 5 read directly) |
| Minimax theorem (von Neumann, Sion); uniqueness in completely mixed games | Lemmas 3.2 and 8.7 | Kaplansky 1945; Shapley and Snow 1950 |
| Linear-programming duality and complementary slackness; LP formulations of randomized online algorithms | Theorem 8.8 | Lund and Reingold 1994 |
| Poisson equation and relative-value iteration for finite Markov chains | Theorems 6.2 to 6.4 | Puterman 1994 |
| Exponential Stein identity (integration by parts against an exponential) | Theorem 5.1(3), Lemma 6.3a, Proposition 8.2 | Standard |
| Williams-Daly-Zachary theorem; Hessian of the expected maximum as a tie Laplacian | Proposition 8.2, in the reading of §9.1 | Williams 1977; Sørensen and Fosgerau 2022 |
| Submodularity of max; Grönwall's inequality; hazard-rate comparison | Theorem 5.2 | Standard |
| Nonsingularity of point-hyperplane incidence matrices of finite projective geometries, including non-Desarguesian planes | Lemma 8.7 | Standard design theory |
| Structure of modular matroids as direct sums of projective geometries | Section 2 | Oxley 2011 |
| Paging with k + 1 pages has ratio H_k | Corollary 6.5, Boolean case | Fiat et al. 1991; McGeoch and Sleator 1991; Achlioptas, Chrobak and Noga 2000 |

## 3. Derived here, potentially original (priority status in Section 9 of the manuscript)

| Result | Status |
|---|---|
| Exact ratio H_m^{(q)} on PG(m, q), with incidence counting that covers non-Desarguesian planes (`../exact-ratio/PAPER.md`) | Proved |
| Clock-race closed form of the single-segment value and its last-finisher hedge for heterogeneous blocks (Theorem 5.1) | Proved. The points-only case is classical. |
| Monotonicity of the single-segment hedge for heterogeneous blocks (Theorem 5.2) | Proved |
| The forced-start phenomenon and the bracket 1 + g ≤ R ≤ 1 + μ (Lemma 6.1, Theorems 6.2, 6.4) | Proved |
| The equalizing adversary for heterogeneous blocks (Theorem 6.2) | Proved. It generalizes the i.i.d. uniform adversary of paging. |
| Non-negativity of the long-run hedge, through the relative-value invariant (Theorem 6.3) | Proved |
| Two-block theorem: R = 1 + g in closed form (Corollary 8.5) | Proved |
| Requested-block and aggregate monotonicity for all modular N (Theorem 8.4) | Proved |
| Uniqueness of the optimal policy, and necessity of monotonicity within span-respecting algorithms (Lemma 8.7, Theorem 8.8) | Proved. The uniqueness step is an instance of Kaplansky's theorem. |
| Exact rational ratios, for example R(PG(2,2) ⊕ point) = 554/273 | Proved. The values come from the closed forms. |
| R = 1 + g for 249 configurations with three or more non-isomorphic blocks | Computer-assisted, in exact rationals |

**What is most likely to have unrecorded precedents:** the clock-race form, and the equalizing adversary.

## 4. Where the complete proofs are

- **Modular theory:** every analytic statement has a complete proof in `MANUSCRIPT.md`, Sections 2 to 8.
- **The single-block case:** `../exact-ratio/PAPER.md`.
- **Computer-assisted statements:** these are labelled, and their certificates are the exact tables of `../modular/results/`.

## 5. Reproducibility

From `research/closure-caching/`, with Python 3, numpy, pandas and scipy, offline:

    python3 modular/modular_reproduce.py   # exact rational tables for all 339 configurations, about 1 minute
    python3 manuscript/verify_v2.py        # checks of Theorem 6.3, Example 7.1 and Proposition 8.6, about 15 seconds

The exact solver is `modular/dps.py`. It uses Python's `fractions` module for all certificates, and floating point only for the evidence search.

## 6. Known limitations

- **Modular matroids only.** For hypermodular non-modular matroids, and for ambient rank above m + 1, the block reduction or the uniform metric fails (Problems 8.11, 8.12).
- **Necessity holds only within span-respecting algorithms.** Whether every optimal algorithm can be taken span-respecting is open (Problem 8.10).
- **The general equality R = 1 + g** for three or more non-isomorphic blocks is conjectural outside the 249 checked configurations.
- **The priority search was not exhaustive.**
  - Achlioptas, Chrobak and Noga could not be read in the original here.
  - Most other cited works were read in part or only in abstract; §9 states which.
- **Randomization helps little on PG(m, q).** The gain over determinism is at most a factor q/(q − 1). The paper's interest is structural and exact, not a large algorithmic gain.

## 7. Remaining conjectures and open problems

- **Conjecture 8.1:** long-run monotonicity for three or more blocks. Equivalently, the inequality of Proposition 8.6(3): A_{jb} + Σ_c (h_b − h_c) T_{jbc} ≥ 0.
- **Problem 8.10:** whether optimal hyperplane algorithms may be taken span-respecting.
- **Problems 8.11 and 8.12:** non-modular hypermodular matroids; ambient rank above m + 1.
