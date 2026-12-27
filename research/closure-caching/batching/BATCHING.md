# Batching, rewriting and revision of protected representations (working note, 2026-12-25; published openly 2026-12-26)

**Scope.** Michele's seven problems on acquisition against rewriting, for a rank-k layer protected by stored redundancy. The prediction investigation is not extended.

**Results preserved.** All earlier results stand: the modular stack theorem, as reviewed in `../hierarchy/STACK_THEOREM.md` §12, the three-way tie proof with its two referee reports and its human-review requirement, `GRADED_REDUNDANCY.md` and `DEFECT.md`.

**Code and checks.**
- The code is `batching.py`; the tables are in `results/`.
- Every counterexample was rechecked by separately written code.
- Costs are kept separate:
  - **acquisition** s, the rank distance of a move;
  - **rewriting**, the stored elements written;
  - **coordination**, the nested optimum minus the sum of the layer optima;
  - **storage**.

**Model.** V = F_q^n, a cache is a rank-k subspace W, and the store holds every projective point of W: [k]_q points, the simplex code, with d = q^{k−1}. A move W → W' with dim(W ∧ W') = k − s has acquisition s and rewriting

  R(s) = [k]_q − [k − s]_q = q^{k−s} [s]_q = (q^k − q^{k−s}) / (q − 1).

The marginal cost R(s) − R(s − 1) = q^{k−s} is decreasing, so R is concave with R(0) = 0. In V, s ≤ s_max = min(k, n − k).

## 1. Problem 1: the tight ratio for single-dimension replacement

Let ρ(s) = s q^{k−1} / R(s) = s (1 − 1/q) / (1 − q^{−s}). It depends on q and s only. With s = k this is Michele's k(1 − 1/q)/(1 − q^{−k}).

**Theorem B1.** Let A* be the minimum acquisition. Any acquisition-optimal schedule that moves one dimension at a time, such as the stack rule, writes q^{k−1} A*.
- (a) Every schedule writes at least (R(s_max)/s_max) · A*. So the unit schedule is within a factor ρ(s_max) of the minimum rewriting over all schedules.
- (b) For the combined cost acquisition + λ · rewriting, the factor is (1 + λ q^{k−1}) / (1 + λ R(s_max)/s_max).
- (c) A schedule minimizing rewriting has acquisition at most ρ(s_max) · A*.
- (d) All three bounds are attained.

*Proof.*
- (a) By concavity and R(0) = 0, R(s)/s is non-increasing, so a move of size s writes at least s R(s_max)/s_max. Sum over moves; every schedule acquires at least A*.
- (b) is the same per-move bound applied to s + λR(s).
- (c) The minimum rewriting is at most q^{k−1} A*. By (a) it is at least (R(s_max)/s_max) times that schedule's own acquisition.
- (d) **Tight family.** Take subspaces W_A, W_B with dim(W_A ∧ W_B) = k − s_max. Request a basis of W_B m times over, then a basis of W_A m times, and so on.
  - Every optimum acquires exactly s_max per block: in all computed cases, three repetitions per block already force it to hold the block's subspace.
  - The unit schedule writes s_max q^{k−1} per block.
  - Batching writes R(s_max) per block. ∎

**Exact checks** (`results/tight_family.csv`, `results/random_ratio.csv`):

| Space | k | s_max | ρ(s_max) | Tight family (2, 4, 8 blocks) | Random instances | Largest ratio | Largest acquisition of a rewrite-optimal schedule / A* |
|---|---|---|---|---|---|---|---|
| GF(2)^4 | 2 | 2 | 4/3 | 4/3 exactly | 115,547 | 4/3 | 1.000 |
| GF(3)^4 | 2 | 2 | 3/2 | 3/2 exactly | 28,661 | 3/2 | 1.333 |
| GF(2)^6 | 3 | 3 | 12/7 | 12/7 exactly | | | |
| GF(2)^5 | 3 | 2 | 4/3 | 4/3 exactly | 7,703 | 4/3 | 1.200 |
| GF(2)^5 | 2 | 2 | 4/3 | | 26,572 | 4/3 | 1.143 |

**ρ grows without bound.** It is about k(1 − 1/q) for large k. So single-dimension revision of a simplex-protected representation becomes arbitrarily wasteful as the representation grows, even though its acquisition is optimal.

## 2. Problem 2: postponing restructuring

