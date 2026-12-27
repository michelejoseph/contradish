# The complete hidden-randomness frontier: audit of ChatGPT's construction, and four follow-up results

Status labels as in OPERATIONAL.md. The attached verify.py, results.txt and NOTE.md did not arrive with the message, so
everything below was rebuilt from the protocol description alone; nothing here depends on ChatGPT's code. Earlier notes
are unchanged.

## 0. Summary

1. **Construction verified exactly (k = 0..4).** My own oracle-only implementation reproduces ChatGPT's counts:
   - k = 1: 42 choices per input, 2,688 executions, 448 transcript-tile pairs;
   - k = 3: 140 choices per input, 8,960 executions, 448 transcript-tile pairs.

   In every case each posterior is uniform on exactly k + 2 points, the leakage equals (6 - k)/7 in exact fractions,
   each path uses exactly k private queries and 5 queries in total, and the error is zero. With PRIVATE_ACQUISITION.md
   Theorem B (any depth, hidden coins) this settles the frontier: (6, 5, 4, 3, 2, 0)/7 for k = 0..5. Credit: the
   k = 1 and k = 3 constructions are ChatGPT's; the k = 4 one was mine (Theorem C), the lower bound is mine.
2. **Infinite family: lower bound proved, construction checked on the next member.** For circuits of N = 2^d points
   in dimension n = N - 2 that are transversals of a subspace, ℓ(k) = 1 - (k+1)/(N-1) for 0 <= k <= n - 2, and 0 at
   k = n - 1. The lower bound is Theorem B's argument verbatim (proof in section 2). For d = 4 (n = 14, N = 16) I
   built an explicit instance and checked sampled transcripts at k = 1, 3, 6 and 12 (the largest k with positive
   leakage); all passed.
3. **Randomness.** The construction's random choice of P is unnecessary (P is announced publicly and its law does
   not depend on X). Fixing P keeps the frontier and lowers coin entropy at k = 1 from 5.39 to log2 6 = 2.585 bits.
   Inside the construction's family, the least coin entropy found is:
   - log2 6 at k = 1 (forced, proved);
   - 2.422 bits at k = 3 (sampled vertex search, verified exactly at the protocol level);
   - log2 3 at k = 4. That is also the exact minimum inside my k = 4 family, by full vertex enumeration.

   The general minimum is open.
4. **Cross-block acquisition (proved).** For the observer of INVARIANT.md (who holds the other blocks), arbitrary
   cross-block parity queries cannot beat block-separable protocols. The exact optimum concentrates privacy: with Q
   private queries per path over m blocks, average leakage = 6/7 - (6 floor(Q/5) + (Q mod 5))/(7m).
5. **Coin reuse (verified).** Sharing the k = 4 coin between two blocks raises a block's leakage from 2/7 to 10/21,
   worse than the best deterministic protocol (3/7).
6. **Interface.** With coordinate (bit) queries the tile label needs depth 6. The best public-first frontier is much
   worse, and with arbitrary binary queries leakage is 0 at k = 0. So the frontier, and with it the separation, belongs
   to the parity interface.

## 1. Audit of the construction

`verify_randomized_frontier.py` implements steps (a)-(h) with oracle access only, solves the leaf from forms and answers,
and asserts the claims inside the construction on every run:
- Z has 2^j points;
- the private stage leaves exactly a pair {z, z+v};
- dim D = r - 1;
- the initial public forms lie in D-perp;
- every measured form lies in w-perp;
- every query is independent of the earlier ones;
- the leaf is a line inside the input's tile.

| k | choices per input | executions | transcript-tile pairs | posterior sizes | leakage (exact) | private | depth | H(coins given X) | H(coins given X, transcript) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 7 | 448 | 224 | 2 | 6/7 | 0 | 5 | 2.807 | 0 |
| 1 | 42 | 2,688 | 448 | 3 | 5/7 | 1 | 5 | 5.392 | 1.000 |
| 2 | 21 | 1,344 | 112 | 4 | 4/7 | 2 | 5 | 4.392 | 1.585 |
| 3 | 140 | 8,960 | 448 | 5 | 3/7 | 3 | 5 | 7.129 | 2.000 |
| 4 | 105 | 6,720 | 224 | 6 | 2/7 | 4 | 5 | 6.714 | 2.322 |

The construction is correct. Two remarks:
- At k = 0 and k = 2 the randomness is unnecessary: deterministic trees already attain 6/7 and 4/7.
- Hidden coins are genuinely needed only at k = 1, 3 and 4, where Theorem A's parity obstruction separates the
  deterministic frontier (6/7, 4/7, 3/7) from the randomized one (5/7, 3/7, 2/7).

