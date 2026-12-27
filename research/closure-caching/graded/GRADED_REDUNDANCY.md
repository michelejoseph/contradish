# Redundancy across abstraction levels, and what closure caching can achieve at once (working note, 2026-12-24; published openly 2026-12-26)

**Scope.** This note answers questions 2 and 3 of the request. Question 1 (the modular stack theorem) was settled in `../hierarchy/STACK_THEOREM.md`, committed as 5be52cd. Its new part, the hierarchical prediction bound, is added there as §11.

**Status of the results.**
- Results labelled Theorem or Proposition are proved here.
- Numbers in tables are exact, by exhaustive search or exact dynamic programming. The code is `graded_redundancy.py`, and the tables are in `results/`.
- Two separating instances were rechecked with independently written code.
- Nothing here is claimed as a new coding-theoretic principle. §5 maps each result to its closest prior art.

**The three-way tie proof, its two referee reports and its human-review requirement are untouched.**

## 0. Correction: Michele's seven is right

`COMPOSITION2.md` Theorem 6.1 gave Σ_j n_q(Δ_j, d) as "the" minimum storage for a flag, 12 for the binary flag (1, 2, 3) at d = 4. That is the minimum only when each level must be rebuilt from stored elements lying inside that level.
- **With cross-level reconstruction allowed,** the seven nonzero vectors of GF(2)^3 suffice. After any three deletions they still span the whole space, and every lower level is a known subspace of it.
- **So the minimum is n_q(k_L, d) = 7.**
- An additive erratum now heads `COMPOSITION2.md`, which is otherwise unchanged. Its "graded redundancy rule" (§7 there) holds for the local architecture only.

## 1. Model

- **The flag.** 0 = W_0 < W_1 < ... < W_L in V = F_q^n, with ranks k_j and quotient dimensions Δ_j = k_j − k_{j−1}.
- **A store** is a multiset S of vectors.
- **Failures.** Any t stored elements may be lost; write d = t + 1.
- **n_q(k, d)** is the shortest length of a linear [n, k, d]_q code. A multiset of vectors spanning a k-space survives every loss of d − 1 elements exactly when, as the columns of a generator matrix, it generates a code of minimum distance at least d.
- **Reconstruction horizon.** Level j has a horizon h(j) ≥ j: it must be rebuilt from the surviving stored elements that lie inside W_{h(j)}.

The three architectures of the request:

| Architecture | Requirement |
|---|---|
| **Independent** | a separate store S_j ⊆ W_j for each level, each surviving t losses |
| **Local (graded)** | one store; horizon h(j) = j, so each level is rebuilt from its own elements |
| **Global (shared)** | one store; horizon h(j) = L, so any surviving element may be used |

Intermediate horizons model reconstruction pathways that can fail. h(j) = m means level j must still be rebuilt when all storage outside W_m is unreachable.

**Theorem 1 (hyperplane criterion; any horizons).** Level j is rebuilt from the survivors inside W_h after every loss of t elements if and only if, for every hyperplane H of W_h that does not contain W_j, S has at least t + 1 elements in W_h \ H.

*Proof.*
- If the survivors inside W_h span a subspace U ⊉ W_j, pick w ∈ W_j \ U. Extend U to a hyperplane H of W_h avoiding w. Then W_j ⊄ H, and every survivor inside W_h lies in H. So the condition fails, or more than t elements were lost.
- Conversely, if some such H holds all but t elements of S ∩ W_h, losing those t leaves every survivor in H, and H does not contain W_j. ∎

**Corollary (constructive algorithm).** For any horizon profile, the minimum storage is an integer covering program:
- one variable per projective point, the count of stored copies;
- one constraint Σ_{v ∈ W_h \ H} c_v ≥ t + 1 for each pair of a level j and a hyperplane H of W_{h(j)} not containing W_j.

`graded_redundancy.robust_horizon` implements exactly these constraints. It agrees with the local and global predicates on every design of size up to 9 for the flag (1,2,3).

## 2. Exact costs of the three architectures

### 2.1 Storage