**Theorem B2.** Let the cost c of a move satisfy c(A, A) = 0 and the triangle inequality. Every schedule can be made lazy without raising its cost: it stays put on hits and, at each miss, makes a single direct move.
- *Proof.* Let S_t be the original states. The lazy schedule keeps its state on hits and moves to S_t at a miss at time t.
  - Its move at t goes from S_{t'}, where t' is its previous move, to S_t.
  - That costs at most Σ_{u=t'+1}^{t} c(S_{u−1}, S_u), and the intervals are disjoint.
  - It is feasible: hits contain x_t, and S_t contains x_t. ∎
- **The theorem applies** to acquisition, to simplex rewriting and to every nonnegative combination of them. Rewriting satisfies the triangle inequality: a point of C missing from A is either missing from B or in B but not in A.
- **It also applies to hierarchies,** whose chain cost is a sum of layer metrics.

**The two parts of laziness must be distinguished.**
- **Staying on a hit** is always free.
- **Restricting each move to one dimension** is free for acquisition, by the stack theorem, whose rule uses unit moves. For rewriting it costs up to the factor ρ(s_max) of Theorem B1, and that factor is attained.
- **So proactive restructuring can always wait until a miss, but it should not be split.** At a miss, the right move may acquire several dimensions at once: it fetches ahead the dimensions that later requests will need.

## 3. Problem 3: the acquisition–rewriting Pareto frontier

**Proposition B3.**
1. Every Pareto point is attained by a lazy schedule, by Theorem B2.
2. Every Pareto point lies in [A*, ρ(s_max) A*] × [R*, q^{k−1} A*], where R* is the least rewriting. This is Theorem B1.
3. The left end, acquisition A*, is reached in polynomial time by the stack rule. The rewriting at that end is not: among acquisition-optimal schedules, batched ones beat the unit rule in 40% to 57% of random instances (`GRADED_REDUNDANCY.md` S3).
4. The frontier can have several points. In GF(2)^5 with k = 2, an instance has front (7, 14), (8, 13) and no point (7, 13) (`GRADED_REDUNDANCY.md` S2, independently rechecked).

**The constructive algorithm** is an exact dynamic program over lazy schedules on all rank-k subspaces (`batching.Layer.pareto`). It is exponential in n, because the number of subspaces is the Gaussian binomial.

**Whether the frontier, or even R*, can be computed in polynomial time in modular geometries is open.** The two nearest known problems point in opposite directions:
- **Polynomial.** Dynamic lot sizing with concave ordering costs ([Wagner and Whitin 1958](https://doi.org/10.1287/mnsc.5.1.89) (not read in full)). Its zero-inventory property is the analogue of Theorem B2: order only when stock runs out. Its state is one-dimensional.
- **NP-hard.** Block-aware caching, where fetching any part of a block costs the same as one page ([Coester, Levin, Naor and Talmon 2022](https://doi.org/10.1145/3490148.3538567) (abstract read; not read in full)). Its abstract says it contains generalized caching and is NP-hard offline, and that its fetching and eviction models separate.
- **Rewriting here** is concave in the dimension fetched, as in block-aware caching. The fetched dimensions are not fixed blocks, but subspaces chosen by the algorithm. I found no reduction either way.

## 4. Problem 4: the stack theorem does not extend to concave movement costs

**Theorem B4.** In the modular geometry GF(2)^5, with layers of ranks (2, 3), each layer storing all its points and the cost being total rewriting, the nested optimum can exceed the sum of the layer optima.

**The instance.** Vectors are written as 5-bit strings.
- **Initial chain:** W_1 = {01001, 10110, 11111}, W_2 = ⟨W_1, 10000⟩.
- **Requests:** 11100 10101 01111 11001 01000 10010 11101 00101 10110.
- **Costs:** nested rewriting 29, against layer optima 12 + 16 = 28.
- **Control.** On the same instance acquisition composes exactly: 12 = 7 + 5.
- **Checks.** Separate code found and confirmed it, and it is deletion-minimal (`results/concave_gap_verified.csv`).

**Frequency** (`results/hierarchy_concave.csv`; exact nested and layer dynamic programs):

| Space | Ranks | Rewriting | Acquisition + rewriting | Acquisition (control) |
|---|---|---|---|---|
| GF(2)^4 | (2,3) | 0 of 359,106 | 0 of 437,299 | 0 of 358,404 |
| GF(2)^5 | (2,3) | 21 of 7,554 | 38 of 7,851 | 0 of 6,967 |
| GF(2)^5 | (2,4) | 0 of 7,219 | 0 of 7,254 | 0 of 7,255 |
| GF(3)^4 | (2,3) | 2,035 of 27,900 (gap up to 2) | 0 of 29,229 | 0 of 31,920 |

**Why it fails, and where it cannot.**
- **The rule's guarantee does not survive concave costs.** The stack rule makes every layer optimal at once by moving one dimension per miss and keeping every future-prefix intersection maximal. Under concave costs each layer wants to batch, and the best batches of adjacent layers need not nest.
- **A second instance, where only the lower layer can batch** (`results/concave_gap_verified_gf3.csv`, separate code).
  - **Setting.** GF(3)^4, ranks (2, 3), where the upper layer consists of hyperplanes and can only make unit moves. Vectors are written as 4-digit ternary strings.
  - **Initial chain:** W_1 = ⟨0100, 1010⟩ and W_2 the plane listed in the CSV.
  - **Requests:** 1211 0011 0110 2112.
  - **Costs:** nested rewriting 18, against 8 + 9. Acquisition again composes exactly: 4 = 3 + 1.
  - **So one batching layer is enough to break nesting.** An earlier guess, that the property survives whenever at most one layer can batch, is refuted.
- **When it does survive.**
  - **Proved:** if no layer can move by more than one dimension (every layer of rank 1 or a hyperplane), each layer's rewriting is q^{k_i − 1} times its acquisition. The rewrite problem is then the acquisition problem with weights c_i q^{k_i − 1}, and Theorem E applies.
  - **Observed:** GF(2)^4 at ranks (2,3) and GF(2)^5 at ranks (2,4), where the lower layer can batch, showed no gap. So did GF(3)^4 under acquisition + rewriting.
  - Which concave cost profiles keep the stack property is open.

**So independently optimal batching schedules are incompatible across levels.** This holds even in modular geometries, where acquisition composes exactly.

## 5. Problem 5: what a hierarchy can achieve at once

**Theorem B5 (achievable).** Take the nested furthest-in-future rule, with a simplex code of the top layer as the only redundancy (the global architecture of `GRADED_REDUNDANCY.md`). It achieves:
- **Storage:** the minimum, n_q(k_L, d) = [k_L]_q for d = q^{k_L − 1};
- **Acquisition:** exactly Σ c_i OPT_i;
- **Rewriting:** zero for every non-top move, and within ρ(s_max) of the top layer's optimum (Theorem B1);
- **Reconstruction:** every level rebuilt after any d − 1 losses.

**What cannot be added:**
1. **Independently exercisable reconstruction** (each level rebuilt from its own storage) requires the local architecture, whose storage is Σ n_q(Δ_j, d), strictly larger (`GRADED_REDUNDANCY.md` Theorems 2 and 3).
2. **Exact acquisition and exact rewriting together.** These are not always compatible (Proposition B3.4).
3. **With the local architecture,** every layer pays rewriting, and Theorem B4 shows that per-layer rewrite optima need not nest. So coordination cost returns, even though acquisition alone composes exactly.

**So minimum storage, optimal acquisition and near-optimal rewriting** (factor ρ) are compatible. Adding independent reconstruction costs storage, and asking for exact rewriting costs either acquisition or nesting.

## 6. Problem 6: minimum-length codes other than the simplex

**Theorem B6 (rewriting lower bound, any store).** Let a store make a rank-k layer survive any d − 1 losses. Then a revision of rank distance s writes at least n_q(s, d) elements.
- *Proof.* Map W + W' onto its s-dimensional quotient by W. Old elements map to 0, and the survivors must still span the image of W'. So the new elements form a d-robust spanning multiset of an s-dimensional space. ∎
- **The simplex meets this bound for every s and every kept subspace.** Its R(s) = q^{k−s} [s]_q equals n_q(s, q^{k−1}), by the Griesmer bound, met by the replicated simplex. So among stores with d = q^{k−1}, the simplex is optimal for both storage and rewriting.

**Exhaustive results for a binary layer of rank 3**, over all minimum-length designs and every kept subspace (`results/code_rewrites_summary.csv`):

| d | n(3,d) | Minimum designs | Rewriting depends only on s | R(1): best K / worst K | R(2): best / worst | Lower bound n(1,d), n(2,d) |
|---|---|---|---|---|---|---|
| 1 | 3 | 28 | 0 | 1 / 3 | 2 / 3 | 1, 2 |
| 2 | 4 | 7 | 0 | 2 / 4 | 3 / 4 | 2, 3 |
| 3 | 6 | 7 | 0 | 3 / 4 | 5 / 6 | 3, 5 |
| 4 (simplex) | 7 | 1 | 1 | 4 / 4 | 6 / 6 | 4, 6 |

**What survives without the simplex:**
- Theorem B6's lower bound.
- Attainment for well-aligned kept subspaces: in the exhaustive k = 3 binary data, the best K always meets it.
- Theorems B2 and B3 (laziness, frontier structure), whose proofs use only the triangle inequality. That inequality holds for "elements of the new store not in the old", for a fixed target design.

**What depends on the simplex's symmetry:**
- **Rewriting as a function of s alone.** For every other minimum design it depends on which subspace is kept. The worst case is the whole store: for d = 1 and 2, a one-dimensional revision can force rewriting all n elements.
- **So rewriting couples to the caching decision.** It becomes a third quantity besides acquisition and s: the alignment of the kept subspace with the code's geometry.
- **Consequences.**
  - The stack rule's choice of kept subspace, which is forced up to ties, can be badly aligned.
  - Theorem B1's ratio no longer has a closed form: a worst-case unit move may write all n elements.
  - Choosing the code to suit the future, or re-encoding adaptively, is an open design problem.

## 7. Problem 7: when maintenance grows more slowly than structure

Theorem B6 answers the compounding question by a counting condition.

**Corollary B7.** Over any schedule, maintenance (rewriting) ≥ Σ_moves n_q(s_j, d) ≥ Σ_moves g_q(s_j, d), where g_q(s, d) = Σ_{i<s} ⌈d / q^i⌉ is the Griesmer bound. Per acquired dimension:
1. **Unit revisions** write at least d per dimension, whatever the code.
2. **Batched revisions of size s** are bounded below only by g_q(s, d)/s per dimension. This is at most 1 + (d/s) · q/(q − 1), which tends to 1 as s grows with d fixed.
3. **Simplex-level protection, d = q^{k−1},** forces at least [k]_q / k per dimension even with full batching. That grows exponentially with k.

**So maintenance per unit of acquired structure stays bounded as the representation grows exactly when three conditions hold:**
- the protection d grows sublinearly in the batch size, in particular d = O(1) while k grows;
- revisions are batched, so that s is large relative to d, which requires abandoning the unit moves of the acquisition-optimal rule (Theorem B1);
- revisions are aligned with the code, so that the lower bound n_q(s, d) is actually met (Theorem B6). Otherwise a single revision can rewrite the whole store.

**When any condition fails, maintenance grows at least as fast as structure:**
- with unit revisions, it grows like d per acquired dimension;
- with simplex protection, by at least [k]_q / k per acquired dimension, which is exponential in k.

**And even when all three hold,** batching optimal for each layer may not nest across layers (Theorem B4). So in a hierarchy the saving can be partly lost to coordination.

## 8. Prior art

- **Concave-cost batching:** dynamic lot sizing with concave costs ([Wagner and Whitin 1958](https://doi.org/10.1287/mnsc.5.1.89) (not read in full)); the zero-inventory property is the analogue of Theorem B2.
- **Caching with batch fetches:** [Coester, Levin, Naor and Talmon 2022](https://doi.org/10.1145/3490148.3538567) (abstract only) on block-aware caching; [Beckmann, Gibbons and McGuffey 2021](https://doi.org/10.1145/3409964.3461818) (not read in full) on block-granularity-aware caching.
- **Prefetching:** integrated prefetching and caching ([Cao, Felten, Karlin and Li 1995](https://doi.org/10.1145/223587.223608) (not read in full)). Theorem B1's batching is prefetching of dimensions at a miss.
- **Reconfiguration and code conversion:** convertible codes ([Maturana and Rashmi 2022](https://doi.org/10.1109/tit.2022.3155972) (not read in full)) minimize the cost of converting coded data. Theorem B6 is a conversion lower bound where the protected subspace, not the code parameters, changes.
- **The Griesmer bound** is [Griesmer 1960](https://doi.org/10.1147/rd.45.0532) (not read in full).
- **No new coding-theoretic principle is claimed.** Theorem B6 is a short projection argument and is likely known in some form.
