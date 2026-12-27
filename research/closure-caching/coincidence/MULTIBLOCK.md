# Multiblock observers: audit of ChatGPT's frontiers and thresholds, and the t = 2 thresholds

Status labels as in OPERATIONAL.md. The attached cai_observer_composition.zip and NOTE.md did not arrive with the
message; everything below is rebuilt from the statements. Earlier notes are unchanged.

## 0. Summary

1. **Every claim checked holds.** That covers: the marginal storage frontier; the marginal parity frontier; the
   composition inequality for the observer who holds all other blocks, with its allocation optimum; the general
   flat-allocation theorem; the partial-disclosure lower bounds 3r and 4r; the t = 1 thresholds m <= 9 (storage) and
   m <= 17 (parity). I re-derived each proof and ran exact checks (`multiblock_audit.py`). One clarification is needed
   (section 1, item 3).
2. **The t = 1 thresholds are classical bounds in disguise.**
   - The storage bound 7m <= 63 is the Rao bound for orthogonal arrays of strength 2 (N - 1 >= m(s - 1), with
     N = 64, s = 8), proved here for architectures whose supports may overlap.
   - The parity bound 15m <= 255 is the partial-spread bound, equivalently the length bound q + 1 for MDS codes of
     dimension 2 over F_16.
   - The constructions are MDS-coset coding, as in wiretap channel II (Ozarow and Wyner) and Reed–Solomon secret
     sharing (McEliece and Sarwate). The reduction from arbitrary architectures to these bounds is the part not
     found in the literature.
3. **New, proved: the parity threshold at t = 2.** With the observer allowed any 2 other blocks, zero leakage at the
   minimum of 12 private queries is possible iff m <= 18. The general step: at the minimum 4r private queries, every
   parity architecture (any depth, hidden coins, cross-block queries) yields an F_2-linear MDS code of dimension r over
   F_16. So the threshold is exactly the longest such code, which for r = 3 is 18 (Bush's bound and the hyperoval
   code, checked).
