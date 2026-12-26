# Symmetry-reduced certificates for the rectangular adversary, and what a proof would need

Status: open research note, 25 December 2026. Continues `RECTANGLE.md` (rectangular factorization and the
rectangular adversary L) and `NESTED.md` (the refined allocation F). Errata to those notes go here, not into them.
Nothing here proves the general conjecture L = R = F.

Notation as in `RECTANGLE.md`: a nested flag cell is a chain W^(h-1) ⊂ … ⊂ W^(0) of fixed pivot profiles over
F_q; states are parametrized as Ω_0 × Ω_1 × … (fibration); the yes-set of "v ∈ W^(j)" is a rectangle
Q_0(v) × … × Q_j(v) × Ω_{j+1} × …; L(A, t) is the value of the game in which the adversary keeps a rectangle A
and answers each query with a legal sub-rectangle (yes, or no on one factor).

**The target cell.** F_2^6, profiles (3,4,6) ⊃ (4,6) ⊃ (6): 1,024 states, factor sizes 128 × 4 × 2, 232 query
rectangles. Before this note: R(13) ∈ [4, 6], R(14) ∈ [3, 4], F(13) = 6, F(14) = 4. It is the only cell of the
1,794 in `NESTED.md`/`RECTANGLE.md` where R was not settled.

## 1. Symmetry (item 1 of the request)

**Group.** The unitriangular group U of the standard flag (all of the Borel group when q = 2) acts on each Schubert
cell, so it permutes the chain states of a nested flag cell.

**Invariance of the query family (proved).** For g in U, the permutation W ↦ gW maps the yes-set of the query
"v ∈ W^(j)" onto the yes-set of "gv ∈ W^(j)", because v ∈ W iff gv ∈ gW. The family of all queries is therefore
mapped onto itself by every g that preserves the cell. No independence of the factors is assumed.

**Restriction to product maps (needed, and checked).** The rectangular game needs more: g must send rectangles to
rectangles and "no on factor i" to "no on factor i". That holds exactly when g acts on Ω_0 × Ω_1 × … as a product
of bijections. `symmetry.py` computes the state permutation of every g from actual subspace membership, keeps the
product maps, and checks again, rectangle by rectangle, that each kept map sends the query family onto itself.

| cell | \|U\| | product maps | effective (distinct) maps | kernel | \|T\| translations | \|Λ0\| | T normal |
|---|---|---|---|---|---|---|---|
| F_2^5 (3,4,5)⊃(4,5)⊃(5), 512 states | 1,024 | 1,024 | 1,024 | 1 | 64 | 16 | yes |
| F_2^6 (3,4,6)⊃(4,6)⊃(6), 1,024 states | 32,768 | 8,192 | 8,192 | 1 | 128 | 64 | yes |

**A criterion (verified, not proved in general).** In both cells, g acts as a product map exactly when it never adds
a free basis vector of the outer level into a pivot position: g_{ic} = 0 whenever i is an outer pivot, c is an outer
free index, and i < c. `symmetry.py` checks this on all 33,792 elements; it agrees on every one. For the 1,024 cell
it forces 2 of the 15 above-diagonal entries to vanish, giving 2^13 = 8,192, as observed. I have not proved the
criterion for other profiles.

**Canonical form.** G = T ⋊ Λ0 with T the translations of Ω_0 (identity on inner factors) and Λ0 the stabiliser
of the origin. Because T is normal, min over λ ∈ Λ0 of the translation-canonical form of λ(A) (min over a ∈ A_0 of
A_0 − a, applied to the whole rectangle) is a G-invariant canonical form. rect2 also computes the stabiliser of every
search node and refutes one query per stabiliser orbit.

## 2. Certificates (items 2 and 3)

**Useless-query lemma.** Call a query useless at A if some legal response equals A. If every informative query at
(A, t) has a legal response A' with L(A', t − 1) ≥ K, then L(A, t) ≥ K. Proof: L is nonincreasing in the budget, so a
useless query cannot help; induct on t.

**Certificate.** A certificate that L(Ω, T) ≥ K is a set of nodes (A, t), each with ∏|A_i| ≥ K, such that at every
node with t > 0 each informative query is either refuted (a legal response whose image under a recorded group
element is a node with budget exactly t − 1) or mapped by a recorded element of Stab(A) onto a query with a smaller
index. Budgets fall by exactly one along every refutation edge, so the induction is well founded. Soundness uses
only: rectangle responses are truthful (`RECTANGLE.md` Theorem 2.1), the useless-query lemma, and invariance of the
query family under the recorded group elements.

