# From failure to principle: interim note (CONFIDENTIAL)

Local only, unpushed, no paid calls. 24 December 2026. Code: `mathenv/f2p.py`; results: `mathenv/results/f2p_*.json`.

## 0. Who did what (provenance)

| Step | Origin |
|---|---|
| The anomalies: count coincidences among 4-letter laws, the 84 unexplained classes, the five rectangle-only conjectures (torus counts differ) | **Environment** (exhaustive enumeration, earlier stages) |
| The twin-switch criterion | **Me, by hand**, reading the anomaly (earlier stage) |
| Reading the twin switch as an L-shaped local recoding, and choosing the hypothesis class "left/up-anchored raster codes" | **Me, by hand** (this stage). The mechanism was *given this class*; it did not invent it |
| Recovering the twin-switch explanations from the anomalies (known-answer control) | **Mechanism** (`context_relabeling`, no form supplied beyond "relabel S letters by a context table") |
| Finding the specific codes for four conjectures, and the all-size soundness and surjectivity certificates | **Mechanism** (CSP search plus two independent certificate checkers I wrote) |
| Prior-art judgement | Me, with web search |

The honest summary: the mechanism extracts explanations *inside* a hypothesis class from failures quickly and with checkable certificates. The jump to a new class (twin switch → anchored raster code) was still mine. The central objective (a mechanism that invents the class) is **not yet met**.

## 1. Known-answer control: recovering the twin switch

Input: the 67 pairs the twin switch explained, given only as count-equal pairs of laws. The mechanism aligns the two laws (letter permutation and reversal minimising Hamming distance of the allowed matrices), takes the endpoints of the differing arcs as the locus, and tests "relabel the locus letters by a table indexed by the neighbouring context".

- Recovered **63 of 67** (16.2 s total, 6.4 candidates and 242 ms per pair on average).
- 58 found as out-context, 5 as in-context; every one at |S| = 2, equal to the locus.
- Alignment distance was 2 for 66 pairs and 4 for one: the minimal difference *is* the locus of the transformation (item 2 of your request, answered yes for this family).
- 6 of 6 sampled certificates checked independently as bijections on the 3×3 torus.
- 4 misses not yet diagnosed. Negative: preserved.

This is rediscovery by construction: the hypothesis family was shaped by knowing the answer. It shows only that the locus can be read off the failure, not that the family can.

## 2. The five rectangle-only conjectures

Mechanism: search for a raster code y(i,j) = p[x(i,j−1), x(i−1,j)](x(i,j)) (None outside the array) from one law to a symmetric image of the other. Such a code is injective on every rectangle (decode in raster order). Two certificates, each with controls:

1. **All-size soundness**: every edge of the image is checked against every internally valid 2×3 patch it depends on, with absent rows and columns for boundaries. Sound for every m×n because a sub-patch of a valid array is internally valid. Gives count_F(m,n) ≤ count_G(m,n) for all m, n.
2. **Surjectivity by induction over raster order**: in every window of earlier cells consistent with the hypothesis (earlier x-edges valid, y valid, code relation holding, existential over unknown contexts), the decoded cell's edges are valid. Controls: identity F→F passes; identity F→(F with one constraint dropped) fails, as it must.

| Conjecture | Result |
|---|---|
| 941 = 956 | **Proved for all rectangles** (code between 180°-rotated forms) |
| 6057 = 6058 | **Proved for all rectangles** (code: after a 0 to the left or above, swap letters 0 and 1) |
| 6630 = 7350 | **Proved for all rectangles** |
| 15469 = 15484 | **Proved for all rectangles** |
| 5605 = 6120 | **Open.** No left/up code in any of 96 symmetric orientations (exhaustive). Wider contexts (L,U,UL; L,U,UR; L,LL,U; L,U,UU): no candidate, but 16 of 32 searches hit the node cap, so this is inconclusive |

Cross-check for 6057→6058: decoding every G-valid array of five sizes (34,278 arrays) gave F-valid arrays; image counts matched on nine sizes up to 4×4 and 2×7.

Why torus counts differ, consistent with this: the codes are anchored at a corner and are not shift-commuting, so they do not act on tori. These are bijections of finite patterns, not conjugacies.

## 3. Residual classes

84 count classes remained split after periodic relabeling and the twin switch. The same anchored-code proof (injection, all-size soundness, inductive surjectivity) was applied to every pair of still-separate components (19 min; `results/f2p_residual_anchored.json`):

- 245 pairs tried, **101 proved equal for all rectangles**.
- **63 of 84** classes gained at least one merge; **51 of 84 fully resolved**; 21 classes untouched; 12 partly merged.
- The new class also **re-proves 63 of the 67 twin-switch pairs**. So it largely subsumes the hand-derived twin switch. Whether its 4 misses are the same 4 as the known-answer control's has not been checked.

Caveat: these 101 are "proved equal" only for rectangle counts. Torus counts were not re-examined for these pairs, so I do not say which are conjugacies.

## 4. Prior art

- **1D analogue is known.** If two regular languages have the same number of words of every length, a letter-to-letter rational bijection between them exists (Béal, Lombardy and Sakarovitch, CSR 2006, LNCS 3967; Maurer and Nivat earlier on rational bijections). I read only a summary of this paper (not read in full). Our raster codes are a 2D, one-cell-memory analogue. In 2D no such general theorem can hold constructively, but the *technique* of a sequential (anchored) recoding is the natural extension.
- **Determinism in 2D SFTs** (southward/NW-deterministic subshifts, Salo and Törmä; Kari) is related in spirit but concerns tilings, not bijections of finite patterns.
- **Twin switch**: one-sided twin reduction (Grohe–Thurley, arXiv 1104.0185; Cai–Govorov, arXiv 1909.03693) plus a realisability condition; a special case of a local recoding. Godsil–McKay switching, Williams state splitting and Johnson–Madden textile splittings are the closest structural relatives. Novelty minor.
- **Specific identities** (941=956, 6057=6058, 6630=7350, 15469=15484 on all rectangles): not found in the literature; OEIS remains unchecked (fetch tool was refused there). These are small identities, plausibly new but low in significance.

## 5. Not done this stage (preserved as open)

Transfer to a different lattice (item 5), library effect on discovering different principles (item 6), and the full cost comparison against conjecture-generation, invariant-synthesis and symbolic-discovery baselines (item 7). Measured costs so far are in sections 1 and 2; no baseline was run, so no comparative claim is made.

## 6. What this says about the central objective

Positive: from a failure (counts agree, torus counts disagree, no 2-block conjugacy), the mechanism turned a one-line hypothesis class into four all-size proofs with independent certificates in about 2 s. The failures carried the locus (alignment) and the type (rectangles but not tori ⇒ anchored, not shift-commuting).

Negative: the step that mattered, reading "rectangles yes, tori no" as "look for corner-anchored bijections", was mine. A mechanism that makes that step needs a map from failure signatures to hypothesis classes. The signature here is concrete and could be encoded (which invariants agree, which disagree, which searches came back empty), which is the next experiment, but I have not built it.