## 2. The infinite family

**Lower bound (proved).** Let A be an affine circuit of N points (all N sum to zero, every N - 1 affinely independent)
in F_2^n with n = N - 2, tiling F_2^n by translates. A 2-flat holds 4 points, and 4 <= N - 1 points of A are affinely
independent, so no 2-flat lies in a tile. So leaves are lines or points, and every path has rank at least n - 1. With
at most k private queries, the public rank is at least n - 1 - k. Every posterior support (hidden coins included) lies
in a flat of dimension at most k + 1. For k + 1 <= n - 1, such a flat holds at most k + 2 circuit points. The protected
graph inside a tile is K_N (degree N - 1), and F_C(q) <= (support - 1), so ℓ >= 1 - (k+1)/(N-1) for 0 <= k <= n - 2.
At k = n - 1 an all-private tree of depth n - 1 gives 0.

**Construction (checked at d = 4).**
- Instance: A = {0, e_1, ..., e_14, e_1 + ... + e_14} in F_2^14, and π maps e_i to the 14 nonzero vectors of F_2^4
  other than one.
- Circuit and transversal checks, all exact: the 16 points sum to 0, every 15 of them are affinely independent, and π
  is a bijection on A.
- For each k, transcripts were sampled. For each one, the likelihood of every point of the tile was computed by
  running the protocol on it for every coin outcome with the announced P.
- Outcome: k = 1 (12 samples), 3 (6), 6 (6) and 12 (1) passed every check: support exactly k + 2, uniform, the true
  input inside it, k private queries, depth 13. The predicted leakages are 13/15, 11/15, 8/15 and 2/15. (A k = 9
  check was dropped as too slow in Python.)

So the generalization holds for d = 3 (all k) and for the d = 4 cases tested. I did not prove the construction's
correctness for general d here. ChatGPT's argument (every candidate history has r - 1 partners leading to the observed
set, with constant probabilities) is the natural proof and matches what the code observes.

## 3. How much hidden randomness the frontier needs

**P need not be random (verified, `fixed_P_check.py`).** With P fixed, posteriors stay uniform on k + 2 points, the
error stays zero, and coin entropy drops (k = 1: 5.392 to 2.585 bits). At k = 3 and 4, P is the whole quotient anyway.

**Least entropy inside the family (`coin_entropy_search.py`, `verify_low_entropy.py`).** A design is a law p on
directions and a law q_e on the r-sets containing each pair e. The posterior is uniform iff every point of a used
r-set has the same weighted degree. Those constraints are linear, and the coin entropy is concave, so its minimum sits
at a vertex.

| k | ChatGPT's construction | least found in this family | status |
|---|---|---|---|
| 1 | 5.392 bits | log2 6 = 2.585 | forced (proved: the four triangles of K4 force p uniform and q = 1/2) |
| 3 | 7.129 | 2.422 (p = 2/5, 2/5, 1/5 on three directions) | vertex sample; design verified exactly at the protocol level, leakage 3/7 |
| 4 | 6.714 | log2 3 = 1.585 (S a function of the pair) | vertex sample, verified exactly. In my own k = 4 family every vertex of all 7 feasible design polytopes has entropy exactly log2 3 (full enumeration) |

General lower bound: open. What is proved: H > 0 (otherwise the algorithm is deterministic and Theorem A applies).
Any two-outcome mixture must use probability 1/2 (otherwise equal posteriors would force a deterministic class of size
6 everywhere, which a partition of 8 cannot have). So a two-outcome design, if one exists, uses exactly 1 bit. No
design with fewer than three outcomes per input was found.

## 4. Cross-block acquisition (proved)

