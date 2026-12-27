# Equality spaces: the seven-atom case at k = 1, and eight atoms

26 December 2026. ChatGPT reports that a denominator-independent enumeration of equality spaces closes the
seven-atom case (2,607 equality spaces, 108 candidate laws, seven modular witnesses). Its package was not attached to
the message, so this note does not audit ChatGPT's reduction or reproduce its counts. It gives an independent
reduction and an independent enumeration, written without seeing ChatGPT's, which reach the same conclusion and a
stronger structural one. Earlier notes are not edited.

Labels as before: **proof**, **computation**, **conjecture**, **refuted**. Everything is about the abstract per-tile
model of ENTROPY_RIGIDITY_AUDIT.md. Abstract feasibility is necessary for an optimal k = 1 protocol and says nothing
about realizability by parity queries.

## 1. The reduction (proof)

Fix n colours. For a set T of triangle types (unordered triples of disjoint nonempty colour sets) let
P_T = {p >= 0, sum p = 1, p(A) = p(B) = p(C) for every (A, B, C) in T}. Write T(p) for the types admissible at p
(equal group weights), and call T *feasible at N* if the integer-incidence system using only the types in T has a
solution with sum b = N.

1. **Monotonicity.** A positive law p is feasible at N iff T(p) is feasible at N. If T is feasible and p > 0 lies
   in P_T, then T is contained in T(p), so p is feasible: one configuration serves every positive point of P_T.
2. **Boundary points stay feasible.** Let p in P_T have zero coordinates, T feasible. Take the configuration of
   step 1. A triangle with a zero-weight group has all three groups of weight 0 (they are equal), so it consists of
   zero-weight colours only: delete it. In every other triangle each group has positive weight, so it keeps a
   positive colour when the zero colours are deleted. The positive colours remain perfect matchings, occurring once
   at every vertex. So the restriction of p to its support is feasible, with no further condition.
3. **Vertices.** Entropy is strictly concave, so on the polytope P_T(p) of a feasible n-atom law p,
   H(p) >= min H over the vertices, with strict inequality unless p is itself a vertex. Each vertex is feasible
   (steps 1 and 2) with at most n atoms. A vertex with full support is a ray: the equations of T(p) restricted to the
   n coordinates have a one-dimensional solution space. Every type of T(v) holds on that line, so the line is the
   *equality space* E(T(v)) = {x : x(A) = x(B) = x(C) for all types of T(v)}, an intersection of type flats.
4. **Seeding by one vertex.** In a feasible configuration the corners at any one vertex of the tile partition the
   colours, each corner the union of two groups of a used type. So the equality space of a feasible ray lies inside
   the equality space of some *vertex configuration*: a partition of the colours into corners c_1, ..., c_m with,
   for each, a type of which c_i is the union of two groups. Since a corner has at least two colours and its type
   needs a third, disjoint group, m >= 2 when n = 7 (partition shapes {5,2}, {4,3}, {3,2,2}).
5. **Necessary conditions at the ray** (all proved earlier): sorted after relabelling, all coordinates positive,
   p1 <= 1/4, and p1 + p2 + 2p3 + p4 <= 1. These cut out a polyhedral cone K.

**Search.** Phase 1 builds the equality spaces of all vertex configurations by adding one corner at a time (the
corner containing the lowest uncovered colour), keeping only spaces that meet K. Phase 2 intersects each with every
further type flat, breadth first, again keeping only spaces that meet K. Every feasible ray r is reached: the chain
from its vertex configuration to E(T(r)) passes only through spaces that contain r, hence meet K. Optionally a space
is discarded when the minimum of H over the polytope (space ∩ closure of K ∩ simplex) is at least log2 6; entropy is
concave, so that minimum is at a vertex of the polytope, and the vertices are enumerated exactly. Each surviving ray
is then decided for every N = 2^d at once by the lattice criterion of ENTROPY_RIGIDITY_AUDIT.md, section 7.

Exactness: spaces are kept as integer bases and compared by exact reduced row echelon form; a space is declared to
miss K only with an exact Farkas certificate (found by linear programming, then solved and checked in rational
arithmetic) or, failing that, by z3; entropies of rays are compared with log2 6 by the integer test
6^M prod a_i^a_i vs M^M.

## 2. Results (computation)

`equality_spaces.py`; outputs in `results/seeds/`.

| n | Search | Start spaces | Equality spaces meeting K | Rays | Rays below log2 6 | Feasible rays (any N = 2^d) | Time |
|---|---|---|---|---|---|---|---|
| 6 | unseeded | | 236 | 4 | 3 | 1: (1,1,1,1,1,1) | 21 s |
| 6 | seeded | 25 | 26 | 3 | 2 | 1: (1,1,1,1,1,1) | 6 s |
| 7 | seeded | 293 | 845 | 42 | 4 | **none** | 252 s |
| 7 | seeded, entropy pruning | 72 | 146 | 29 | 4 (the same) | **none** | 150 s |
| 8 | seeded, entropy pruning | not finished (section 5) | | | | | stopped at 30 min |

Six atoms reproduce rigidity: the only feasible ray is six equal seeds. The unseeded seven-atom search was stopped
after its second level (8,601 spaces, 14 minutes); seeding by a vertex is what makes the search small.

The four seven-atom rays below log2 6 are (4,4,3,2,1,1,1)/16, (5,5,4,2,2,1,1)/20, (6,5,5,3,3,1,1)/24 and
(6,6,4,3,3,1,1)/24 (entropies 2.5778, 2.5610, 2.5750, 2.5629). Each has a rational incidence solution and lattice gcd
G = 6: no integer solution at any power of two. Of all 42 rays, 15 have no rational incidence solution, 10 have no
admissible pattern or vertex type, and 17 have G = 6. No ray is feasible.