**Independent verifier.** `verify_cert.py` shares no search code with `csrc/rect2.c`. It rebuilds the query
rectangles from subspace membership, checks that the solver input matches them, checks that every translation and
every Λ0 element is a product of bijections mapping the query family onto itself, and checks every node.

**Monotone antichains (item 2).** Monotonicity (A ⊆ B ⇒ L(A, t) ≤ L(B, t)) gives two pruning rules: a stored success
A' ⊆ A at budget ≥ t proves success at (A, t), and a stored failure B ⊇ A at budget ≤ t proves failure. They were
not needed for the 512 cell, and I have not implemented them: with canonical forms, "A' ⊆ A" must be tested as
"A' ⊆ g(A) for some g in G", and a stored antichain needs an index that supports that query. This is the next
engineering step if the plain search does not finish (§2.2).

### 2.1 The 512-state cell (validation)

| claim | verdict | nodes searched | certificate nodes | refutations | symmetry links | discovery | file | verification |
|---|---|---|---|---|---|---|---|---|
| L(9) ≥ 6 | FORCES | 10,942 | 10,929 | 200,796 | 72,415 | 2.8 s | 5.0 MB | 2.5 s, VERIFIED |
| L(9) ≥ 7 | NOT | 43 | | | | 9 ms | | |
| L(10) ≥ 4 | FORCES | 16,709 | 16,682 | 386,554 | 98,040 | 5.0 s | 8.9 MB | 6.2 s, VERIFIED |
| L(10) ≥ 5 | NOT | | | | | | | |

Times are from the first runs; a rerun under load (`csrc/rect2_512.txt`) took 3.7 s and 6.4 s to discover and
3.8 s and 6.0 s to verify, with identical node and record counts. Compressed, the certificates are 0.98 MB and
1.78 MB (`certificates/`, SHA-256 of the uncompressed files in `csrc/rect2_512.txt`).

The old solver (`rect.c`, translations only) needed 213,577 memoized states for L(9) ≥ 6: the full group reduces the
search about twentyfold. Since L ≤ R ≤ F, the FORCES certificates give L(9) = R(9) = F(9) = 6 and
L(10) = R(10) = F(10) = 4, now independently checkable. The NOT verdicts are search results, not certificates, but
they are also implied by L ≤ F.

### 2.2 The 1,024-state cell

**Status: unresolved.** rect2 (compiled with 4 words per set and a 2^23-entry memo table) ran on (t = 13, K = 6) for
its full limit of 7,000 s (about 114 minutes of processor time, 1.5 GB resident at the end), and on a second
processor on (t = 14, K = 4) for its limit of 6,500 s (about 103 minutes of processor time, 1.6 GB). Neither returned
a verdict and neither filled its memo table; both were stopped by the time limit. No certificate exists, so
R(13) ∈ [4, 6] and R(14) ∈ [3, 4] stand as before. The logs (`csrc/rect2_1024.txt`, `csrc/rect2_1024_t14.txt`)
hold only the start line, because rect2 reports at the end.

What would change this, in order of expected value: (1) the antichain pruning above; (2) printing progress and
writing partial certificates, so a long run is not lost at its limit; (3) iterative deepening on the threshold
(prove L(13) ≥ 5 first, which may be much cheaper, and would already raise the lower bound); (4) a longer run on a
machine with more memory.

Baseline for comparison (old solver, translations only, `csrc/baseline_1024.txt`): L(8) ≥ 28 in 45 s with 524,763
memoized states, L(9) ≥ 24 in 132 s with 2,269,231. The growth from t = 8 to t = 9 is about fourfold per budget step,
which puts a translation-only search at t = 13 well beyond these runs; the 64-fold extra symmetry of Λ0 recovers
only part of that.

## 3. Potential functions (item 4)

A potential Φ(A, t) with Φ(Ω, t) = F(t), Φ(A, 0) ≤ ∏|A_i|, and the one-step condition (for every query some legal
response A' has Φ(A', t − 1) ≥ Φ(A, t)) proves L ≥ F. Any valid Φ satisfies Φ ≤ L on every rectangle the game can
reach. I looked for counterexamples first.

**What a potential must see (`potential_checks.py`).** On the 512 cell, for 220 random outer sets A_0 of each size
(inner factors full) I computed the whole frontier t ↦ L(A_0 × Ω_1 × Ω_2, t) and asked whether three signatures of
A_0 determine it.

