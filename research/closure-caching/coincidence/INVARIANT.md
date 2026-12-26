# The protected-confusion profile: an invariant for the recovery–confidentiality phenomena

Status: open research note, 25 December 2026. Builds on CONSOLIDATION.md. The theorems in §2 are proved here for
arbitrary finite systems; §3 shows that the invariant is not a function of the standard graph invariants, with a
certified pair; §4 says plainly what it does not explain. No claim of a universal law.

## 1. The objects

- V a finite evidence set, |V| = N, uniform prior; m independent blocks X_1, …, X_m.
- G a Δ-regular graph on V: its edges are the protected distinctions.
- F a hereditary family of subsets of V containing all singletons: the posterior supports from which every
  authorized recovery can still be completed (for the circuit, sets meeting at most four cosets of each of the 105
  matching kernels; in the size-cap model, all sets of at most s points).
- An encoder has public memory M and private memory K, arbitrary and jointly distributed with X^m. Zero-error
  recovery means supp(X_i | M, K) ∈ F almost surely, for every i.
- Leakage: for each block and each edge test (reveal a uniformly random edge at X_i), the protected bit is which end
  is X_i, and ℓ is the average conditional mutual information with the observer holding M and X_{−i}. Under the
  uniform prior, ℓ = 1 − (1/(mΔ)) Σ_i E F_G(P(X_i | M, X_{−i})), with F_G(p) = Σ_{edges xy} f(p_x, p_y) and
  f(a, b) = (a+b) h2(a/(a+b)).
- Private rate h = H(K | M)/m.

**The invariant.** R_F(p) = min { I(X; B) : X ~ p, B ∈ F, X ∈ B a.s. } (convex-corner entropy of F), and

  g_{G,F}(r) = sup { F_G(p) : R_F(p) ≤ r },  ĝ_{G,F} = its least concave majorant.

ĝ is nondecreasing and concave on [0, R_F(U)], with ĝ(R_F(U)) ≥ F_G(U) = Δ (U uniform on V). Its two endpoint numbers
are:
- the **confusion capacity** M_F(G) = ĝ(0) = max { F_G(p) : supp p ∈ F };
- the **retention floor** R_F(U).

## 2. Theorems (general)

**Theorem 1 (universal converse).** For every (V, G, F), every m and every zero-error encoder,
ℓ ≥ 1 − ĝ_{G,F}(h)/Δ.

*Proof.* Since P(X_i | M, X_{<i}) = E[P(X_i | M, X_{−i}) | M, X_{<i}] and F_G is concave (f is jointly concave),
E F_G(P(X_i|M, X_{−i})) ≤ E F_G(P(X_i|M, X_{<i})). Fix (M, X_{<i}) = (μ, x). The set B = supp(X_i | μ, K, x) lies
inside supp(X_i | μ, K) ∈ F, so B ∈ F (F hereditary); B is a function of K given (μ, x) and contains X_i. By the
definition of R_F and data processing, R_F(P(X_i | μ, x)) ≤ I(X_i; B | μ, x) ≤ I(X_i; K | μ, x). Hence
F_G(P(X_i|μ,x)) ≤ ĝ(I(X_i; K | μ, x)). Average with Jensen (ĝ concave, nondecreasing), sum over i with Jensen again,
and use the chain rule Σ_i I(X_i; K | M, X_{<i}) = I(X; K | M) ≤ H(K | M) = mh:
mΔ(1 − ℓ) ≤ m ĝ(h). ∎

For the circuit, the sharp inequality F_G ≤ 7 + 7R_8 gives ĝ(h) = 7 + 7h on [0, 3], and Theorem 1 is the archive's
finite-m theorem. The proof uses nothing about the circuit.

**Theorem 2 (exactness without private memory under a regular group action).** If a group Γ acts regularly on V and
preserves G and F (e.g. G a Cayley graph and F the size-cap family), then for every m the optimal leakage with
h = 0 is exactly 1 − M_F(G)/Δ.

*Proof.* Converse: Theorem 1 with ĝ(0) = g(0) = M_F (a concave majorant at the left endpoint takes the value there,
and R_F(p) = 0 iff supp p ∈ F). Achievability: take p* attaining M_F and, independently for each block,
P(M_i = t | X_i = x) = p*(t^{−1}x). This is a channel because t ↦ t^{−1}x is a bijection, M_i is uniform, and the
posterior given M_i = t is the translate of p*, which has support in F and the same F_G. ∎

**Theorem 3 (retention floor; linear versus nonlinear).** Every zero-error encoder satisfies
I(X; M, K) ≥ m R_F(U). If the encoder is linear (posterior supports are cosets of subspaces), the floor is
R_{F_lin}(U) with F_lin the cosets in F.

*Proof.* Theorem 1's chain step with M trivial and K = (M, K). For linear encoders the support B is a coset in F. ∎

For the circuit R_F(U) = 3 (size cap 8, attained by the tiling) and R_{F_lin}(U) = 4 (no 3-dimensional coset is
feasible, since no linear encoder supports all 105 obligations, and every 2-dimensional coset is): the 1-bit
nonlinear advantage per block is the difference of two endpoints of the profile.

**Theorem 4 (price of perfect joint confidentiality).** If G is connected and ℓ = 0, then h ≥ R_F(U).
If V is partitioned by sets of F of equal size s, a private label of the part attains ℓ = 0 with h = log2(N/s).

