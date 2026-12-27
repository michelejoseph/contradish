# Audit: seed entropy beyond k = 4, randomness composition, and storage with overlapping supports

25 December 2026, second pass. This note audits two sets of ChatGPT results that arrived as text:
1. a general bound on seed probabilities, an attaining family, and a randomness composition theorem;
2. an orthogonal-array extraction for storage with overlapping supports, with entropy bounds.

No code or files from ChatGPT arrived; every check below is my own. Earlier notes are unchanged. The manuscript
(`PAPER_PRIVATE_ACQUISITION.md`) is revised to match. Status words: **valid** (I checked the proof), **checked**
(exact computation), **open**.

## 0. Summary

- **Every claim holds.** I re-derived each proof and checked the computable parts exactly. Two points of scope are
  added in sections 3 and 5.
- **Seed entropy is now exact on an infinite family (ChatGPT).** At k = N - B - 2 with B = 2^b, 1 <= b <= d - 2, the
  least seed entropy, least min-entropy and least number of seeds are all log2(N/B - 1). Optimal laws are uniform.
  My Proposition 1 (N = 8, k = 4) is the case N = 8, B = 2; ChatGPT's proof is shorter and does not use parity
  queries.
- **New here: amortization depends on the observer.** ChatGPT's composition theorem says independent blocks need
  their randomness added up, against an observer who also knows the other blocks' inputs and transcripts. For the
  same family, one shared seed is exactly optimal for every block against an observer who sees every transcript but
  not the other inputs (exact two-block check at N = 8). So "randomness does not amortize" is a statement about that
  observer.
- **The t = 2 storage question I left open is settled (ChatGPT).** With overlapping supports, nonlinear and stochastic
  encoders, zero leakage against any 2 disclosed blocks at the minimum 9 private bits is possible iff m <= 10. The key
  is a common transversal: every translate of A meets C in exactly one point.
- **Literature.** The randomness side sits inside a live literature on the randomness complexity of private
  computation. That includes Dittmer and Ostrovsky (ICALP 2026), who give exact counts for 1-private protocols, and
  Kushilevitz, Ostrovsky and Rosén, who give amortization results for XOR. Our counts are for a different model.
- **One citation error corrected.** The manuscript's first version gave the wrong venue for the amortization paper
  (section 6).

## 1. The likelihood bound (ChatGPT): valid

**Claim.** Let a fiber of N equally likely inputs be observed through a randomized channel, every positive posterior
being uniform on exactly r < N inputs. Then every transcript t has likelihood w_t <= (N - r)/r on its support. So
every seed has probability at most (N - r)/r, at least r/(N - r) seeds are needed, and H(U) >= log2(r/(N - r)).

**Check.**
- For each input x, Σ_{t : x in S_t} w_t = 1. Summing over the N inputs gives r Σ_t w_t = N.
- For a transcript t and an input x outside S_t: w_t <= Σ_{s : x not in S_s} w_s = N/r - 1.
- A seed of probability p sends each input to some transcript with likelihood at least p, so p <= (N - r)/r.
- Then H(U) >= H_∞(U), with equality iff the law is uniform.

The bound is informative only for r > N/2. At N = 8 it gives 1/3 at k = 4 (my Proposition 1), 3/5 at k = 3 (weaker
than my bound of 1/2, which uses that two 5-sets of an 8-set meet), and nothing at k = 1.

## 2. The attaining family (ChatGPT): valid and checked

**Construction.** N = 2^d, B = 2^b, 1 <= b <= d - 2, r = N - B, k = r - 2.
1. Privately query the d - 1 quotient coordinates other than the lowest. This fixes a pair {z, z + 1} and its block
   h, a coset of the b-dimensional subspace W spanned by the b lowest directions.
2. Draw a uniform nonzero seed a in F_2^(d-b), and exclude block g = h + a.
3. S is the r quotient points outside block g, and D the span of their representative differences.
   - dim D = r - 1, because r <= N - 1 points of a circuit are affinely independent.
   - S affinely spans the quotient, because r > N/2 and a proper affine subspace has at most N/2 points. So the
     public forms (a basis of D-perp, B - 1 of them) are independent of the quotient forms.
