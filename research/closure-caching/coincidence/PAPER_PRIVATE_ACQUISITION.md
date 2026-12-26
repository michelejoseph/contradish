# Private Acquisition Through Parity Queries: Exact Leakage Frontiers and Randomness Complexity

Working manuscript, 25 December 2026; revised three times since the first draft, with audits in
RANDOMNESS_STORAGE_AUDIT.md, ENTROPY_DISCLOSURE_AUDIT.md and ENTROPY_GROUP_AUDIT.md. Theorems are numbered in the order
in which they were established, not in the order of the sections. Michele Joseph, with results developed jointly with two
AI assistants (ChatGPT and Claude); attribution is given result by result in section 1.3. Every computational statement is reproducible from the
scripts in `research/closure-caching/coincidence/` (Appendix A). Status: draft for expert review. No priority
claim is made until the review in section 9 has been completed by someone outside this project.

## Abstract

An agent must learn which tile of a known tiling contains a hidden point x of F_2^n, using parity queries u.x. Each
query is either public (an observer sees it and its answer) or private. The observer also sees the output. We measure
the leakage about the protected within-tile distinctions: the average, over the pairs of points in a tile, of the
information the public transcript gives about which of the two is x. For tilings by translates of an affine circuit of
N = 2^d points (n = N - 2), we determine the exact least leakage as a function of the private-query budget k:
- for deterministic algorithms (and public coins), at any depth;
- for algorithms with hidden coins, where it equals 1 - (k + 1)/(N - 1).

Hidden coins strictly help at three of the five nontrivial budgets for N = 8. We then study the randomness this
requires: the least number of seeds and the least seed entropy. These are exact on an infinite family of budgets
(log2(N/B - 1) bits at k = N - B - 2) and at k = 1 for the number of seeds, with bounds elsewhere. With b fair coins
the frontier is missed by a margin of order 4^(-b) whenever k + 2 has an odd factor, and with one fair coin at k = 1 the
least leakage is exact. We also show:
- the frontiers depend on the query interface and on what the observer knows, not on the static data alone;
- cross-block parity acquisition gives no gain against an observer who knows the other blocks;
- zero leakage against observers who know t other blocks, at the minimal private cost, is possible exactly up to the
  length of an additive MDS code, which gives exact thresholds for t = 1 and t = 2;
- randomness adds up across blocks against an observer who knows the other blocks, but a single shared seed suffices
  against one who sees only transcripts; in between, against an observer who knows t other inputs, the least
  randomness is exactly (t + 1) log2(N/B - 1) bits iff a corresponding orthogonal array exists, and the number of
  equally likely seeds must be divisible by (N/B - 1)^(t+1).

The setting is a worked case of private computation with additional information; the general principles involved are
established, and our contribution is the specific exact results.

## 1. Introduction

### 1.1 Setting and motivation

Protocols that compute a function while revealing as little as possible beyond its value have been studied since
Kushilevitz (1989) and Bar-Yehuda, Chor, Kushilevitz and Orlitsky (1993), in communication complexity
(privacy-approximation ratios: Feigenbaum, Jaggard and Schapira, 2014), in mechanism design (contextual privacy:
Haupt and Hitzig), and in learning with an eavesdropping intermediary (covert learning: Canetti and Karchmer, 2021).
We study a small, fully explicit instance in which every quantity can be computed exactly:
- an agent with a parity-query interface;
- two channels, public and private, with a budget on the private one;
- a tiling whose tiles are affine circuits, so that no tile contains an affine plane.

The question is how the least leakage depends on the private budget, on randomness, on the interface and on the
observer.

### 1.2 Results

1. **Deterministic frontier (Theorem 1).** For N = 8: 6/7, 6/7, 4/7, 4/7, 3/7, 0 for k = 0..5, at any depth and with
   public coins. For general N: a lower bound by an explicit partition problem, attained at depth n - 1 for N = 8
   (attainment for N > 8 not checked).
2. **Randomized frontier (Theorems 2 and 3).** 1 - (k + 1)/(N - 1) for 0 <= k <= n - 2, and 0 at k = n - 1, with
   hidden coins and any depth.
3. **Separation.** For N = 8, hidden coins strictly beat determinism at k = 1, 3 and 4.
4. **Randomness complexity (section 6).**
   - Every seed has probability at most (N - r)/r, r = k + 2 (Theorem 4). At k = N - B - 2 with B = 2^b,
     1 <= b <= d - 2, the least number of seeds, least min-entropy and least entropy are all log2(N/B - 1), attained
     only by uniform laws (Theorem 5). This includes k = 4 at N = 8 (three seeds) and k = N - 4 (N/2 - 1 seeds).
   - k = 1 (all N): exactly 6 seeds, and six seeds must be equally likely; seed entropy between 2.48 and
     log2 6 ≈ 2.585. Every law within total variation 1/32 of six equal seeds has entropy at least log2 6. Every
     feasible law with seven atoms in the per-tile model is a mixture of laws uniform on six of its atoms, so its
     atoms are at most 1/6 and its entropy exceeds log2 6.
   - k = 3 (N = 8): at most 8 seeds; equal seeds must number a multiple of 10 (10 suffice); entropy at most 2.922.
   - No fixed number of fair coin flips attains the frontier at k = 1, 3, 4. With b fair coins the excess leakage is
     of exact order 4^(-b) for every fixed instance in which k + 2 has an odd factor (Theorem 10). With one fair coin
     at k = 1 the least leakage is exactly 1 - (1 + 3 h2(1/3))/(2(N - 1)) (Theorem 11).
5. **Interface and observer dependence (section 7).** One instance has two frontiers depending on whether coins are
   visible. Coordinate queries need depth 6 instead of 5. Arbitrary binary queries give zero leakage at k = 0.
6. **Multiblock (section 8).**
   - Cross-block parity queries give no gain against an observer who knows the other blocks; the optimum concentrates
     privacy.
   - Randomness composition: against an observer who knows the other blocks' inputs and transcripts, optimal blocks
     need their seed entropies added (Theorem 8). Against an observer who sees every transcript but not the other
     inputs, one shared seed is optimal for every block: whether randomness amortizes depends on the observer.
     Against an observer who knows t other inputs, the least randomness is exactly (t + 1) log2(N/B - 1) bits iff an
     index-one orthogonal array OA((N/B - 1)^(t+1), m, N/B - 1, t + 1) exists (Theorem 9). At N = 8 the threshold is
     m <= 4 for t = 1 and m <= t + 2 for every t >= 2. Equally likely seeds must number a multiple of
     (N/B - 1)^(t+1) (Theorem 12); so at N = 8 the least numbers of equally likely seeds are 18 for t = 1,
     5 <= m <= 7, and 54 for t = 2, m = 5.
   - Zero leakage against an observer who knows any t other blocks, at the minimal 4(t + 1) private queries, is
     possible iff an F_2-linear MDS code of length m and dimension t + 1 over F_16 exists. So the thresholds are
     m <= 17 at t = 1 and m <= 18 at t = 2.

### 1.3 Attribution