**Theorem 2.**
- (a) Independent: Σ_j n_q(k_j, d).
- (b) Local: Σ_j n_q(Δ_j, d) (`COMPOSITION2.md` Theorem 6.1, which is exactly this case).
- (c) Global: n_q(k_L, d).
- (d) Global ≤ local ≤ independent.
- (e) Local < independent whenever L ≥ 2.
- (f) Global < local whenever L ≥ 2, d ≥ 2 and the Griesmer bound is attained at (k_L, d).

*Proof.*
- **(c), lower bound.** Choose a projection of V onto W_L that fixes W_L. It maps the survivors to a spanning set of W_L, so S has at least n_q(k_L, d) elements.
- **(c), attainment.** An optimal code inside W_L attains it.
- **(d), global ≤ local.** The direct sum of the quotient codes is an [Σ n_q(Δ_j, d), k_L, ≥ d] code.
- **(d), local ≤ independent, and (e).** n_q is strictly increasing in k, and k_j > Δ_j for j ≥ 2.
- **(f).** Let g(k, d) = Σ_{i<k} ⌈d / q^i⌉ be the Griesmer bound. Then g(a + b, d) = g(a, d) + Σ_{i<b} ⌈d / q^{a+i}⌉. Its i = 0 term ⌈d / q^a⌉ is smaller than d when d ≥ 2 and a ≥ 1. So g is strictly subadditive in k, and Σ_j n_q(Δ_j, d) ≥ Σ_j g(Δ_j, d) > g(k_L, d) = n_q(k_L, d). ∎

**Binary flag (1,2,3), exhaustive** (`results/storage.csv`):

| t (d) | Independent | Local | Global |
|---|---|---|---|
| 1 (2) | 9 | 6 | 4 |
| 2 (3) | 14 | 9 | 6 |
| 3 (4) | 17 | 12 | 7 |

### 2.2 Reconstruction reads

Let ρ_j be the worst case, over losses of t elements, of the fewest surviving elements whose span contains W_j. Always k_j ≤ ρ_j ≤ k_{h(j)}.

**Theorem 3 (read-optimality is locality).** ρ_j = k_j for every loss pattern if and only if level j is rebuilt from its own survivors, that is, h(j) = j.

*Proof.* If |T| = k_j and span T ⊇ W_j, then span T = W_j by dimension, so T ⊆ W_j. Conversely, a basis of W_j can be chosen among its own survivors. ∎

**Corollary (separation).** Every architecture that is read-optimal at every level is local. So under the conditions of Theorem 2(f), no store achieves both minimum storage and minimum reconstruction reads.

**The exact trade-off for (1,2,3)** (`results/storage_vs_reads.csv`). Each entry is the minimum storage for worst-case read budgets (ρ_1, ρ_2), with ρ_3 = 3:

| t | (1, 2) | (1, 3) | (2, 2) | (2, 3) |
|---|---|---|---|---|
| 1 | 6 | 5 | 5 | 4 |
| 2 | 9 | 8 | 8 | 6 |
| 3 | 12 | 10 | 10 | 7 |

- The simplex store (all seven vectors) reads level 1 with 2 elements and level 2 with 3, against 1 and 2 for local.

### 2.3 Pathway failure: storage prices of reconstruction horizons

Exact minima for (1,2,3) (`results/horizons.csv`):

| t | W1 in W1, W2 in W2 (local) | W1 in W1, W2 in W3 | W1 in W2, W2 in W2 | W1 in W2, W2 in W3 | global |
|---|---|---|---|---|---|
| 1 | 6 | 5 | 5 | 5 | 4 |
| 2 | 9 | 8 | 8 | 7 | 6 |
| 3 | 12 | 10 | 10 | 9 | 7 |

**Read budgets and horizons are different axes.**
- Read budget (2,3) costs 7 at t = 3, but horizon "W1 in W2, W2 in W3" costs 9.
- The simplex rebuilds W_1 from two elements, but those may lie outside W_2, for example e_3 and e_1 + e_3.

**Prices of protecting pathways are subadditive but not additive.** At t = 3, relative to global:
- confining level 1 to W_2 costs +2;
- confining level 1 to W_1 costs +3;
- confining level 2 to W_2 (which also confines level 1 to W_2) costs +3;
- full locality costs +5.

**Lower bounds.**
- Projecting onto quotients gives a lower bound for every profile. For example, "W1 in W1, W2 in W3" needs n_q(1,4) = 4 elements in W_1 and n_q(2,4) = 6 outside it, which is 10 and tight.
- For "W1 in W2, W2 in W3" the quotient bound gives only 8, against the true 9. I have no closed form for general profiles; the covering program of §1 is the exact algorithm.

