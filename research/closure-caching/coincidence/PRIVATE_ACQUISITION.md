# Private acquisition on the circuit tiling: audit, extensions, and the unification question

(Named PRIVATE_ACQUISITION.md because ACQUISITION.md in this folder is an unrelated, preserved note.)

Status labels used below: **proved** (a proof is written here or in a note it cites, and was checked line by line),
**verified** (exact computation, reproducible from a script listed in section 9), **restricted negative** (no
improvement exists inside a stated family of algorithms; says nothing outside it), **open**, **refuted**.
Nothing here claims originality for contextual privacy, private computation, or parity-query complexity. Those
fields are established (section 7). Earlier notes are unchanged.

## 1. Model (as given in the ChatGPT handoff, restated)

The tiling of F_2^6 by the 8 translates of the affine circuit A = {0,2,19,20,21,28,50,62} by
C = {0,3,13,14,52,55,57,58}. Input x is uniform on F_2^6; the task is to output its tile label E(x) with zero
error by a parity decision tree. Each query is marked public (its identity and answer are seen by the observer) or
private (unseen). The observer also sees E. At most k private queries are allowed on every root-to-leaf path.
Leakage is the average over tiles and over the 28 within-tile pairs {a,b} of the information the public transcript
gives about which of a, b is the input. Equivalently, leakage = 1 - (1/7) E_tau F_C(q_tau), where q_tau is the
posterior on the tile given transcript tau and F_C(q) = sum over pairs of f(q_a, q_b) = (q_a + q_b) h_2(q_a / (q_a + q_b)).
For a deterministic tree whose transcript classes in a tile have sizes z_i, this is 1 - sum z_i (z_i - 1) / 56.

## 2. Audit of the ChatGPT acquisition claims

| Claim | Verdict | How checked |
|---|---|---|
| Depth 4 is impossible, depth 5 possible | **verified**, also **proved** (leaves must be monochromatic affine sets, so dimension at most 1, so codimension at least 5) | `acquisition_audit.py` |
| Exact frontier at depth 5: leakage 6/7, 6/7, 4/7, 4/7, 3/7, 0 for k = 0..5 | **proved** (lower bound below) and **verified** (public-first dynamic program attains each value) | `acquisition_audit.py` |
| Zero leakage needs k = 5 | **proved** (a class equal to the whole tile forces the public functionals to be constant on a spanning set, hence trivial) | by hand |
| m independent copies need 5m queries | **proved** (each leaf projects to dimension at most 1 in each block); an elementary deterministic direct-sum fact for this function, not a new direct-sum theorem | by hand |
| General feasibility criterion (permissible public forms are L^perp, L spanned by within-component differences; greedy is exact) | **proved** (monotone under subcollections) and **verified** (greedy agrees with brute force on 3000 of 3000 instances, 561 feasible) | `acquisition_audit.py` |
| F_2^3 example with 1/2 bit | **verified** (minimum split fibre 2) | `acquisition_audit.py` |
| No private-first two-dimensional kernel design works at k = 4 | **verified** (0 designs with a valid public completion) | `acquisition_audit.py` |

The handoff's lower-bound argument is valid. Its stated caveat was that it covered depth-5 trees. Section 3 removes
the caveat for deterministic algorithms. Section 4 shows the caveat about randomness was real: hidden coins change
the answer.

## 3. Theorem A (proved): the frontier holds at every depth for deterministic trees and public coins

**Statement.** Let T be any deterministic zero-error parity decision tree for E, of any depth, with at most k
private queries on every path. Its leakage is at least 6/7, 6/7, 4/7, 4/7, 3/7, 0 for k = 0..5. The same holds for
any mixture of such trees whose coins the observer sees.