| Result | Who |
|---|---|
| Problem setting, circuit tiling, deterministic frontier at depth 5 | ChatGPT (model and depth-5 frontier); audited by Claude |
| Theorem 1 at all depths and with public coins | Claude |
| Theorem 2 (randomized lower bound, all N) | Claude (N = 8), extended to the family by ChatGPT and checked by Claude |
| Theorem 3 construction for k = 1, 3 and the family | ChatGPT; independent oracle-level verification by Claude |
| k = 4 construction (three seeds) | Claude |
| Seed lower bounds at k = 1 (six seeds, p <= 1/4, H >= 9/4), divisibility | ChatGPT; audited by Claude |
| Ten- and eight-seed designs at k = 3; k = 4 entropy for N = 8 (first proof, superseded by Theorem 4); relaxation and polytope computations | Claude |
| Theorem 4 (likelihood bound), Theorem 5 (the N/B - 1 family), Theorem 8 (randomness composition) | ChatGPT; audited and independently verified by Claude |
| Observer dependence of amortization (shared seed optimal against the transcript-only observer) | Claude |
| Storage: orthogonal-array extraction with overlapping supports, m <= 10 at t = 2, entropy bounds near saturation | ChatGPT; audited by Claude |
| k = 1 entropy bound 19/8 (obstructions for j = 4, 5, merging lemma, polytope certificate) | ChatGPT; audited and reproduced by Claude |
| Triple-merging lemma and the k = 1 bound 2 + (1/4) log2 3 (superseded) | Claude |
| k = 1 entropy bounds 2.42769, 39/16 and 49/20 (top-three counting, merging and largest-atom obstructions; triangle-group relaxation; global transcript constraint) | ChatGPT; audited and independently reproduced by Claude |
| Group relaxation on all tracked atoms, exclusion of (4,4,3,2,2,1)/16, automatic merging lemma, the bound 2.45914 | Claude |
| Six-seed rigidity, the two forbidden neighbourhoods, the integer-incidence characterization, attained rational minimum of the per-tile polytope, local optimality of six equal seeds, the seven-atom search to denominator 80 | ChatGPT; audited and reproduced by Claude |
| Robust exclusion lemma decided for all N = 2^d, the denominator bound 576 for seven-atom vertices, the seven-atom search to denominator 160, the bound 2.48 | Claude |
| Seven atoms closed by an enumeration of equality spaces (reported; package not yet audited) | ChatGPT |
| Independent equality-space reduction (boundary vertices stay feasible, seeding by one vertex), enumeration, and the mixture structure of seven-atom laws | Claude |
| Theorem 9 (partial disclosure, orthogonal-array criterion, heavy-seed bounds) | ChatGPT; audited by Claude, who added the t = 2 threshold at N = 8 |
| Theorems 10, 11 (finite fair coins, one fair coin at k = 1), Theorem 12 (divisibility), the 18- and 54-seed results, ternary thresholds for t >= 2 | ChatGPT; audited and checked by Claude |
| Cross-block theorem, coin reuse, bit-query computation | Claude |
| Marginal-observer frontiers, partial-disclosure lower bounds, t = 1 thresholds | ChatGPT; audited by Claude |
| Additive-MDS characterization, t = 2 parity threshold | Claude |

### 1.4 What this paper is not

It is not a theory of intelligence, memory or authority. Earlier framings in this project (a "compression-aware"
universal law) were tested against these results and do not survive: the frontiers below depend on the interface and
the observer, not on any single invariant of the static data (section 7).

## 2. Model

**The tiling.** Let N = 2^d, d >= 3, n = N - 2. An affine circuit is a set A of N points of F_2^n that sums to zero,
with every N - 1 of its points affinely independent. We assume A is a transversal of a linear subspace C of dimension
n - d, so that the translates A + c (c in C) tile F_2^n. The quotient map π: F_2^n -> F_2^n / C ≅ F_2^d is a bijection
on A; a_z denotes the point of A with π(a_z) = z.

Main example: N = 8, n = 6, A = {0, 2, 19, 20, 21, 28, 50, 62}, C = {0, 3, 13, 14, 52, 55, 57, 58} (integers as bit
vectors). Classically, F_2^6 here is the space of even subsets of an 8-set modulo complement, and A is an affine frame
with automorphism group S_8.

**The task.** x is uniform on F_2^n. An algorithm makes parity queries u.x, adaptively. Each query is labeled public
or private, and it outputs the tile label E(x) with zero error. Budget: at most k private queries on every path.
Coins are either public (seen by the observer) or hidden. The observer sees the public queries, their answers, and
E(x).

**Leakage.** For each tile and each of its C(N, 2) pairs {a, b}, let I_ab be the mutual information between the
public transcript and the bit "x = a or x = b", conditioned on x being in {a, b}. Leakage is the average of I_ab over
tiles and pairs, between 0 (nothing revealed beyond the tile) and 1. Equivalently,
ℓ = 1 - (1/(N - 1)) E_τ F(q_τ), where q_τ is the posterior on the tile given the transcript τ and
F(q) = Σ over pairs of (q_a + q_b) h2(q_a/(q_a + q_b)).

## 3. Three lemmas

**Lemma 1 (leaves).** At the end of a zero-error path, the set of points consistent with all answers is an affine flat
(the leaf) inside one tile. It has dimension at most 1.
*Proof.* Any 4 points of an affine 2-flat are affinely dependent; any 4 <= N - 1 points of A are independent. ∎

**Lemma 2 (public flats).** Let τ be a public transcript, Φ_τ the flat cut out by its public answers, and r_τ its
public rank. Every path consistent with τ has rank at least n - 1 (Lemma 1), so r_τ >= n - 1 - k. Every point with
positive likelihood for τ, under any coin outcome, lies in Φ_τ. So the posterior support lies in a tile intersected
with a flat of dimension at most k + 1. For k + 1 <= n - 1, that holds at most k + 2 points.
*Proof.* A flat of dimension f <= n - 1 contains at most f + 1 points of A, by affine independence of any N - 1 points. ∎

**Lemma 3.** F(q) <= s - 1 for a law q on s points, with equality iff q is uniform.
*Proof.* (q_a + q_b) h2(·) <= q_a + q_b with equality iff q_a = q_b; sum over pairs. ∎

## 4. The deterministic frontier

**Theorem 1.** Let T be a deterministic zero-error algorithm, of any depth, with at most k <= n - 2 private queries on
every path. In every tile, the transcript classes (points sharing a public transcript) have sizes z_i, where each
z_i <= k + 2, and z_i <= k + 1 whenever z_i is odd. Hence ℓ(T) >= 1 - max Σ z_i(z_i - 1) / (N(N - 1)), the maximum
taken over partitions of N under these constraints. The bound also holds for mixtures with public coins.

*Proof.* Size: Lemma 2.
- If the public rank of a class's transcript is exactly n - 1 - k, every path in the class has exactly k private
  queries of full rank, and its leaf is a line inside the class. A deterministic tree sends both endpoints of a leaf
  along the same path, so the class is a disjoint union of lines and its size is even.
- If the public rank is larger, the flat has dimension at most k, so the class has at most k + 1 points.
- With public coins, each coin outcome is such a tree, and leakage is an average over outcomes.

Finally, ℓ = 1 - Σ_i z_i(z_i - 1)/(N(N - 1)) when classes are uniform, which they are for deterministic trees on the
uniform prior. ∎

For N = 8 the bound is 6/7, 6/7, 4/7, 4/7, 3/7 for k = 0..4 (partitions 2+2+2+2 twice, 4+4 twice, 6+2), and 0 at
k = 5. It is attained by depth-5 public-first trees found by exhaustive dynamic programming
(`acquisition_audit.py`). For N > 8 we have not checked attainment.

## 5. The randomized frontier

**Theorem 2 (lower bound).** With hidden coins, any depth and at most k <= n - 2 private queries per path,
ℓ >= 1 - (k + 1)/(N - 1).
*Proof.* Lemmas 2 and 3. ∎

**Theorem 3 (construction).** For every 0 <= k <= n - 2 there is an algorithm of depth n - 1, with exactly k private
queries on every path, attaining ℓ = 1 - (k + 1)/(N - 1). At k = n - 1, an all-private tree of depth n - 1 gives 0.

*Construction* (ChatGPT). Let r = k + 2 and j = ceil(log2 r).
1. Fix any j-dimensional subspace P of the quotient. Publicly query a basis of P-perp (lifted through π). The answers
   give the quotient coset Z of P that contains π(x).
2. Draw v uniformly from P minus 0. Privately query j - 1 quotient forms that extend P-perp to a basis of v-perp. The
   answers give the pair {z, z + v} containing π(x).
3. Draw S uniformly among the r-subsets of Z that contain the pair. Let D be the span of the differences of the
   a_z, z in S. Publicly extend to a basis of D-perp. The public forms depend only on (P, S).
4. Let w = a_z + a_{z+v}. Privately extend all measured forms to a basis of w-perp.

The leaf is the line {a_z, a_{z+v}} + c, inside the tile. The counts:
- public queries: (d - j) + (n - r + 1 - (d - j)) = n - r + 1;
- private queries: (j - 1) + (r - 1 - j) = r - 2 = k.

*Proof of optimality.* Since r <= n = N - 2, the points a_z for z in S are affinely independent, and no other point
of A lies in their affine hull. So the transcript determines S and the posterior support is {a_z + c : z in S}.
Because r > 2^(j-1), S affinely spans Z, so π(D) = P and the private forms of step 2 are independent of D-perp. For
x = a_z + c with z in S, the likelihood of the transcript is

  Pr[P] · #{v : z + v in S}/(2^j - 1) · 1/C(2^j - 2, r - 2) = (r - 1)/((2^j - 1) C(2^j - 2, r - 2)),

which does not depend on z. So every posterior is uniform on r points, and Lemma 3 gives equality in Theorem 2. ∎

