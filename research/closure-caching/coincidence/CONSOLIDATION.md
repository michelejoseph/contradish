# Consolidation of the two research tracks: audit, dependency map, priority, and the unification question

Status: open research note, 25 December 2026. Supersedes the open-problem statements of `CIRCUIT_AUDIT.md` §3,
which was written before the archive arrived. `CIRCUIT_AUDIT.md` itself is kept unchanged as a record; its
reconstructed definitions turned out to match the archive's (START_HERE.md and cai_sharp_tensorization/NOTE.md),
except that the archive writes my S(p) as 2 + 2F_C(p).

Archive: `CAI_Contradish_handoff_UPDATED.zip` (192 files), unpacked to a scratch folder; no links in it. Archive
paths below are relative to its top level.

## 1. Audit of the sharp inequality and its consequences

### 1.1 Complete-graph list-entropy inequality: proof checked, holds

Statement (cai_sharp_tensorization/NOTE.md (1)): for N > s ≥ 1 and every distribution p on N points,

  F_C(p) ≤ s − 1 + C(N, s) R_s(p),  C(N, s) = max_{0 ≤ l < s} [ l + (N − s)/log2((N − l)/(s − l)) ].

I checked every step independently:

| Step | Check |
|---|---|
| capped case R_s = H − log s | water filling with no capped coordinate |
| boundary p_i = 1/s, induction on s | H(p) − log s = T(H(y) − log(s − 1)) with T = 1 − 1/s; tail increase by homogeneity and the (N−1, s−1) case; cross increase ≤ T(H(y) − log(s−1)) by Karamata applied to the convex x ↦ g(a + x), using that uniform on s − 1 points majorizes every distribution capped at 1/(s−1) |
| coefficient recursion 1 + C(N−1, s−1) ≤ C(N, s), and l + C(N−l, s−l) ≤ C(N, s) | immediate from the definition of C (reindex l' ↦ l + l') |
| stationarity φ(p_i) = const | with Σ_j over the whole support including i, Σ_{j≠i} ln(p_i + p_j) − (n−1) ln p_i + C ln p_i = φ(p_i) − ln 2 |
| at most two values | x φ'(x) = Σ_j x/(x + p_j) − (n − C) strictly increasing |
| larger value cannot occur twice | second derivative along e_a − e_b equals exactly 2φ'(x) (I recomputed it: the self-pair and mutual-pair terms cancel), and φ'(x) > 0 at the larger of two solutions |
| one-larger family | D(r) = −(n−2) + (n−2) log2(1+r) − (n−1−C) log2 r rederived from dF_C/dx and dH/dx = −log2 r; D(1) = 0; D convex in log r, so the family's maximum is at an endpoint |
| uniform case | (n − s)/log2(n/s) is the logarithmic mean of n and s, increasing in n |
| general case | heavy set of size l < s, R_s = T(H(y) − log(s−l)); baseline support s gives F_C ≤ s − 1 by f(a,b) ≤ a + b; each heavy coordinate's cross increase ≤ R_s; tail by the capped case for (N − l, s − l) |
| C(64, 8) = 56/3 | the seven comparisons (64−l)^(56−3l) ≥ (8−l)^(56−3l) 2^168 reduce to l + 56/log2((64−l)/(8−l)) ≤ 56/3; rechecked by their verifier (closest: 9^53 against 2^168) |

Independent numerical test (`list_entropy_check.py`, written from the statement only): for 14 parameter pairs
(N, s) from (3, 1) to (64, 8), multistart maximization of F_C − (s − 1) − C(N, s) R_s found no value above
2.1e−16. The best slope found never exceeded C(N, s); for (3, 2) it reached 1.9718, against C = 2 and the
uniform slope 1.7095, which confirms the archive's point (cai_robust_frontier §4) that uniform distributions do
not always determine the sharp slope, more strongly than its witness (1.7715).

**Verdict: theorem, independently checked.** Combined with my Theorem 3.1 of `CIRCUIT_AUDIT.md`
(F_G ≤ 4 + (3/16) S = 4 + (3/8)(1 + F_C)) it proves F_G(p) ≤ 7 + 7 R_8(p) ≤ 7 + 7 R(p), the sharp conjecture.
My interval-certificate plan is no longer needed. My size-only inequality (*) is exactly (1) at (64, 8).

### 1.2 Finite-m tensorization: proof checked, holds in its stated model