4. Privately complete to a basis of w-perp, w = a_z + a_{z+1}. Both endpoints lie in S, so all forms vanish on w.
   - Private queries: (d - 1) + (n - 1 - (d - 1) - (B - 1)) = n - B = k.
   - Posterior: a history in block h' != g produces the transcript of g under the one seed h' + g alone, so every
     posterior is uniform on the r histories outside block g.

The seed count N/B - 1 meets the bound of section 1 (r/(N - r) = N/B - 1). So at these k:

> least seed support = least min-entropy = least Shannon entropy = log2(N/B - 1),

and every Shannon-optimal law is uniform on N/B - 1 seeds. At k = N - 4 (B = 2) this is log2(N/2 - 1), which grows
with N, unlike the six seeds of k = 1.

**My independent check** (`verify_B_family.py`, oracle-only). Points are even subsets of an N-set modulo complement,
with A = {0} ∪ {{0, i}}. Checks made: every query count; total rank n - 1 with kernel exactly {0, w}; the leaf inside
one tile; every posterior uniform on r points; exact leakage.

| N | B | k | seeds | inputs | executions | leakage = frontier |
|---|---|---|---|---|---|---|
| 8 | 2 | 4 | 3 | all | 192 | 2/7 |
| 16 | 2 | 12 | 7 | all | 114,688 | 2/15 |
| 16 | 4 | 10 | 3 | all | 49,152 | 4/15 |
| 32 | 2 | 28 | 15 | 256 tiles | 122,880 | 2/31 |
| 32 | 4 | 26 | 7 | 256 tiles | 57,344 | 4/31 |
| 32 | 8 | 22 | 3 | 256 tiles | 24,576 | 8/31 |
| 64 | 2 | 60 | 31 | 256 tiles | 507,904 | 2/63 |
| 64 | 4 | 58 | 15 | 256 tiles | 245,760 | 4/63 |
| 64 | 8 | 54 | 7 | 256 tiles | 114,688 | 8/63 |
| 64 | 16 | 46 | 3 | 256 tiles | 49,152 | 16/63 |

No posterior failed, and each seed probability equals the bound (N - r)/r.

**Open.** For other k with r > N/2 the bound log2(r/(N - r)) need not be attained. For example N = 16, k = 11 gives
r = 13, at least 5 seeds and H >= log2(13/3) = 2.115. The k = 1 gap (9/4 to log2 6) and k = 3 (at most 2.922, every
seed at most 1/2) are untouched by this section.

## 3. Randomness composition (ChatGPT): valid, with its observer made explicit

**Claim.** Take m blocks with block-separable protocols (T_i depends on X_i and a shared tape U) and an observer for
block i who knows X_{-i}, T_{-i} and T_i. If every block attains its frontier, then
H(U) >= Σ_i log2(r_i/(N - r_i)).

**Check.**
- Given (X_{-i}, T_{-i}), the law of U is still independent of X_i, since T_{-i} is a function of (X_{-i}, U) and
  X_i is independent of both.
- Block i's leakage averages the conditional protocols' leakages, so each conditional protocol is optimal almost
  surely. Section 1 then bounds every atom of T_i given (X, T_{-i}) by (N - r_i)/r_i.
- H(U) >= H(T | X) = Σ_i H(T_i | X, T_{<i}) >= Σ_i H(T_i | X, T_{-i}).

**Valid.** It says nothing when r_i <= N/2 (the bound is then 0), and it does not cover cross-block queries.

**New: the observer decides.** `amortization_check.py` runs the N = 8, k = 4 member of the family on two blocks with
one shared seed and computes block 1's leakage exactly.