## 3. The seven-atom theorem and its structure

**Theorem (proof from section 1, six-seed rigidity, the five-seed theorem, and the computation of section 2).**
For every N = 2^d, every feasible law p with exactly seven positive atoms is a mixture of laws uniform on six of its
seven colours:

  p = sum over S of λ_S u_S, with |S| = 6, λ a probability vector with at least two positive entries,

so p_i = (1 - μ_i)/6 with μ_i = λ of the six-set that misses colour i. Consequently every atom is at most 1/6, and
H(p) > log2 6.

*Proof.* The vertices of P_T(p) are feasible laws with at most seven atoms (section 1). None has seven: it would be a
feasible seven-atom ray, and there is none. None has five or fewer (five-seed theorem). So each vertex is a six-atom
feasible law, hence uniform on its support (rigidity). p has seven atoms, so it is not a vertex, and strict
concavity gives H(p) > log2 6.

The infimum over seven-atom laws is log2 6, approached by mixtures that put almost all weight on one six-set; it is
not attained.

**Cross-check (computation, independent of the enumeration).** Brute force over every seven-atom law with largest atom
at most 1/4 and denominator at most 42 (3,700 laws, no entropy filter) finds 9 feasible laws at N = 8 and 16, for
instance (2,2,2,2,2,1,1)/12 and (7,7,7,7,7,4,3)/42, and every one has all atoms at most 1/6, as the theorem requires
(`results/seeds/seven_atom_structure_check.json`).

## 4. Comparison with ChatGPT's report

ChatGPT reports 2,607 equality spaces, 108 candidate laws and seven modular witnesses. My counts are 845 spaces
(293 seeded starts), 42 rays, 4 below log2 6. The definitions evidently differ: mine count only spaces meeting the
sorted cone K after seeding, and only rays, while ChatGPT's may count spaces before symmetry reduction or before the
cone conditions, and "candidates" may include non-ray laws. The conclusions agree: no feasible seven-atom law has
entropy at most log2 6, for any N = 2^d. The count comparison, the seven witnesses and the five local vertex
configurations wait for the package.

## 5. Eight atoms

The method carries over unchanged (7,770 types instead of 1,701; vertex configurations with two to four corners).
Steps 1 to 4 of section 1 hold for any n, and with the seven-atom theorem the vertices of P_T for an eight-atom law
are six-equal-seed laws or eight-atom rays. So **every feasible eight-atom law is a mixture of six-equal-seed laws and
feasible eight-atom rays**, and the eight-atom case reduces to the finitely many feasible eight-atom rays below
log2 6.

The run did not finish here. Phase 1 completed two levels in 27 minutes (427,913 cone tests, 17,244 spaces discarded
by the entropy bound, 659 start spaces so far, 844 open states) and was stopped before its third level and phase 2
(`results/seeds/equality_spaces_8_partial.log`). No brute-force denominator enumeration was used or is needed. What
would make it fast, in order of expected gain: (a) also impose at each corner type its global constraint
w + p_i <= 1/2, which is valid because the corner types are used, merging states with equal space and coverage by
keeping only the constraints they share; (b) seed with two vertices joined by an edge instead of one; (c) move the
inner loop (child spaces and cone tests) to compiled code. Eight-atom feasible rays do exist, for instance
(3,3,1,1,1,1,1,1)/12 (entropy 2.79), so the eight-atom question is whether any lies below log2 6.

## 6. What the modular obstruction suggests (conjecture)

In every case computed so far (2,175 + 7,175 integer-stage rejections in the bounded search, and every seven-atom
ray with a rational solution) the lattice gcd is 6, never another odd number: integrality fails only modulo 3.
Conjecture: for every law with a rational incidence solution, G is 2 or 6.
If so, abstract feasibility at k = 1 would be decided by a rational system plus a single congruence modulo 3, and
the same holds for any N not divisible by 3.

The structural theorem suggests the support-independent statement. At a fixed N every feasible law is a mixture of
feasible rays (by section 1, applied repeatedly to the vertices of P_T, which have smaller support or are rays). A
mixture of laws with entropy at least log2 6 has entropy at least log2 6, so **H(U) = log2 6 holds exactly when every
feasible ray has entropy at least log2 6**; the seven-atom theorem is this statement for rays with at most seven
atoms. By the vertex bound, at N = 8 it is a statement about rays with at most 113 atoms. Eight-atom feasible rays exist (for instance
(3,3,1,1,1,1,1,1)/12, a vertex of the N = 8 polytope found earlier, with entropy 2.79), so the support-independent
statement is about entropy, not about the absence of rays.

## 7. Analytic classification (not done)

The theorem of section 3 rests on a finite computation. A structural proof would show directly that no seven-atom
ray is feasible. The rays split into three kinds by their obstruction (no pattern or vertex type; no rational
incidence solution; a mod 3 obstruction), which is the natural starting point; I have not attempted the case
analysis, and ChatGPT's five local vertex configurations, which I have not seen, may be the right organization.

## 8. Files

- `equality_spaces.py`: sections 1 and 2 (`--seeded`, `--entropy-prune`). Outputs `results/seeds/equality_spaces_7.json`,
  `equality_spaces_7_entropy.json`; the stopped eight-atom run, `results/seeds/equality_spaces_8_partial.log`.
- `results/seeds/seven_atom_structure_check.json`: the cross-check of section 3.