| \|A_0\| | sizes only: conflicting classes | which forms c·x are constant on A_0 | number of values of every form c·x |
|---|---|---|---|
| 2 | 0 of 1 | 0 of 14 | 0 of 14 |
| 3 | 1 of 1 | 8 of 9 | 0 of 90 |
| 4 | 0 of 1 | 0 of 8 | 0 of 163 |
| 6 | 1 of 1 | 1 of 1 | 6 of 163 |

- Sizes alone fail at |A_0| = 3: frontiers (24, 12, 6, 3, 2, 1, …) and (24, 16, 8, 4, 2, 1, …) for equal sizes.
- The set of constant forms, which is the extra information the `RECTANGLE.md` candidate uses, fails at |A_0| = 3 and
  6, in 9 of 10 classes.
- The full alphabet profile (number of distinct values of each of the 7 nonzero forms, a translation-invariant and
  much finer signature) still fails at |A_0| = 6: profile (4, 3, 3, 4, 4, 4, 4) carries frontiers
  (48, 24, 12, 6, 3, 2, 1, 1) and (48, 24, 12, 6, 4, 2, 1, 1).

So no potential that is a function of the residual alphabet sizes of linear forms can equal L. A valid potential could
still be smaller than L, so this does not refute the method; it shows that a tight potential must see more of the
geometry of A_0 than form alphabets, for instance how the values of different forms are coupled.

**The `RECTANGLE.md` candidate (`potential_candidate.py`): refuted in both precise readings.** The candidate was
stated informally. I tested two readings:
- Φ1: the refined allocation F on the cell's rows, each row's size replaced by the number of values its coordinate
  takes on A (a row constant on A costs nothing and unlocks the inner tests that need it);
- Φ2 = min(Φ1, ∏|A_i|), which repairs Φ1 at t = 0.

Both give Φ(Ω, 9) = 6 = F(9) at the root. Of the 26,299 rectangles reachable in at most 3 answers, 8,448 violate the
one-step condition. Example: A with factor sizes (4, 2, 1) at budget 6. Φ1 = Φ2 = 8, but the exact value is L(A, 6) = 1 (L(A, t) = 8, 4, 3, 2, 1, 1, 1 for t = 0..6), so
Φ > L and neither reading is a lower bound at all. The mechanism: row-projection sizes treat a 4-point outer set as
the product of its projections, which a single outer query splits 1 : 3.

Lesson: the outer factor must be measured by an exact one-factor quantity on A_0 itself (the one-factor game value,
which `RECTANGLE.md` Theorem 2.2 bounds by Alon–Füredi), not by row projections, and the signature tests above show
that even exact form alphabets are not enough. I have no repaired candidate.

## 4. Claims (a) and (b), separately (item 5)

(a) Mixed queries never help the algorithm against the rectangular adversary: L = L_unmixed.
(b) The unmixed frontier equals the allocation: L_unmixed = F (for nested cells, L_unmixed = R_unmixed).

Each is open. Neither implies the other: (a) is a statement about the adversary's game; (b) is about the unmixed game
and the allocation formula.

**Evidence already in hand.** In the 272 of 386 nontrivial cells where the sweep of `RECTANGLE.md` gave L = F at
every budget, L ≤ L_unmixed ≤ F forces both (a) and (b). The 512 cell now has certificates for both (§2.1).

**(a) is not a consequence of prefix closure (`prefix_closed_checks.py`).** Nested queries are prefix-closed: the
level-j truncation of a query is a query. I drew 3,000 random prefix-closed two-factor rectangle families (arbitrary
outer subsets, arbitrary inner subsets) and compared L with L_unmixed: 1,468 have L < L_unmixed at some budget. The
smallest: outer factor of size 3, inner of size 2, outer sets {1}, {1,2}, {1,3}, one inner query ({1,2}, {2}); L
= (6, 3, 2, …) against L_unmixed = (6, 4, 2, …). The mechanism: a mixed query offers three overlapping responses
for one query, where an unmixed sequence pays two.

**What makes mixed queries harmless (`mixing_mechanism.py`, `outer_richness.py`).** All families below are
prefix-closed, with two factors.

| outer family | inner query sets | families | with L < L_unmixed |
|---|---|---|---|
| all affine hyperplanes of F_2^{d0}, d0 = 2, 3 | random affine hyperplanes | 385 | 0 |
| as many random half-sets as hyperplanes | random half-sets | 385 | 0 |
| hyperplanes / random half-sets (mixed pairings) | half-sets / hyperplanes | 770 | 0 |
| all 28 two-point sets of an 8-point factor | affine subspaces of codim 1 or 2 of F_2^2 | 80 | 0 |
| k random subsets of 8 points, random sizes, k = 3, 7, 14, 28 | any proper subset of 4 points | 160 | 22, 15, 9, 3 |
| k random half-sets of 8 points, k = 3, 7, 14, 28 | any proper subset of 4 points | 160 | 2, 1, 3, 2 |
| k random subsets of 8 points, random sizes, k = 3, 7, 14, 28 | random half of the 4 points | 160 | 23, 15, 6, 1 |
| k random half-sets of 8 points, k = 3, 7, 14, 28 | random half of the 4 points | 160 | 2, 0, 0, 0 |