The random choice of P in ChatGPT's original description is unnecessary, because P is announced publicly; fixing it
lowers the randomness (section 6).

**Verification.** An independent oracle-only implementation (`verify_randomized_frontier.py`) was run.
- N = 8, every input and every coin outcome, k = 0..4:
  - transcripts: 448, 2,688, 1,344, 8,960 and 6,720 executions;
  - every posterior uniform on k + 2 points;
  - leakage exactly (6 - k)/7, with k private queries and depth 5 on every path.
- N = 16 (n = 14), an explicit instance: sampled transcripts at k = 1, 3, 6, 12, all consistent with the theorem.

**Corollary (separation).** For N = 8, hidden coins strictly beat deterministic algorithms at k = 1 (5/7 vs 6/7),
k = 3 (3/7 vs 4/7) and k = 4 (2/7 vs 3/7), and do not help at k = 0, 2. Where they help, the reason is Theorem 1's
parity step. A deterministic class is a disjoint union of leaf lines, while hidden coins let different seeds cover
the same point with different lines.

**An alternative construction at k = 4 (Claude).** Two private queries give the coset of a 4-dimensional kernel. One
public parity is drawn from four functionals summing to zero, each coset using three of them with probability 1/3.
Two private queries finish. This uses three seeds (section 6).

## 6. Randomness complexity

A hidden-coin algorithm is a law on deterministic trees (seeds). We ask how many seeds, and how much seed entropy
H(U), the frontier of Theorem 2 requires.

### 6.1 Structure at the optimum

At ℓ = 1 - (k+1)/(N-1) every transcript-tile posterior is uniform on exactly r = k + 2 points (Lemma 3). Every public
transcript has rank exactly n - 1 - k. Every path has k private queries of full rank. Every leaf is a line. So under a
fixed seed, each transcript-tile class is a union of disjoint lines inside an r-point cell.

### 6.2 k = 1 (all N): six seeds are necessary and sufficient

The following is ChatGPT's argument; we checked each step.
1. At k = 1 a seed contributes either nothing or one pair to each three-point cell. Uniformity of the posterior forces
   the three edge weights of each cell to be equal (w). Each seed splits a tile into N/2 pairs with distinct
   transcripts.
2. **p <= 1/4.** Take a seed of probability p and one of its pairs {a, b}, in cell {a, b, c}. Then w >= p, so c has
   likelihood 2w >= 2p for that transcript. Under the same seed, c lies in another pair with another transcript, again
   with likelihood at least 2p. These are distinct transcripts of c, so 4p <= 1.
3. **Four seeds** would all be 1/4. Each cell would then use exactly three seeds, one per edge, and the 2N seed-pair
   occurrences in a tile would have to be divisible by 3. They are not, since N = 2^d.
4. **Five seeds.** Let p be the largest probability and a its multiplicity. A cell containing a largest seed has
   w = p, because its three edge groups use at most five atoms, so one group is a single atom.
   - a = 1: 3p = 1, contradicting p <= 1/4.
   - a = 2: the third group needs two smaller seeds, and the remaining one has weight 1 - 3p >= p, a contradiction.
   - a = 3, p < 1/4: every largest-seed cell uses exactly the three largest seeds. At a vertex they give three
     occurrences, while each such cell gives 0 or 2.
   - a = 3, p = 1/4: the two smaller seeds always share an edge. Merge them, which gives four seeds.
   - a = 4 or 5: the largest-seed occurrences number 2N or 5N/2, not divisible by 3.

   We checked each case, including the merging step (a cell holding a smaller seed must also hold a largest seed,
   since two seeds cannot fill three edge groups).
5. **Six equal seeds suffice:** fixed P, v uniform among 3, and a third vertex chosen by one bit. Verified exactly
   (`seeds_verify.py`): 384 executions, 64 transcript-tile cells, every posterior on 3 points, every history covered
   by exactly 2 seed occurrences, leakage 5/7.

**Seed entropy at k = 1.** The lower bound has been raised several times. As bounds, steps 1 to 7 are superseded by
step 8, but their lemmas are used there and are kept for the record.
1. **9/4 (ChatGPT; checked).** The top four masses sum to at most 7/8 and each is at most 1/4, so (1/4, 1/4, 1/4,
   1/8, 1/8) majorizes every feasible law.
2. **19/8 (ChatGPT; audited and reproduced).** Write δ_j for the mass outside the j largest seeds.
   - *Obstruction for j = 4, 5.* If p_j > δ_j, every triangle holding a top-j seed holds one in each edge group, and
     some group holds only one, so w <= min(1/3, p_1 + δ_j). If two top-j seeds outweigh that bound, every such
     triangle holds exactly three top-j occurrences, against jN/2 not being divisible by 3.
   - *Merging lemma.* Under four stated inequalities the 4th and 5th seeds always share an edge. Merged, they break
     the top-four bound, which holds in the per-tile relaxation by the same counting.
   - *Certificate.* Four rational polytopes (with 23, 18, 10 and 10 vertices) have every vertex at least 19/8. We
     reproduced the vertex counts and the exact integer comparisons independently.
3. **2 + (1/4) log2 3 ≈ 2.39624 (Claude; superseded).** A triple-merging lemma (seeds 4, 5 and 6 always share an
   edge under six stated inequalities) excludes the extremal vector of step 2. Its own extremal vector,
   (1/4, 1/4, 1/4, 1/12, 1/12, 1/12), violates the top-three bound of step 4.
4. **2.42769 (ChatGPT; audited and reproduced).**
   - *Top-three counting.* p_1 + p_2 + 2p_3 + p_4 <= 1. Otherwise every triangle holding one of the three largest
     seeds holds two or three of them in separate groups, and a two-large triangle has seed 4 in its third group.
     Counting large-seed occurrences at each vertex forces exactly one "side" incidence per vertex, N/2 two-large
     triangles with distinct centres, and a partition of the other N/2 vertices into triangles: 3 would divide N/2.
   - *Merging obstruction.* Under six stated inequalities, seeds 4 and 5 always share an edge.
   - *Largest-atom obstruction.* Five stated inequalities contradict the structure of a triangle holding seed 1.
   - Certificate: minimum 2.4276943 at (1/4, 1/4, 1/6, 1/6, 1/8, 1/24), reproduced in our own formulation.
5. **39/16 and 49/20 (ChatGPT; audited and reproduced).**
   - *Triangle-group relaxation.* For a triangle holding a given seed, assign the other tracked seeds to its three
     edge groups or to "unused". With A_g the tracked mass of group g and d the untracked mass, A_g <= 1/3 and
     3A_g - (A_0 + A_1 + A_2) <= d.
   - *Global transcript constraint.* If a seed of probability p has a pair in a triangle, the third vertex has
     likelihood 2w there and at least 2p in another transcript, so w + p <= 1/2.
   - *Top four.* p_1 + p_2 + p_3 + p_4 <= 5/6, a linear consequence of step 4 and p_1, p_2 <= 1/4.
6. **2.45914 (Claude).**
   - Applying the group relaxation to each of the six largest seeds, with all six tracked, certifies 2.45281. The
     relaxation's minimum is then attained at (4, 4, 3, 2, 2, 1)/16, with entropy 11/4 - (3/16) log2 3 ≈ 2.4528195.
   - That law is infeasible, by an argument that uses the global constraint:
     1. Every triangle holding seed 1 or seed 2 has w = 1/4.
     2. No triangle can avoid both, because {3, 2, 2, 1}/16 has no split into three groups of equal weight.
     3. So every triangle is made of three of the blocks {1}, {2}, {3, 6}, {4, 5}.
     4. Merging seeds 3 and 6, and seeds 4 and 5, then gives four seeds of weight 1/4, which the divisibility count
        excludes.
   - *Automatic merging lemma.* For a partition of the tracked seeds, suppose every triangle type that splits a
     block violates its linear constraints. Then each block always shares an edge, and the merged law must satisfy
     p <= 1/4 and the top-four bound.
   - With all 202 partitions of the six tracked seeds, the certificate reaches 2.45914, in 29 seconds. The
     relaxation's minimum is then 5/3 + (1/2) log2 3 ≈ 2.4591479, at (1/4, 1/4, 1/6, 1/6, 1/12, 1/12). The remaining
     gap is log2 6 - 2.45914 ≈ 0.1258 bits.
   - That law is also infeasible, by a counting argument that uses integrality:
     1. Every triangle holds seed 1 or seed 2. The only other possible triangle type, ({3}, {4}, {5, 6}) with
        w = 1/6, leaves some vertex unable to place its remaining seeds.
     2. Counting the pair occurrences of seeds 1 to 4 over the three remaining triangle types forces N/6 triangles of
        one type.

     The 0/1 program of 6.5 had also excluded this law. A counting version of the merging lemma, with integrality,
     is the next step.
