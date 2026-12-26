# Audit: k = 1 seed entropy (counting, merging, triangle-group and global constraints), finite randomness, divisibility

25 December 2026, late evening. Audits ChatGPT's results of this evening: the 2.42769, 39/16 and 49/20 bounds on the
least seed entropy at k = 1, the seed-count divisibility theorem and the 18- and 54-seed results under partial
disclosure, the ternary saturation thresholds for every disclosure order, the finite-seed robustness theorem, and the
one-fair-bit theorem at k = 1. Earlier notes (ENTROPY_DISCLOSURE_AUDIT.md and before) are not edited; this note
supersedes the k = 1 entropy statements made there.

Labels: **proof** (a written argument checked line by line), **computation** (an exact or certified computation),
**conjecture**, **refuted**.

## 0. Summary

| Item | Source | Verdict |
|---|---|---|
| Top-three counting obstruction p1+p2+2p3+p4 <= 1 | ChatGPT | proof valid; it excludes the extremal vector (1/4,1/4,1/4,1/12,1/12,1/12) of my triple-merging bound, so 2 + (1/4) log2 3 is superseded |
| Merging obstruction for seeds 4, 5 (six inequalities) | ChatGPT | proof valid |
| Largest-atom obstruction (five inequalities) | ChatGPT | proof valid |
| H >= 2.42769 (certificate) | ChatGPT | reproduced independently: same minimum, same extremal (1/4,1/4,1/6,1/6,1/8,1/24) |
| Triangle-group relaxation | ChatGPT | valid necessary condition |
| H >= 39/16 | ChatGPT | reproduced independently (6 s) |
| Global transcript constraint w + p <= 1/2 | ChatGPT | proof valid |
| Top-four bound S4 <= 5/6 | ChatGPT | valid; a linear consequence of the top-three bound and p1, p2 <= 1/4 |
| H >= 49/20 | ChatGPT | reproduced independently |
| Group relaxation on all six atoms: H >= 2.45281 | Claude | computation; the relaxation's minimum is attained at (4,4,3,2,2,1)/16, H = 11/4 - (3/16) log2 3 = 2.4528195... |
| (4,4,3,2,2,1)/16 is infeasible | Claude | proof (a block-merging argument using the global constraint); also infeasible by the 0/1 program of the previous round |
| Automatic merging lemma; H >= 2.45914 | Claude | proof of the lemma; certificate by computation |
| (1/4,1/4,1/6,1/6,1/12,1/12) is infeasible | Claude | proof (counting with integrality); also infeasible by the 0/1 program of the previous round |
| Divisibility D^s divides M for equiprobable tapes | ChatGPT | proof valid |
| 18 equiprobable seeds exact for t = 1, 5 <= m <= 7; 54 for t = 2, m = 5 | ChatGPT | valid; arrays and exact leakage checked |
| Ternary saturation for s >= 3 iff m <= s + 1 | ChatGPT | valid; it also follows directly from Bush's bound (levels 3 <= strength s) |
| H(U) >= s log2 3 + (1/3) log2(4/3) for s >= 3, m >= s + 2 | ChatGPT | valid |
| Finite-seed robustness: Delta >= d(r-d)/(4 ln2 N(N-1)M^2), rounding upper bound, Theta(4^-b) | ChatGPT | proof valid; checked exactly at N = 8, k = 4 for 63 values of M |
| Robust partial-disclosure divisibility | ChatGPT | proof valid as a sketch (checked step by step, not computed) |
| One fair bit at k = 1: least leakage 1 - F*/(N-1), F* = (1 + 3 h2(1/3))/2 | ChatGPT | proof valid; attainment verified exactly at N = 8 |

## 1. The lemmas behind 2.42769

Notation as in the 19/8 proof: on one tile each seed is a perfect matching whose pairs are labelled by transcripts;
every transcript's three-point cell (triangle) has three edge groups of common weight w; a seed contributes at most
one pair per transcript; every vertex lies in exactly one pair of each seed; p1 <= 1/4.