| Observer of block 1 | Leakage |
|---|---|
| T_1 | 2/7 (optimal) |
| T_1 and T_2 | 2/7 (optimal) |
| T_1, T_2 and X_2 (the theorem's observer) | 6/7 |
| same, two independent seeds | 2/7 |

The reason: without X_2, T_2 is independent of the seed, since the excluded block g_2 = h_2 + a is uniform for every
a. With X_2 the observer reads a off g_2, and block 1 becomes a deterministic tree whose classes are pairs. So total
randomness log2 3 suffices for any m against an observer who sees every transcript but not the other inputs. The
no-amortization theorem is about the stronger observer. This is one more case of the interface and observer
dependence the manuscript records, and it refines the coin-reuse example of section 8 (there 10/21, here 6/7 for a
different construction).

## 4. Storage with overlapping supports (ChatGPT): valid and checked

Model as in INVARIANT.md and MULTIBLOCK.md: m blocks X_i uniform on F_2^6, public memory M, private label K, and
every posterior support of a block given (M, K) feasible for the 105 obligations (it meets at most 4 cosets of each
obligation kernel).

**4.1 Supports.** Valid and checked (`storage_oa_audit.py`).
- **Counting.** A nonzero vector lies in 15 obligation kernels if it is in D and in 9 otherwise (computed). A
  feasible s-set has at least 105(s²/4 - s) ordered collisions and at most 15 s(s - 1), so s <= 8, and at s = 8 all
  differences are in D.
- **Classification.** Such an 8-set is an 8-clique of Cay(F_2^6, D). Seven pairwise intersecting pairs of an 8-set
  form a star, so the clique is a translate of A.
- **Computed.** There are exactly 64 eight-cliques, and they are the translates of A. All are feasible, and none
  extends to a feasible 9-set. Exhaustive enumeration of the feasible sets containing 0 gives the counts 1, 63,
  1,953, 39,711, 280, 168, 56, 8 by size, and the 8 eight-point ones are translates of A.
- **Common transversal.** Every translate A + v meets C in exactly one point, because A is a transversal of the
  cosets of C (all 64 checked).

**4.2 Saturation.** Valid.
- Zero leakage against any t = r - 1 disclosed blocks makes every r-tuple X_T uniform given M, so
  P(X_T = x, K = j | M) <= 8^(-2r).
- A label's support lies in a product of local supports of size at most 8, so P(K = j | M) <= 8^(-r) and
  H(K|M) >= 3r.
- At equality every label's supports are full products of translates of A, and the products for distinct labels are
  disjoint. Reading off the point of C in each local support gives words that pairwise agree in at most r - 1
  coordinates: an index-one OA(8^r, m, 8, r), or equivalently an MDS code of size 8^r over 8 symbols.
- This needs no linearity, determinism, disjoint supports or single tiling. The converse is the label construction
  of MULTIBLOCK.md.

So H(K|M) = 3r is attainable iff an OA(8^r, m, 8, r) of index one exists. At r = 3, fixing one coordinate leaves an
OA(64, m - 1, 8, 2), and Rao gives 7(m - 1) <= 63, so m <= 10. The hyperoval [10, 3] code over F_8 attains it (all
120 triples checked). **This settles the question MULTIBLOCK.md section 4 left open.** For other r, the threshold is
the longest MDS code over 8 symbols, as stated there for label architectures; it now holds for all architectures.

**4.3 Beyond saturation.** Valid and checked.
- **Heavy labels.** Call a label heavy if its probability exceeds c = (2L - 1)/(2L²), L = 8^r. A heavy label has a
  full product of translates, and two heavy labels cannot share a word on r coordinates, so at most B are heavy, B
  being any bound on such codes.
- **Majorization.** The probability vector is then majorized by (1/L × B, c × (L - B), δ), with δ = (L - B)/(2L²).
  The partial sums check, the vector sums to 1 and δ <= c (exact).
- **Plotkin step.** At m = r + 8, fixing r - 2 coordinates leaves codes of length 10 and distance 9 over 8 symbols.
  Plotkin's bound is 9/(9 - 70/8) = 36 (exact), so B <= 36 · 8^(r-2), and the same bound holds for larger m by
  puncturing.
- **Bounds (computed to 50 digits).** H(K|M) >= 6.01240616650641 (r = 2, m >= 10) and 9.00155288379756 (r = 3,
  m >= 11), matching ChatGPT. I cannot check the stated improvement factors (70 and 564), since the earlier bounds
  they compare with are not in my notes.

**4.4 Upper bound.** Valid and checked. The 65 columns (1, x, y, x² + xy + y²) and (0, 0, 0, 1) over F_8 are the
points of an elliptic quadric (an ovoid) of PG(3, 8). Q is anisotropic (checked), and all 43,680 triples of columns
are independent (checked). So the [65, 4] code has strength 3, and coset coding stores 12 private bits for every
m <= 65 at r = 3. For 11 <= m <= 65: 9.0016 <= H_min <= 12, with the true value **open**.

**Classical parts.** Orthogonal arrays and the Rao and Bush bounds, MDS codes and their equivalence with index-one
orthogonal arrays, the Plotkin bound, hyperovals and ovoids (Bose 1947 for the ovoid arrays). **Candidate
contributions:** the extraction of an orthogonal array from an arbitrary optimal representation via the common
transversal, and the conversion of code-size bounds into entropy bounds near saturation. The extraction uses that the
maximum supports are exactly the translates of one circuit. Whether it generalizes to other rigid families is open.

## 5. Scope notes

1. Sections 1 and 2 concern the parity-query randomized optimum, but section 1 itself is a statement about any
   channel with uniform posteriors of a fixed size. That is a plain min-entropy argument, and its novelty lies only
   in the application.
2. The composition theorem and the storage saturation theorem are both direct-sum statements under an observer who
   knows the other blocks. Section 3 shows the acquisition one fails for a weaker observer. For storage the weaker
   (marginal) observer was already shown in MULTIBLOCK.md to need only 3 private bits for any m.

## 6. Literature (randomness complexity)

- **Dittmer and Ostrovsky, ICALP 2026** ([doi:10.4230/LIPIcs.ICALP.2026.79](https://doi.org/10.4230/LIPIcs.ICALP.2026.79);
  IACR ePrint 2025/1121). Exact and near-exact random-bit counts for perfectly 1-private multiparty protocols:
  - helper-party computation of any circuit with exactly 2 random bits in the worst case;
  - n-party AND without helpers with 5 bits (from Couteau and Rosén's 6);
  - built from sliding-window independence generators.

  It counts uniform random bits for multiparty perfect privacy. We count seeds and entropy for a single agent's
  partial-leakage optimum. Same question type, different model.
- **Kushilevitz, Ostrovsky and Rosén, Amortizing randomness in private multiparty computations** (PODC 1998; SIAM J.
  Discrete Math. 16 (2003) 533-544, [doi:10.1137/S089548010135274X](https://doi.org/10.1137/S089548010135274X)).
  - Re-using the same random bits across sequential XOR computations, with a randomness-rounds trade-off, and
    optimality of the randomness used.
  - A later paper (arXiv 2610.29954) cites from it a lower bound of (1 - 2/K)L random bits for L instances of 1-private
    XOR. I have not read that bound in the original.

  This is the closest precedent for the composition theorem: randomness that does not fully amortize across
  instances.
- **Kushilevitz and Mansour, Randomness in private computations** (PODC 1996). The founding lower bounds. I have not
  read it in full.
- **Goyal, Ishai and Song, CRYPTO 2022.** Tight bounds on the randomness complexity of perfectly secure MPC,
  including amortization over many additions.
- **Kushilevitz, Ostrovsky, Prouff, Rosén, Thillard and Vergnaud (TCC 2019,**
  [doi:10.1007/978-3-030-36033-7_15](https://doi.org/10.1007/978-3-030-36033-7_15)**).** AND cannot be 1-privately
  computed with one random bit.

None of these treats a single agent with a public and a private query channel, or a partial-leakage optimum. The
counts in sections 1 to 3 should be presented as exact randomness complexity in a new small model, using a standard
min-entropy argument. No claim is made for the general principle.

**Correction to the manuscript's first version.** It cited the amortization paper as "J. Comput. System Sci. 58
(1999) 129-136". That reference belongs to a different paper by the same authors, one the TCC 2019 AND paper cites
for an AND upper bound. The correct venues are PODC 1998 and SIAM J. Discrete Math. 16 (2003).

## 7. Files

| File | sha256 (first 12) | Output |
|---|---|---|
| `verify_B_family.py` | 6158ecdd4909 | `results/seeds/verify_B_family.json` |
| `amortization_check.py` | ec20e3711ee4 | `results/seeds/amortization_check.json` |
| `storage_oa_audit.py` | 1295ac062dab | `results/storage/storage_oa_audit.json` |