**Proof.** Fix x and its public transcript tau; let r be the rank of the public functionals on tau. For each y with
the same transcript in the same tile, y's leaf is the affine set cut out by all functionals on y's path. It is
monochromatic, and an affine set of dimension 2 holds at most 3 points of a tile (every 7 points of the circuit are
affinely independent), so the leaf has dimension at most 1 and codimension at least 5. The leaf's codimension is at
most r plus the number of private functionals, so r >= 5 - k. The class of x lies in the tile intersected with a flat
of dimension 6 - r <= k + 1. For k <= 4 that flat has dimension at most 5, so it holds at most k + 2 points of the
tile. If r = 5 - k exactly, every leaf in the class has codimension exactly 5, so it is a line {y, y'} inside the
tile, and y' follows the same path because the tree is deterministic; the class is a disjoint union of such lines,
so its size is even. If r > 5 - k the class has at most k + 1 points. So class sizes are at most 2, 2, 4, 4, 6 for
k = 0..4, and odd sizes are at most k + 1. Maximizing sum z (z - 1) over partitions of 8 under these caps gives
8, 8, 24, 24, 32 (for k = 4, 6 + 2 = 32 beats 5 + 3 = 26 and 6 + 1 + 1 = 30), which are the stated values. Public
coins: each coin outcome is such a tree, and leakage averages over outcomes. QED.

So extra queries beyond depth 5, interleaved in any order, do not help deterministic or public-coin algorithms.

## 4. Hidden randomness

### 4.1 Theorem B (proved): a lower bound for any algorithm

With hidden coins and at most k <= 4 private queries per path, leakage is at least 1 - (k + 1)/7: that is
6/7, 5/7, 4/7, 3/7, 2/7 for k = 0..4.

**Proof.** The posterior support of tau is the set of y with P(tau | y) > 0. Each such y has a coin outcome whose path
carries tau's public functionals, so the rank argument of Theorem A gives r >= 5 - k and the support has at most
k + 2 points. Since h_2 <= 1, f(a, b) <= a + b, so F_C(q) <= s - 1 for support size s, with equality for the uniform
distribution. QED.

The parity step of Theorem A fails with hidden coins: different coin outcomes give different leaf lines through the
same point, and their union need not be a disjoint union of lines. So the deterministic frontier and this bound can
differ at k = 1, 3, 4, and they agree at k = 0, 2.

### 4.2 Theorem C (verified exactly, independently re-verified): hidden coins attain 2/7 at k = 4

The randomized frontier at k = 4 is exactly 2/7, strictly below the deterministic 3/7.

Construction (`hidden_randomness_exact.py`, rechecked from scratch by `verify_hidden_k4.py`):

1. Two private parity queries spanning the annihilator of the 4-dimensional kernel
   K = {0,1,2,3,12,13,14,15,52,...,59}. Their answers reveal which of the 4 cosets of K holds x.
2. One public parity drawn with hidden coins from the four functionals {12, 16, 32, 60}, which sum to zero. Each
   coset uses three of them with probability 1/3 each and omits one: the coset of 0 omits 16, of 4 omits 32, of 16
   omits 60, of 20 omits 12.
3. Two private queries finish. An explicit completion was found and checked leaf by leaf for all 24 (coset, parity,
   answer) cells.

Every path has 4 private queries and 1 public one (depth 5). In all 32 positive-probability transcripts the posterior
is uniform on 6 points of the tile, so leakage is 1 - 5/7 = 2/7. The verifier recomputes leakage from the pairwise
definition (not from F_C), gets 2/7 exactly, and as a control gets 3/7 for the deterministic 6 + 2 design.

Mechanism. A single public parity splits each tile 6/2 or 4/4, so a deterministic tree must expose some points on a
small side. Here the private answers tell the algorithm which parities keep x on the 6-point side of its tile, and
the coins choose among those so that every 6-point side is filled with equal weight. No point ever lands on a 2-point
side. The randomness is necessary: a deterministic choice per coset would be a deterministic tree, which Theorem A
bounds by 3/7.

What is and is not new. That private randomness can change the minimum additional information a protocol reveals, and
that the answer depends on the leakage measure, is an established theme in private computation (section 7:
Bar-Yehuda, Chor, Kushilevitz and Orlitsky; Jakoby and Liśkiewicz show that under their own measure randomization never
helps). The specific separation (3/7 versus 2/7 for this function, query model and measure) and its construction were
not found in the literature searched; that is a claim about one instance only.

### 4.3 k = 1 and k = 3 (open; restricted negatives)

- k = 3: deterministic 4/7, lower bound 3/7. Family: j private non-adaptive queries, then a 2-dimensional public subspace
  drawn with hidden coins, then private completion. The exact-target test (posterior uniform on 5 points everywhere) is
  infeasible for all 2110 kernels tried (j = 0..3, every kernel). The convex program's global optimum is 4/7 for every
  j <= 2 (all kernels) and on a sample of 150 kernels at j = 3. **Restricted negative.** Necessary conditions for 3/7 in
  general: on every transcript exactly two independent public functionals, and tile cells of shape 5/1/1/1 under them.
  Such cells exist (take the functionals whose 6/2 splits have minority pairs {c,d} and {b,d}).
- k = 1: deterministic 6/7, lower bound 5/7. The analogous family (4 public parities chosen non-adaptively) has no valid
  design at all, so it says nothing. **Open.**

Why the optimizer values are global within a family: the observer's channel is linear in the coin distribution, and
mutual information is convex in the channel for a fixed input distribution, so each kernel's problem is convex.

## 5. Private acquisition versus private storage

| Quantity | Value | Source |
|---|---|---|
| Private storage for zero leakage, general encoders | 3 bits (convex-corner entropy R_F(U)) | INVARIANT.md, T3 |
| Same, linear encoders | 4 bits | INVARIANT.md, T3 |
| Private queries for zero-leakage acquisition, deterministic or randomized | 5 | section 2; with coins, support 8 needs r = 0 on every path, and every path needs codimension 5 |
| Leakage with 4 private queries | 3/7 deterministic, 2/7 hidden coins | Theorems A, C |

The gap between 5 and 3 is the gap between the parity decision-tree depth of E (5) and its entropy (3 bits). It comes
from restricting to parity queries, a standard feature of the query model, not from anything specific to privacy. Both
the 5 and the linear-storage 4 trace to one elementary fact: every tile affinely spans F_2^6, so no nonzero linear
functional is constant on a tile.

The more informative comparison: hidden coins change the acquisition frontier (3/7 to 2/7 at k = 4) while every static
invariant of the instance (graph, feasible family, storage frontier, the protected-confusion profile of INVARIANT.md)
is unchanged. So no quantity that depends only on the instance and the budget can be the acquisition frontier. The
access model, including who sees the coins, is a necessary extra parameter.

## 6. The proposed unifying theory of constrained representation transformations

Strong form tested: one invariant of (geometry, protected structure, budget) determines the frontiers of the nested
Schubert-cell game, the recovery-hypergraph and confidentiality frontiers, authority preservation under memory
transformations, and leakage through observable transcripts.

1. **Refuted (strong form).** Section 5: same instance, same budget, two acquisition frontiers depending on whether the
   observer sees the coins. INVARIANT.md already recorded that the protected-confusion profile does not explain the
   nested adaptive phenomena.
2. **Weak form reduces to established frameworks.** With the access model as a parameter, the statement becomes: compute
   a function by a restricted class of operations while an observer sees part of the trace, and minimize leakage or
   cost. That is private computation with additional information in query or communication models (Kushilevitz;
   Bar-Yehuda et al.; Feigenbaum, Jaggard and Schapira; Haupt and Hitzig for the mechanism-design reading), specialized
   to parity queries (Gavinsky; Besselman et al.). Calling it a new theory would rename established fields.
3. **What the results actually share** is narrow and elementary: (i) the circuit's affine independence (every 7 points
   independent, all 8 span), which caps class sizes and forbids constant functionals on tiles; (ii) convexity of mutual
   information; (iii) leaf-dimension counting in parity trees. These explain sections 2 to 5 and the storage theorems.
   No theorem transfers from them to the nested game: it has no leakage measure, its containment-dominance result has
   no analogue here, and the 1,024-state cell is still unresolved. The connection to the nested game is **not
   established**.