**Correlated failures alone do not favour locality.** Suppose losses are budgeted per domain instead, at most t among elements whose least containing level is j, for each j (`results/failure_domains.csv`). Then the global requirement needs 4, 7 and 8 for t = 1, 2, 3, still below local's 6, 9 and 12, even though up to 3t elements may be lost. What makes locality necessary is unreachable pathways, not correlated losses.

### 2.4 Revision (adaptation) cost

A revision replaces one level W_j by W_j' with dim(W_j ∩ W_j') = k_j − 1, keeping the flag nested. Its cost is the number of stored elements that must be written so that the guarantee holds for the new flag. Deleting is free.

**Proposition 4.**
- (a) **Global:** revising any level below the top costs 0, since the store depends only on W_L.
  - Revising the top costs at least d, whatever the storage. Project W_L + W_L' onto its 1-dimensional quotient by W_L. Old elements map to 0, so at least d new elements must have nonzero image for one to survive t losses.
  - The simplex attains d when d = q^{k_L − 1}: the points of W_L ∩ W_L' are reused, and the q^{k_L − 1} new points are written.
- (b) **Independent:** a revision of level j costs at least d by the same projection applied to store j, and d is attained in every case computed.
- **Every architecture pays at least d to revise its top level,** by the same projection applied to the top quotient.
- (c) **Local, levels with Δ_j = Δ_{j+1} = 1:** revising level j costs exactly d − ⌊m / q⌋ for the best design, where m ≥ d is the size of the level-(j+1) quotient store.
  - *Proof.* The new W_j' is one of the q points of PG(W_{j+1}/W_{j−1}) other than W_j/W_{j−1}. The new level-j store needs d copies in W_j' \ W_{j−1}, and only level-(j+1) elements lie there. Spreading the m level-(j+1) elements evenly over the q candidates leaves at most d − ⌊m/q⌋ to write. The new level-(j+1) quotient is served by the old level-j elements, which all lie outside W_j'.

**Exact values for (1,2,3)** (`results/revision_rewrites.csv`, `revision_rewrites_joint.csv`, `top_revision.csv`). Each entry is the worst case over revisions, for the best design at that storage:

| t | Independent, level 1 or 2 | Local, level 1 or 2 | Local, any lower revision (joint) | Global, lower | Top revision (all) |
|---|---|---|---|---|---|
| 1 | 2 | 1 (0 with +2 storage) | 1 | 0 | n/a |
| 2 | 3 | 2 (1 with +1) | 2 (1 with +2) | 0 | n/a |
| 3 | 4 | 2 (1 with +2) | 2 (2 with +2) | 0 | 4 (global 7 or 8; local 12 or 13) |

- **Slack storage does not help independent stores** within +2.

### 2.5 Verification

Certifying that a given store meets its guarantee reduces, by Theorem 1, to hyperplane tests.

| Architecture | Hyperplane tests | (1,2,3), q = 2 |
|---|---|---|
| Independent | Σ_j [k_j]_q | 11 |
| Local | Σ_j [Δ_j]_q | 3 |
| Global | [k_L]_q | 7 |