7. **Six-seed rigidity and local optimality (ChatGPT; audited).**
   - *Rigidity.* Six positive seed weights must be equal. If not, let p > 1/6 be the largest, with multiplicity a.
     No triangle uses all six seeds (w = 1/3 would break w + p <= 1/2), so every triangle has a singleton group, and
     a triangle holding a largest seed has w = p. Each a from 1 to 5 is then excluded: by a leftover atom heavier than
     p (a = 1), by divisibility of largest-seed occurrences by 3 (a = 4, 5, with a merge for a = 4), by the side-
     incidence count of step 4 (a = 3), and for a = 2 by counting the triangle types with and without smaller-only
     triangles, which ends at (1/4, 1/4, 1/6, 1/6, 1/12, 1/12) and a medium-small imbalance at one vertex.
   - *Forbidden neighbourhoods.* If q has masses in (1/D)Z with D even and TV(p, q) < 1/(2D), every triangle holding
     a tracked seed projects onto a valid triangle pattern of q, because unequal reference sums differ by at least
     1/D. This excludes total variation below 1/32 around (4,4,3,2,2,1)/16 and below 1/24 around
     (3,3,2,2,1,1)/12, for every tail.
   - *Local optimality.* If TV(p, u) <= 1/32, u six equal seeds, then H(p) >= log2 6, with equality only at u. Each
     tracked triangle has two of the six largest seeds in every group or one in every group; the global constraint
     bounds the first case, and in the second the co-occurrence graph of the six seeds is connected with diameter at
     most 3, so their weights differ by at most 3δ, δ the mass beyond the sixth. A chi-square bound and the head-tail
     decomposition give H(p) - log2 6 >= (δ/ln 2)(ln(1/(6δ)) + 1 - δ - 81δ/(1 - δ)) > 0.
   - *Finite reduction.* At a fixed N the per-tile polytope of 6.5 has its entropy minimum at a vertex: a rational
     law with at most 1 + 2·C(N, 3) atoms (113 at N = 8).
8. **2.48 (Claude).**
   - *Robust exclusion lemma.* The projection argument works for any six-atom reference q: if q's integer-incidence
     system, built from its valid patterns only, has no solution with sum b = N, then no feasible law lies within
     1/(2D) of q. Its solutions are the integer points of a rational cone, so the attainable N form a semigroup
     whose group is G Z, with G computable exactly; G with an odd factor excludes every N = 2^d at once. This
     reproduces both neighbourhoods above (G = 6 for each).
   - With the three exclusions, the certificate reaches 2.4692; its surviving point (4,4,3,3,2,1)/17 has no valid
     vertex partition, so the lemma excludes a ball of radius 1/68 around it, and the certificate then reaches
     2.48 (`k1_iterate.py`).
   - *Seven atoms.* A seven-atom vertex of the polytope is the cofactor vector of a 7 × 7 matrix with entries in
     {-1, 0, 1} and a first row of ones, so its denominator is at most 576, the largest determinant of a 7 × 7 sign
     matrix, and each numerator at most 160. An exact search (integer incidence decided by z3) finds no feasible
     seven-atom law below log2 6 with denominator at most 160; every law rejected by integrality is decided for all
     N = 2^d at once by the lemma above (G = 6 in each of 7,175 cases). ChatGPT's search to 80 is reproduced with the
     same candidate counts. A complete seven-atom theorem needs the range 161 to 576.