4. **Authority preservation under memory transformations** (the Contradish line) relates by analogy only: "a linear
   compression cannot keep protected distinctions apart" is T3's 3-versus-4 gap. No result here bears on authority.

Verdict: the mathematics does not support a unifying theory beyond the established frameworks. The concrete, checkable
contributions are Theorem A (all depths, deterministic), Theorem B (randomized lower bound), Theorem C (an exact
separation at k = 4), and the restricted negatives at k = 3.

## 7. Priority audit

| Work | What it establishes | Relation to this note |
|---|---|---|
| Haupt and Hitzig, Contextually Private Mechanisms, arXiv:2112.10812 (v8, 2025) | Protocols that elicit private types produce superfluous revelations; maximal contextual privacy; query order as the design choice | The general principle (route queries to avoid revealing what the outcome does not need) is theirs and older; our public/private split, parity queries and MI leakage are a narrower model |
| Bar-Yehuda, Chor, Kushilevitz, Orlitsky, IEEE TIT 39(6) 1993, doi:10.1109/18.265501 | Minimum additional information revealed in computing f; trade-off with communication | Our leakage is an additional-information measure; trading a private resource against leakage is their theme |
| Jakoby and Liśkiewicz, ASIACRYPT 2005, doi:10.1007/11593447_7 | Under their measure, randomized protocols never beat deterministic ones; notes odd properties of earlier measures | Randomization's effect depends on the measure; our separation is one instance under an MI measure, not a new class of phenomenon |
| Feigenbaum, Jaggard, Schapira, ACM TALG 10(3) 2014, doi:10.1145/2601067 | Privacy-approximation ratios; privacy versus communication | Same family of questions in communication complexity |
| Gavinsky, Unambiguous parity-query complexity, arXiv:2401.11274 (ECCC TR24-009) | Deterministic parity protocols partition inputs into affine subspaces; lower bounds for unambiguous randomized parity complexity | The affine-partition view used in Theorem A is standard |
| Besselman, Göös, Guo, Maystre, Yuan, Direct Sums for Parity Decision Trees, CCC 2025, doi:10.4230/LIPIcs.CCC.2025.16 | Direct sums for randomized parity decision trees under stated conditions | The 5m composition claim is an elementary deterministic special case, not a contribution to that question |

