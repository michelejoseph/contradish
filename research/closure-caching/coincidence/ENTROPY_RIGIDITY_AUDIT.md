# Audit: six-seed rigidity, local optimality of six equal seeds, and the seven-atom search (k = 1)

26 December 2026. Audits two results ChatGPT sent after ENTROPY_GROUP_AUDIT.md: (1) six-seed rigidity, the forbidden
neighbourhoods of (4,4,3,2,2,1)/16 and (3,3,2,2,1,1)/12, the integer-incidence characterization, the finite reduction
and the bounded-numerator lemma; (2) strict local entropy optimality of six equal seeds, and an exact seven-atom search.
Earlier notes are not edited.

Labels: **proof** (a written argument checked line by line), **computation** (exact, or certified), **conjecture**,
**refuted**. Every statement here is about the abstract fixed-tile triangle model (below) unless it says otherwise.
Feasibility in that model is necessary for an optimal k = 1 protocol, not sufficient: nothing here shows that a law
is realized by parity queries.

The model, as in the earlier notes: on one tile of N = 2^d points, each seed (colour) of weight p_i is a perfect
matching; every edge of every seed lies in exactly one transcript; each transcript is a triangle {a, b, c} whose three
edges carry disjoint nonempty groups of seeds of a common weight w; a seed contributes at most one edge to a
transcript. Consequences used throughout: each colour occurs exactly once at every vertex, the corners at a vertex
partition the colours, p_i <= 1/4, and the global constraint w + p <= 1/2 for every participating seed.

## 0. Summary

| Item | Source | Verdict |
|---|---|---|
| Six-seed rigidity: six positive atoms must be equal, for every N = 2^d | ChatGPT | **proof valid** (every case checked); confirmed by computation for every six-atom law with denominator up to 120 |
| Forbidden neighbourhoods: TV(p, (4,4,3,2,2,1)/16) >= 1/32 and TV(p, (3,3,2,2,1,1)/12) >= 1/24 for every feasible law, any tail | ChatGPT | **proof valid** |
| Integer-incidence characterization (necessary and sufficient for the abstract model at a given N) | ChatGPT | **proof valid**; implemented independently and checked by building explicit models |
| Finite reduction: 136,080 compressed strategies at N = 8; minimum attained at a rational vertex with at most 113 atoms | ChatGPT | **proof valid**; the polytope itself was in section 6.5 of the manuscript already, the vertex consequence is new |
| Bounded numerators: entries <= 55 (j = 6), <= 216 (j = 7) | ChatGPT | **valid**; sharpened here to entries <= 48 and 160, and total denominator <= 160 and 576 (section 4) |
| Local optimality: TV(p, u) <= 1/32 implies H(p) >= log2 6, equality only at u, any countable support, every N = 2^d with d >= 3 | ChatGPT | **proof valid**; constants and the diameter lemma checked by computation |
| Seven-atom search, M <= 80, N = 8: zero feasible laws below log2 6 | ChatGPT | **reproduced** (same 162,329 and 17,513 candidates); extended to M <= 160 and decided for every N = 2^d (section 6) |
| Robust exclusion lemma for any six-atom reference law, decided for all N = 2^d at once | Claude | proof (section 7); generalizes ChatGPT's two neighbourhoods and reproduces both |
| Seed entropy H >= 2.48 (was 2.45914) | Claude | **computation**: the certificate with the three exclusion balls and one robust ball (section 7) |

## 1. Six-seed rigidity (proof valid)

Six positive weights, largest p > 1/6 with multiplicity a. Checked step by step:
- No triangle uses all six colours: then w = 1/3 and w + p > 1/2. So each triangle uses at most five colours and has
  a singleton group, hence w <= p; a triangle holding a largest seed has w >= p, so w = p, the largest seed is alone
  in its group, and a group without a largest seed holds at least two smaller atoms. (p <= 1/4 is used below.)
- **a = 1.** The other two groups use four of the five smaller atoms; the fifth weighs 1 - 3p >= p. Contradiction.
- **a = 5.** One smaller atom cannot form a group, so every largest-seed triangle uses three largest seeds:
  3 | 5N/2, false.