(For d1 = 1 an inner half-set is a single point, so several rows coincide there; the counts are as computed.)

Reading: mixed queries help less as the outer family grows, and stopped helping in every tested family where both the
outer and the inner query sets split their factors in half and the outer family had at least 7 sets. Affine structure
is not needed for that: random half-sets behave like hyperplanes. Balance is not necessary either: the nested cells
have 1 : 3 outer splits, yet L = L_unmixed = F in all 272 cells where the sweep finished. So the evidence points to an
exchange property (balanced splits whose halves look alike to the rest of the game), which Proposition 4.1 makes
precise in its strongest form, and not to linear algebra as such.

**A sufficient condition for (a), with proof.** Write V = L_unmixed. For a rectangle A, a query Q and a factor f
that Q cuts (A_f ⊄ Q_f), let A^{+f} and A^{-f} be A with A_f replaced by A_f ∩ Q_f and by A_f \ Q_f.

> **Proposition 4.1 (symmetric split).** Suppose that at every rectangle A reachable in the game and for every mixed
> query Q at A, the lowest factor f that Q cuts satisfies:
> (i) the family contains a query cutting only f with the same split of A_f (in nested cells, the level-f
> truncation of Q, by `RECTANGLE.md` Theorem 1.2), and
> (ii) some automorphism σ of the game (a product map preserving the query family) maps A^{+f} onto A^{-f}.
> Then L(A, t) = V(A, t) for all reachable A and all t.

*Proof.* L ≤ V because unmixed play is allowed. For L ≥ V it suffices that V is an adversary potential for the full
game: for every query some legal response r has V(r, t − 1) ≥ V(A, t). For unmixed queries this is the definition of
V. Let Q be mixed, f its lowest cut factor. If V(A^{-f}, t − 1) ≥ V(A, t), answer "no on f" (legal and equal to
A^{-f}). Otherwise, by (i), V(A, t) ≤ max(V(A^{-f}, t − 1), V(A^{+f}, t − 1)), and V(A^{+f}, t − 1) = V(A^{-f}, t − 1)
by (ii) since automorphisms preserve V; so V(A, t) ≤ V(A^{-f}, t − 1), a contradiction. Induction on t gives L ≥ V.
∎

**What it covers and what it does not.** In the nested cells over F_2, translations of Ω_0 are automorphisms
(§1), and an inner factor set is always a hyperplane of its factor, so inner residual sets stay affine and every
inner split is into two cosets. But the outer factor sets are affine of codimension 2 (16 of 64 points in the 512
cell, 16 or 32 of 128 in the 1,024 cell), so an outer split is 1 : 3 and no automorphism can exchange its halves.
Proposition 4.1 therefore settles (a) only for mixed queries whose lowest cut factor is inner and whose halves are
exchanged by an automorphism; mixed queries that cut the outer factor are exactly the case left open. The argument
also explains why prefix closure alone cannot suffice: without an exchanging symmetry, a mixed query saves the
second query of the unmixed pair.

**Proof template from the literature.** The deterministic direct-sum proof of Jain, Klauck and Santha splits a
k-instance tree into single-instance trees by letting instance i skip every query on another instance and follow
the shallower branch. It uses that each query reads one instance. A mixed query reads several factors, which is the
step that fails here, and it is the same step Besselman et al. identify for parity queries.

**Consequence for a proof.** A proof of (a) must use more than the rectangle and prefix structure, which random
families satisfy while violating (a). In the actual cells every non-full factor yes-set is an affine subspace
(checked for both cells), of codimension 1 in the inner factors and 2 in the outer factor; the adversary's outer
residual sets are not affine (a complement of a codimension-2 coset), which is why residual sizes such as 6 appear.
The open case is a mixed query whose lowest cut factor is the outer one, with its 1 : 3 split.

## 5. Literature and the direct-sum question (item 6)