ℓ ≥ max(0, 3/4 − h/4) for every m, attained by public/private time-sharing of the tile label. Checked:
28m(1 − ℓ) = Σ_i E F_G(P(X_i | M, X_{−i})) (uniform blocks, so the prior protected bit has entropy 1); concavity
of F_G moves conditioning from X_{−i} to X_{<i}; zero-error recovery makes every posterior support given
(M, K) recovery-compatible, hence of size ≤ 8, and so given (M, K, X_{<i}); the necessity half of the list-entropy
characterization (D(P_{B|X=i} ‖ P_B) ≥ log 1/P(i ∈ B)) gives E R_8 ≤ I(X_i; K | M, X_{<i}); the chain rule sums
these to I(X; K | M) ≤ H(K | M). The step avoids the invalid Σ_i H(K | M, X_{−i}) ≤ H(K | M) that the original
handoff warned about. Attainment: each of the 28 directions has exactly one edge inside each tile (the 28
differences are distinct), so a public tile leaks 3/4 and a private one 0.

Model assumptions that the result needs, and that a reader must not drop: zero error; isolated two-bit recovery per
block; independent uniform blocks; the observer's side information is exactly (M, X_{−i}, the protected quotient);
memory-only leakage, unless the output-only hash construction is used (6,720 checks rerun).

### 1.3 Robust imperfect-recovery bound (cai_robust_frontier): proof checked

The collision count 9·C(u,2) + 6e(U) uses the incidences 15 (directions in S) and 9 (others); 28·15 + 35·9 = 735
= 105·7, consistent. e(U) ≤ (4u + 3u²/8)/2 from G ≤ 4I + 24J/64. Cauchy–Schwarz over four outputs, convexity over
queries, and the layer-cake integration give e(p) ≥ (7/20) τ_8(p). The auxiliary private variable L adds at most
h2(δ) + δ log2 56 per block, and the tensorization bound needs only the support cap, so
ℓ ≥ max(0, 3/4 − [h + h2(δ) + δ log2 56]/4) with δ = 20ε/7 ≤ 1/2. **Converse only**, as the note says.

### 1.4 Exact small-error frontier, public memory (cai_small_error): argument checked; non-effective

Checked: e(p) = (4/7)·(mass off the core) near a uniform clique (each outside point misses the occupied cosets in 60
of 105 queries); S_8 symmetrization is valid because F is concave and the near-core error depends only on that
mass; F(p_d) = 7 + 18d + 168 f((1−d)/8, d/56) from the edge counts 28, 168, 700; the global step (compactness gives
F ≤ 7 off the neighbourhoods at small error, and a steep tangent of the concave V dominates everything else);
attainment by translation symmetrization. The expansion 3/4 − (3/16)ε log2(1/ε) − [3/2 + (3/16) log2 e]ε matches
the verifier's numerical second coefficient 1.7705. **Limitation:** e_0 > 0 exists by compactness but is not
computed, so the theorem gives no explicit range of validity. Positive private state: achievability only.

### 1.5 Equality rigidity

F_G = 7 + 7R_8 iff p is uniform on a translate of A or on all of F_2^6. Consistent with my exhaustive enumeration
(the maximum supports are exactly the 64 translates) and with the strictness of the coefficient comparisons. The
multi-block structural consequences (cai_robust_frontier §3) I checked at the level of the argument's shape only.

### 1.6 Reproducibility sweep

All 25 remaining `check.py` programs run cleanly in isolated copies (with output paths under /mnt/data redirected
to the copy): 18 reproduce their archived outputs byte for byte, 7 have no archived output. Record:
`results/circuit_audit/archive_sweep.txt`. The three main verifiers (sharp tensorization, robust frontier, small
error) also reproduce. A precompiled binary in cai_rectangle_followup was not run.

## 2. Dependency map

Tiers: **C** classical; **V** theorem whose proof I checked; **R** reported theorem, code reproduced, proof not
audited here; **E** computational evidence only; **O** open; **X** refuted.