**Top-three counting obstruction (proof valid).** Suppose p1+p2+2p3+p4 > 1, i.e. p3 > d4 (the mass beyond four).
Each step checks:
- T = 1-p1-p2-p3 = p4 + d4 < 2 p3, and p3 > 1/6. The second uses p1 + p2 <= 1/2, so p3 + T >= 1/2; the write-up
  leaves this use of p <= 1/4 implicit.
- A triangle holding a large seed (one of the three largest) has w >= p3; two groups without large seeds would need
  2w >= 2p3 > T of tail mass. So it holds a second large seed, in another group (a seed occurs once per transcript).
- No group holds two large seeds (2 p3 > 1/3 >= w).
- With exactly two large seeds, the third group has weight w >= p3 but no large seed; without seed 4 it would weigh at
  most T - p4 = d4 < p3. So it holds seed 4.
- Each vertex has exactly three large-seed pair occurrences. A three-large triangle gives 2 at each vertex; a two-large
  triangle gives 2 at its centre and 1 at each side vertex. So every vertex has an odd number of side incidences;
  each uses seed 4's unique pair at that vertex, so there is exactly one. Hence N/2 two-large triangles with distinct
  centres, and the other N/2 vertices are partitioned into three-large triangles: 3 divides N/2, false for N = 2^d.

Consequence: my bound 2 + (1/4) log2 3 of the previous round had its minimum at (1/4,1/4,1/4,1/12,1/12,1/12), whose
left side is 13/12. That bound and its extremal vector are superseded. The triple-merging lemma itself remains valid
but adds nothing once this obstruction is used.

**Merging obstruction for seeds 4, 5 (proof valid).** Hypotheses (strict): p3 > T - p5; p3 + p4 > 1/3; 3p4 > T;
3(p3+p5) > 1 - p4; 3p5 > T - p4; d5 < 1/8.
- Large-seed triangles hold two or three large seeds in separate groups: 2p3 > T follows from the first hypothesis and
  p5 <= p3; 2p3 > 1/3 from the second and p4 <= p3.
- In a two-large triangle the third group weighs at least p3; without p5 it weighs at most T - p5 < p3, without p4 at
  most T - p4 <= T - p5. So it holds both.
- In a three-large triangle every group holds a large seed, so p4 cannot join (p3 + p4 > 1/3 >= w); if p5 joins, then
  3w >= 3(p3+p5) > 1 - p4, more than the triangle can hold without p4.
- In a triangle with no large seed, 3w <= T; p4 cannot take part (3p4 > T), and without p4, p5 cannot (3p5 > T - p4).
- So seed 4's pairs are all in two-large triangles, always on the same edge as seed 5. Both are perfect matchings, so
  they coincide; merging gives four atoms of total mass 1 - d5 > 7/8, against the top-four bound, which holds in the
  per-tile relaxation by its own counting argument.

**Largest-atom obstruction (proof valid).** Hypotheses (strict): p1 + p5 > 1/3; p3 + d5 < p1; p3 + p5 > p1 + d5;
p2 + p3 > p1 + d5; 2(p4+p5) > p1 + p2 + d5. In a triangle with seed 1, seed 1's group holds no other top-five seed and
p1 <= w <= p1 + d5. A group holding seed 3 together with seed 4 or 5 would weigh more than p1 + d5, so a group without
seeds 1, 2 must hold seeds 4 and 5 (with only one of them, or with seed 3 alone, it weighs at most p3 + d5 < p1). The
write-up cites the second and third hypotheses for this step, correctly. So one group holds seed 2 and not seed 3,
seed 3 is absent, the first two groups weigh 2w <= p1 + p2 + d5, and the third weighs at least p4 + p5: contradiction.

