# Private Acquisition Through Parity Queries: Exact Leakage Frontiers and Randomness Complexity

Working manuscript, 25 December 2026; second revision of sections 6.4, 8 and 9, with the audit in
RANDOMNESS_STORAGE_AUDIT.md. Michele Joseph, with results developed jointly with two AI assistants (ChatGPT and
Claude); attribution is given result by result in section 1.3. Every computational statement is reproducible from the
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
(log2(N/B - 1) bits at k = N - B - 2) and at k = 1 for the number of seeds, with bounds elsewhere. We also show:
- the frontiers depend on the query interface and on what the observer knows, not on the static data alone;
- cross-block parity acquisition gives no gain against an observer who knows the other blocks;
- zero leakage against observers who know t other blocks, at the minimal private cost, is possible exactly up to the
  length of an additive MDS code, which gives exact thresholds for t = 1 and t = 2;
- randomness adds up across blocks against an observer who knows the other blocks, but a single shared seed suffices
  against one who sees only transcripts.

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
   - k = 1 (all N): exactly 6 seeds; entropy between 9/4 and log2 6, with every law whose probabilities are
     multiples of 1/16 or 1/24 and whose entropy is below log2 6 ruled out by computation.
   - k = 3 (N = 8): at most 8 seeds; equal seeds must number a multiple of 10 (10 suffice); entropy at most 2.922.
   - No fixed number of fair coin flips attains the frontier at k = 1, 3, 4.
5. **Interface and observer dependence (section 7).** One instance has two frontiers depending on whether coins are
   visible. Coordinate queries need depth 6 instead of 5. Arbitrary binary queries give zero leakage at k = 0.
6. **Multiblock (section 8).**
   - Cross-block parity queries give no gain against an observer who knows the other blocks; the optimum concentrates
     privacy.
   - Randomness composition: against an observer who knows the other blocks' inputs and transcripts, optimal blocks
     need their seed entropies added (Theorem 8). Against an observer who sees every transcript but not the other
     inputs, one shared seed is optimal for every block: whether randomness amortizes depends on the observer.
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

**Seed entropy at k = 1.** ChatGPT's bound 9/4 <= H(U) <= log2 6 is correct. We checked the majorization step: the
top four masses sum to at most 7/8, each mass is at most 1/4, so (1/4, 1/4, 1/4, 1/8, 1/8) majorizes every feasible
law, and Schur concavity gives H >= 9/4. A per-tile relaxation (section 6.5) rules out further specific laws.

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
  probabilities (1/5, 1/5, 1/10 × 6) and H(U) = 2.922 bits. (In terms of the coins drawn during a run, conditioned on
  the input, the same design uses 2.422 bits; the two measures differ because coins can be drawn adaptively.)
  Whether 2.922 is least is open.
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

So the gap 9/4 <= H(U) <= log2 6 at k = 1 is not closed. What is now known: any law below log2 6 must use
probabilities outside (1/16)Z and (1/24)Z. We conjecture that log2 6 is the answer. Closing the gap needs either a
bound on the top-t masses of P for t = 5, 6 or an argument that uses more than one tile.

**k = 4.** Every law with probabilities in (1/8)Z or (1/12)Z and entropy below log2 3 (27 laws) is infeasible. This
agrees with Theorem 4, which settles the case for all laws.

**k = 3.** Of the 38 laws with probabilities in (1/10)Z and entropy below 2.922 (these include every law of this
denominator with at most 7 atoms), we ran 15 before stopping for time:
- 10 infeasible;
- 3 time-limited with a seed of 6/10, settled as infeasible by the bound p <= 1/2 of 6.4;
- 2 time-limited with a seed of 1/2, (5, 4, 1)/10 and (5, 3, 1, 1)/10, which remain open;
- the other 23 (three with a seed of 1/2, twenty with every seed at most 4/10) were not run.

So the questions of 6.4 at k = 3 (fewer than 8 seeds, entropy below 2.922) stay open.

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

