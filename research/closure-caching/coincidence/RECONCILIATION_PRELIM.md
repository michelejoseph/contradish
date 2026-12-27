# Reconciliation with ChatGPT's seven later packages: what can be checked before the packages arrive

26 December 2026. The summary of seven ChatGPT packages arrived as text; the ZIP itself did not (it was not attached,
and it is not in Downloads). This note records what I could check from the summary and from the repository. The
audit of the packages, above all the global k = 1 certificate, is not done. Earlier notes are not edited.

## 1. Arithmetic rigidity: 1/(2r) lies in L = sum_i Z p_i (proof, Claude, independent of ChatGPT's)

Setting: one tile of N = 2^d histories; every transcript t has a uniform posterior on r histories (r odd); at a
history v in t its likelihood l_t is the total mass of the seeds active at (t, v), so l_t lies in L; every seed is
active at an even number of the r histories of each transcript (even incidence; r = 3 and pairs at k = 1).

- At every history v the transcripts through v exhaust the seeds: sum over t through v of l_t = 1.
- Summing r l_t over the r histories of t counts each active seed an even number of times: r l_t lies in 2L.
  Since r is odd, l_t = r l_t - (r - 1) l_t lies in 2L; write l_t = 2 x_t with x_t in L.
- At a history: sum of x_t = 1/2, so 1/2 is in L. Over the tile: sum_t r l_t = N, so sum_t x_t = N/(2r) =
  2^(d-1)/r is in L; with 1 in L and gcd(2^(d-1), r) = 1, 1/r is in L.
- 1/2 and 1/r in L with r odd give 1/(2r) in L (a r + 2 b = 1 has integer solutions).

So every rational feasible law has its primitive denominator divisible by 2r; at k = 1 (r = 3) by 6, and no dyadic law
is feasible. This agrees with ChatGPT's stated theorem (I have not seen its proof). Consistency check: every feasible
law found in my searches has denominator divisible by 6 (six equal seeds; (2,2,2,2,2,1,1)/12; (3,3,3,3,3,2,1)/18;
(7,7,7,7,7,4,3)/42; (3,3,1,1,1,1,1,1)/12), and seven equal seeds are infeasible.

## 2. Already in the manuscript

- **The omission bound and the infinite family.** "Every seed atom is at most (N - r)/r" and "H_min = log2(N/b - 1)
  at k = N - b - 2, attained only by uniform laws, including k = 4 at N = 8" are Theorems 4 and 5 of the manuscript
  (attributed to ChatGPT and audited by Claude, 25 December). The summary's "new sharp infinite-family theorem" is
  the same result; it should not be reported as new.
- **Independent seed versus conditional choice at k = 3.** The manuscript already separates the two:
  E_x H(C | X = x) = 2.422 bits for the direction design, and least complete-seed entropy 2.922 bits, attained by
  (1/5, 1/5, 1/10 × 6), the same law as ChatGPT's (2,2,1,1,1,1,1,1)/10. So the 2.422 figure was never an
  independent-seed claim, and the independent-seed bounds at k = 3 stated in the summary (2.40 <= H_min <= 2.922)
  are consistent with the manuscript.

## 3. The dyadic feasibility criterion is prior art

My test "decided for every N = 2^d at once" (ENTROPY_RIGIDITY_AUDIT.md, section 7: the lattice gcd G of sum b over the
integer solutions on the span of the cone) and ChatGPT's dyadic procedure are both applications of a known fact: a
rational polyhedron contains a dyadic point iff its affine hull does, a special case of Theorem 2.4 in the arXiv
version of [Abdi, Cornuéjols, Guenin and Tunçel 2025](https://doi.org/10.1007/s10107-024-02146-4) (not read in full),
which attributes it to the authors' earlier work. The generic criterion is theirs; only its use for the
triangle-incidence systems is ours.

## 4. ChatGPT's counterexample to the union-mask test

(3,3,2,1,1,1,1)/12: my code finds a rational incidence solution, 23 admissible patterns, 15 vertex types, and lattice
gcd G = 6, so it is infeasible at every power of two, as ChatGPT says. The complete test (rational system plus the
lattice condition) decides it; the union-mask congruence alone does not. This is consistent with the conjecture in
EQUALITY_SPACES.md, section 6 (G is 2 or 6 whenever a rational solution exists).

## 5. Reconciling the seven-atom counts

ChatGPT's 108 candidates include vertices where an upper inequality is active (p_i = 1/4, or w + p_i = 1/2), so they
are not all equality-space rays; mine (42 rays) are exactly the full-support vertices of P_T. Both reductions are
valid: mine uses only the equalities of the used types, whose polytope's vertices are rays or boundary points
(EQUALITY_SPACES.md, section 1); ChatGPT's adds proved inequalities as facets and so has more vertices. A
line-by-line comparison needs the package.

## 6. Waiting for the packages

The global k = 1 certificate (package 05), the eight- and nine-atom enumerations, the local rank theorem, the
double-cap decomposition, the k = 3 five-history results and the 2.40-bit certificate are not audited here.