**Proposition 5 (complexity separation).**
- **Certifying a global store is coNP-complete.** It is exactly the decision "minimum distance ≥ d" for the code the store generates, already at L = 1, and that problem is coNP-complete ([Vardy 1997](https://doi.org/10.1109/18.641542) (not read in full)).
- **Certifying a local store is polynomial** whenever every Δ_j ≤ c log_q |S|. It takes Σ_j [Δ_j]_q tests, each linear in |S| after one elimination per level.
- **The caveat.** A known construction such as the simplex needs no certification. The hardness bites after adaptation, when rewrites leave an arbitrary store that must be re-certified.

### 2.6 Summary of the three architectures

| | Storage | Reads | Survives loss of higher storage | Lower revision | Top revision | Verification |
|---|---|---|---|---|---|---|
| Independent | worst | optimal | yes | d | d | Σ [k_j] |
| Local | middle | optimal (Thm 3) | yes | about d/2 (binary) | d | Σ [Δ_j], polynomial |
| Global | optimal | up to k_L | no | 0 | d | [k_L], coNP-complete |

**On these measures, independent is weakly dominated by local.** Its only advantage left is isolation: a revision touches one store, where local touches two adjacent quotient stores.

**The answer to the trade-off question is yes.** Local and global recoverability trade off nontrivially, in opposite directions, depending on what happens to the pathways:
- **When pathways fail** (higher storage unreachable), confinement is required, and its storage price is the horizon covering program: 7, 9, 10, 12 at t = 3.
- **When pathways change** (levels are revised), global is free below the top, while local costs about d/2 per revision.
- **So the cheapest-to-revise architecture is exactly the one that fails when pathways fail.**
- **Intermediate horizons sit between the two.** Under "W1 in W2, W2 in W3" at t = 3, storage 10 makes each lower revision free, with a design chosen for that revision; the joint design was not computed (`results/revision_rewrites.csv`).

## 3. Integration with closure caching

**Setting.** The hierarchical cache of `STACK_THEOREM.md` evolves under requests. A redundancy store must protect the current flag against t losses at all times, and every stored element written is charged. Four goals:
- **(A)** minimum acquisition Σ c_i (layer moves);
- **(R)** maximum inferential reach toward future requests, r(W_i ∧ F) for every future-prefix flat F;
- **(V)** cheap revision of the redundancy store;
- **(B)** robust reconstruction of every level.

**Theorem 6 (achievable together, constructively).** The nested furthest-in-future rule, with an optimal code for the top layer as the only redundancy (the global architecture; the simplex when d = q^{k_L − 1}), simultaneously gives:
1. **(A)** nested cost Σ c_i OPT_i, the minimum (Theorem E);
2. **(R)** after every step, for every layer and every future-prefix flat F, r(W_i ∧ F) = min(k_i, r(W_i^prev ∧ F) + a_i). By Lemma M, this is the maximum over all moves of minimum cost. Against any competitor, the reach deficit is at most the cost advantage (the invariant of Theorem D);
3. **(B)** every level rebuilt after any t losses, at the minimum storage n_q(k_L, d) (Theorem 2c);
4. **(V) below the top** zero rewrites for every move of layers 1, ..., L − 1 (Proposition 4a). The top layer moves OPT_L times, each a one-dimension move costing d rewrites with the simplex.

*Proof.* Combine the cited results. The rule's layer moves are always of rank distance a_i ≤ 1. ∎

**Theorem 7 (what cannot be had together).**
- **(S1) Storage against read-optimal, confined or cheaply verifiable reconstruction.** Under Theorem 2(f)'s conditions this is exact: Theorem 3 with Proposition 5.
- **(S2) Acquisition against top-level rewrites.** There are request sequences on which no schedule minimizes both acquisition and redundancy rewrites (`results/acquisition_vs_rewrites.csv`, exact Pareto fronts over all schedules):
  - **The instance.** A single top layer of rank 2 in GF(2)^5, with simplex storage (3 points, t = 1). The initial line is spanned by 6 and 9. The requests are 12 7 9 5 20 21 22 23 10 21 (vectors as integers).
  - **The front:** acquisition 7 needs 14 rewrites, while 13 rewrites need acquisition 8.
  - **Checks.** Separate code confirmed it, and it is deletion-minimal (`results/acq_rewrite_conflict_verified.csv`).
  - **Frequency.** At rank 3 in GF(2)^5, 86 of 13,213 random instances have no simultaneous optimum. At rank 2 in GF(2)^4, none of 347,169 do.
- **(S3) Even among acquisition-optimal schedules, the lazy rule is not rewrite-optimal.** The rule moves one dimension per miss and so writes d per move. Moving two dimensions at once writes 2^k − 2^{k−2} < 2d in the binary case. Batched schedules with the same acquisition beat the lazy one in a large share of instances (`results/lazy_vs_batched_rewrites.csv`): in GF(2)^4 at rank 2, 86,331 of 213,298; in GF(2)^5, 12,868 of 22,442 at rank 2 and 4,641 of 8,875 at rank 3. The largest saving seen was 25% of rewrites.
- **(S4) Revision against pathway robustness** (§2.6).

**Theorem 8 (when rewrites cannot conflict with acquisition).** If every move of rank distance δ costs exactly w·δ rewrites, every acquisition-optimal schedule is rewrite-optimal. Rewrites are then w times acquisition.
- This held as a control in the dynamic program (0 conflicts in every row).
- **It is not realized by any store above:** the simplex's rewrite cost is strictly subadditive in δ. That subadditivity is the source of (S2) and (S3).

**Answer to question 3.**
- **Minimum acquisition, maximum future reach, robust reconstruction at minimum storage, and free revision of every non-top layer are achievable together,** by the stack rule plus a top-level code (Theorem 6).
- **The trade-offs are exactly three:**
  - storage against read-optimal, confined and polynomially verifiable reconstruction (S1);
  - acquisition against top-level rewrites, through the batching that subadditive rewrite costs reward (S2, S3);
  - revision cost against pathway robustness (S4).
- **The constructive algorithm** for the second trade-off is the exact bi-objective dynamic program over flats used here. It is exponential in the dimension, since the states are all flats of the layer's rank. A polynomial rule for the Pareto front is open.

## 4. Open problems

1. **A closed form for horizon profiles** beyond the quotient bound (§2.3), for example for "W1 in W2, W2 in W3", whose exact value 9 the quotient bound misses.
2. **A batching version of the stack rule** that is lexicographically optimal (acquisition first, then rewrites), or a proof that no greedy rule is.
3. **Joint design of the store across lower-level revisions.** For local designs, per-revision optima (1 at t = 3 with +2 storage) differ from the joint optimum (2).
4. **Hierarchical versions of (S2)** where the top layer deviates from its acquisition-optimal schedule. It is open whether lower layers can still attain OPT_i under a fixed non-optimal top schedule.

## 5. Prior art

Every result above has close relatives. None is claimed as a new coding-theoretic principle.

- **Locally repairable codes** recover a symbol from a few others. The locality–distance bound is in [Gopalan et al. 2012](https://doi.org/10.1109/tit.2012.2208937) (not read in full); optimal constructions are in [Tamo and Barg 2014](https://doi.org/10.1109/isit.2014.6874920) (not read in full).
  - Theorem 3 is the subspace analogue of *information locality*: a nested message subspace recovered from the symbols lying in it.
  - The storage–read trade-off of §2.2 is of the same kind as the locality–distance trade-off, but for nested subspaces, not single symbols. I have not found this exact version.
- **Codes with hierarchical locality** ([Sasidharan, Agarwal and Kumar 2015](https://doi.org/10.1109/isit.2015.7282657) (not read in full)). Here every symbol sits in nested local codes, an inner local code and a middle code of larger dimension. This is the closest structure to the horizon profiles, with locality nested over symbols, not over message subspaces.
- **Hierarchical codes for peer-to-peer storage** ([Duminuco and Biersack 2008](https://doi.org/10.1109/p2p.2008.9) (not read in full)). These trade maintenance traffic against storage, between replication and erasure codes.
- **Regenerating codes** ([Dimakis et al. 2010](https://doi.org/10.1109/TIT.2010.2054295) (not read in full)) trade storage against repair bandwidth after node failure. Our revision cost is different: the protected subspace changes, not the stored nodes.
- **Convertible codes** ([Maturana and Rashmi 2022](https://doi.org/10.1109/tit.2022.3155972) (not read in full)) minimize the cost of converting coded data to new code parameters. **Locally repairable convertible codes** ([Maturana and Rashmi 2023](https://doi.org/10.1109/isit54713.2023.10206604) (not read in full)) study the trade-off between local repair and conversion.
  - This is the closest prior art to (S4): local recoverability against cheap adaptation.
  - Our version changes the protected subspace instead of (n, k), and measures locality by subspace confinement. Before any novelty claim, this paper should be read in full.
- **Unequal error protection** ([Masnick and Wolf 1967](https://doi.org/10.1109/tit.1967.1054054); [Dunning and Robbins 1978](https://doi.org/10.1016/s0019-9958(78)90492-8) (not read in full)) and **priority encoding transmission** ([Albanese et al. 1996](https://doi.org/10.1109/18.556670) (not read in full)) give message subspaces different protection with unrestricted decoding. That is the global architecture with level-dependent d.
- **The Griesmer bound** is [Griesmer 1960](https://doi.org/10.1147/rd.45.0532) (not read in full).