- **a = 4.** Types: three largest, or two largest and {s1, s2} with s1 + s2 = p (so p = 1/5). Without the second
  type, 3 | 2N. With it, s1 and s2 occur only together (two colours cannot make three groups), so they have identical
  matchings; merged, five colours of weight 1/5, each triangle using three: 3 | 5N/2.
- **a = 3.** Types: three largest, or two largest and one group of at least two smaller atoms. At a vertex the three
  largest occurrences are 2 (centre or three-largest corner) or 1 (side corner) per corner, so the number of side
  incidences is odd; each uses two or more of the three smaller colours, so it is exactly 1. Then N/2 two-largest
  triangles with distinct centres, and the other N/2 vertices are partitioned into three-largest triangles: 3 | N/2.
  The case p = 1/4 (a group of all three smaller atoms) is covered, since a side incidence still uses at least two.
- **a = 2.** Largest-seed types: A (two largest, one pair of smaller atoms), B (one largest, two pairs; forces
  p = 1/4). A group of three smaller atoms leaves a smaller atom of weight 1 - 3p >= p; four would need p = 1/3.
  Without smaller-only triangles, 2A + B = N and 2A + 4B = 2N give 3B = N. A smaller-only triangle is D (three
  equal singletons) or E (two equal singletons z and a pair u + v = z; these are the only splits of four atoms into
  three equal groups, since u = v as singletons would need 2z = u < z).
  - D with p = 1/4: either equation forces all four smaller weights to 1/8, E is then impossible, and
    2A + B = N, 2A + 4B + 3D = 2N give 3D = 6A - 2N, false mod 3.
  - D with p < 1/4: B is impossible. If 2x = p (then y != x, else p = 1/4), y lies in no A, D or E triangle. Otherwise
    every A pair is {x, y}; y occurs in A triangles only, always on the edge joining the two side corners, so every
    vertex has exactly one A side incidence, and its second largest occurrence cannot be supplied.
  - E (no D): 3z = 1 - 2p; 2z = p would give p = 2/7, and u + v = z < p; so the pairs of weight p are z + u and z + v.
    For p < 1/4 only one, say z + u, occurs; v then occurs only in E triangles beside u, so u is used up at every
    vertex and no A side corner exists. For p = 1/4 the law is (1/4,1/4,1/6,1/6,1/12,1/12); A and B corners hold equally
    many medium and small colours, the E corner between the two medium edges holds two medium and no small ones, no
    other E corner fits at that vertex, so its two small colours cannot be placed.

Every multiplicity is covered, so six atoms must be equal. **Computation:** with my own integer-incidence code
(section 3), every primitive six-atom law with largest atom at most 1/4 and denominator up to 120 (281,648 laws, no
entropy filter, no lemma pruning) was tested at N = 8, 16 and 32: the only feasible one is uniform.

## 2. Forbidden neighbourhoods (proof valid)

For a reference law q with masses in (1/D)Z, D even, and TV(p, q) < 1/(2D):
- A group's actual weight and the reference weight of its tracked part differ by at most TV (a difference p(S) - q(S)
  for one set S), so the three reference weights differ by less than 1/D and are equal; a group without tracked
  colours would force all three to 0, so every triangle with a tracked colour projects onto a valid pattern.
- A reference violation of w + q_i <= 1/2 is at least 1/D (1/2 is in (1/D)Z because D is even); w_q - w and q_i - p_i
  together are one difference p(S) - q(S) when i is outside the group used, so less than 1/D in total.
- q_A = (4,4,3,2,2,1)/16: the only patterns are three of the bundles {1}, {2}, {3, 6}, {4, 5}; bundles are
  inseparable, so 3 | 2N. q_B = (3,3,2,2,1,1)/12: 4 A, 4 B and 1 E pattern; the medium-small balance excludes E even
  with untracked colours (an untracked-only corner holds no tracked colour); then 2A + B = N and A + 2B = N give
  3A = N.

My implementation finds 4 admissible patterns for q_A and 11 for q_B before the global constraint (8 after the
vertex-compatibility pruning), and both laws are integer-infeasible at N = 8, 16, 32 and 64. ChatGPT's 9 for q_B
uses the global constraint as a filter; the extra ones are excluded either way.

## 3. Integer-incidence characterization (proof valid; independent implementation)

