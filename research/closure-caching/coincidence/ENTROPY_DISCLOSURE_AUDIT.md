# Audit: the k = 1 entropy bound 19/8, a further merging lemma, and randomness under partial disclosure

25 December 2026, third pass. Two ChatGPT results arrived as text:
1. a k = 1 seed-entropy lower bound of 19/8;
2. a partial-disclosure extension of the randomness composition theorem.

No code from ChatGPT arrived; every check below is my own. Earlier notes are unchanged; the manuscript is revised to
match. Status words: **valid** (proof checked), **checked** (exact computation), **evidence**, **open**.

## 0. Summary

- **19/8 at k = 1: valid and checked.** Every step of the proof holds in the per-tile relaxation. My independent
  rational vertex enumeration reproduces the four polytopes exactly: 23, 18, 10 and 10 vertices, every vertex at least
  19/8 by exact integer comparison, the minimum 19/8 attained at q = (1/4, 1/4, 1/4, 1/8, 1/16, 1/16).
- **New: a triple-merging lemma raises the bound to 2 + (1/4) log2 3 ≈ 2.39624 bits.** It excludes the extremal
  vector q, and an exact vertex enumeration over the combined system (576 polytopes) gives the new minimum. The
  remaining gap to log2 6 is 0.18872 bits.
- **The next obstacle is identified.** The minimizing vector (1/4, 1/4, 1/4, 1/12, 1/12, 1/12) is consistent with
  every lemma so far, but the per-tile 0/1 program already showed it infeasible. A further lemma therefore exists;
  I have not found it.
- **Partial disclosure: valid and checked.**
  - Under strong disclosure, H(U) >= s log2 q with s = t + 1 and q = N/B - 1.
  - Equality holds iff an index-one OA(q^s, m, q, s) exists.
  - Above saturation, the heavy-seed coding argument gives quantitative entropy bounds.
  - Exact brute-force leakage checks of the constructions passed, and two negative controls failed as expected.
- **One extra exact threshold.** At N = 8, t = 2, the threshold is exactly m <= 4. Bush's bound applies because the
  alphabet size 3 does not exceed the strength 3, and exhaustive search confirms that no OA(27, 5, 3, 3) exists.
- **The two k = 3 entropy figures are different quantities, and both are correct.**
  - 2.422 bits is the average entropy of the coins drawn during a run, given the input, in the construction family.
  - 2.922 bits is the entropy of a complete seed (one deterministic tree).

  Every lower bound in the manuscript is stated for the seed. Section 4 says which also hold for drawn coins.

## 1. The 19/8 proof (ChatGPT): valid

The per-transcript relaxation: on one tile, each transcript has a 3-point posterior; a seed puts at most one pair in
it; the three edge groups (seeds contributing each edge) have equal weight w. Write δ_j for the mass outside the j
largest seeds.

- **Top-four bound in the relaxation.** ChatGPT's earlier bound p_1 + ... + p_4 <= 7/8 is needed for merged atoms, so
  it must hold in the relaxation itself. It does:
  - If the sum exceeded 7/8, every top-four atom would exceed 1/8 > δ_4.
  - Then any two top-four atoms weigh at least 7/8 - 1/2 = 3/8 > 1/3 >= w.
  - So every triangle holding a top-four atom holds exactly three top-four occurrences.
  - But there are 2N such occurrences, which is not divisible by 3.
- **Obstruction for j = 4, 5.** Valid.
  - If p_j > δ_j, a group without a top-j atom weighs at most δ_j < w, so each group holds one.
  - With j < 6 atoms and 3 groups, some group holds exactly one, so w <= p_1 + δ_j; also 3w <= 1.
  - If two top-j atoms outweigh w, every such triangle holds exactly three top-j occurrences, against jN/2 not being
    divisible by 3.