Searches so far (OpenAlex, arXiv and the web, December 2026) found none of Theorems 1-8 or the seed
counts of section 6 stated for this setting (Theorem 4 is a standard min-entropy argument; only its use here is
ours). The questions themselves are established: least leakage is the private-computation question with additional information, and least randomness is the randomness-complexity question
of private computation (row above). A search for exact randomness counts in single-agent parity protocols found
nothing, but that literature is large and was only sampled. These searches were made by the authors' assistants;
an expert in private computation and in coding theory should repeat them before submission.

## 10. Open problems

1. The least seed entropy at k = 1 (between 9/4 and log2 6; section 6.5 rules out every law with probabilities in
   (1/16)Z or (1/24)Z below log2 6) and at k = 3 (at most 2.922). Conjecture: log2 6 at k = 1.
2. Least seed support at k = 3 (at most 8).
3. Whether Theorem 4 is attained at budgets with r > N/2 outside the family of Theorem 5; randomness composition
   with cross-block adaptive queries (Theorem 8 assumes block-separable protocols).
4. Deterministic attainment of Theorem 1 for N > 8.
5. The marginal (no disclosure) observer in cross-block acquisition; the least private storage entropy beyond
   saturation (between 9.0016 and 12 bits for 11 <= m <= 65 at t = 2, section 8.1).
6. Interfaces between parity queries and arbitrary queries (coordinate queries, subspace membership).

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
| Storage extraction, supports, entropy bounds, ovoid and hyperoval codes | `storage_oa_audit.py` | `results/storage/storage_oa_audit.json` |
| Multiblock frontiers, t = 1 thresholds, incidence ranks | `multiblock_audit.py` | `results/multiblock/multiblock_audit.json` |
| Hyperoval codes (t = 2) | `hyperoval_check.py` | `results/multiblock/hyperoval_check.json` |

## References

- Ball, S., Gamboa, G., Lavrauw, M. On additive MDS codes over small fields. Adv. Math. Commun. 17 (2023) 828-844. doi:10.3934/amc.2021024
- Bar-Yehuda, R., Chor, B., Kushilevitz, E., Orlitsky, A. Privacy, additional information, and communication. IEEE Trans. Inf. Theory 39 (1993) 1930-1943. doi:10.1109/18.265501
- Besselman, T., Göös, M., Guo, S., Maystre, G., Yuan, W. Direct sums for parity decision trees. CCC 2025. doi:10.4230/LIPIcs.CCC.2025.16
- Blundo, C., De Santis, A., Persiano, G., Vaccaro, U. Randomness complexity of private computation. Comput. Complex. 8 (1999) 145-168. doi:10.1007/s000370050025
- Bose, R. C. Mathematical theory of the symmetrical factorial design. Sankhyā 8 (1947) 107-166.
- Bush, K. A. Orthogonal arrays of index unity. Ann. Math. Statist. 23 (1952) 426-434. doi:10.1214/aoms/1177729387
- Canetti, R., Karchmer, A. Covert learning: how to learn with an untrusted intermediary. TCC 2021; IACR ePrint 2021/764.
- Couteau, G., Rosén, A. Random sources in private computation. IACR ePrint 2023/074.
- Dittmer, S., Ostrovsky, R. On randomness complexity of 1-private protocols. ICALP 2026, LIPIcs 374, 79:1-79:23. doi:10.4230/LIPIcs.ICALP.2026.79
- Feigenbaum, J., Jaggard, A. D., Schapira, M. Approximate privacy: foundations and quantification. ACM Trans. Algorithms 10 (2014). doi:10.1145/2601067
- Gargano, L., Körner, J., Vaccaro, U. Capacities: from information theory to extremal set theory. J. Combin. Theory Ser. A 68 (1994) 296-316. doi:10.1016/0097-3165(94)90108-2
- Gavinsky, D. Unambiguous parity-query complexity. arXiv:2401.11274 (2024).
- Goyal, V., Ishai, Y., Song, Y. Tight bounds on the randomness complexity of secure multiparty computation. CRYPTO 2022.
- Haupt, A., Hitzig, Z. Contextually private mechanisms. arXiv:2112.10812.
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