```
C  S_8 = O_6^+(2) geometry: affine frame A, 28 nonsingular directions (quadratic bent form), 105 perfect matchings,
   30 totally singular planes, SRG(64,28,12,12) .................................................. CIRCUIT_AUDIT §1
C  Frullani PSD kernel for f; convex-corner entropy; list-entropy characterization of R_s (uniform matroid)
V  incidence bound 105(u²/4 − u) ≤ 15u(u−1) => |posterior support| ≤ 8 => I(X;M) ≥ 3 bits (also exhaustive)
V  rigidity: maximum supports = the 64 translates of A; 240 tilings = 30 planes × 8 cosets (exhaustive)
V  105 vs 81 linear separation (exhaustive)                     E  fractional tiling vertex (1/3, 2/3)
V  spectral step F_G ≤ 4 + (3/8)(1 + F_C) (SRG spectrum)
V  complete-graph inequality (1), any N, s                       X  "uniform distributions give the sharp slope"
      └─> sharp inequality F_G ≤ 7 + 7R_8 ≤ 7 + 7R              X  S ≤ 16·2^{R_8} (CIRCUIT_AUDIT)
            ├─> finite-m tensorization ℓ*(h) = max(0, 3/4 − h/4)      [supersedes the single-block frontier and the
            │      ├─> robust bound (V, converse only)                 asymptotic g(h) characterization: both now
            │      └─> equality structure (V shape)                    follow, with g(h) = 7 + 7h]
            └─> zero-error equality classification ─> small-error exact frontier, public memory (V, e_0 implicit)
V  general regular-graph version: F_G ≤ λ + (Δ−λ)(1+F_C)/N combined with (1); exact when s-cliques tile and meet
   the spectral intercept (cai_sharp_tensorization §4)            X  "spectral data determine the frontier" (§5)
R  single-query privacy does not compose; joint privacy forces I(X;M) = 0 (cai_composition reproduced)
R  multistage interval-rank feasibility; foresight covering numbers (classical blocking sets); Pareto and
   Grassmannian coverage; isolated (27/35)^m linear success; group-recovery allocation
R  authority track: affine future traces and repair cost; guarded authority; factored OBDD certificates and the
   coNP/PSPACE statements; reconfiguration checks — not audited in this round
O  positive-private-state small-error converse; validity interval; exact C_*(N, s); nested claims (a), (b);
   the 1,024-state cell; uniform-Grassmannian numerical extremality; nonlinear group recovery
```

The two tracks share no proved dependency. The nested-cell results (HIDDEN, NESTED, RECTANGLE, CERTIFICATES) depend
on Alon–Füredi, Schubert-cell coordinates and the rectangular factorization, none of which the confidentiality track
uses, and vice versa.

## 3. Priority audit of the candidate contributions

Searched this round (not comprehensive): pairwise binary-entropy sums against entropy, Jensen–Shannon kernels on
graphs, list decoding and leakage, secure and leakage-aware index coding.

| Statement | Nearest prior work found | Assessment |
|---|---|---|
| complete-graph inequality (1) with coefficient C(N, s) | no direct match; the s = 1 case F_C ≤ (N−1)H/log2 N is the archive's own earlier lemma | candidate original, elementary in form; needs a targeted search in inequality literature (majorization, Jensen–Shannon sums) before any claim |
| sharp F_G ≤ 7 + 7R | built from classical parts (SRG spectrum, Frullani kernel, corner entropy) plus (1) | the combination for this problem appears new; the parts are not |
| recovery–confidentiality frontier and its tensorization | leakage under decoding constraints is studied in index coding (Liu, Ong, Yeoh, Sadeghi, Kliewer, Johnson); secure list decoding (Hayashi) | new application in a different model (isolated rank-3 recovery obligations, directional quotient observer); not a new kind of result |
| robust bound | Fano / list-decoding continuity | specific constants new; method standard |
| small-error coefficient 3/16 | logarithmic corrections are classical | the exact coefficient for this geometry is a new computation |
| circuit, tilings, 105, 30, 240 | classical O_6^+(2) geometry | not original |

## 4. Nested cells (continued separately)

- **Symmetry groups reconciled.** The archive's coordinate check (cai_symmetry_criterion) reproduces my criterion,
  g35 = g45 = 0 in 1-based indexing, giving 8,192 of 32,768. Its larger factorwise affine group of order 24,576
  contains maps outside the unitriangular group. These are different groups; the larger one is the better pruning
  group if its invariance is verified.
- **Containment dominance strengthens my Proposition 4.1.** If an automorphism fixing the other factors maps A^{+f}
  into (not onto) A^{−f}, the mixed query is no better than its truncation (same proof, using monotonicity). This
  covers 1 : 3 outer splits, the case I had left open. Measured on the 512-state cell with the 64 outer
  translations (`containment_dominance.py`): every outer-cutting mixed query is covered at depth 1 (3,216 of 3,216),
  59,832 of 60,312 at depth 2, 459,656 of 491,240 (93.6%) at depth 3. So it shrinks the open case for claim (a)
  but does not close it, and coverage falls with depth.
