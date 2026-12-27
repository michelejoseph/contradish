# Audit: global entropy rigidity at k = 1 (H >= log2 6, equality only for six equal seeds)

26 December 2026. This note audits ChatGPT's `PROOF.md`, "Global Shannon entropy rigidity in the
triangle-incidence model": a computer-assisted proof. Only the proof text arrived; ChatGPT's `verify.py` and C++
code did not. Every computation below is my own, written from the proof's description. Earlier notes are not
edited.

Labels: **proof** (an argument checked line by line), **computation**, **open**. Scope is the abstract
fixed-tile triangle model of `ENTROPY_RIGIDITY_AUDIT.md`. Feasibility there is necessary for an optimal k = 1
protocol, by the reduction already in the manuscript. This note does not re-audit that reduction.

## 0. Verdict

| Item | Verdict |
|---|---|
| Elementary facts (k >= 6, p_i <= 1/4, w + p_i <= 1/2) | **proof valid** |
| Local rigidity: TV(p, u) <= 1/32 implies H >= log2 6, equality only at u | already audited (`ENTROPY_RIGIDITY_AUDIT.md`, section 5) |
| Six-head projection: conditions (1) and (2), monotone in p, so testing at the lower corner is safe for every real p in a box | **proof valid** |
| Corner and partition pruning; union-span and full incidence systems mod 3 | **proof valid** (necessary conditions only, which is all the cover uses) |
| Box tightening and the majorization entropy lower bound | **proof valid** |
| Finite cover of [0, 1/4]^6 | **computation, reproduced exactly** by an independent implementation (`global_k1_cover.py`) |
| N = 8 realization of six equal seeds | **computation, replayed** |
| **Theorem: every feasible law has H(p) >= log2 6, with equality iff p is uniform on six colours, for every N = 2^d, d >= 3** | **established in the abstract model**, given the soundness arguments above and the reproduced cover |

**Consequence for the manuscript.** Open problem 1 of `PAPER_PRIVATE_ACQUISITION.md` (section 10) is settled at
k = 1: the least seed entropy is exactly log2 6, attained only by six equal seeds. The lower bound comes from this
theorem and the reduction; the upper bound from the six-equal-seed protocol already in the manuscript. The interval
"between 2.48 and log2 6" (Summary item 4 and section 6.2) should be replaced by this result, with the earlier
certificates kept as history. The k = 3 question stays open.

## 1. Soundness arguments (checked)

- **Elementary facts.**
  - A vertex cannot have one corner, since a corner has mass 2w <= 2/3. All vertices having two corners would give
    3T = 2N, impossible for N a power of two. So some vertex has at least three corners of at least two colours
    each, and k >= 6.
  - Opposite an edge whose group contains i, the corner has mass 2w and does not contain i, while i lies in another
    corner of mass at least 2p_i. Hence w + p_i <= 1/2, and p_i <= w gives p_i <= 1/4.
- **Projection.**
  - A projected triangle with largest tracked group mass z has true weight w >= z.
  - It uses mass 3w and none of the omitted head colours, giving condition (1): 3z + p(F \ U) <= 1.
  - w + p_i <= 1/2 gives condition (2): 2(z + max_{i in U} p_i) <= 1.
  - Both left-hand sides are nondecreasing in every coordinate, so patterns allowed at the box's lower corner
    contain the patterns allowed anywhere in the box.
  - Patterns are not required to have equal projected masses (tail colours may make up the difference), so the
    relaxation is safe.
- **Vertex partitions.** The tracked parts of the corners at a vertex partition the six head colours. Corners with
  empty tracked part are dropped. A nonempty mask that occurs twice in one triangle sits at two different vertices
  and is counted twice.
- **Mod-3 systems.**
  - Each colour lies in N/2 edge groups: a perfect matching has N/2 edges, each in exactly one triangle. N/2 is a
    power of two, hence a unit mod 3, so the all-ones vector lies in the F_3 span of the union indicators.
  - In the full system, each nonempty corner mask is counted once by triangles and once by vertex partitions, and
    the vertex count is N. Scaling by (N/2)^(-1) gives the target (1, 0, 2).
  - Using a superset of the true columns cannot produce a false exclusion.
- **Box tightening.** Lower bounds propagate down the sorted order, upper bounds propagate up, and u_i <=
  1 - sum_{j != i} l_j. All three preserve every sorted feasible point. My implementation iterates to a fixed point
  rather than three passes; both are sound, and the counts agree.
- **Majorization bound.**
  - The prefix bound Q_j = min(sum_{i<=j} u_i, 1 - sum_{i>j, i<=6} l_i) holds for every head in the box.
  - The greedy head is sorted. Tail atoms are at most p_6 <= u_6, so the appended u_6-atoms keep the prefix
    domination beyond six.
  - Both vectors sum to 1, so Schur concavity gives H(greedy) <= H(p).
- **Equality.** Entropy leaves have H > log2 6, and exclusion leaves contain no feasible law. So a feasible law with
  H <= log2 6 lies in a local-rigidity leaf, where it must be u.

## 2. Independent cover (computation)

`global_k1_cover.py` (mine; numpy; runs in about 10 s) generates the 714 projected triangle patterns and the 203
vertex partitions independently, and applies the tests in the proof's order.

| Count | ChatGPT (`PROOF.md` section 7) | `global_k1_cover.py` |
|---|---|---|
| nodes | 7,467 | 7,467 |
| binary splits | 3,733 | 3,733 |
| strict entropy leaves | 2,193 | 2,193 |
| union-span exclusions | 392 | 392 |
| corner-pruning exclusions | 555 | 555 |
| full-incidence mod-3 exclusions | 530 | 530 |
| local-rigidity leaves | 64 | 64 |
| empty / unresolved | 0 / 0 | 0 / 0 |

- **Floating point.** My entropy test is in floating point, so I recorded its margins. The smallest margin of any
  entropy leaf above log2 6 is **1.641 × 10^-5 bits**, about eleven orders of magnitude above the rounding error of
  a sum of at most a few thousand terms. ChatGPT's verifier uses exact rational bounds instead.
- **Robustness.**
  - Demanding a margin of 10^-6 leaves the tree unchanged.
  - Demanding 10^-4 needs 7,471 nodes (two more exclusions) and still closes, with smallest margin
    1.531 × 10^-4 bits.

## 3. Sharpness (computation)

ChatGPT's N = 8 realization of six equal seeds was replayed:
- triangles (1,2,16), (1,4,8), (2,8,32), (3,12,48), (4,16,32), (10,17,36);
- vertex partitions (3,60), (5,18,40), (9,34,20), (15,48), (17,46), (27,36), (51,12), (53,10).

The checks:
- groups pairwise disjoint and of equal size;
- every vertex partitions the six colours;
- each colour lies in exactly N/2 = 4 edge groups;
- w + p <= 1/2;
- the 18 corners are matched by backtracking to the 18 vertex slots, with each triangle's three corners at distinct
  vertices.

## 4. What remains

- An independent re-audit of the reduction from parity-query protocols to the triangle model, which ChatGPT also
  leaves out of scope. The manuscript's audited version is the one relied on here.
- k = 3 (at most 2.922 bits), and the drawn-coin entropy H(C | X) at k = 1 and k = 3.
- Priority: none claimed. The techniques (box branch-and-bound, majorization, modular incidence) are standard.