4. **Storage at t = 2: exact only for label architectures.** Where private states select tiles of one tiling, the
   threshold is 10 (Bush's bound and the F_8 hyperoval code). For general storage architectures with overlapping
   supports, the Rao-type rank argument does not extend to strength 3 (section 4), so the t = 2 storage threshold is
   open.

## 1. The marginal frontiers (verified)

1. **Storage, observer holding M only.**
   - Construction: M = (E_i + E_1) for i >= 2, K = E_1. Exact checks at m = 2 and 3: H(K|M) = 3, every label is
     recovered, and every marginal label posterior is uniform, so marginal leakage is 0.
   - Converse: for each block, the other blocks act as the encoder's own randomness, so INVARIANT.md Theorem 1 with
     m = 1 gives 3/4 - h/4 with h the total H(K|M).
   - Public time-sharing gives the line: 0.75 at h = 0, 0.375 at h = 1.5, 0 at h = 3.
   - **Valid.**
2. **Parity, marginal observer.**
   - Proof: dim D/U <= k and dim π_i(U) <= 2 give dim π_i(D) <= 2 + k.
   - Construction, checked on every input for m = 2 (4,096) and m = 3 (262,144), k = 0..4: total queries 4m, private
     k, every block recovered with feasible supports.
   - The pairwise marginal leakage of every block equals 25/28, 22/28, 18/28, 12/28, 0, independent of m.
   - **Valid.** The same anchor trick as in storage: one private copy protects every block marginally.
3. **The two observers are separate problems.** The storage construction above leaves the observer who holds the other
   blocks at leakage 3/4, while that observer's frontier at the same h = 3 is 3/8 (m = 2) or 1/2 (m = 3). ChatGPT says
   this, and it matters in practice: a system has one encoder, so it must choose which observer it protects against, or
   pay for both. **Clarification, not an error.**

## 2. The composition inequality and the allocation optimum (verified)

- Proof check: W = ⊕ (D ∩ E_i) ⊆ D and V = W ∩ U give dim W - dim V <= dim D - dim U <= k. V lies in ⊕ π_i(V),
  π_i(V) ⊆ D_i, and dim π_i(V) <= 2, so Σ max(0, dim D_i - 2) <= k. This is the argument of RANDOMIZED.md Theorem G
  (there with lines in place of 2-flats); it allows arbitrary cross-block queries, hidden coins and any depth.
  **Valid.**
- Allocation: g = (3, 6, 10, 16, 28) with increments 3, 4, 6, 12. The closed form 28q + 3(m - q) + g_r - 3 matches a
  dynamic program for every m = 1..20 and every budget, and the average-budget chord identity holds throughout.
  **Valid.**
- **General flat-allocation theorem.** The same argument with c_i(D) = dim D minus the largest compatible subspace of
  D gives Σ c_i(D_i) <= k. Blockwise schemes attain each local objective |D_i ∩ S_i| (Cayley degree bound, uniform on
  a coset). **Valid.** It is the multiblock form of OPERATIONAL.md Theorem E.

## 3. Partial disclosure and the t = 1 thresholds (verified)

- **Lower bounds.** Zero leakage against an observer holding any t blocks, on a connected Cayley protected graph,
  forces every (t+1)-tuple to be uniform given the public memory.
  - Storage: each block's support given (M, K) has at most 8 points, so H(K|M) >= 3r.
  - Parity: π_R(D) is the whole space while dim π_i(U) <= 2, so k >= 4r.

  **Valid**, with arbitrary architectures.
- **Storage at t = 1.** Equality forces 64 equiprobable private states. K is a function of any pair (given μ), and
  pair posteriors are uniform on products of 8-point supports. Then:
  - the incidence matrices have row and column sums 8;
  - rows of distinct blocks meet in exactly one state;
  - centered rows of distinct blocks are orthogonal;
  - each centered rank is at least 7, from Frobenius norm 512 and operator norm 64.

  Checked numerically on the extended [9, 2] Reed–Solomon construction over F_8: all those identities hold, each
  centered rank is exactly 7, and the nine centered row spaces together fill all 63 dimensions, so the bound is tight.
  **Valid.** Classical form: this is Rao's bound N - 1 >= m(s - 1) for orthogonal arrays of strength 2. What is added
  here is that the supports S_i(κ) need not come from one partition.
- **Parity at t = 1.** At k = 8: D/U has dimension 8, the coordinate maps onto the 4-dimensional local quotients have
  pairwise trivially intersecting 4-dimensional kernels, so 15m <= 255.
  - Checked: the [17, 2] code over F_16 gives 17 kernels of size 16 that pairwise meet only in 0 and cover all 255
    nonzero vectors, a full spread.
  - Checked: all 136 coordinate pairs of that code, and all 36 of the [9, 2] code over F_8, are information sets.

  **Valid.**

## 4. New: the thresholds at t >= 2

**Theorem H (parity, proved).** Let r = t + 1 <= m. Zero leakage against an observer holding any t other blocks, with
exactly 4r private queries per path, is possible iff there is an F_2-linear MDS code of length m and dimension r over
the alphabet F_2^4.

Proof.
1. *Forward direction.* Take any path and its leaf U, with transcript direction D, so dim D/U <= 4r. For every r-set R,
   π_R(D) is everything, so the map D/U → ⊕_{i in R} F_2^6/π_i(U) is onto, and its target has dimension at least 4r.
   Hence dim D/U = 4r, dim π_i(U) = 2, and every such map is a bijection.
2. *The code.* The vectors (φ_1(v), ..., φ_m(v)) for v in D/U then form an F_2-linear code of size 16^r. Every r
   coordinates determine v, so the code is MDS.
3. *Converse.* Given such a code, publish the parities of its syndrome applied to the rank-4 labels L(X_i), and query r
   information coordinates privately. That is 4(m - r) public and 4r private queries.

QED.

Consequences:
- t = 1 (r = 2): m <= 17, ChatGPT's result.
- **t = 2 (r = 3): m <= 18, exactly.** Any MDS code of size q^r has length at most q + r - 1 (Bush, 1952; it holds for
  unrestricted codes), so m <= 18. The hyperoval code [18, 3] over F_16 attains it (all 816 triples of columns
  checked independent, `hyperoval_check.py`). So 12 private queries suffice iff m <= 18.
- r >= 4: the threshold lies between 17 (Reed–Solomon) and 15 + r. It equals the longest F_2-linear MDS code over
  F_16. The MDS conjecture predicts 17 for 4 <= r <= 14 and 18 for r = 15. For additive codes over F_16 it has been
  proved only under F_4-linearity (Ball, Gamboa and Lavrauw), so here it is open.

**Storage.**
- *Label architectures* (the private state picks one tile of a fixed tiling per block; the structure is an orthogonal
  array of index 1 over 8 symbols). The threshold at r is the longest MDS code over an 8-symbol alphabet. Bush's bound
  gives m <= 10 at r = 3, and the hyperoval code [10, 3] over F_8 attains it (all 120 triples checked). For the other r
  the classification of 8-ary MDS codes (Kokkala, Krotov and Östergård; Kokkala and Östergård) settles the values: 9
  for r in {2, 4, 5, 6}, 10 for r in {3, 7}, and r + 1 for r >= 8.
- *General architectures* (supports may overlap): only r = 2 is settled (m <= 9, by the rank argument).
- The strength-3 analogue fails. The inner product of two interaction vectors that share a block involves four
  indicators with two from one block. The exact-intersection counts (any triple of rows meets in exactly one state)
  do not control those terms unless rows of one block are equal or disjoint.
- So whether overlapping supports could beat 10 blocks at t = 2 is open, and it is the precise form of "can nonlinear
  architectures beat the coding constructions" for storage.

For parity no such question remains at r = 3, since the interface forces linear structure.

## 5. Relation to established fields

| Field | Relation |
|---|---|
| Orthogonal arrays (Rao 1947, doi:10.2307/2983576; Bush 1952, doi:10.1214/aoms/1177729387) | The storage thresholds are Rao (r = 2) and Bush (r = 3) bounds; the overlap-tolerant form at r = 2 is the only extension |
| MDS codes, partial spreads, hyperovals; MDS classification for q <= 8 (arXiv:1411.5822, 1504.06982); additive MDS codes (Ball, Gamboa, Lavrauw, Adv. Math. Commun. 17 (2023), doi:10.3934/amc.2021024) | The parity thresholds are lengths of additive MDS codes |
| Wiretap channel II (Ozarow and Wyner, AT&T Bell Labs Tech. J. 63 (1984), doi:10.1002/j.1538-7305.1984.tb00072.x); RS secret sharing (McEliece and Sarwate, CACM 24 (1981), doi:10.1145/358746.358762) | "Publish the syndrome, keep the position" is coset coding against an observer of t symbols |
| Rate-distortion secrecy (Schieler and Cuff) | The observer dichotomy of section 1 is their disclosure dichotomy |

What is not in these sources, as far as found: the reductions showing that any storage architecture (at r = 2) and any
parity acquisition architecture (all r) must contain these classical objects, and the resulting exact thresholds 9, 17
and 18. Bush's DOI resolved through the helper; the other four through Crossref by fetch (the helper was rate-limited).

## 6. Files

| File | sha256 (first 12) | Output (`results/multiblock/`) |
|---|---|---|
| `multiblock_audit.py` | df8156c62c6e | `multiblock_audit.json` |
| `hyperoval_check.py` | 6f58c63ff339 | `hyperoval_check.json` |