- The 1,024-state cell is still unresolved (CERTIFICATES §2.2); the archive's threshold runs timed out at 12 s.

## 5. Is there a general invariant? Formulation and falsification

**What the strongest results actually show.** For a uniform prior, a protected graph G, and a family F of
recovery-feasible posterior supports, the memory-only frontier is governed by the profile
  g_{G,F}(h) = sup { E F_G(p) : E R_F(p) ≤ h },
the upper concave envelope of the points (R_F(p), F_G(p)). This is the general form of the archive's asymptotic
reduction, and the finite-m theorem shows it tensorizes whenever a sharp linear bound F_G ≤ α + β R_F holds and is
attained by a tiling. The four properties of the question map onto it exactly: information quantity is H(K | M);
accessibility is F (which posteriors the authorized recoveries tolerate); geometry is G; composition is the chain rule
plus concavity of F_G. That is a precise common abstraction, and it is a single-letterization of the same type as
the privacy funnel and corner-entropy coding, not a new kind of law.

**Falsification test: is the frontier a spectral invariant?** The natural strong form of the unification would say
that (N, Δ, λ, s) determine the frontier, as the circuit, rook and complete-graph examples might suggest. It is false
(`cospectral_frontier.py`). The 4×4 rook graph and the Shrikhande graph are both SRG(16, 6, 2, 2) with the same
spectrum {6, 2^6, (−2)^9}; take support cap s = 4 in both. At zero private state the rook graph's frontier is
exactly 1/2 (max F_G over four-point supports is 3, attained by the 8 four-cliques, and the rows tile). The Shrikhande
graph has no four-cliques; its max F_G over four-point supports is 2.5431, so its frontier is at least
1 − 2.5431/6 = 0.5761 > 1/2. Same information budget, same accessibility cap, same spectrum, different frontier.
**The invariant is the clique-tiling geometry of the protected graph relative to the feasible supports, which the
spectrum only bounds.**

**Does the profile connect the two tracks?** I tested the obvious candidates and found no proved link:
- the nested game is adaptive (sequential queries), and its value is not a function of any static entropy of the
  residual set: counts-only and alphabet-profile potentials fail (CERTIFICATES §3);
- single-query confidentiality does not compose (reproduced), so "invariance under composition" holds only for the
  joint edge functional, not for per-query notions.

The shared mathematics is narrower: both tracks reduce to images of non-linear sets under linear maps with exact
large symmetry (Alon–Füredi coverings there, coset images |L(B)| here), and both are tractable only after the
symmetry is made exact. I do not have a theorem that spans them.

**Strongest defensible contribution, as of now.** The pair (1) + spectral step, giving an exact, tensorizing
recovery–confidentiality frontier for a canonical finite geometry, with robustness and small-error refinements;
together with the observation (this note) that such frontiers are clique-tiling invariants, not spectral ones. It is
a sharp, finite, well-proved result in a specific model. It is not a universal law of intelligence or computation.

## 6. What this implies for Contradish (model-level, not deployment guarantees)

- **Composition must be checked jointly.** Per-query authorization checks can each pass while their combination
  violates a protected distinction (single-query privacy does not compose). Contradish's non-amplification check
  should evaluate the set of authorized observations together.
- **Retention floors are computable.** Supporting a fixed family of authorized future recoveries forces a minimum
  retained state (here 3 bits per block, and only the circuit tiling attains it), so "forget to protect" and "keep to
  remain correctable" trade off along an exact line in this model.
- **Geometry, not just quantity, decides leakage.** Two systems with the same information budget and the same
  authorized-access cap can have different leakage floors (rook versus Shrikhande), so audits must inspect the
  structure of protected distinctions, not only counts of bits retained.

## 7. Files

`list_entropy_check.py` (be1beb5a1faa), `containment_dominance.py` (6b0db7623596), `cospectral_frontier.py`
(feb4a1db4bb5); outputs `results/circuit_audit/list_entropy_check.json`, `results/circuit_audit/archive_sweep.txt`,
`results/containment_dominance_depth{1,2,3}.json`, `results/cospectral_frontier.json`.