9. **Seven atoms (Claude, independently of ChatGPT's enumeration, which reaches the same conclusion).**
   - *Reduction.* A positive law is feasible exactly when its set of admissible types is, so one configuration serves
     every positive law in the polytope P_T cut out by the equalities of a feasible type set T. At a boundary point
     of P_T a triangle with a zero-weight group consists of zero-weight seeds only and can be deleted, so the
     restriction to the support is still feasible. Hence the vertices of P_T are feasible laws, and a vertex with
     full support is a ray of the arrangement of type equalities (an equality space of dimension one).
   - *Search.* The corners at one vertex of the tile partition the seeds into unions of two groups of used types,
     so every feasible ray lies in the equality space of such a vertex configuration. Starting from those spaces and
     adding type equalities one at a time, keeping only spaces that meet the cone of proved necessary conditions,
     reaches every feasible ray. For seven seeds: 293 starting spaces, 845 spaces in all, 42 rays, 4 below log2 6;
     none is feasible for any N = 2^d (15 have no rational incidence solution, 10 no admissible pattern or vertex
     type, 17 an obstruction modulo 3).
   - *Theorem.* With rigidity and the five-seed theorem, every feasible seven-atom law is a mixture of at least two
     laws uniform on six of its seven seeds: p_i = (1 - μ_i)/6 for a probability vector μ. So every atom is at most
     1/6 and H > log2 6; the infimum log2 6 is not attained. A brute-force check of all 3,700 seven-atom laws with
     denominator at most 42 finds 9 feasible laws, all of this form.
   - All the bounds in steps 1 to 9 hold for every N = 2^d. Certificates use exact vertex enumeration and 60-digit
     logarithms with a guard band, and exact integer comparison inside it (`k1_group_certificate.py`).

These bounds concern the entropy of a complete seed; see 6.4 for coins drawn during a run.

### 6.3 Equal seeds and fair coins

This is ChatGPT's observation; we checked it.
- With s equal seeds, each r-point cell receives the same count c_T at each of its points. Counting a tile's
  occurrences gives N s = r Σ c_T.
- If r is odd, every seed contributes an even number of points to a cell (unions of lines). So c_T is even, and
  summing at a vertex shows s is even.
- For N = 8: s must be a multiple of 6 at k = 1, of 10 at k = 3, and of 3 at k = 4.
- So no fixed number of fair coin flips attains the frontier at k = 1, 3, 4. Variable-length (rejection) sampling
  does.

### 6.4 k = 3 (N = 8)

- **k = 3: ten equal seeds suffice (new).** They come from a design in the construction's family: directions with
  probabilities 2/5, 2/5, 1/5, and, for each pair, a law on the 5-sets containing it, found by a vertex search and
  rationalized exactly. Split into 4, 4 and 2 seeds, it gives ten deterministic trees with probability 1/10 each.
  Verified exactly: 640 executions, 48 cells, every posterior uniform on 5 points, leakage 3/7. So 10 is the least
  number of equal seeds.
- **A lower-entropy law at k = 3.** Coupling each direction's per-pair choices optimally gives 8 seeds with
  probabilities (1/5, 1/5, 1/10 × 6) and H(U) = 2.922 bits. Whether 2.922 is least is open.
- **Two entropy measures.** Let U be a complete seed and C(x) the coins actually drawn on input x. Then
  H(T | X) <= H(C | X) <= H(U).
  - The design above draws its direction (1.522 bits) and then a 5-set that depends on the input pair, for
    E_x H(C | X = x) = 2.422 bits. Its least complete-seed entropy is 2.922 bits. Both numbers are correct; they
    measure different things.
  - The seed counts and the k = 1 entropy bounds (6.2) concern H(U). Theorem 4 below bounds transcripts, so it also
    bounds H(C | X).
  - At k = 1 Theorem 4 gives nothing (r = 3 < N/2), and the least H(C | X) is open (the six-seed design draws
    log2 6 bits).
- **k = 3: every seed has probability at most 1/2.** A seed's classes need at least two posterior supports (5 < 8),
  any two 5-sets of an 8-point tile share at least 2 points, and such a point has likelihood at least p from each
  support, so 2p <= 1. Theorem 4 gives only 3/5 here. This yields only H(U) >= 1; it is used in 6.5 to settle cases.

### 6.4a Large budgets: an exact family (ChatGPT)

**Theorem 4 (likelihood bound).** Suppose every positive posterior of a randomized protocol is uniform on exactly r
of the N points of a tile. Then every seed has probability at most (N - r)/r. Hence H(U) >= H_∞(U) >= log2(r/(N - r))
and there are at least r/(N - r) seeds.

*Proof.* Let w_t be the common likelihood of transcript t on its support S_t. For each point x,
Σ_{t : x in S_t} w_t = 1; summing over the N points gives Σ_t w_t = N/r. For x outside S_t,
w_t <= Σ_{s : x not in S_s} w_s = N/r - 1. A seed of probability p gives each point some transcript with likelihood at
least p. ∎

The argument uses no parity structure; it is a min-entropy bound for uniform-posterior channels. It is informative
only for r > N/2. At N = 8, k = 4 it gives p <= 1/3, which our first proof of this case (a case analysis on the
supports a seed uses) also gave.

**Theorem 5 (attaining family).** Let B = 2^b, 1 <= b <= d - 2, r = N - B and k = r - 2. Some algorithm attains the
frontier with N/B - 1 equally likely seeds. Hence at these budgets the least number of seeds, the least min-entropy
and the least Shannon entropy all equal log2(N/B - 1), and every entropy-optimal law is uniform.

*Construction.*
1. Privately query the d - 1 quotient coordinates other than the lowest, which locates π(x) in a pair {z, z + 1} and
   in a block h, a coset of the span W of the b lowest directions.
2. Draw a uniform nonzero seed a in F_2^(d-b) and exclude block g = h + a.
3. Let S be the r quotient points outside block g, and D the span of the differences of their representatives.
   - dim D = r - 1, since r <= N - 1.
   - S affinely spans the quotient, since r > N/2, so π(D) is the whole quotient.
   - Publicly query a canonical basis of D-perp (B - 1 forms), independent of the quotient forms.
4. Privately complete to a basis of w-perp, w = a_z + a_{z+1}. Both endpoints lie in S, so every measured form
   vanishes on w.

Counts: n - 1 queries, of which (d - 1) + (n - 1 - (d - 1) - (B - 1)) = k are private. A point in a block h' != g
produces the transcript of g under the single seed h' + g. So every posterior is uniform on the r points outside block
g, and the seed probability 1/(N/B - 1) equals the bound of Theorem 4. ∎

*Verification* (`verify_B_family.py`, oracle-only):
- every input for (N, B) = (8, 2), (16, 2), (16, 4);
- every point of 256 sampled tiles for N = 32 (B = 2, 4, 8) and N = 64 (B = 2, 4, 8, 16), with up to 507,904
  executions per setting;
- checked each time: query counts, a rank n - 1 leaf inside one tile, uniform posteriors on r points, and leakage
  exactly 1 - (k + 1)/(N - 1).

At N = 8 this is k = 4 with three seeds. At k = N - 4 the requirement is log2(N/2 - 1) bits, growing with N, while
k = 1 needs six seeds for every N. For other budgets with r > N/2 (for example N = 16, k = 11: at least 5 seeds), the
bound of Theorem 4 is not known to be attained.

### 6.5 A per-tile relaxation

On one tile, the conditions of 6.1 are linear constraints on seed weights once the seeds' pair structures are chosen.
For a fixed vector of seed probabilities, feasibility is a small 0/1 program (`seed_relaxation.py`). Infeasibility
proves that no algorithm uses seeds with those probabilities. Feasibility proves nothing about realizability by parity
queries.

The conditions are summed over the transcripts that share a posterior support, so they hold for every algorithm
attaining the frontier: a seed's class has likelihood p at each of its points for its transcript, and every point of
a support has the same summed likelihood.

**A correction.** The first version of the k = 3 and k = 4 programs also required that a seed have at most one
class per support. That is not a proved condition, so those runs (kept as
`results/seeds/seed_relaxation_k4_capped_unsound.json`) are not used. With it removed, every k = 4 answer was
unchanged.

**k = 1.** We tested every law whose probabilities are multiples of 1/16 or of 1/24, with at least six atoms, each
at most 1/4, the top four summing to at most 7/8, and entropy below log2 6: 47 laws. All 47 are infeasible. One,
(3, 3, 3, 3, 2, 2)/16, hit the 300-second limit and was proved infeasible in 479 seconds with a longer limit.
Sanity checks: one seed is infeasible, six equal seeds are feasible.

**The k = 1 seed polytope.** On one tile a seed is a labelled perfect matching (each pair labelled by the third point
of its support), and there are 136,080 of them. The tile behaviour of an algorithm is a law on them in the polytope P
cut out by the triangle equalities, and H(U) is at least the entropy of that law. Two exact facts
(`seed_polytope_k1.py`, `seed_polytope_vertices.py`):
- The largest mass of a single behaviour in P is exactly 1/4, certified for each of the 12 orbits under S_8 by an LP
  with a rational dual solution checked exactly. So ChatGPT's bound p <= 1/4 is the best this relaxation can give for
  one atom, and the min-entropy bound stops at 2 bits.
- P has vertices with an atom of 1/4, for example the law (1/4, 1/4, 1/12 × 6), checked exactly, with entropy 2.792
  (above log2 6). Whether any algorithm realizes such a law is unknown.

So this polytope alone cannot close the k = 1 gap (now 2.48 <= H(U) <= log2 6, section 6.2), although its entropy
minimum over the polytope is attained at a rational vertex with at most 113 atoms at N = 8 (6.2, step 7). What the 0/1
program adds: any law below log2 6 must use probabilities outside (1/16)Z and (1/24)Z. It had already proved
infeasible the extremal vectors of steps 3 and 6 of section 6.2, (6, 6, 6, 2, 2, 2)/24 and (4, 4, 3, 2, 2, 1)/16, before
any lemma did. We conjecture that log2 6 is the answer.

**k = 4.** Every law with probabilities in (1/8)Z or (1/12)Z and entropy below log2 3 (27 laws) is infeasible. This
agrees with Theorem 4, which settles the case for all laws.

**k = 3.** Of the 38 laws with probabilities in (1/10)Z and entropy below 2.922 (these include every law of this
denominator with at most 7 atoms), we ran 15 before stopping for time:
- 10 infeasible;
- 3 time-limited with a seed of 6/10, settled as infeasible by the bound p <= 1/2 of 6.4;
- 2 time-limited with a seed of 1/2, (5, 4, 1)/10 and (5, 3, 1, 1)/10, which remain open;
- the other 23 (three with a seed of 1/2, twenty with every seed at most 4/10) were not run.

So the questions of 6.4 at k = 3 (fewer than 8 seeds, entropy below 2.922) stay open.

### 6.6 Finitely many fair coins (ChatGPT; audited)

Write r = k + 2. A protocol driven by M equally likely seeds has integer likelihood counts c_i (out of M) on each
posterior support, padded to length r.

**Theorem 10 (finite fair coins).**
1. The excess leakage over the frontier is
   Δ = (1/(NM(N - 1))) Σ_τ Σ_{i<j} (c_i + c_j)(1 - h2(c_i/(c_i + c_j))),
   and Δ >= d(r - d)/(4 ln 2 · N(N - 1) M^2), where d = NM mod r. This holds on every tile, for every zero-error
   protocol with these seeds.
2. Rounding an exact L-seed protocol to M seeds gives Δ <= (r - 1)η^2/((N - 1)(1 - η) ln 2), η = L/M.
3. So with M = 2^b and r having an odd factor, the least leakage with b fair coins exceeds the frontier by
   Θ(4^(-b)) for each fixed instance (constants not sharp).

*Proof.*
- (1) The identity Σ_{i<j}(c_i + c_j) = (r - 1)C_τ turns the leakage gap into the displayed sum. Pinsker's
  inequality bounds each term below by (c_i - c_j)^2/(2 ln 2 (c_i + c_j)), and c_i + c_j <= 2M.
- (1, continued) An integer vector of length r and total C has Σ_{i<j}(c_i - c_j)^2 >= j(r - j), where j = C mod r.
  Since j(r - j) is subadditive modulo r, the bound passes to the tile total NM.
- (2) The χ² bound on divergence, with every likelihood perturbed by a factor in [1 - η, 1 + η]. ∎

Checked exactly at N = 8, k = 4 for M = 3..64 and M = 2^2..2^12 (`finite_randomness_check.py`): the formula matches
the direct leakage, both bounds hold, and the excess vanishes iff 3 divides M.

**Theorem 11 (one fair coin at k = 1).** Every k = 1 protocol with at most two seeds has leakage at least
1 - F*/(N - 1), where F* = (1 + 3 h2(1/3))/2 ≈ 1.877444, and this is attained.

*Proof.*
- A three-point posterior needs two seeds contributing distinct leaf pairs. These meet in one point, giving
  (1/2, p/2, (1 - p)/2).
- F is concave and symmetric in p, so it is largest at p = 1/2.
- Attainment: P = span(1, 2), the two directions v = 2 and v = 3, and the smallest remaining point as the third
  vertex. Verified exactly at N = 8: every posterior is (1/2, 1/4, 1/4), and the leakage is 0.7317937 (the frontier
  is 5/7 ≈ 0.7143). ∎

## 7. Interface and observer dependence (negative results)

These results are why the paper claims no invariant of the static data.
- **Coin visibility.** The same instance and budget give 3/7 with public coins and 2/7 with hidden coins (k = 4).
- **Interface.** Under coordinate queries, the tile label has decision-tree depth 6, and the best public-first
  deterministic leakage is 1, 13/14, 6/7, 23/28, 9/14, 3/7, 0 for k = 0..6 (an upper bound; interleaved trees not
  searched). Under arbitrary binary queries, asking the three label bits publicly gives zero leakage at k = 0.
- **Storage versus acquisition.** For the companion storage problem, the static optimum of the recovery–confidentiality
  trade-off is not attainable through parity operations at any intermediate budget (OPERATIONAL.md, Theorem E). There
  the operational frontier is governed by the protected degree inside affine flats.
- **Toy interface example.** With four histories and lists of size 2, balanced binary queries need one query and
  singleton tests need two, though the static data are identical.

## 8. Several blocks

m independent blocks; parity queries may combine blocks arbitrarily; at most Q private queries per path in total.

**Theorem 6 (observer who knows the other blocks).** The least average leakage is
6/7 - (6 floor(Q/5) + (Q mod 5))/(7m) for N = 8 and Q <= 5m. Cross-block parity queries give no gain, and the optimum
protects floor(Q/5) blocks perfectly.

*Proof.* With U_i the public directions supported on block i, and f_i = dim U_i, we get Σ_i (f_i - 1)_+ <= Q. The
reason: the intersection of ⊕ U_i with the kernel of the private functionals lies in the leaf's direction space,
whose projections have dimension at most 1. Observer i's posterior lies on a translate of U_i in a tile. A concave
allocation follows. ∎

**Coin reuse.** If observer i can compute block i's coins from what it holds, block i is deterministic in its eyes.
Exact example: sharing the k = 4 coin between two blocks raises leakage from 2/7 to 10/21, which is worse than the best
deterministic protocol (3/7).

**Theorem 7 (partial disclosure).** Let r = t + 1 <= m. Zero leakage against an observer who knows any t other
blocks needs at least 4r private parity queries (ChatGPT). With exactly 4r, it is possible iff an F_2-linear MDS code
of length m and dimension r over the alphabet F_2^4 exists.

*Proof.* At 4r, every path's leaf direction U and transcript direction D satisfy dim D/U = 4r, and for every r-set R
the map D/U -> ⊕_{i in R} F_2^6/π_i(U) is a bijection. The coordinate maps define the code. Conversely, publish the
syndrome of the code on the rank-4 labels and query r information coordinates privately. ∎

Consequences:
- t = 1: m <= 17, attained by the extended Reed–Solomon code over F_16 (ChatGPT; the coordinate kernels form a spread).
- t = 2: m <= 18, by Bush's bound n <= q + r - 1 for MDS codes, attained by the hyperoval code [18, 3] over F_16.
- t >= 3: between 17 and 15 + r, which is the open MDS conjecture for additive codes over F_16.
- Against an observer who knows nothing about other blocks, one private copy of a single block's label protects all
  blocks (ChatGPT): the marginal frontier does not depend on m.

**Theorem 8 (randomness composition; ChatGPT).** Let each block run a block-separable protocol (T_i depends on X_i
and a common hidden tape U), and judge block i against an observer who knows X_{-i}, T_{-i} and T_i. If every block
attains its frontier, then H(U) >= Σ_i log2(r_i/(N - r_i)), and independent optimal seeds attain this for the family
of Theorem 5. So m copies of the N = 8, k = 4 problem need exactly m log2 3 bits.

*Proof.* Given (X_{-i}, T_{-i}), the law of U is still independent of X_i. Block i's leakage averages over these
conditional protocols, so each is optimal and Theorem 4 bounds every atom of T_i given (X, T_{-i}). Then
H(U) >= H(T | X) >= Σ_i H(T_i | X, T_{-i}). ∎

The bound is 0 when r_i <= N/2, and it does not cover cross-block queries.

**The observer decides whether randomness amortizes (Claude).** Run the N = 8, k = 4 member of Theorem 5 on two
blocks with one shared seed (`amortization_check.py`, exact). Block 1's leakage is 2/7 (optimal) against an observer
who sees T_1, or T_1 and T_2. It is 6/7 against Theorem 8's observer, who also knows X_2, and 2/7 again with
independent seeds. Without X_2, T_2 is independent of the seed, since the excluded block h_2 + a is uniform for every
a; with X_2 the observer reads a off it. So log2 3 bits suffice for any number of blocks against an observer who sees
every transcript but not the other inputs, and Theorem 8's additivity is a property of the stronger observer.

Precedent: Kushilevitz, Ostrovsky and Rosén studied re-using random bits across repeated private XOR computations,
and a lower bound linear in the number of instances is attributed to them (section 9).

**Theorem 9 (randomness under partial disclosure; ChatGPT, audited).** Use the family of Theorem 5 on m blocks with block-separable
protocols and a shared tape U, and let q = N/B - 1 and s = t + 1 <= m. The observer of block i sees every block's
public transcript and tile label and knows any t other inputs. Require optimal leakage for every block and every
choice of known inputs. Then:
1. every seed has probability at most q^(-s), so H(U) >= s log2 q;
2. H(U) = s log2 q is attainable iff an index-one OA(q^s, m, q, s) exists;
3. above saturation, if B_0 bounds the size of a q-ary code of length m whose words pairwise agree in fewer than s
   places, the seed law is majorized by B_0 atoms of q^(-s), atoms of c = q/((q + 1) q^s), and a remainder below c.

*Proof.*
- (1) Given X_{J\i} and the other transcripts, the tape is still independent of X_i, so each conditional protocol is
  optimal and Theorem 4 bounds its transcript atoms by 1/q. The chain rule over any s-set J gives
  P(T_J = a | X_J) <= q^(-s).
- (2) At equality there are q^s equal seeds and each T_i takes q equal values. For a fixed input, the seeds' words
  never agree on s coordinates, so they form the array. Conversely, map array symbols to the q local seeds:
  unknown blocks' transcripts are independent of the tape, and known inputs reveal only their seeds, which strength s
  leaves uninformative about the rest.
- (3) A heavy seed's transcript value has probability at least q^(s-1) p > 1/(q + 1), so at most q values per
  coordinate carry heavy seeds, and heavy seeds form such a code. ∎

At N = 8 (q = 3):
- **t = 0:** one shared ternary seed, log2 3 bits for any m.
- **t = 1:** 2 log2 3 bits iff m <= 4 (Rao; the array (a, b, a+b, a+2b)). For 5 <= m <= 13, 3 log2 3 bits suffice
  (13 projective functionals on F_3^3), and Plotkin gives H(U) >= 3.3083 bits for every m >= 5.
- **t >= 2:** (t + 1) log2 3 bits iff m <= t + 2. The array is s = t + 1 free coordinates and their sum. The bound is
  Bush's, since the alphabet size 3 does not exceed the strength s; ChatGPT gave a second route through the Delsarte
  bound A_3(5, 3) <= 18. Exhaustive search also finds no OA(27, 5, 3, 3).
- **Above saturation, s >= 3, m >= s + 2:** H(U) >= s log2 3 + (1/3) log2(4/3) (ChatGPT). Heavy seeds number at most
  18 · 3^(s-3), so a majorization argument applies.

`partial_disclosure_check.py` computes block 1's leakage exactly by brute force for these constructions (m = 3 and 4,
t = 0, 1, 2); every posterior is uniform on 6 points. Negative controls (a shared seed with t = 1; a strength-2
array with t = 2) fail as they should. Orthogonal arrays and the Rao, Bush and Plotkin bounds are classical. What is
specific here is their necessity in every optimal block-separable protocol. The theorem does not cover mixed-block
queries or approximate leakage.