**Read.**
- [Jain, Klauck and Santha 2010](https://doi.org/10.1016/j.ipl.2010.07.020) (read through an automatic summary of
  the arXiv 1004.0105 full text, which stopped inside the deterministic proof): direct sum theorems hold for
  deterministic and randomized decision trees, for all relations, with ordinary variable queries. The deterministic
  proof builds, for each instance i, a tree that keeps the queries on instance i and, at a query on another instance,
  follows the shallower subtree; the depths then add up to at most the depth of the k-instance tree. It relies on
  each query reading one variable of one instance.
- [Besselman, Göös, Guo, Maystre and Yuan 2025](https://doi.org/10.4230/LIPIcs.CCC.2025.16) (read via an automatic
  summary of the full text, arXiv 2412.06552): first direct sum results for randomized parity decision trees, where a
  parity query may span several instances. They define the pure rank of a query set in each copy and note that depth
  can exceed the sum of pure ranks, unlike for ordinary queries. Whether a perfect deterministic direct sum holds for
  parity decision trees is stated as open; they prove D(f^k) ≥ k · D(f)^{1/2} and D(f^k) ≥ k · D(f) / log spar(f),
  via a direct sum for parity certificate complexity.
- [Knop, Lovett, McGuire and Yuan 2021](https://doi.org/10.1145/3406325.3450999) (not read in full): AND-decision
  trees, whose queries are conjunctions of variables, as the query model matching AND-functions.
- Montanaro's composition theorem for decision trees (arXiv 1302.4207, not read in full).

**Where the nested game sits.** A query "v ∈ W^(j)" is a conjunction across factors of affine conditions within each
factor. That is between parity decision trees (one affine condition, across copies) and AND-decision trees
(conjunctions). Claim (a) is the search analogue, under a product adversary, of the cross-copy question that
Besselman et al. leave open for deterministic parity trees; the nested game is not a direct sum, because the inner
condition's coefficients depend on the outer state.

**Verdict on an original direct-sum theorem.** Not established. The structure supports a precise question, not a
theorem yet:

> For conjunctive affine queries on a product of F_q-spaces, coupled through the outer coordinates, does the
> rectangular adversary lose nothing to queries that cut several factors?

General prefix-closed rectangle families answer no (§4); families with balanced splits in every factor answered yes
in every test, and the nested cells answered yes wherever the sweep finished. A proof would be new
as far as I can find, but its closest relative (deterministic parity direct sum) is itself open, which is a warning
about difficulty, not evidence of novelty. I found no paper treating search or residual-size games with conjunctive
affine queries.

## 6. Files

All under `research/closure-caching/coincidence/`. SHA-256 prefixes of the versions that produced the results:

| file | sha256 | what |
|---|---|---|
| `symmetry.py` | 2c75be4bcced | group enumeration, product maps, invariance check, block criterion, T ⋊ Λ0 split |
| `csrc/rect2.c` | 914731e93385 | certifying search with canonical forms, stabiliser orbits, useless-query skipping |
| `verify_cert.py` | ed7ae65ab2b1 | independent certificate verifier |
| `potential_checks.py` | a62d6ffe104d | signature tests (§3) → `results/potential_checks.csv` |
| `potential_candidate.py` | 661dd19e25cc | candidate potential (§3) → `results/potential_candidate.csv` |
| `prefix_closed_checks.py` | ac27444de67f | random prefix-closed and hyperplane families (§4) → `results/prefix_closed_checks.csv` |
| `mixing_mechanism.py` | 8f6f893e1568 | affine / balanced families (§4) → `results/mixing_mechanism.csv` |
| `outer_richness.py` | 7ba6498f28f7 | outer richness and inner balance (§4) → `results/outer_richness.csv` |
| `csrc/f25_345_45_5_rect2.txt`, `csrc/f26_346_46_6_rect2.txt` | 5fe0c901a7a2, f7fb80ad0c54 | solver inputs with SUB and Λ0 |
| `csrc/*_sym.json` | | group data |
| `csrc/rect2_512.txt`, `csrc/rect2_1024*.txt`, `csrc/baseline_1024.txt` | | run logs |
| `certificates/cert512_t9_K6.txt.gz`, `certificates/cert512_t10_K4.txt.gz` | 7c5c47286a83, 754446520ba8 | certificates |

`potential_candidate.csv` records the one-step counts printed by its run; that run's sampled Φ-versus-L comparison was
stopped to free the processor for the 1,024 search, and the example's exact values were computed separately.
`potential_checks.py` was run for |A_0| ≤ 6; a size-8 pass was dropped as too slow in Python.

To check a certificate: `gunzip -k certificates/cert512_t9_K6.txt.gz` then
`python verify_cert.py 5 2 "((3,4,5),(4,5),(5,))" csrc/f25_345_45_5_rect2.txt certificates/cert512_t9_K6.txt`.
