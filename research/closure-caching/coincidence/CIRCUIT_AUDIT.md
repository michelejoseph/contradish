# Audit of the affine-circuit and confidentiality track, and the sharp inequality

Status: open research note, 25 December 2026. Written without the archive or START_HERE.md, which did not arrive
with the message. Every definition below that the message does not state was reconstructed, and the reconstruction
is tested by whether it reproduces the reported numbers exactly. Where the archive defines something differently,
the corresponding result here does not apply to it.

## 0. Summary

| Claim from the message | Verdict here | How |
|---|---|---|
| A = {0,2,19,20,21,28,50,62} is an affine circuit | confirmed | XOR of all 8 is 0; every 7 are affinely independent; affine rank 6 |
| A + C tiles F_2^6 for C = {0,3,13,14,52,55,57,58} | confirmed; C is a linear subspace | all 64 sums distinct |
| 105 selected rank-3 obligations, nonlinear 3 bits + 2 recovery bits support all | reproduced: exactly the 105 kernels K with \|L(A)\| = 4 | exhaustive over all 1,395 rank-3 maps |
| no 3-bit linear representation supports all 105; best supports 81 | reproduced exactly | all 1,395 linear 3-bit representations |
| every universally successful representation leaves at most 8 histories per posterior state | reproduced: the largest feasible support has 8 points | exhaustive enumeration of the hereditary family |
| at optimality supports have affine-circuit geometry | sharper: the maximum supports are exactly the 64 translates of A | same |
| 240 optimal deterministic tilings | reproduced: 240 = 30 subspace complements × 8 cosets | exact cover |
| nonintegral extreme fractional cover | reproduced: a vertex of the fractional-tiling polytope with weights 1/3 and 2/3 on 22 supports | LP vertex, columns independent |
| f(a,b) = (a+b)h2(a/(a+b)) = (1/ln 2) ∫ (1−e^{−ta})(1−e^{−tb}) t^{−2} dt, PSD | confirmed, and classical | analytic proof below; numeric error 6e−14 |
| sharp conjecture F_G(p) ≤ 7 + 7R(p) | **reduced to a one-dimensional inequality, which holds in an exhaustive scan; proof not certified** | §3 |

Reconstructed definitions: a rank-3 obligation is a surjective linear L: F_2^6 → F_2^3; a representation leaves a
posterior support B; L is recoverable from it with b bits iff \|L(B)\| ≤ 2^b. F is the family of supports on which
all 105 selected obligations are recoverable with 2 bits. D is the set of the 28 differences of A, and
F_G(p) = Σ over pairs {x, x+δ}, δ ∈ D, of f(p_x, p_{x+δ}). This reading gives F_G = 7 at p uniform on A (R = 0)
and F_G = 28 at p uniform on F_2^6 (R = 3), so the conjectured line 7 + 7R is tight at both ends and the 28 in
ℓ∞*(h) = 1 − g(h)/28 is F_G of the uniform distribution. I take that agreement as evidence that the reading matches
the archive, not as proof.

## 1. The construction is classical

Let E be the even-weight vectors of F_2^8 and V = E/⟨11111111⟩, a 6-dimensional space, with the quadratic form
Q(S) = \|S\|/2 mod 2. S_8 acts on V, and S_8 ≅ O_6^+(2).

> **Proposition 1.1.** Any eight points of F_2^6 with total sum 0 and every seven affinely independent (an affine
> frame) are equivalent under AGL(6,2) to A, and every permutation of them is induced by exactly one affine map.
> Under the identification a_i ⊕ a_j ↔ e_i + e_j:
> - D (the 28 differences) is the set of nonsingular vectors of Q, so 1_D is a quadratic bent function and
>   Cay(F_2^6, D) is strongly regular with parameters (64, 28, 12, 12), the folded halved 8-cube;
> - the 105 selected obligations are the spans of the four pair-differences of the 105 perfect matchings of the
>   eight points;
> - the 3-spaces K for which A + K tiles F_2^6 are the 30 totally singular planes of Q.