**The 2.42769 certificate (reproduced).** I did not have the bundle; I rebuilt the system in my own formulation
(section 3). With these three lemmas and the earlier ones (J4, J5, M5, my M6), but without the triangle-group
relaxation, the exact minimum is 2.42769427110 at (1/4, 1/4, 1/6, 1/6, 1/8, 1/24), ChatGPT's value and extremal
vector. (This is also the minimum of the CE polytope reproduced in the previous round.)

## 2. The triangle-group relaxation and the global constraint

**Triangle-group relaxation (valid).** For a tracked seed i, some transcript holds one of its pairs. Assign the
other tracked seeds to the three edge groups or to "unused"; with A_g the tracked mass of group g and d the untracked
mass, w >= A_g, 3w <= sum A + d and w <= 1/3. Eliminating w gives exactly ChatGPT's six inequalities. Valid for every
assignment; the union over assignments is a necessary condition.

**Global transcript constraint (valid).** If a seed of probability p has a pair {a, b} in a triangle {a, b, c}, then
c has likelihood 2w for that transcript; under the same seed c lies in another pair, in another transcript (one pair
per transcript), whose groups weigh at least p, so c has likelihood at least 2p there. The likelihoods of c sum to 1:
w + p <= 1/2. This generalizes the argument for p <= 1/4.

**S4 <= 5/6 (valid).** From S4 + p3 <= 1 and p3 >= (S4 - 1/2)/2. It is a linear consequence of constraints already in
my polytope, so it adds nothing there; in ChatGPT's decomposition it sharpens the region III majorizer to
(1/4, 1/4, 1/4, 3/32, 3/32, 1/32, 1/32), which is sorted and dominates every law of that region in partial sums (its
fourth partial sum 27/32 exceeds 5/6, which is allowed). Its entropy, 2.45281953, happens to equal the minimum below.

## 3. Independent certificate (`k1_group_certificate.py`)