Necessity is incidence counting. Sufficiency: two corners of one triangle share a nonempty group and the slots at a
vertex are disjoint, so a bijective matching of corners to slots of the same mask never puts two corners of a
triangle at one vertex; every colour occurs once at every vertex, so its edges form a perfect matching; equal group
weights make each posterior uniform. Checked.

`seven_atom_search.py` (mine, written without ChatGPT's checker): admissible types are all unordered triples of
disjoint nonempty colour sets with equal sums (350 for six colours, 1,701 for seven, as ChatGPT counts); the global
constraint is **not** used as a filter, so that rejections do not depend on it; corner masks and vertex partitions are
pruned to a fixed point; then the incidence system is solved exactly by z3 (5.5.0), first over the rationals with
sum b = 1 (an empty rational system rules the law out for every N) and then over the integers for each N. Each
feasible answer can be turned into an explicit model and checked (done for six equal seeds at N = 8 and 16: every
colour a perfect matching, every triangle on three distinct vertices).

## 4. Finite reduction and bounded numerators

**Finite reduction (proof valid).** Triangles on the same three points can be merged (a matching has at most one edge
inside a triple); a seed then is a perfect matching with a third vertex per pair, (N-1)!! (N-2)^(N/2) = 136,080
strategies at N = 8; merging identical strategies lowers entropy; the feasible laws are exactly the points of the
polytope cut out by two equalities per triple and normalization; entropy is concave, so the minimum is attained at a
vertex, which has at most 1 + 2·C(N,3) = 113 atoms and rational weights. The polytope and its 136,080 behaviours are
already in section 6.5 of the manuscript (`seed_polytope_k1.py`); the new point is the attained, rational, bounded-
support minimum, which removes the countable-support issue for the abstract model at each fixed N.

**Bounded numerators (valid; sharpened).** At a vertex with j atoms the restricted equality matrix B is
(j - 1) × j of rank j - 1 with rows e_G - e_G' in {-1, 0, 1}. Its kernel is the vector of signed maximal minors c,
and all c_i have one sign because the vertex is positive.
- ChatGPT's Hadamard bound gives |c_i| <= (j-1)^((j-1)/2): 55 and 216.
- |det| is multilinear in each entry, so its maximum over entries in [-1, 1] is attained at entries ±1; the maximal
  ±1 determinants of orders 5, 6 and 7 are 48, 160 and 576 (Ehlich and Zeller; OEIS A003433). So |c_i| <= 48 for
  j = 6 and <= 160 for j = 7.
- **Total denominator (Claude).** Expanding det([1; B]) along its first row gives sum_i c_i, and the c_i have one
  sign, so M = sum_i |c_i| = |det([1; B])|, a j × j determinant with entries in [-1, 1]. Hence **M <= 160 for six
  atoms and M <= 576 for seven** (before division by the gcd, which only lowers it).

So a seven-atom counterexample, if one exists at some N, implies one that is a vertex with seven atoms whose weights
are a_i / M with M <= 576 and every a_i <= 160 (the face spanned by its strategies has its entropy minimum at a vertex
with at most seven atoms; six or fewer is excluded by rigidity and the five-seed theorem). This makes the seven-atom
problem a finite search over M <= 576, independent of N. It is not finished (section 6).

## 5. Local optimality (proof valid)

Hypotheses δ = 1 - (p1 + ... + p6) <= 1/32, p6 > δ, 2 p6 > p1 + δ. Checked:
- Every group of a tracked triangle weighs w >= p6 > δ, so holds a tracked atom; a group with exactly one tracked atom
  weighs at most p1 + δ < 2 p6, so then no group holds two. Hence each tracked triangle has two tracked atoms in every
  group (A) or one in every group (B).
- Case A: w >= (1 - δ)/3 and w + p1 <= 1/2 give p1 <= 1/6 + δ/3; with q = p/(1 - δ), x_i = q_i - 1/6 <= a =
  δ/(2(1 - δ)) and >= -5a; (a - x_i)(x_i + 5a) >= 0 summed gives sum x_i^2 <= 30 a^2; D(q || u) <= chi^2 = 6 sum x_i^2
  <= 45 δ^2/(1 - δ)^2.
- Case B: colours in one triangle differ by at most δ (their groups' untracked parts total at most δ). A component C
  of the co-occurrence graph satisfies 3 | |C| N/2, so 3 | |C|; a component of three colours would give each vertex
  three occurrences in corners of two: impossible. So one component; every edge lies in a triangle, so the diameter
  is at most 3 (proof checked; also **computation**: all 32,768 graphs on six labelled vertices, 5,133 of them
  connected with every edge in a triangle, maximum diameter 3). Range <= 3δ, variance bound sum <= 6R^2/4, D <= 81
  δ^2/(1 - δ)^2.
- H(p) >= h2(δ) + (1 - δ) H(q) and -ln(1 - δ) >= δ give the stated bracket, decreasing on (0, 1/32]; at δ = 1/32 it
  is ln(16/3) + 31/32 - 81/31 = 0.0298232... (computed to 20 digits; ChatGPT's certified rational lower bound
  0.02981247 is below it). The bracket stays positive up to δ = 0.031500..., so 1/32 is close to what this proof gives.
- TV(p, u) <= 1/32 implies δ <= 1/32, p6 >= 1/6 - 1/32 and p1 <= 1/6 + 1/32, hence both hypotheses (26/96 > 22/96).

## 6. Seven-atom search (computation)

All primitive sorted seven-atom laws with largest atom at most 1/4 and entropy below log2 6 (exact test
6^M prod a_i^a_i > M^M), tested with my code of section 3 (`seven_atom_search.py`, output
`results/seeds/seven_atom_search.json`):

| Range | Pruning | Candidates | Below log2 6 | No admissible triangle | No vertex partition | Incidence inconsistent | Feasible |
|---|---|---|---|---|---|---|---|
| M <= 80, N = 8, 16, 32 | none | 162,329 | 46,585 | 13,476 | 30,934 | 2,175 | 0 |
| M <= 80, N = 8, 16, 32 | top three | 130,954 | 17,513 | 5,220 | 11,792 | 501 | 0 |
| M <= 160, N = 8, 16 | top three | 10,224,676 | 1,649,513 | 1,146,646 | 495,692 | 7,175 | 0 |

ChatGPT's counts (162,329 candidates, 17,513 after the top-three bound) are reproduced exactly. The split between
the three rejection stages differs from ChatGPT's (5,796 / 11,188 / 529) because I do not use the global constraint
as a filter; the totals agree. No law failed at the rational stage: every law rejected at the last stage has a
rational solution and no integer one at the listed N.

Scope: N = 8 and 16 (and 32 for M <= 80) only; a law excluded at N = 16 is excluded at 8 (solutions scale up), not
conversely. Every law rejected at the integer stage was then decided for all N = 2^d by the lemma of section 7 applied
with TV = 0 (`results/seeds/seven_atom_all_powers.json`): all 2,175 (M <= 80, no pruning) and all 7,175 (M <= 160)
have G = 6, so none is feasible at any power of two. Laws rejected at the earlier stages do not depend on N. So: **no
seven-atom law with entropy below log2 6 and denominator at most 160 is feasible, for any N = 2^d.** Every
integer-stage rejection in this range is a divisibility-by-3 obstruction. By section 4 a complete seven-atom theorem
needs M <= 576; the search reaches M = 160. Also checked: every
six-atom law with M <= 120 (281,648 laws, no pruning), feasible only when uniform, at N = 8, 16, 32.

## 7. Robust exclusion balls and the certificate

**Lemma (Claude; generalizes section 2).** Let q be a law on six positive colours with masses in (1/D)Z, D even. Call
a pattern admissible at q if it is three disjoint nonempty colour sets of equal q-mass w_q with w_q + q_i <= 1/2 for
every participating colour. If a feasible law p (any tail) has TV(p, q) < 1/(2D), the argument of section 2 shows that
every triangle holding a tracked colour projects onto an admissible pattern, that the tracked part of each of its
corners is a corner of that pattern, and that the tracked parts of the corners at a vertex partition the six colours.
Counting gives a solution of q's integer-incidence system restricted to admissible patterns, with sum b = N. So if that
system has no solution, no feasible law at N lies within total variation 1/(2D) of q.

**All N = 2^d at once.** The solutions are the integer points of a rational cone C. On the span V of C (the
equations, with the variables that are zero on all of C removed; found exactly with z3), C has nonempty interior, so
its integer points generate the lattice V ∩ Z^n, and the values of sum b form a semigroup whose group is G Z, with G
the gcd of sum b over an integer basis of that lattice (computed by unimodular column reduction). If C = {0}, or G has
an odd prime factor, no power of two is attained; if G is a power of two, every large power of two is.

`robust_balls.py` (output `results/seeds/robust_balls.json`) reproduces both of ChatGPT's neighbourhoods this way:
(4,4,3,2,2,1)/16 has 4 admissible patterns and G = 6; (3,3,2,2,1,1)/12 has 9 (ChatGPT's count) and G = 6; both are
integer-infeasible at N = 8, 16, 32, 64. Control: six equal seeds have G = 2 and are feasible.

**The certificate.** `k1_group_certificate.py` gains the flag `tv`: for sorted p1..p6 and tail t the least L1
distance to a sorted six-atom q over all labellings is sum |p_i - q_i| + t, so TV >= r is a disjunction of 64
half-spaces sum s_i(p_i - q_i) + t >= 2r. The three exclusions are TV(p, u) >= 1/32 (the local theorem: inside, H >=
log2 6, above every target used), TV(p, q_A) >= 1/32 and TV(p, q_B) >= 1/24.

| Flags | Target | Result | Nodes | Time |
|---|---|---|---|---|
| global merge (previous round) | 2.45914 | certified | 2,504 | 29 s |
| global merge tv | 2.45914 | certified | 2,504 | 29 s |
| global merge tv | 2.47 | not certified: surviving point (4,4,3,3,2,1)/17, H = 2.46924078 | 8,856 | 217 s |
| global merge tv | 2.4692 | **certified** | 8,856 | 209 s |

So **H(U) >= 2.4692** at k = 1, for every N = 2^d (computation; every disjunction used is a proved necessary
condition). Only the q_B exclusion was used in branching (43 times).

The new obstacle (4,4,3,3,2,1)/17 is infeasible by rigidity (six atoms, not equal); robustly, it has 3 admissible
patterns and no vertex partition, so the lemma excludes TV < 1/68 around it for every N. `k1_iterate.py` adds such
balls automatically (flag `balls`, file `k1_balls.json`) and reruns. At target 2.48: round 0 leaves only
(4,4,3,3,2,1)/17 (265 s); with its ball, round 1 **certifies 2.48** (31,984 nodes, 619 s;
`results/seeds/k1_iterate_248over100.json`).

So **H(U) >= 2.48** at k = 1, for every N = 2^d (computation). The gap to log2 6 is 0.1050 bits. A run at 2.50 did
not finish its first round in 16 minutes and was stopped; the branch and bound grows with each 64-way disjunction, and
a better encoding of the balls (one L1 constraint per node, split only where needed) is the obvious next step.

## 8. What is and is not established

- Proved (abstract model, every N = 2^d): fewer than six atoms impossible; six atoms only if uniform; any law within
  total variation 1/32 of six equal seeds has entropy at least log2 6, with equality only there; no feasible law
  within 1/32 of (4,4,3,2,2,1)/16 or within 1/24 of (3,3,2,2,1,1)/12.
- Proved (abstract model, each fixed N): the entropy minimum is attained, at a rational law with at most 1 + 2 C(N,3)
  atoms; a seven-atom counterexample would give one with denominator at most 576.
- Computed: no seven-atom law below log2 6 with denominator at most 160 is feasible, for any N = 2^d (section 6);
  H(U) >= 2.48 (section 7).
- Not established: the global optimum (conjecture: log2 6); the full seven-atom case; anything about realizability by
  parity queries; any priority claim.

## 9. Files

- `seven_atom_search.py`: sections 1 to 3 and 6. Output `results/seeds/seven_atom_search.json`.
- `local_theorem_checks.py`: section 5. Output `results/seeds/local_theorem_checks.json`.
- `k1_group_certificate.py`: new flags `tv` and `balls` (section 7). Outputs `results/seeds/k1_group_certificate_*_tv.json`.
- `robust_balls.py`: the lemma of section 7. Output `results/seeds/robust_balls.json`; with TV = 0 on the seven-atom
  rejections, `results/seeds/seven_atom_all_powers.json`.
- `k1_iterate.py`, `k1_balls.json`: the iteration and the ball it used. Output `results/seeds/k1_iterate_248over100.json`.