**Model.** m independent uniform blocks; parity queries over F_2^{6m}, with any functional across blocks; hidden
coins; zero error for every block's tile; at most Q private queries per path. The observer for block i holds the
other blocks X_{-i}, the public transcript and the outputs (INVARIANT.md's observer).

**Theorem G.** The least average leakage is 6/7 - (6 floor(Q/5) + (Q mod 5)) / (7m), for Q <= 5m.

Proof. Fix a transcript, its public flat Φ, and one consistent path with leaf L. Let U_i = dir Φ ∩ V_i (directions
supported on block i), and f_i = dim U_i.

1. Observer i's posterior lies in a translate of U_i intersected with a tile, so ℓ_i >= φ(f_i), where
   φ(f) = 1 - f/7 for f <= 5 and φ(6) = 0.
2. Each projection π_i(L) is a flat inside a tile, so it has dimension at most 1.
3. The subspace (⊕ U_i) ∩ ker(private) lies in dir L and has dimension at least Σ f_i - Q. Each of its elements has
   block components in π_i(dir L) ∩ U_i.
4. Hence Σ f_i - Q <= Σ min(1, f_i), that is, Σ (f_i - 1)_+ <= Q.
5. Minimizing Σ φ(f_i) under this budget:
   - f = 0 never helps;
   - raising a block from 1 to 6 costs 5 and gains 6/7 (6/35 per unit), against 1/7 per unit below 5;
   - so spend the budget on full blocks, and the remainder at 1/7 per unit.

Achievability is block-separable: floor(Q/5) blocks run an all-private tree (leakage 0), one block uses the remainder
(the frontier (6 - ρ)/7, with hidden coins for ρ = 1, 3, 4), and the others run all-public trees (6/7). QED.

Consequences:
- Cross-block parity functionals give nothing for this observer.
- The single-block frontier is not convex, so spreading the budget evenly is wasteful. With 4 private queries per
  block on average, protecting four blocks in five perfectly and exposing the fifth gives 6/35 = 0.171, against 2/7 =
  0.286 for equal shares.
- For an observer who holds M only, the storage counterexample of OPERATIONAL.md section 2 suggests cross-block
  schemes can help. Acquisition under that observer was not analysed.

## 5. Reusing randomness across blocks (verified, `randomness_reuse_interface.py`)

Two blocks run my k = 4 design with the same coin. The observer for block 1 holds X_2 and both transcripts; from X_2
and block 2's public parity it recovers the coin exactly (H(coin | X, transcript) = 0 in that design). Block 1's
leakage, computed exactly: 2/7 with fresh coins, **10/21 with a shared coin**, which is worse than the best
deterministic tree (3/7), because conditioning on the coin leaves a mixture of suboptimal deterministic trees.

General principle (proved, short). If observer i can compute block i's coins from what it holds, block i's protocol
is deterministic in its eyes, and its leakage is at least the deterministic frontier. So against this observer coins
cannot be reused, and the total randomness is at least the sum over blocks of what each block's coins must keep hidden
from the others' transcripts. ChatGPT's construction leaves 1 to 2.3 bits of its coins hidden even given X and the
transcript, so partial reuse might survive there; that was not tested.

## 6. A different interface

- **Bit (coordinate) queries.** The tile label has bit-query decision-tree depth 6, against parity depth 5. The best
  public-first deterministic leakage is 1, 13/14, 6/7, 23/28, 9/14, 3/7, 0 for k = 0..6. This is an upper bound on the
  optimum; interleaved trees were not searched. Leaves are subcubes, hence flats, so Theorem B's bound still holds
  there but is far from these values. Whether randomness separates under bit queries was not computed.
- **Arbitrary binary queries.** Asking the three label bits publicly gives zero leakage at k = 0, and every frontier
  collapses.

So the frontier and the deterministic-versus-randomized separation are properties of the parity interface, not of
the static data. This is consistent with OPERATIONAL.md.

## 7. Priority

No paper with this frontier (or the family formula) turned up, in this round's search or the earlier ones. The
nearest precedents:
- Private computation and additional information: Bar-Yehuda, Chor, Kushilevitz and Orlitsky; Jakoby and
  Liśkiewicz; privacy-approximation ratios of Feigenbaum, Jaggard and Schapira, including dissection protocols for
  their "tiling functions" (a different notion from this tiling).
- Covert learning (Canetti and Karchmer, TCC 2021, ePrint 2021/764). An eavesdropper watches oracle queries; covert
  learners exist for parities and decision trees under LPN. Covert quantum learning, by a separate group, uses a public
  oracle phase followed by a private one.
- Parity decision trees (Gavinsky; Besselman et al.).

The architecture "public queries, then private queries, so as to minimize what an eavesdropper learns" is therefore not
new. The defensible claim is the exact frontier for this function, its family generalization, the separation, Theorem
G and the reuse result: specific theorems in established fields. An expert check in private computation and covert
learning should precede any priority claim.

## 8. Files

| File | sha256 (first 12) | Output (`results/randomized/`) |
|---|---|---|
| `verify_randomized_frontier.py` | 7fc7d92fb1cd | `verify_randomized_frontier.json` |
| `fixed_P_check.py` | dd6d5f062ce7 | `fixed_P_check.json` |
| `coin_entropy_search.py` | bfa7964ef71c | `coin_entropy_search.json` |
| `verify_low_entropy.py` | 35f43c4b66da | `verify_low_entropy.json` |
| `randomness_reuse_interface.py` | 39bab30a1759 | `randomness_reuse_interface.json` |

Run order: the first four in any order, except `verify_low_entropy.py` after `coin_entropy_search.py`;
`randomness_reuse_interface.py` reads `results/acquisition/hidden_randomness_exact.json`.