Formulation (mine, not ChatGPT's three regions):
- Variables p1 >= ... >= p6 and t = 1 - sum p (all atoms after the sixth). Objective H(p1..p6, t) + k t on the region
  2^k p6 <= t <= 2^(k+1) p6 (k = 0..5), a valid lower bound because the atoms after the sixth are each at most p6. The
  objective is concave, so a polytope's minimum is at a vertex. No separate majorization region is needed.
- Every lemma is a disjunction that holds for every algorithm. The group relaxation is applied to each of the six
  tracked atoms, with all other five tracked.
- Branch and bound: exact vertex enumeration (double description in integer arithmetic, checked against brute-force
  enumeration on three polytopes); a node is certified when every vertex meets the target; otherwise the code branches
  on the first disjunction the lowest vertex violates, pruning exactly (a constraint violated at every vertex is
  violated on the node). A vertex that violates no remaining disjunction is reported as a surviving point.
- Entropy comparisons: 60-digit logarithms (correctly rounded), guard band 1e-45, exact integer comparison inside it.

| System | Certified | First surviving point | Time |
|---|---|---|---|
| 19/8 lemmas + M6 (previous round) | 2.396 | (1/4,1/4,1/4,1/12,1/12,1/12), H = 2.39624 | 2 s |
| + top-three, merging, largest-atom | 2.42769 | (1/4,1/4,1/6,1/6,1/8,1/24), H = 2.4276943 | 1 s |
| + group relaxation on p1 only | 49/20 | | 6 s |
| + group relaxation on all six atoms | 2.45281 | (1/4,1/4,3/16,1/8,1/8,1/16), H = 2.4528195 | 6 s |
| + global constraint in every group alternative | 2.45281 | the same point | 5 s |
| + automatic merging lemma (section 4) | 2.45914 | (1/4,1/4,1/6,1/6,1/12,1/12), H = 5/3 + (1/2) log2 3 = 2.4591479 | 29 s |

So ChatGPT's 39/16 and 49/20 are reproduced. In my formulation 49/20 does not need the global constraint, and the
group relaxation alone stops at H(4,4,3,2,2,1)/16 = 11/4 - (3/16) log2 3 ≈ 2.4528195. That law satisfies every
local lemma above, with or without the global constraint; ChatGPT's reported minimum 2.452819531115 is the same value.

**That law is infeasible (proof, Claude).** Let p = (4,4,3,2,2,1)/16 with no further atoms.
1. A triangle holding seed 1 has w >= 1/4 and, by the global constraint, w <= 1/2 - 1/4; so w = 1/4 and seed 1 is
   alone in its group. The same holds for seed 2.
2. A triangle with neither seed 1 nor seed 2 would split {3/16, 1/8, 1/8, 1/16} into three disjoint nonempty groups of
   equal weight. That is impossible.
3. So every triangle has w = 1/4 and its groups are three of the four blocks {1}, {2}, {3, 6}, {4, 5} (the only subsets
   of seeds 2..6 of weight 1/4).
4. Seeds 3 and 6 always share an edge, and so do seeds 4 and 5. Merging gives four seeds of weight 1/4, which the
   divisibility count excludes (each triangle uses exactly three of them, so 3 divides 2N).

The 0/1 program of the previous round had already proved this law infeasible by computation (it is one of the 47
laws in (1/16)Z), and it was the next obstacle there too.

## 4. The automatic merging lemma (Claude)

A triangle type assigns each tracked seed to one of the three (unlabelled) edge groups or to "unused". For a given law
it is feasible iff some w satisfies A_g <= w <= 1/3, w + p_max <= 1/2 (p_max the largest participating seed) and
3w <= sum A + t; eliminating w, this is a conjunction of linear inequalities in p.

*Lemma.* Let pi be a partition of the tracked seeds. If every type that splits a block of pi (some but not all of the
block's seeds take part, or two of them lie in different groups) is infeasible, then every block's seeds always lie on
one edge of one transcript, so merging each block into one seed gives a law that satisfies every condition of the
relaxation; in particular each merged atom is at most 1/4 and any four atoms sum to at most 7/8.

*Proof.* Every transcript triangle realizes some type; by hypothesis it splits no block. So whenever one seed of a
block has a pair in a transcript, all of them have that same pair there; the seeds of a block have identical
matchings and labels, and the merged seed is a valid seed of the relaxation. ∎

As a disjunction: some splitting type is feasible, or the merged law satisfies those bounds. All 202 partitions of the
six tracked seeds with a non-singleton block are included. This generalizes ChatGPT's merging obstruction, my triple
merging lemma, and the argument of section 3 (which needs only the block {4, 5}: merged, the top four weigh 15/16).

**Result.** With the global constraint and the merging lemma, the certificate reaches 2.45914 (29 s, 2,504 nodes;
the only merging disjunction used is the block {4, 5}). The relaxation's minimum is then attained at
(1/4, 1/4, 1/6, 1/6, 1/12, 1/12), where H = 5/3 + (1/2) log2 3 ≈ 2.4591479; the run at 2.45915 reports it as the
surviving point. The gap to log2 6 is now 0.1258 bits (it was 0.1350 at 49/20). The certified bound is the rational
2.45914; the value 5/3 + (1/2) log2 3 is the relaxation's minimum, not a proved bound.

**The next obstacle is infeasible (proof, Claude).** Let p = (3,3,2,2,1,1)/12 with no further atoms.
1. A triangle holding seed 1 or 2 has w = 1/4 (global constraint) with that seed alone in its group. The other groups
   of weight 1/4 are {2} and the four pairs {3,5}, {3,6}, {4,5}, {4,6}.
2. A triangle without seeds 1, 2 splits {1/6, 1/6, 1/12, 1/12} into three equal groups: only ({3}, {4}, {5, 6}),
   w = 1/6. Take a vertex v of such a triangle.
   - Seeds 1 and 2 have their pairs at v in triangles of weight 1/4. If these are different triangles, v's likelihoods
     add to at least 1/2 + 1/2 + 1/3 > 1.
   - If it is one triangle, v still has to place the seeds not used by the two triangles at v. These are {5, 6}, {4}
     or {3}, depending on which two edges of ({3}, {4}, {5, 6}) meet at v.
   - They would need a third triangle in which v lies on two edges carrying only those seeds. That requires a
     triangle of weight 1/12, or two disjoint nonempty groups from {4} or {3}: neither exists.
   So every triangle holds seed 1 or 2.
3. Let a, b, c be the numbers of triangles of the types ({1},{2},X), ({1},X,Y) and ({2},X,Y), with X, Y among the four
   pairs. Seed 1 occurs N/2 times: a + b = N/2; seed 2: a + c = N/2. Seeds 3 and 4 each occur once in every b- and
   c-triangle and, between them, exactly once in every a-triangle (each pair contains exactly one of 3, 4). So
   a + 2b + 2c = N. Hence b = c = N/6, not an integer for N = 2^d.

The previous round's 0/1 program had also proved this law infeasible. The argument needs integrality, which a
linear disjunction cannot express. So the next step is a counting version of the merging lemma: for each family of
feasible triangle types, test whether the occurrence equations have an integral solution for N = 2^d, with
the infeasibility regions written as disjunctions as in section 4. Tracking a seventh atom alone does not reach this
point: the obstruction is integrality, not resolution.

## 5. Partial-disclosure seed counts and thresholds (attachment on divisibility)

**Divisibility (proof valid).** Base case: optimality of each block against an observer of all transcripts forces
every local posterior to be uniform on R points (marginalizing other transcripts cannot raise leakage, and the
single-block converse forbids lowering it); counting input-seed pairs in a tile gives NM = R sum_a n_a, so D divides M.
Step: conditioning on one block's input and transcript leaves the tape uniform on n_a atoms and independent of the
other inputs; the other blocks must be optimal against s - 2 further known inputs (the observer already knows this
block), and equality of the average forces equality in every conditioning event; by induction D^(s-1) divides each n_a,
hence NM/R, and since N/gcd(N,R) is coprime to D, D^s divides M. For R = N - B, gcd(R, N) = B and D = q. Valid for
arbitrary adaptive local protocols; not for mixed-block queries.

**18 and 54 seeds (valid, computation).**
- t = 1, 5 <= m <= 7: nine seeds would be saturation, impossible for m >= 5; divisibility forces 9 | M; the L18
  three-level columns form OA(18,7,3,2) (checked), and driving the protocols with a uniform row gives exact leakage 2/7
  for every block against every single known input (42 cases, every posterior uniform on 6 points). A strength-2
  array suffices for t = 1 although its index is 2. Control: against two known inputs the same array gives 6/7.
- t = 2, m = 5: no OA(27,5,3,3) (previous round); divisibility forces 27 | M; my integer program found an
  OA(54,5,3,3) with distinct rows (checked by counting every column triple), with exact leakage 2/7 in all 30 cases.
- These are least numbers of equiprobable seeds. Whether non-uniform tapes have smaller Shannon entropy is open, as
  ChatGPT says.

**Ternary thresholds for s >= 3 (valid).** ChatGPT's route: puncture to length s + 2, shorten on s - 3 coordinates,
obtain a ternary (5, 27, 3) code, against A_3(5,3) <= 18. The Krawtchouk values of f = 3K1 + K2 + K5 are
(102, 21, 21, -6, -6, -6) (computed), and the Delsarte inequality gives b <= 18. A shorter route: Bush's bound for
index-one arrays with q <= s levels gives m <= s + 1 directly (the route used in the previous round for s = 3). Both
are classical; the operational reduction is the candidate contribution.

**Entropy above saturation for s >= 3 (valid).** Heavy seeds (p > 3/(4L), L = 3^s) form a code whose words agree in
at most s - 1 places; puncturing and partitioning give at most 18 * 3^(s-3) = 2L/3 of them; the majorizer has total
mass 1 and entropy s log2 3 + (1/3) log2(4/3) (computed for s = 3..7: gap 0.13834583309 each time). At s = 3, m = 5:
4.89323 <= H <= log2 54 = 5.75489.

## 6. Finite-seed robustness (attachment on k = 1 and finite randomness, sections 6-8)

**Excess formula and lower bound (proof valid).** With integer likelihood counts c_i out of M equiprobable seeds and
support at most r, Delta = (1/(NM(N-1))) sum_T sum_{i<j} (c_i + c_j)(1 - h2(c_i/(c_i + c_j))), because
sum_{i<j} (c_i + c_j) = (r - 1) C_T over r padded slots. Pinsker gives (a - b)^2/(2 ln2 (a + b)); c_i + c_j <= 2M;
the least squared-difference sum of an integer vector of length r and total C is j(r - j), j = C mod r (checked
exhaustively for r <= 6, C <= 14); j(r - j) is subadditive mod r (checked for r <= 11). So
Delta >= d(r - d)/(4 ln2 N(N-1) M^2), d = NM mod r, per tile and for every protocol.

**Upper bound and order (proof valid).** Rounding an L-seed exact protocol to M seeds perturbs every likelihood by a
factor in [1 - eta, 1 + eta], eta = L/M; the chi-square bound gives Delta <= (r - 1) eta^2/((N - 1)(1 - eta) ln 2).
With M = 2^b and r having an odd factor, d is never 0, so the excess is Theta(4^-b) for each fixed instance. Exact check
at N = 8, k = 4 (r = 6, three seeds rounded to M seeds, M = 3..64 and 2^2..2^12): the formula matches the direct
leakage, both bounds hold, the excess vanishes iff 3 | M, and Delta M^2 at M = 2^b settles near 0.618.

**Robust partial-disclosure divisibility (proof valid as written, not computed).** If D^s does not divide M, some
reduced posterior cell (observer of block i seeing T_J and knowing X_{J\i}, tiles fixed) is not uniform on r points,
because the divisibility induction uses only the uniformity of these cells; a non-constant padded integer vector has
squared-difference sum at least r - 1; normalization N^s M and averaging over the s observers give the stated bound;
the full observer sees more. Not extended to mixed-block queries.

## 7. One fair bit at k = 1 (attachment received during this round; the message was cut off mid-construction)

**Converse (proof valid).** With two seed atoms p, 1 - p, a transcript with a three-point posterior has public rank
n - 2, so under each seed its class is empty or one leaf pair; three points need two distinct pairs, which meet in one
point; the posterior is (1/2, p/2, (1 - p)/2). F is concave in q (each term is a perspective of h2) and symmetric in p,
so F <= F* = (1 + 3 h2(1/3))/2 = 1.87744375108, attained at p = 1/2; supports of at most two points give F <= 1. Hence
leakage >= 1 - F*/(N - 1) for every protocol with at most two seeds (one fair bit).

**Attainment (computation).** I read the construction as: P = span(1, 2), two equiprobable seeds v = 2 and v = 3,
third vertex the smallest remaining point of the coset (the message breaks off at "select the smallest remaining
coset"). Run exactly with the oracle-only protocol on all 64 inputs: every posterior has likelihoods (1, 1/2, 1/2),
and the leakage is 0.73179374985 = 1 - F*/7. Every pair of the six k = 1 seeds, with weights p in (1/20)Z, gives at
least this value. At N = 8 the frontier is 5/7 = 0.71429 and the deterministic optimum 6/7.

## 8. Files

- `k1_group_certificate.py`: the certificate of sections 3 and 4 (flags select the systems of the table).
  Outputs `results/seeds/k1_group_certificate_*.json` for the targets reported.
- `finite_randomness_check.py`: sections 5 to 7. Output `results/seeds/finite_randomness_check.json`.