**Theorem 12 (seed-count divisibility; ChatGPT, audited).** In the setting of Theorem 9, with R the optimal support
size and D = R/gcd(R, N), a tape of M equally likely seeds that attains the optimum for every block and every choice
of t known inputs has D^(t+1) dividing M. For the family of Theorem 5, D = N/B - 1.

*Proof.*
1. For s = 1: every local posterior is uniform on R points, and counting the input-seed pairs of a tile gives
   NM = R Σ_a n_a.
2. Inductive step: condition on one block's input and transcript. This leaves the tape uniform on n_a seeds and
   independent of the other inputs, and the other blocks must be optimal against t - 1 further known inputs.
3. So D^t divides each n_a, hence NM/R, and N/gcd(N, R) is coprime to D. ∎

Consequences at N = 8 (`finite_randomness_check.py`):
- *t = 1, 5 <= m <= 7.* Nine seeds are impossible and M must be a multiple of 9. The three-level columns of the
  classical L18 array form an OA(18, 7, 3, 2), whose 18 seeds give leakage exactly 2/7 for every block against every
  single known input.
- *t = 2, m = 5.* M must be a multiple of 27, and 27 is impossible. An OA(54, 5, 3, 3), found by integer programming,
  gives 2/7 in all 30 cases.
- These are the least numbers of equally likely seeds. Whether non-uniform tapes do better in Shannon entropy is
  open.