All six DOIs resolved on 2026-12-25; none of those with Crossref status is marked retracted.

## 8. What remains

- Randomized frontiers at k = 3 and k = 1: open. A general LP over randomized trees with adaptive public queries is the
  natural next attack; the necessary conditions in 4.3 bound its size.
- Whether Theorem C's design (four functionals summing to zero, each coset omitting one) generalizes to other tilings
  by circuits: not tested.

## 9. Files

| File | sha256 (first 12) | Produces |
|---|---|---|
| `acquisition_audit.py` | 121f1c94fb3c | `results/acquisition/acquisition_audit.json` |
| `hidden_randomness.py` | b2777bf93c20 | `results/acquisition/hidden_randomness.json` (numerical, first 40 kernels per j) |
| `hidden_randomness_exact.py` | d070cc672912 | `results/acquisition/hidden_randomness_exact.json` (exact design at k = 4; infeasibility at k = 3, 1) |
| `verify_hidden_k4.py` | c109c044d6c4 | `results/acquisition/verify_hidden_k4.json` (independent check) |
| `hidden_randomness_convex.py` | b7edab3818d3 | `results/acquisition/hidden_randomness_convex.json` (k = 3, 1 family optima) |

Reproduce: `python3 -I <script> results/acquisition` from this folder, in the order above (the verifier reads the
exact script's output). Needs numpy and scipy.