*Proof.* Seven affinely independent points determine an affine map onto any ordered seven distinct points of A; the
eighth point is the sum of the seven, so it goes to the remaining point because A also sums to 0. That gives the
8! automorphisms and uniqueness. The isomorphism E/⟨1⟩ → F_2^6, e_i + e_8 ↦ a_i ⊕ a_8 (i ≤ 7), is well defined
because the one relation on both sides is that the seven images sum to the all-ones class, resp. to 0. The rest is
standard O_6^+(2) geometry.

Computer checks (`circuit_classical.py`): 40,320 affine automorphisms; the 105 matching spans equal the selected
set; 30 transversal 3-spaces, each containing no element of D; Walsh spectrum of 1_D is ±8 (28 and 36 times);
algebraic degree 2; λ = μ = 12.

**What this changes in the priority assessment.** The circuit, its tiling, the 105, the 30 and the 240 are classical
objects ([Rothaus 1976](https://doi.org/10.1016/0097-3165(76)90024-8) (not read in full) for bent functions; the
O_6^+(2) and halved-cube facts are textbook). What could be new is what they are used for: the recovery
separation (105 against 81), the rigidity statement as a theorem about representations, and the confidentiality
results. The construction is canonical, which strengthens those results: it was not a lucky search hit.

## 2. Established mathematics behind the entropy quantities

- R(p) = min over q in conv{1_B : B ∈ F} of Σ p_x log2(1/q_x) is the entropy of p with respect to the convex corner
  generated by the feasible supports ([Csiszár, Körner, Lovász, Marton and Simonyi 1990](https://doi.org/10.1007/bf02122693)
  (not read in full)), and its form min I(X; B) over B ∈ F with X ∈ B is Körner's graph-entropy characterization,
  here for a hereditary family rather than independent sets ([Simonyi 1995](https://doi.org/10.1090/dimacs/020/08),
  survey, not read in full). Zero-error source coding with side information uses the same quantity
  ([Alon and Orlitsky 1996](https://doi.org/10.1109/18.532875), not read in full).
- The kernel identity is Frullani's integral: both sides vanish at a = 0 and have a-derivative ln((a+b)/a). Since
  1 − e^{−ta} is a Bernstein function, the integrand is a mixture of rank-one kernels, so [f(a_i, a_j)] is PSD.
  (200 random Gram matrices: smallest eigenvalue −2e−14.) The Hilbert-space embedding of Jensen–Shannon-type
  quantities is classical ([Fuglede and Topsøe 2004](https://doi.org/10.1109/isit.2004.1365067), not read in full).
- The spectral step below is the Hoffman/Delsarte eigenvalue method for a strongly regular graph.

## 3. The sharp inequality

### 3.1 Spectral reduction (proved)

> **Theorem 3.1.** For every probability vector p on F_2^6,
> F_G(p) ≤ 4 + (3/16) S(p), where S(p) = Σ over ordered pairs (x, y), x = y included, of f(p_x, p_y).

*Proof.* With φ_t(a) = (1 − e^{−ta})/t and f(a, b) = (1/ln 2) ∫ φ_t(a) φ_t(b) dt,
F_G(p) = (1/(2 ln 2)) ∫ φ_t(p)^T Adj φ_t(p) dt. The adjacency matrix of Cay(F_2^6, D) has eigenvalue 28 on the
constants and ±4 on all other characters, so by Parseval φ^T Adj φ ≤ 4|φ|² + (24/64)(Σφ)². Integrating,
∫|φ|² = ln 2 · Σ f(p_x, p_x) = 2 ln 2 (because f(a, a) = 2a) and ∫(Σφ)² = ln 2 · S(p). ∎

S depends only on the multiset of probabilities. Since every feasible support has at most 8 points, the corner of F
lies inside {0 ≤ q ≤ 1, Σq ≤ 8}, so R8(p) ≤ R(p), where R8 is water filling. Hence:

> **Corollary 3.2.** If (*) S(p) ≤ 16 + (112/3) R8(p) holds for every probability vector on 64 points, then
> F_G(p) ≤ 7 + 7 R8(p) ≤ 7 + 7 R(p) for every p.

(*) is tight at p uniform on 8 points (16 = 16) and uniform on 64 points (128 = 16 + 112). Random checks of
Theorem 3.1: F_G − (4 + 3S/16) ≤ −0.49 on 300 random p.

### 3.2 Reduction of (*) to three levels (proved)

> **Lemma 3.3.** Φ = S − (112/3) R8 − 16 attains its maximum over the simplex at a vector with at most three
> distinct nonzero values.

*Proof.* Φ is continuous, so a maximizer p* exists; it maximizes Φ on the relative interior of its support face,
where S is smooth and R8 is differentiable (the water-filling optimum is unique; by Danskin's theorem
∂R8/∂p_x = log2(1/q*_x), which is 0 on capped coordinates and log2(1/(c p_x)) on uncapped ones, and is continuous
across the cap). With p fixed, put Ĝ(u) = 2 Σ_y log2(1 + p_y/u), which is strictly decreasing; then
∂S/∂p_x = Ĝ(p_x). Stationarity gives Ĝ(p_x) = μ on capped coordinates (one value) and
Ψ(p_x) := Ĝ(p_x) + (112/3) log2(c p_x) = μ on uncapped ones. Ψ'(u) = (1/(u ln 2))(112/3 − 2 Σ_y p_y/(u + p_y)),
and the bracket is strictly increasing in u, so Ψ decreases and then increases: at most two solutions. ∎

### 3.3 Exhaustive scan (numerical, not a certificate)

`three_level_scan.py` scanned all 43,744 multiplicity patterns (m1, m2, m3) with m1 + m2 + m3 ≤ 64 on a grid of
the masses, then refined the best 60 by local optimization. Largest Φ: 1.3e−13, attained only at uniform-on-8 and
uniform-on-64 (written in different level patterns). Independent multistart search over all 64 coordinates (600
starts) and a two-level grid gave the same maximum 0.

**Negative result.** The cleaner form S(p) ≤ 16 · 2^{R8(p)} (which would imply (*) by convexity of 2^R on [0, 3])
is false: S/(16 · 2^{R8}) reaches 1.594 at a distribution with four values near 0.1787 and sixty near 0.0048
(`exp_form.py`).

**What remains for a proof.** A certificate that Φ ≤ 0 on each of the 43,744 two-dimensional pattern domains:
interval arithmetic away from the two tight points, and a second-order argument at them (both are boundary or
symmetric points, where Φ = 0 exactly). That is a finite, well-posed computation. Until it is done, (*) and hence
the sharp conjecture are supported, not proved.

**If the archive's F_G differs** from the pairwise-entropy sum above, Theorem 3.1 does not apply as stated; the
method does, whenever F_G is a sum of f over the edges of a graph with known spectrum.

## 4. Nested-cell certificates

Not advanced in this round. `CERTIFICATES.md` §2.2 stands: no verdict at budgets 13 and 14 after about 1.9 hours each.

## 5. Connections between the two tracks (assessed, not overclaimed)

- Both tracks ask which linear quotients of F_q^n can still tell states apart after an adversary or a
  representation has merged some of them. In the nested track the queries are memberships in subspaces of a flag; in
  this track the obligations are quotient maps with an image-size budget. The combinatorial core of both is the
  image of a nonlinear set under linear maps: Alon–Füredi-type covering there, \|L(A)\| here.
- Both are governed by large symmetry groups, and both became tractable only after the symmetry was made exact
  (the unitriangular product maps there, S_8 ≅ O_6^+(2) here).
- I found no common theorem. A single invariant across the two would have to explain both the adaptive gap
  (sequential queries) and the static separation (one-shot representation). Nothing computed so far points to one,
  and the two problems have different extremal objects.

## 6. Files

`circuit_audit.py` (sha 43a3359f2026), `circuit_followup.py` (1eeb0e1a1744), `circuit_classical.py` (a019998b6d35),
`sharp_inequality_probe.py` (22fd30ce624f), `size_only_inequality.py` (0c7265662b1b), `exp_form.py` (bf9349895e56),
`three_level_scan.py` (33dd95290088); outputs in `results/circuit_audit/`.