- A robust form (ChatGPT): if D^(t+1) does not divide M, the mean excess leakage is at least
  (R - 1)/(4 ln 2 · s N^s (N - 1) M^2).

### 8.1 The storage analogue (ChatGPT; audited)

In the companion storage problem (public memory M, private label K, each block's posterior support feasible for the
105 obligations), zero leakage against any t = r - 1 disclosed blocks needs H(K|M) >= 3r, for arbitrary
nonlinear, stochastic encoders whose supports may overlap. Equality holds iff an index-one OA(8^r, m, 8, r) exists.
- **Supports.** A feasible support has at most 8 points, by counting collisions: a vector lies in 15 obligation
  kernels if it is a pair difference and in 9 otherwise. The 8-point ones are exactly the 64 translates of A, by the
  star structure of intersecting pairs.
- **Extraction.** Every translate of A meets the subspace C in exactly one point. At equality, the points of C in a
  label's supports form a word, and two words agree in at most r - 1 places.
- **Thresholds.** At r = 3 this gives m <= 10 (Rao's bound after fixing one coordinate), attained by the hyperoval
  code over F_8, settling the question left open in MULTIBLOCK.md for overlapping supports.
- **Beyond saturation.** Bounding the number of near-optimal labels by Plotkin's bound gives
  H(K|M) >= 6.01240616650641 (r = 2, m >= 10) and 9.00155288379756 (r = 3, m >= 11). The ovoid code over F_8 gives
  H(K|M) <= 12 for m <= 65 at r = 3.

The orthogonal arrays, MDS codes, Plotkin bound, hyperovals and ovoids are classical. The candidate contributions are
the extraction from arbitrary representations and the entropy bounds near saturation. All checks are in
`storage_oa_audit.py`.

## 9. Relation to prior work and priority

| Area | What is established there | What is specific here |
|---|---|---|
| Private computation, additional information (Kushilevitz; Bar-Yehuda et al. 1993; Jakoby and Liśkiewicz 2005; Feigenbaum et al. 2014) | Minimizing information beyond f's value; randomization's effect depends on the measure | Exact frontiers for one function family, under a parity interface with a private channel |
| Contextual privacy (Haupt and Hitzig) | Protocols that avoid superfluous revelation | (principle only) |
| Covert learning (Canetti and Karchmer, TCC 2021) | Learning through monitored oracle queries; public-then-private phases | Our observer sees public queries only; the target is a known function |
| Parity decision trees (Gavinsky; Besselman et al., CCC 2025) | Leaves are affine subspaces; direct sums | Lemma 1 is standard |
| Orthogonal arrays and MDS codes (Rao 1947; Bush 1952; MDS conjecture; additive MDS codes: Ball, Gamboa, Lavrauw 2023) | Length bounds, constructions | Theorem 7 reduces any parity architecture to these objects |
| Wiretap channel II (Ozarow and Wyner 1984); Reed–Solomon secret sharing (McEliece and Sarwate 1981) | Coset coding against observers of t symbols | The constructions of section 8 are instances |
| Rate-distortion secrecy (Yamamoto 1997; Schieler and Cuff 2014) | Key rate against eavesdropper payoff; disclosure changes the answer | The observer dichotomy of section 8 is their dichotomy |
| Graph capacities and qualitative independence (Gargano, Körner and Vaccaro 1994); coding for computing (Orlitsky and Roche 2001) | The same subspace-count f_d appears in extremal set theory, with a different objective; functional compression against side information | The static storage profile of section 7 is not new as an extremal quantity; only its operational comparison is ours |
| Classification of small MDS codes (Kokkala and Östergård 2016) | Exhaustive classifications over small alphabets | Does not reach F_16, so it does not settle section 8 at t >= 3 |
| Randomness complexity of private computation (Kushilevitz and Rosén 1994; Kushilevitz and Mansour 1996; Kushilevitz, Ostrovsky and Rosén 1998/2003; Blundo, De Santis, Persiano and Vaccaro 1999; Kushilevitz, Ostrovsky, Prouff, Rosén, Thillard and Vergnaud 2019; Goyal, Ishai and Song 2022; Couteau and Rosén; Dittmer and Ostrovsky, ICALP 2026) | Random bits needed by perfect multiparty private protocols; trade-offs with rounds; amortization over repeated computations; exact small counts (2 bits with helper parties for any circuit; 5 bits for n-party AND) | The question of section 6 is theirs. Our setting differs (one agent, a public and a private channel, a partial-leakage optimum), and the exact counts are ours. Theorem 8 is a direct-sum statement of the kind they study for XOR; the observer dependence of amortization (section 8) is specific to our observers |
| Plotkin's bound; orthogonal arrays from ovoids (Bose 1947) | Code-size bounds; strength-3 arrays from elliptic quadrics | Used as stated in section 8.1 |
| Delsarte's linear-programming bound (1973); the L18 array and small strength-3 arrays (Hedayat, Sloane and Stufken 1999; Brouwer, Cohen and Nguyen 2006); Pinsker's inequality | Code bounds; existence tables for small orthogonal arrays; divergence bounds | Used as stated in sections 6.6 and 8; the reductions to them are ours |

Searches so far (OpenAlex, arXiv and the web, December 2026) found none of Theorems 1-12 or the seed
counts of section 6 stated for this setting (Theorem 4 is a standard min-entropy argument; only its use here is
ours). The questions themselves are established: least leakage is the private-computation question with additional
information, and least randomness is the randomness-complexity question of private computation (row above). A search for exact randomness counts in single-agent parity protocols found
nothing, but that literature is large and was only sampled. These searches were made by the authors' assistants;
an expert in private computation and in coding theory should repeat them before submission.

## 10. Open problems

1. The least seed entropy at k = 1 (between 2.48 and log2 6; six atoms must be equal, a law near six equal seeds
   cannot do better, and seven-atom laws are mixtures of six-equal-seed laws; it would follow in general from: every
   feasible ray other than six equal seeds has entropy above log2 6) and at k = 3 (at most 2.922). Conjecture: log2 6 at k = 1. Also the least entropy of drawn coins, H(C | X), at k = 1 and k = 3.
2. Least seed support at k = 3 (at most 8).
3. Whether Theorem 4 is attained at budgets with r > N/2 outside the family of Theorem 5; randomness composition
   with cross-block adaptive queries (Theorem 8 assumes block-separable protocols).
4. Deterministic attainment of Theorem 1 for N > 8.
5. The marginal (no disclosure) observer in cross-block acquisition; the least private storage entropy beyond
   saturation (between 9.0016 and 12 bits for 11 <= m <= 65 at t = 2, section 8.1); the least tape entropy beyond
   saturation in Theorem 9 (at N = 8, t = 1: between 3.3083 and 4.7549 bits for 5 <= m <= 13).
6. Interfaces between parity queries and arbitrary queries (coordinate queries, subspace membership).
7. Sharp constants in Theorem 10 (the k = 1 and k = 3 rounding experiments use larger designs than the six- and
   ten-seed ones); the least leakage with exactly b fair coins for small b > 1.

## Appendix A. Reproducibility

All scripts are in `research/closure-caching/coincidence/`; outputs in `results/`.

| Claim | Script | Output |
|---|---|---|
| Depth-5 deterministic frontier (N = 8), feasibility criterion | `acquisition_audit.py` | `results/acquisition/acquisition_audit.json` |
| k = 4 three-seed construction | `hidden_randomness_exact.py`, `verify_hidden_k4.py` | `results/acquisition/` |
| Theorem 3 at N = 8 (all k) and N = 16 (samples) | `verify_randomized_frontier.py` | `results/randomized/verify_randomized_frontier.json` |
| Fixed P | `fixed_P_check.py` | `results/randomized/fixed_P_check.json` |
| Least coin entropy in the construction family | `coin_entropy_search.py`, `verify_low_entropy.py` | `results/randomized/` |
| Six and ten equal seeds; 8-seed coupling | `seeds_verify.py` | `results/randomized/seeds_verify.json` |
| Per-tile relaxation (k = 1, 3, 4) | `seed_relaxation.py` | `results/seeds/seed_relaxation_*.json` |
| k = 1 seed polytope: largest atom (exact LP certificates), quarter-atom vertices | `seed_polytope_k1.py`, `seed_polytope_vertices.py` | `results/seeds/seed_polytope_k1.json`, `results/seeds/seed_polytope_vertices.json` |
| Coin reuse; coordinate queries | `randomness_reuse_interface.py` | `results/randomized/randomness_reuse_interface.json` |
| Theorem 5 family (N = 8 to 64) | `verify_B_family.py` | `results/seeds/verify_B_family.json` |
| Shared seed against three observers | `amortization_check.py` | `results/seeds/amortization_check.json` |
| k = 1 entropy: ChatGPT's four polytopes reproduced; triple-merging system | `k1_entropy_certificate.py` | `results/seeds/k1_entropy_certificate.json` |
| Theorem 9: structure, arrays, nonexistence, exact leakage, heavy-seed bounds | `partial_disclosure_check.py` | `results/seeds/partial_disclosure_check.json` |
| k = 1 entropy: branch-and-bound certificates (lemmas, group relaxation, global constraint, automatic merging) | `k1_group_certificate.py` | `results/seeds/k1_group_certificate_*.json` |
| k = 1: integer-incidence feasibility, six-atom check to 120, seven-atom search to 160 | `seven_atom_search.py` | `results/seeds/seven_atom_search.json` |
| k = 1: local theorem checks (diameter lemma, constants) | `local_theorem_checks.py` | `results/seeds/local_theorem_checks.json` |
| k = 1: equality spaces, seven atoms (eight atoms: partial run) | `equality_spaces.py` | `results/seeds/equality_spaces_7*.json`, `results/seeds/seven_atom_structure_check.json` |
| k = 1: robust exclusion balls; certificate with balls (2.48) | `robust_balls.py`, `k1_iterate.py`, `k1_group_certificate.py` (flags tv, balls) | `results/seeds/robust_balls.json`, `results/seeds/k1_iterate_*.json` |
| Theorems 10-12: fair-coin bounds, one-coin construction, L18 and OA(54,5,3,3), Krawtchouk certificate | `finite_randomness_check.py` | `results/seeds/finite_randomness_check.json` |
| Storage extraction, supports, entropy bounds, ovoid and hyperoval codes | `storage_oa_audit.py` | `results/storage/storage_oa_audit.json` |
| Multiblock frontiers, t = 1 thresholds, incidence ranks | `multiblock_audit.py` | `results/multiblock/multiblock_audit.json` |
| Hyperoval codes (t = 2) | `hyperoval_check.py` | `results/multiblock/hyperoval_check.json` |

## References

- Ball, S., Gamboa, G., Lavrauw, M. On additive MDS codes over small fields. Adv. Math. Commun. 17 (2023) 828-844. doi:10.3934/amc.2021024
- Bar-Yehuda, R., Chor, B., Kushilevitz, E., Orlitsky, A. Privacy, additional information, and communication. IEEE Trans. Inf. Theory 39 (1993) 1930-1943. doi:10.1109/18.265501
- Besselman, T., Göös, M., Guo, S., Maystre, G., Yuan, W. Direct sums for parity decision trees. CCC 2025. doi:10.4230/LIPIcs.CCC.2025.16
- Blundo, C., De Santis, A., Persiano, G., Vaccaro, U. Randomness complexity of private computation. Comput. Complex. 8 (1999) 145-168. doi:10.1007/s000370050025
- Bose, R. C. Mathematical theory of the symmetrical factorial design. Sankhyā 8 (1947) 107-166.
- Brouwer, A. E., Cohen, A. M., Nguyen, M. V. M. Orthogonal arrays of strength 3 and small run sizes. J. Statist. Plann. Inference 136 (2006) 3268-3280. (ChatGPT's draft named the third author as van Dam; corrected.)
- Bush, K. A. Orthogonal arrays of index unity. Ann. Math. Statist. 23 (1952) 426-434. doi:10.1214/aoms/1177729387
- Canetti, R., Karchmer, A. Covert learning: how to learn with an untrusted intermediary. TCC 2021; IACR ePrint 2021/764.
- Couteau, G., Rosén, A. Random sources in private computation. IACR ePrint 2023/074.
- Delsarte, P. An algebraic approach to the association schemes of coding theory. Philips Res. Rep. Suppl. 10 (1973).
- Dittmer, S., Ostrovsky, R. On randomness complexity of 1-private protocols. ICALP 2026, LIPIcs 374, 79:1-79:23. doi:10.4230/LIPIcs.ICALP.2026.79
- Feigenbaum, J., Jaggard, A. D., Schapira, M. Approximate privacy: foundations and quantification. ACM Trans. Algorithms 10 (2014). doi:10.1145/2601067
- Gargano, L., Körner, J., Vaccaro, U. Capacities: from information theory to extremal set theory. J. Combin. Theory Ser. A 68 (1994) 296-316. doi:10.1016/0097-3165(94)90108-2
- Gavinsky, D. Unambiguous parity-query complexity. arXiv:2401.11274 (2024).
- Goyal, V., Ishai, Y., Song, Y. Tight bounds on the randomness complexity of secure multiparty computation. CRYPTO 2022.
- Haupt, A., Hitzig, Z. Contextually private mechanisms. arXiv:2112.10812.
- Hedayat, A. S., Sloane, N. J. A., Stufken, J. Orthogonal Arrays: Theory and Applications. Springer, 1999.
- Jakoby, A., Liśkiewicz, M. Revealing additional information in two-party computations. ASIACRYPT 2005. doi:10.1007/11593447_7
- Kokkala, J. I., Östergård, P. R. J. Further results on the classification of MDS codes. Adv. Math. Commun. 10 (2016) 489-498. doi:10.3934/amc.2016020
- Kushilevitz, E., Mansour, Y. Randomness in private computations. PODC 1996, 181-190.
- Kushilevitz, E., Ostrovsky, R., Rosén, A. Amortizing randomness in private multiparty computations. PODC 1998; SIAM J. Discrete Math. 16 (2003) 533-544. doi:10.1137/S089548010135274X (the first revision of this manuscript gave a wrong venue)
- Kushilevitz, E., Ostrovsky, R., Prouff, E., Rosén, A., Thillard, A., Vergnaud, D. Lower and upper bounds on the randomness complexity of private computations of AND. TCC 2019, LNCS 11892. doi:10.1007/978-3-030-36033-7_15
- Kushilevitz, E., Rosén, A. A randomness-rounds tradeoff in private computation. CRYPTO 1994. doi:10.1007/3-540-48658-5_36
- McEliece, R. J., Sarwate, D. V. On sharing secrets and Reed-Solomon codes. Commun. ACM 24 (1981) 583-584. doi:10.1145/358746.358762
- Orlitsky, A., Roche, J. R. Coding for computing. IEEE Trans. Inf. Theory 47 (2001) 903-917. doi:10.1109/18.915643
- Ozarow, L. H., Wyner, A. D. Wire-tap channel II. AT&T Bell Lab. Tech. J. 63 (1984) 2135-2157. doi:10.1002/j.1538-7305.1984.tb00072.x
- Plotkin, M. Binary codes with specified minimum distance. IRE Trans. Inf. Theory 6 (1960) 445-450.
- Rao, C. R. Factorial experiments derivable from combinatorial arrangements of arrays. J. R. Stat. Soc. Suppl. 9 (1947) 128-139. doi:10.2307/2983576
- Schieler, C., Cuff, P. Rate-distortion theory for secrecy systems. IEEE Trans. Inf. Theory 60 (2014) 7584-7605. doi:10.1109/TIT.2014.2365175
- Yamamoto, H. Rate-distortion theory for the Shannon cipher system. IEEE Trans. Inf. Theory 43 (1997) 827-835. doi:10.1109/18.568694