- **Merging lemma.** Valid. I rechecked each case:
  - two large-containing groups: the third holds both mediums, and no large group holds a medium;
  - three large groups: no medium appears, via p_3 + p_5 > p_1 + δ;
  - one large group: impossible;
  - no large atom: impossible.

  So the two medium seeds have identical tile behaviour. Merging them is legitimate in the relaxation, and the top-four
  bound then fails.
- **Reduction.**
  - If δ_5 >= 1/16, the law is majorized by q.
  - Otherwise p_5 > δ_5, and the case split A/C × D/E with the tail coalesced is a valid lower bound.

**Reproduction** (`k1_entropy_certificate.py`, part A: vertices solved exactly in rationals, entropy compared by the
integer test prod a_i^a_i · 2^(D·target) <= D^D):

| Case | Vertices | All >= 19/8 (exact) | Least entropy | at |
|---|---|---|---|---|
| AD | 23 | yes | 2.40252 | (1/4, 1/4, 3/16, 5/32, 1/8, 1/32) |
| AE | 18 | yes | 2.41039 | (1/4, 1/4, 11/60, 3/20, 2/15, 1/30) |
| CD | 10 | yes | 2.375 = 19/8 | q |
| CE | 10 | yes | 2.42769 | (1/4, 1/4, 1/6, 1/6, 1/8, 1/24) |

H(q) = 19/8 exactly (exact test both ways). **19/8 is a valid lower bound for every N = 2^d.** The proof uses p <= 1/4,
the triangle structure and jN/2 not divisible by 3, all of which hold for every N.

## 2. New: a triple-merging lemma (M6)

Let p_1 >= ... >= p_6 be the six largest seeds and t the mass of the rest. Suppose all of:
- p_3 > p_4 + p_5 + t;
- p_3 + p_4 > p_1 + p_6 + t;
- p_3 + p_6 > p_1 + t;
- p_6 > t;
- p_4 > p_6 + t;
- t < 1/8.

Then no algorithm attains the k = 1 frontier.

*Proof.* Call seeds 1 to 3 large and 4 to 6 small. Consider a transcript (triangle) in which some small seed appears.
- **A large seed appears too.** Then w >= p_3.
  - A group without a large seed must hold all three smalls, since any two smalls plus the tail weigh at most
    p_4 + p_5 + t < p_3.
  - If exactly two groups hold large seeds, the third holds all three smalls.
  - If only one group holds large seeds, the other two would each need all three smalls: impossible.
  - If all three groups hold large seeds, each holds exactly one. If some group has no small, then w <= p_1 + t, and
    a group with a large and a small weighs at least p_3 + p_6 > p_1 + t. So no group has a small, contradicting the
    choice of triangle. If every group has one small, the group with seed 4 weighs at least p_3 + p_4 and the group
    with seed 6 at most p_1 + p_6 + t: again a contradiction.
- **No large seed appears.** Then w >= p_6 > t, so every group needs a small: one each. The group with seed 4 then
  weighs at least p_4 > p_6 + t, which bounds the group with seed 6.

So whenever a small seed appears, all three sit on the same edge of the same transcript. Seeds 4, 5 and 6 then have
identical tile behaviour, and merging them in the relaxation gives four atoms of mass 1 - t > 7/8, against the top-four
bound. ∎

The vector q satisfies all six hypotheses (1/4 > 3/16; 3/8 > 5/16; 5/16 > 1/4; 1/16 > 0; 1/8 > 1/16; 0 < 1/8), so M6
excludes it. (It also falls to a direct argument: in q, seeds 4, 5 and 6 can only appear together, and merging them
gives four seeds of 1/4, which 6.2 rules out.)

**Combined certificate** (`k1_entropy_certificate.py`, part B).
- **Variables:** (p_1, ..., p_6, t).
- **Constraints:** the base constraints, with J4, J5, the merging lemma M5 and M6 each written as the disjunction of
  its failed hypotheses. Every algorithm satisfies them, with no branching on the tail.
- **Tail:** the atoms after the sixth are each at most p_6, so they add at least t log2(t/p_6) bits beyond a
  coalesced atom. The region k (2^k p_6 <= t <= 2^(k+1) p_6, or t >= 32 p_6 for k = 5) adds a guaranteed k·t. The
  objective stays concave, so minima are at vertices.

