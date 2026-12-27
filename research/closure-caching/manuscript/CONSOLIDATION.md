# Consolidation of the closure-caching results (working note, 2026-12-24; published openly 2026-12-26)

**What this file does.** It lists the status of every claim in the closure-caching documents, with the manuscript statement that now carries it. The source documents stay unchanged as a record:
- `../exact-ratio/PAPER.md`;
- `../structure/STRUCTURE.md` and its correction note `CORRECTIONS-2026-12-24.md`;
- `../modular/MODULAR.md`.

**Precedence.** Where they disagree with `MANUSCRIPT.md`, the manuscript holds.

**Status labels.**
- **Valid:** proved and unaffected.
- **Superseded:** true, but replaced by a stronger or cleaner statement.
- **Corrected:** false or unproved as stated; the correct statement is given.

## PAPER.md (single block)

| Claim | Status | Now |
|---|---|---|
| Proposition 1, offline bounds | Valid | Proposition 2.3 (modular case) |
| Observation, OPT = r(S_1) + s − 1 (computational) | Valid; proved for hypermodular N as STRUCTURE T2.2 | Not needed: Proposition 2.3 suffices |
| Theorem 1, deterministic ratio m | Valid | Unchanged |
| Theorems 2 to 4, R = H_m^{(q)} on PG(m, q) and on any projective geometry of rank m + 1 ≥ 3 | Valid | Also Corollary 6.5 |
| Section 5, other results | Unaffected by the corrections; not re-examined here | Unchanged |

## STRUCTURE.md

| Claim | Status | Now |
|---|---|---|
| T1.1 to T1.3, L2.1, T2.2 | Valid | Proposition 2.3, Lemma 2.2 |
| L2.3, restriction to hyperplanes (sketched) | Superseded | Theorem 4.1 (complete proof) |
| T3.1, R ≥ 1 + max_e V(cl e) | Corrected. The renewal step assumed free segment starts; it is valid only for isomorphic blocks. | Theorem 6.2: R ≥ 1 + g |
| T3.2, upper bound under monotone hedges | Valid; its hypothesis is now proved (Theorem 5.2). The bound 1 + max V is weaker than 1 + μ. | Theorem 6.4(1) |
| Conjecture 3.3, R = 1 + max_e V(cl e) | Corrected. The single-segment identity "LP = V" is true; as a statement about R it is false. | Corollary 5.3; Example 7.1 (refutation without computer assistance) |
| T3.4(b), equal chain profiles, different values | Valid, with ratios 2.420276 (L_6 ⊕ PG(2,2)) and 2.282727 (point ⊕ L_3 ⊕ L_6) | Table 7.2 |
| T3.4(c), PG(2,2) ⊕ point and PG(3,2) have equal ratio 2.238095 | Corrected: the ratios are 554/273 and 47/21 | Example 7.1 |
| T3.4(c), rank-4 line formula (9q² + 10q + 3)/(2(q+1)(2q+1)) | Corrected: a single-segment value, and the ratio only for two equal lines | Corollary 6.5 |
| S1 to S3 tables ("exact ratios") | Corrected: exact single-segment values; ratios only for isomorphic-block sums | Theorem 5.1 |
| T4.1, t copies of PG(k − 1, q): Θ(k + log t) | Valid; now exact as 1 + V(k − e_1) | Corollary 6.5 |
| T5.1, N5.2, graphic matroids | Unaffected | Unchanged |
| T6.1 to T6.3, quotients and adaptation | Unaffected | Unchanged |

## MODULAR.md

| Claim | Status | Now |
|---|---|---|
| Lemma 1, reduction by counting | Valid | Lemmas 3.1 and 3.2 |
| Theorem A | Valid | Theorem 4.1 |
| Theorem B, race of clocks | Valid | Theorem 5.1 |
| Theorem C, monotone single-segment hedge | Valid | Theorem 5.2. The hazard bound z ≤ 1 now has a self-contained proof. |
| Corollary, LP = V | Valid | Corollary 5.3 |
| Theorem D, statement 1 + g ≤ R ≤ 1 + μ | Valid | Theorems 6.2 and 6.4(1) |
| Theorem D, proof of the lower bound | **Corrected (gap).** It used the linear W_h as the value of the free game with terminal values h, which requires that no state be clipped. That had only been checked numerically. | Theorem 6.2 gives a direct proof with an equalizing adversary that needs no relative values. Theorem 6.3 also proves that no state is clipped. |
| Theorem E | Valid; its hypothesis is halved, since non-negativity is now a theorem | Theorems 6.3 and 6.4(2) |
| §5, R = 1 + g for 339 configurations | Valid (computer-assisted) | Appendix A |
| §6 open problem 1 | Proved for two blocks. In general, the requested block's condition and the aggregate condition are proved. What remains is one inequality on three-way tie densities, for three or more blocks. | Theorem 8.4, Corollary 8.5, Proposition 8.6 |
| §8, citation "Gan and Sun 2026" | **Corrected:** the authors are Gan, Sun and Umboh | Section 9 |
| §8, "read Achlioptas, Chrobak and Noga" | Done, through an automatic summary of its full text. It treats uniform paging only and uses no clock race. | Section 9 |

## Other documents written this session

- **`../structure/CORRECTIONS-2026-12-24.md`:** valid. The manuscript adds the Theorem D proof gap above.
- **`../foundations/GAP_CHECK.md` and `../foundations/CERTIFICATE_CLOSURE.md`:** closed investigations, unaffected.
- **A correction to CERTIFICATE_CLOSURE.md, Q4, from review.** That note said that making discovery cheaper with a symmetry "is a prior, not something the reasoner learned".
  - **The correction.** A reasoner can infer a candidate symmetry from evidence and then test it. The honest accounting is the description length of the space of candidate symmetries, plus the queries needed to certify the chosen one.
  - **What still holds.** The no-compounding bound P4 holds for any fixed hypothesis space. A symmetry inferred and tested within a larger space is still bound by the counting argument over that space.
  - **Not pursued.** No precise unresolved problem was identified.

## What is new, what is classical, and what is open

**New, as far as found** (Section 9 lists the comparisons):
- the exact q-harmonic ratio;
- the q-weighted clock race with its last-finisher hedge;
- the monotone single-segment hedge for heterogeneous blocks;
- the forced-start long-run theory;
- the equalizing adversary;
- the non-negativity theorem;
- the tie-Laplacian form of the hedge;
- the two-block theorem;
- uniqueness of the optimal policy and the necessity of monotonicity within span-respecting algorithms;
- exact rational ratios.

**Classical:**
- the all-points (paging) case;
- generic O(log n) bounds for uniform metrics;
- Yao's principle;
- Poisson equations.

**Open:**
- Conjecture 8.1 for three or more blocks, now reduced to the inequality of Proposition 8.6(3). Within span-respecting algorithms it is equivalent to R = 1 + g, and to the existence of a potential, of a monotone optimal policy and of a dual certificate (Theorem 8.8);
- Problem 8.10: whether optimal hyperplane algorithms may be taken span-respecting;
- hypermodular non-modular matroids;
- ambient rank above m + 1.