*Proof.* f(a, b) ≤ a + b with equality iff a = b, so F_G(p) ≤ Δ with equality iff p is constant along every edge,
i.e. uniform (G connected). ℓ = 0 forces F_G(P(X_i | M, X_{−i})) = Δ a.s., so these posteriors are uniform, hence so
are P(X_i | M, X_{<i}); the chain step of Theorem 1 then gives mR_F(U) ≤ I(X; K | M) ≤ mh. Attainment: M empty,
K the part label. ∎

This is a Shannon-type perfect-secrecy statement (key entropy at least what the decoder needs), here with the
recovery-feasibility family in the role of the message. For the circuit it is the archive's "exactly three private
bits restore composition".

**Corollary 5 (why single-query privacy does not compose).** Each edge test alone can be passed at h = 0 whenever
some feasible support contains both ends with equal mass. All tests jointly need ĝ(h) = Δ, which requires
h ≥ R_F(U) > 0 unless V ∈ F. Per-query privacy constrains one edge at a time; the profile constrains their sum.

## 3. The invariant is not a function of the standard invariants

**Proposition 6 (certified).** Let G1 = Cay(Z24, ±{1, 3, 10, 11}) and G2 = Cay(Z24, ±{1, 2, 3, 11}), size cap s = 5.
1. **Shared invariants.** Both are 8-regular on 24 vertices, with the same adjacency spectrum
   {8, 4², 3², 1², 0⁴, −1⁶, −2⁴, −3², −4}. Both have clique number 4, independence number 6 and Lovász ϑ = 6.
2. **Consequences of the shared invariants.** Both therefore have the same Motzkin–Straus Lagrangian (1 − 1/ω)/2,
   the same Körner graph entropies of G and its complement under the uniform law (log2 χ_f with χ_f = N/α and N/ω
   for vertex-transitive graphs), and the same Hoffman, Delsarte and spectral confusion bounds.
3. **The invariant differs.** M_5(G1) ≤ 3.291145 < 3.632282 ≤ M_5(G2), so by Theorem 2 the exact zero-private-state
   leakage floors differ: at least 0.588607 for G1 and at most 0.545965 for G2, for every m.

*Proof of 3.* F_H is concave and nondecreasing under adding edges, so M_5(G) is the largest F* over 5-vertex
subgraphs. Exhaustive count: every 5-set of G1 spans at most 8 edges; G2 has a 5-set spanning 9 (K5 minus an
edge). The two 8-edge types are K5 minus two disjoint edges (F* ≤ 3.224151) and K5 minus a 2-path
(F* ≤ 3.291145); K5 minus an edge has F* ≥ 3.632282. Upper bounds are Frank–Wolfe duality gaps of a concave
program (gap below 5e−8); lower bounds are attained values. The floating-point margin is 0.34. ∎

(`invariant_search.py`, `certify_separation.py`. Seven such classes were found among 4,197 connected Cayley
graphs of degree 6 or 8 on the three abelian groups of order 24; none on orders 16, 25, 27. The spectrum listed
above is the run's output for this class, in `results/invariant_search_24.json`.)

**Why the classical invariants miss it.** The quadratic Lagrangian is maximized on cliques (Motzkin–Straus), so it
sees only ω. The entropic edge functional is not: on 5 points, K5 minus an edge (3.632) beats every 4-clique (3.000).
Confusion capacity measures how much protected structure a feasible support can hold, and dense non-clique supports
hold more than cliques. That is information about the s-vertex subgraph densities of G, which spectrum, ω, α and
ϑ do not fix.

Nearest prior work found:
- entropic reformulations of the Turán and Lagrangian theory relate an entropic quantity to the Lagrangian and the
  spectral radius (Chao and Yu, arXiv 2412.08075, read in summary only);
- Rényi-type confusion functionals are bounded via Motzkin–Straus and compared with Körner entropy (Birthday problem
  and zero-error list codes, arXiv 1802.04719, read in summary only).

Neither treats this bounded-support Jensen–Shannon edge functional, as far as these summaries show. A full priority
check is still needed.

## 4. What the invariant explains, and what it does not

| Phenomenon | Explained by |
|---|---|
| 3-bit retention floor; 1-bit nonlinear advantage | Theorem 3: R_F(U) = 3 versus R_{F_lin}(U) = 4 |
| frontier ℓ*(h) = 3/4 − h/4 for the circuit | Theorem 1 with ĝ linear (sharp inequality) |
| exactly 3 private bits restore composition | Theorem 4 |
| single-query privacy does not compose | Corollary 5 |
| rigidity (only translates of A attain equality) | equality cases of ĝ(0) = M_F |
| rook versus Shrikhande; G1 versus G2 | Theorem 2 and Proposition 6: M_F is not spectral or clique-determined |
| small-error log correction | the local shape of the profile with an error relaxation of F (archive, not re-derived here) |
| nested-cell adaptive gaps (L, R, F; mixed queries) | **not explained**: the nested value is sequential and is not a function of static residual signatures (CERTIFICATES §3). The profile is a one-shot quantity. |

So the profile is one invariant for one track, proved general for that track and shown not to reduce to standard
graph invariants. I found no invariant spanning both tracks and do not claim one.

## 5. Files

`invariant_search.py` (f0978e1b3424, order 24 run), `certify_separation.py` (a07c5648313a); outputs
`results/invariant_search.json` (order 16), `results/invariant_search_{24,25,27}.json`, `results/certify_separation.json`.