| System | Polytopes | Least objective | At |
|---|---|---|---|
| without M6 (consistency check) | 96 | 19/8 (exact) | q |
| with M6 | 576 | 2.39624062518 | (1/4, 1/4, 1/4, 1/12, 1/12, 1/12), t = 0 |

- **Exact:** every vertex of the M6 system has objective >= 2.39. The least value, identified with 60-digit
  arithmetic, is 3/2 + (1/4) log2 12 = 2 + (1/4) log2 3.
- **Result (proved, given the audited lemmas):** H(U) >= 2 + (1/4) log2 3 ≈ 2.39624 at k = 1, for every N = 2^d.
  The gap to log2 6 shrinks from 0.20996 to 0.18872 bits.

**The next obstacle.** The vector (6, 6, 6, 2, 2, 2)/24 is consistent with J4, J5, M5 and M6, since its weight
patterns {L}, {L}, {4,5,6}; {L,4}, {L,5}, {L,6}; and {4}, {5}, {6} are all locally admissible. Yet the per-tile 0/1
program proved it infeasible (seed_relaxation_k1.json). The obstruction there is global (how occurrences of each
seed fit across transcripts), not local to one triangle. A counting argument over these three triangle types gives
only that the number of {L}, {L}, {4,5,6} triangles is a multiple of 3, which is no contradiction. **Open.**

## 3. Partial disclosure (ChatGPT): valid and checked

Setting: the B-family on m blocks with local seeds from a shared tape. The observer of block i sees every public
transcript (answers and tile label) and knows any t other inputs. Let s = t + 1 and q = N/B - 1.

- **Conditional atom bound.** Valid.
  - Given X_{J\i} and T_{-i}, the tape is still independent of X_i, because the protocols are block-separable.
  - Leakage averages over conditions, so every conditional protocol is optimal. The likelihood bound then gives
    P(T_i = a | X_J, T_{-i}) <= 1/q, and averaging keeps the bound under coarser conditioning.
  - The chain rule gives P(T_J = a | X_J) <= q^(-s), so every seed has probability at most q^(-s) and
    H(U) >= s log2 q.
- **Saturation.** Valid.
  - The law is uniform on q^s seeds, and every chain term equals log2 q, so each T_i takes q equiprobable values for
    each local input.
  - The words read off for a fixed input never agree on s coordinates. That makes an index-one OA(q^s, m, q, s).
  - The proof allows arbitrary block-separable local protocols.
- **Converse.** Valid and checked.
  - (E_i, V_i) is uniform for a uniform input whatever the seed, so unknown blocks reveal nothing about the tape. A
    known input reveals its seed.
  - Strength s then leaves A_i uniform given any s - 1 other seeds.
  - Exact structure checks: every transcript value arises from the same number of inputs under each of the 3 seeds,
    and the 3 seeds give 3 distinct transcripts for each input.
- **Heavy seeds.** Valid.
  - The bound q^(s-1) p on the value of a heavy seed follows from the conditional atom bound applied to s - 1 more
    coordinates. Since that exceeds 1/(q + 1), at most q values per coordinate carry heavy seeds.
  - Heavy seeds then form a q-ary code with pairwise agreement below s, and the majorization is as in the storage
    case.

**Exact leakage of block 1** (`partial_disclosure_check.py`; every input of the known blocks, every transcript of every
block, every seed; a posterior is accepted only if uniform on exactly 6 points):

| Case | Posteriors not uniform on 6 | Leakage |
|---|---|---|
| t = 0, m = 3, one shared seed | 0 | 2/7 |
| t = 1, m = 3, OA(9,4,3,2) columns 1-3, X_2 known (also X_3) | 0 | 2/7 |
| t = 1, m = 4, OA(9,4,3,2), X_2 known (also X_4) | 0 | 2/7 |
| t = 2, m = 4, rows (a, b, c, a+b+c), X_2, X_3 known (also X_3, X_4) | 0 | 2/7 |
| control: t = 1, m = 3, one shared seed, X_2 known | all | 6/7 |
| control: t = 2, m = 3, strength-2 array only, X_2, X_3 known | all | 6/7 |

**Arrays and thresholds at N = 8 (q = 3).**
- **t = 1.** OA(9,4,3,2) (rows (a, b, a+b, a+2b)) has strength 2. Rao gives m <= 4, and exhaustive search confirms it:
  the largest ternary code of length 5 and distance 4 has 6 words, fewer than 9. So 2 log2 3 bits suffice iff
  m <= 4. The 13 projective functionals on F_3^3 are pairwise uniform (checked), so 3 log2 3 bits suffice for m <= 13.
- **t = 2 (new exact threshold).** The rows (a, b, c, a+b+c) have strength 3 (checked). Bush's theorem for index-one
  arrays whose number of levels is at most the strength gives m <= strength + 1 = 4. Exhaustive search confirms it:
  there are 24 Latin cubes of order 3, and no pair of them extends the array to 5 columns. So 3 log2 3 bits suffice
  iff m <= 4, and ChatGPT's caution about strength three is unnecessary here.
- **Above saturation at t = 1 (lower bounds; exact optima open).** From Plotkin's bound
  B_0 <= floor(3(m - 1)/(m - 3)):

| m | B_0 | H(U) >= |
|---|---|---|
| 5 | 6 | 3.30827083453526 |
| 6 | 5 | 3.39841284836405 |
| 7, 8, 9 | 4 | 3.43299930663728 |
| >= 10 | 3 | 3.44661666762820 |

  These match ChatGPT's figures. They sit against 3 log2 3 = 4.7549 bits, which suffice for m <= 13.

**Scope** (as ChatGPT says): block-separable protocols, exact optimal leakage, and observers who see all transcripts.
Mixed-block queries and approximate leakage are not covered.

**Classical parts:** orthogonal arrays, the Rao, Bush and Plotkin bounds, limited independence from linear
functionals. **Candidate contribution:** the necessity of these arrays in every optimal block-separable protocol, and
the exact thresholds that follow.

## 4. The two k = 3 entropy figures

For a hidden-coin algorithm, let U be a complete seed (one deterministic tree) and C(x) the coins actually drawn on
input x. Then H(T | X) <= H(C | X) <= H(U).
- **2.422 bits** is E_x H(C | X = x) for the cheapest design found in the construction family. It is the
  `min_entropy_found_bits` of `coin_entropy_search.json`, which measures coins drawn adaptively. The directions are
  drawn with probabilities (2/5, 2/5, 1/5), H = 1.522, followed by an input-dependent choice of 5-set.
- **2.922 bits** is the least H(U) over couplings of those per-pair choices into complete seeds (`seeds_verify.json`):
  1.522 + 0.4(1.5) + 0.4(1.5) + 0.2(1.0).
- **Which bounds apply to which.**
  - The k = 1 bounds (9/4, 19/8, and now 2.396) and the support counts are about H(U).
  - Theorem 4's likelihood bound concerns transcripts, so it bounds H(T | X) and hence also H(C | X). At k = 4 this
    makes log2 3 a bound on drawn coins too.
  - At k = 1 Theorem 4 gives nothing (r = 3 < N/2). For the six-seed design H(C | X) = log2 3 + 1 = log2 6, and the
    least H(C | X) at k = 1 is open.

RANDOMIZED.md (preserved) calls 2.422 "least coin entropy". That is correct for drawn coins, and the manuscript now
names the quantity at each use.

## 5. Files

| File | sha256 (first 12) | Output |
|---|---|---|
| `k1_entropy_certificate.py` | 6e251cfda416 | `results/seeds/k1_entropy_certificate.json` |
| `partial_disclosure_check.py` | 12ce48afecff | `results/seeds/partial_disclosure_check.json` |
