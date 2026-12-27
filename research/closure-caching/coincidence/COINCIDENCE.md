# Why acquisition composes and restructuring does not: the capacity–cost coincidence (working note, 2026-12-25; published openly 2026-12-26)

Michele Joseph (contradish research). Folder: `research/closure-caching/coincidence/`.

- **Protected files.** Nothing protected is edited. `hierarchy/`, `defect/`, `batching/`, `graded/`, `foundations/`, `compounding/`, `exact-ratio/PAPER.md`, `structure/STRUCTURE.md`, `modular/MODULAR.md`, `manuscript/MANUSCRIPT.md` and `three-way-tie/` are cited, not changed.
- **The certified-construction direction stays closed** (`compounding/CLOSURE.md`). Nothing here reopens it.
- **Labels.** Every claim carries one:
  - **[Proved]** a proof is given here;
  - **[Proved elsewhere]** with the file;
  - **[Exact]** an exact dynamic-programming computation, reproducible from the scripts in this folder;
  - **[Observed]** a computer search that found no counterexample (evidence, not proof);
  - **[Conjecture]**;
  - **[Classical]** or **[Prior art]**, with a source.

## 0. The answer in one paragraph

Acquisition cost is the increment of the same quantity that defines capacity: rank, which is dimension, which is the logarithm of the number of stored vectors. Modularity is exactly the condition under which that quantity is a valuation (classical), and a valuation gives every level a geodesic metric made of unit steps that every layer prices identically. Restructuring cost counts points, [r]_q = (q^r − 1)/(q − 1). That is a strictly convex function of rank for every q ≥ 2, so it is not a valuation, and per-dimension restructuring gets cheaper as more is restructured at once. The cheapest schedules therefore batch, and how far a layer should batch depends on its capacity, so the layers' optima stop sharing one order of priority and nesting them costs extra. At q = 1 (paging, the Boolean lattice) points and rank coincide, which is why paging composes under both costs. Section 3 turns this into a theorem with a sufficient condition and exact gadgets showing that each half of the condition is needed.

## 1. Model and conventions

- **Lattice and levels.** L is a lattice of finite length with height function h. Layer i (i = 1, …, L) holds an element W_i of height k_i, with k_1 < … < k_L.
- **Nesting and service.** A schedule is **nested** if W_1 ≤ W_2 ≤ … ≤ W_L at every service time. A request x is served when x ≤ W_1.
  - In geometric lattices a request is an atom.
  - In the computations of §6, requests are join-irreducible elements: cyclic subgroups, principal down-sets.
- **Costs.** Layer i has a nonnegative move cost κ_i on its level and a weight c_i > 0.
  - **Service-time convention.** Between two requests a layer may make any sequence of moves; only the states at service times must be nested and serving.
  - So all costs act only through their shortest-path closures κ̄_i on level k_i.
  - For the costs in Corollary 3, the conclusions also hold when nesting is required after every single move (Remark after Theorem 1).
- **Height distance.** d_h(A, B) = h(A) − h(A ∧ B), for A, B of equal height.
  - Acquisition cost is d_h. In matroids, d_h(A, B) = r(B) − r(A ∧ B).
  - Restructuring (rewrite) cost on PG(n − 1, q) is R(s) = q^{k−s}[s]_q at s = d_h. This is the number of projective points of B outside A (`batching/BATCHING.md`).
- **OPT_i** is the optimum of layer i alone. **Nested OPT** is the optimum over nested schedules.
- **Projection lemma** [Proved elsewhere, `hierarchy/STACK_THEOREM.md`; it holds for any costs]: nested OPT ≥ Σ c_i OPT_i. The **gap** is the difference.
- **Height stack property of L at (k_1, …, k_L).** For all weights, nested starts and request sequences, nested OPT with costs c_i d_h equals Σ c_i OPT_i. Known cases:
  - flats of modular matroids [Proved elsewhere: Theorem E, `hierarchy/STACK_THEOREM.md`];
  - truncations of modular matroids, which cover uniform matroids [Proved elsewhere: Theorem 4, `defect/DEFECT.md`].
  - It fails for M(K5) [Exact, `defect/DEFECT.md`].

## 2. Two classical facts used throughout

**F1 [Classical].** A lattice of finite length is modular if and only if its height function is a valuation: h(A) + h(B) = h(A ∨ B) + h(A ∧ B). In a modular lattice, δ(A, B) = h(A ∨ B) − h(A ∧ B) is a metric (Birkhoff, *Lattice Theory*, [10.1090/coll/025](https://doi.org/10.1090/coll/025)). For A, B of equal height, d_h = δ/2. So d_h is a metric on every level of a modular lattice.

**F2 [Classical].** In a modular lattice, any two chains generate a distributive sublattice (Birkhoff, same source). This is the lattice form of "two flags have a common adapted basis", the role played by Lemma A in the stack theorem's proof.

## 3. The coincidence theorem

**Lemma 2 (unit geodesics) [Proved].** Let L be modular of finite length, and let A, B have height k with s = d_h(A, B). Then there are elements A = C_0, C_1, …, C_s = B, all of height k, with d_h(C_j, C_{j+1}) ≤ 1.

*Proof.*
1. Let M = A ∧ B. Choose maximal chains M = A_0 ⋖ … ⋖ A_s = A and M = B_0 ⋖ … ⋖ B_s = B, and put C_j = A_{s−j} ∨ B_j.
2. A_{s−j} ∧ B_j lies between M and A ∧ B = M, so it equals M. By F1, h(C_j) = (h(M) + s − j) + (h(M) + j) − h(M) = k.
3. Both C_j and C_{j+1} lie above A_{s−j−1} ∨ B_j, which has height k − 1 by the same computation. So h(C_j ∧ C_{j+1}) ≥ k − 1.
4. Finally C_0 = A ∨ M = A and C_s = M ∨ B = B. ∎

**Corollary 3 (superlinear distance costs) [Proved].** Let L be modular of finite length, and let κ(A, B) = φ(d_h(A, B)) on level k. Suppose φ(0) = 0 < φ(1) and φ(s) ≥ s φ(1) for 1 ≤ s ≤ k. Then κ̄ = φ(1) · d_h. This holds for every convex φ with φ(0) = 0.

*Proof.*
- *Upper bound.* By Lemma 2, κ̄(A, B) ≤ s φ(1).
- *Lower bound.* Take any path with step distances s_1, …, s_m. By F1 (triangle inequality), Σ s_j ≥ s. So its cost is Σ φ(s_j) ≥ Σ s_j φ(1) ≥ s φ(1). ∎

**Theorem 1 (capacity–cost coincidence) [Proved].** Let L have the height stack property at (k_1, …, k_L). Let each layer's cost satisfy κ̄_i = λ_i d_h on level k_i, for some λ_i > 0. Then:
- (i) For every request sequence and nested start, nested OPT = Σ c_i OPT_i under the costs κ_i.
- (ii) Every algorithmic guarantee proved for the height model transfers, with layer i's unit price λ_i: a height-model move A → B is carried out along a cheapest κ_i-path, which costs λ_i d_h(A, B). In particular:
  - recency-greedy stays nested and k_i-competitive at every layer [`defect/DEFECT.md` Theorem 6];
  - the prediction bound of Theorem P, OPT_i + 4η per layer [`hierarchy/STACK_THEOREM.md` §12], holds with each unit priced at λ_i.

*Proof.* Under the service-time convention:
1. The cost of a schedule is Σ_i c_i Σ_t κ̄_i(W_i(t − 1), W_i(t)).
2. So nested OPT and every OPT_i depend on κ_i only through κ̄_i = λ_i d_h.
3. Substitute, and apply the height stack property with weights c_i λ_i. Part (ii) is the same substitution applied to the algorithm's moves. ∎

**Remark.** For costs as in Corollary 3 the theorem also holds if nesting is required after every move.
- The stack theorem's optimal nested rule makes unit moves, and each unit move costs φ_i(1) = λ_i.
- So that schedule is nested at every step and attains Σ c_i OPT_i, while the projection lemma bounds nested OPT below.

**What the theorem isolates.** The reduction itself is short. Its content is that it names exactly what the stack theorem uses from the cost: after closure, the cost must be the height metric up to scale. Section 5 shows that dropping either half of the hypothesis (the valuation, or the proportionality) produces exact counterexamples.

**Proposition 7 (sandwich) [Proved].** Suppose L has the height stack property and α_i d_h ≤ κ̄_i ≤ β_i d_h. Then nested OPT ≤ max_i(β_i/α_i) · Σ c_i OPT_i^{κ}.

*Proof.* Take the optimal nested height schedule for weights c_i β_i. Its κ-cost is at most Σ c_i β_i OPT_i^{d} ≤ Σ c_i (β_i/α_i) OPT_i^{κ}. ∎

For rewriting, β/α = R(1)/(R(k)/k) = k q^{k−1}/[k]_q. For example, this is 4/3 at k = 2, q = 2. The bound is coarse: B4's gap on GF(2)^5 is 29 against 28.

## 4. Restructuring: the q-dichotomy, and information versus storage

**Proposition 4 (rewriting) [Proved].** On the k-subspaces of F_q^n, with R(s) = q^{k−s}[s]_q:
- (i) R(s) = Σ_{j=1}^{s} q^{k−j}. So R(s) ≤ s R(1), with equality for all s if and only if q = 1. For q ≥ 2 and s ≥ 2, the inequality is strict, and R(s)/s decreases strictly in s.
- (ii) R is subadditive: [a + b]_q = [a]_q + q^a [b]_q gives R(a + b) = q^{k−a−b}[a]_q + q^{k−b}[b]_q ≤ R(a) + R(b). R is also nondecreasing. Hence the closure of R ∘ d_h is R ∘ d_h: going through intermediate states never helps.
- (iii) So the hypothesis of Theorem 1 holds for rewriting exactly when q = 1.
  - There R = d_h, and the stack identity is the Boolean case. Its unit-cost form is Mattson, Gecsei, Slutz and Traiger's result that the optimal policy is a stack algorithm [Prior art, [10.1147/sj.92.0078](https://doi.org/10.1147/sj.92.0078); Belady's MIN, [10.1147/sj.52.0078](https://doi.org/10.1147/sj.52.0078)].
  - For every q ≥ 2 and k ≥ 2 the hypothesis fails, and the failure is real [Exact, `batching/BATCHING.md` B4]:
    - GF(2)^5 at ranks (2, 3): nested 29 against a sum of 28;
    - GF(3)^4: 18 against 17;
    - §5.2 below: a gap of 0.5 on GF(2)^5 when only the top layer uses a concave cost.

**Proposition 5 (valuation versus point count) [Proved].** On the subspace lattice, let P(V) = [h(V)]_q be the number of projective points of V. For incomparable A, B, write a = h(A ∧ B), x = h(A) − a ≥ 1 and y = h(B) − a ≥ 1. Then

P(A ∨ B) + P(A ∧ B) − P(A) − P(B) = q^a (q^x − 1)(q^y − 1)/(q − 1) > 0 for q ≥ 2,

using h(A ∨ B) = a + x + y (F1). So P is strictly supermodular and not a valuation, while h = log_q |V| is a valuation.
- Acquisition cost is the increment h(B) − h(A ∧ B) of the valuation.
- Rewrite cost is the increment P(B) − P(A ∧ B) of the non-valuation.

**Reading (item 5 of the request).**
- The dimension of a subspace is its information content: the logarithm of the number of distinguishable stored states. The point count is the size of the store: the number of facts it can answer directly.
- Both live on the same lattice and describe the same knowledge.
  - Composition holds for the information measure because it is a valuation.
  - It fails for the storage measure because that is a convex function of the valuation.
- So exact composition is a property of the pair (representation, cost), not of the information alone, and the two halves have different owners:
  - **Modularity is a property of the representation:** which closure system is used, so that height is a valuation.
  - **Linearity in that valuation is a property of the maintenance mechanism:** how changes are paid for.

## 5. Necessity: each departure from coincidence breaks composition

### 5.1 Two valuations (cost is a valuation, but not the capacity valuation)

**Gadget W [Exact, `coincidence_checks.py`].**
- *Setting.* Boolean lattice on {0, 1, 2, 3}, ranks (2, 3). The cost is v(B) − v(A ∧ B) for the valuation v(S) = Σ_{e∈S} w_e, with w = (1, 2, 3, 4). Capacity is still height.
- *Instance.* Requests 3, 2, 0, 1, 2, from the start {0, 1} ⊂ {0, 1, 2}.
- *Result.* OPT_1 = 9, OPT_2 = 5, nested OPT = 15, so the gap is 1. In an exhaustive search over all sequences of length ≤ 7 from this start, 5 is the shortest length with a gap.

| Layer | Optimal schedule (states after each request) |
|---|---|
| Bottom | {0,3}, {0,2}, {0,2}, {1,2}, {1,2} |
| Top | {1,2,3}, {0,1,2}, {0,1,2}, {0,1,2}, {0,1,2} |

- *Conflict.* At the first request, the bottom keeps 0 and evicts 1, while the top evicts 0 (its cheapest to fetch again) and keeps 1. No nested schedule realizes both.
- *Mechanism.* With unit costs, furthest-in-future gives one order of priority valid at every capacity (Mattson's inclusion property). With weights, each layer trades weight against time to next use, and the solution of that trade depends on capacity.
- *Status.* The model is weighted paging [Prior art: Bansal, Buchbinder, Naor, [10.1109/focs.2007.43](https://doi.org/10.1109/focs.2007.43)]. That its offline optima need not nest is elementary and probably known; we do not claim it.

### 5.2 Sublinear functions of height (batching)

**Proposition 6 (an exact family) [Proved; the grid is also Exact].**
- *Setting.* Boolean lattice on six elements, ranks (2, 3). The bottom cost is φ(d_h) with φ(1) = 1 and φ(2) = t ∈ [1, 2]; the top cost is d_h.
- *Instance.* Requests 3, 4, 2, 5, 0, 2, from the start {0, 1} ⊂ {0, 1, 2}.
- *Claim.* The gap is exactly 2 − t: OPT_1 = 2t + 1, OPT_2 = 3, nested OPT = t + 6.

*Proof.*
1. **OPT_2 = 3.** Items 3, 4 and 5 must each be fetched, and Belady's rule attains 3 with {0,2,3}, {0,2,4}, {0,2,4}, {0,2,5}, ….
2. **Classify bottom schedules** by their number of double moves (moves at distance 2, cost t).
   - A double replaces both slots. So a double before the fifth request evicts 0, and then 0 must be fetched again.
   - **No double:** unit-cost Belady gives 5.
   - **One double:** at least 2 + m ≥ 5 items are fetched (m singles), so the cost is ≥ t + 3.
   - **Two doubles:** cost 2t + m with m ≥ 1. With m = 1, the only schedule is {3,4}, {3,4}, {2,5}, {2,5}, {0,2}, {0,2}.
     - 3 is needed only first, 4 only second, 5 only fourth, and 2 is held from the third request to the sixth.
     - The other pairings need a second single.
   - Hence OPT_1 = min(2t + 1, t + 3, 5) = 2t + 1 for t ≤ 2.
3. **Upper bound on nested OPT: t + 6.**

| Layer | States after each request | Cost |
|---|---|---|
| Bottom | {0,3}, {0,4}, {2,5}, {2,5}, {0,2}, {0,2} | t + 3 |
| Top | {0,2,3}, {0,2,4}, {0,2,5}, {0,2,5}, {0,2,5}, {0,2,5} | 3 |

   These are nested at every request.
4. **Lower bound on nested OPT: t + 6.**
   - A nested schedule whose bottom uses at most one double costs ≥ (t + 3) + 3.
   - If its bottom uses two doubles and costs < t + 3, it is the unique schedule above. Then:
     - the top must be {3, 4, x} at the first request, so items 3 and 4 are fetched (cost 2);
     - it must contain {2, 5} at the third, so item 5 is fetched (cost 1);
     - it must contain {0, 2} at the fifth. If x = 2, item 0 was evicted and is fetched again; if x = 0, item 2 was evicted and is fetched by the third request; if x = 1, both are (cost ≥ 1 in every case).
   - So the top costs ≥ 4, and the total is ≥ 2t + 5 ≥ t + 6 for t ≥ 1.
   - (A double after the fifth request leaves 3, 4, 2 and 5 to four singles, so such a bottom costs ≥ t + 4.) ∎

**Exact computation.** An exhaustive check over all sequences of length ≤ 6 from this start gives a worst gap of 2 − t at t = 1.5, 1.6, 1.667, 1.7, 1.75, 1.8 and 1.9, and 0 at t = 2. Larger gaps occur for smaller t: 1.0 at t = 1.25, from requests 2, 3, 4, 5, 0, 1.

**Consequence [Proved].** For this family, exact composition on every input holds **if and only if** φ(2) ≥ 2φ(1).
- *Sufficiency* is Corollary 3, because d_h ≤ 2 at rank 2.
- *Necessity* is Proposition 6.
- *Mechanism.* Sublinearity rewards the bottom for replacing both slots at once ({0,4} → {2,5}). The bottom's batching moves are not available to the top as unit moves at the same times. The gap is exactly the batching discount 2φ(1) − φ(2).

**Top-layer sublinearity [Exact / Observed].**
- On GF(2)^5 at ranks (2, 3), a concave top cost (φ(2) = 1.5) with an acquisition-cost bottom gives a gap of 0.5 [Exact, random search of 600 sequences].
- On Boolean lattices, the same top-layer change produced no gap at ranks (1,2), (2,3), (1,3) or (2,4) [Observed, earlier runs].
- This asymmetry is unexplained (open problem O1 in §9).

**Sanity check of Corollary 3 [Observed].** Convex costs φ(s) = s² on both layers gave no gap: on Boolean 6 (1,500 random sequences of length 10) and on GF(2)^5 (600 of length 9).

### 5.3 Height not a valuation (non-modular geometry)

- In M(K5), cost and capacity coincide (both are rank), yet the stack property fails [Exact, `defect/DEFECT.md`]. Coincidence of cost with height is therefore not enough: height must be a valuation on the part of the lattice the hierarchy uses.
- `defect/DEFECT.md` Theorem 1 shows that no bound on the gap in terms of trajectory defects exists. So the modularity half cannot in general be quantified by a single defect number.

## 6. Beyond matroids, and which inferential representations compose

**Evidence [Observed, `coincidence_checks.py`].** With height cost and requests taken as join-irreducible elements, no gap was found (largest gap 0 in every row of `results/coincidence_checks.csv`). Tested:
- **Distributive lattices of down-sets** of four posets (two 3-chains, a V with a chain, a crown, a 7-element poset). Ranks (1,2), (1,3), (2,3), (2,4), (3,4), 800 random sequences of length 10 each, with random nested starts.
- **Subgroup lattices of abelian p-groups** (modular, not distributive, not atomistic): Z4×Z4 (15 subgroups), Z4×Z2×Z2 (27), Z8×Z2 (11), Z9×Z3 (10), Z4×Z4×Z2 (54). 600 sequences each.
- Earlier this session: Boolean lattices and GF(2)^n, likewise with no gap.

**Conjecture C.** Every modular lattice of finite length has the height stack property at every rank vector, with requests taken as join-irreducible elements.
- **Route.** F2 replaces the common adapted basis of Lemma A, and F1 replaces rank additivity.
- **Obstacle.** The furthest-in-future rule must be restated when a request is not an atom. A join-irreducible element of height > 1 can be partly present (a proper subgroup of a cyclic group). The unit-move structure of the optimum then has to be shown again.
- Unit geodesics (Lemma 2) already hold in this generality. The obstacle is the exchange step, not the metric.

**Inferential representations.** Every finite lattice is the lattice of closed sets of some closure system [Classical]. So the question "which representations compose?" becomes "which closure systems have a modular closed-set lattice on the levels used?". If Conjecture C holds, the answer includes:
- linear span (subspaces);
- single-premise implication, whose closed sets are the down-sets of a preorder, a distributive lattice (the caching geometry of Bienkowski et al., [arXiv 1602.08563](https://arxiv.org/abs/1602.08563), is a tree instance);
- subgroup generation in abelian groups, and more generally normal subgroups (Dedekind).

Multi-premise (Horn) closure generally produces non-modular lattices. Theorem 1 says nothing there, and §5.3 shows failures occur.

## 7. One account of the earlier results (item 3 of the request)

Exact composition, as far as the results in this repository go, requires two coincidences:
- (a) the capacity height is a valuation on the levels used;
- (b) every layer's closed cost is a positive multiple of that valuation's metric.

| Result | (a) | (b) | Outcome | How it fits |
|---|---|---|---|---|
| Stack theorem, Theorem E (`hierarchy/`) | yes (modular) | yes (rank) | exact | the base case of Theorem 1 |
| Truncation theorem, DEFECT Theorem 4 | modular below the truncation rank | yes | exact | consistent; **not re-derived** from (a) and (b) |
| Theorem P (prediction) | yes | yes | OPT_i + 4η per layer | transfers to every coincident cost (Theorem 1(ii)) |
| Recency-greedy, DEFECT Theorem 6 | any matroid | yes | k_i-competitive | transfers (Theorem 1(ii)) |
| GRADED Theorem 8 (move cost w·δ) | yes | yes, linear in δ | acquisition-optimal = rewrite-optimal | linear costs leave optimizers unchanged |
| BATCHING B4 (rewriting, q ≥ 2) | yes | **no**: R is concave, R(s) < sR(1) | gap | Proposition 4 |
| Proposition 6 (Boolean, φ(2) < 2φ(1)) | yes | **no** | gap exactly 2φ(1) − φ(2) | Proposition 6 |
| Gadget W (weighted) | yes | **no**: a different valuation | gap 1 | §5.1 |
| M(K5), DEFECT | **no** | yes | gap | §5.3 |

**What this account does not explain:**
- whether (a) is necessary within matroids. That is Conjecture T of `defect/DEFECT.md` (universal stack property if and only if the matroid is a truncation of a modular matroid);
- whether (b) is necessary layer by layer: the Boolean top layer tolerates concave costs in every case tested;
- the truncation theorem's own proof.

**Answer to item 2.** Beyond modularity, a sufficient condition is (a) together with (b) in the strong form "closure proportional to d_h" (Theorem 1 with Corollary 3). Necessity is proved only for the bottom-layer family of Proposition 6, and shown by exact gadgets for the other departures. A full characterization is open.

## 8. Comparison with neighbouring theories (item 6 of the request)

| Area | What it has | Relation to this note |
|---|---|---|
| **Stack algorithms and the inclusion property** (Mattson, Gecsei, Slutz, Traiger 1970, [10.1147/sj.92.0078](https://doi.org/10.1147/sj.92.0078); Belady 1966, [10.1147/sj.52.0078](https://doi.org/10.1147/sj.52.0078)) | For unit-cost paging, the optimal contents at all capacities nest | **Prior art for the q = 1, unit-cost case** of Theorem 1(i). The modular and projective cases and the coincidence condition are not in it. |
| **Multi-level and exclusive caching** (Gill, FAST 2008, "On Multi-level Exclusive Caching") | Says the offline optimum for multi-level exclusive hierarchies is elusive; gives bounds | Different model: exclusive levels, response-time metric. Ours is inclusive (nested). |
| **Weighted and multi-level paging** (Bansal, Naor, Talmon, SPAA 2021, [10.1145/3409964.3461801](https://doi.org/10.1145/3409964.3461801); weighted paging, [10.1109/focs.2007.43](https://doi.org/10.1109/focs.2007.43)) | Pages of several types and weights; online ratios | Their "levels" are page types, not nested capacities. §5.1 is the weighted case of our hierarchy. |
| **Heterogeneous and laminar slots** (Chrobak, Haney, Liaee, Panigrahi, Rajaraman, Sundaram, Young, STACS 2023, [10.4230/LIPIcs.STACS.2023.23](https://doi.org/10.4230/LIPIcs.STACS.2023.23)) | Slot-laminar paging, offline NP-hardness | Hierarchy constraints on where a page may sit, not on a span-hit geometry. |
| **Metrical service and task systems** (e.g. Chiplunkar, Vishwanathan, [10.1007/s00453-014-9903-7](https://doi.org/10.1007/s00453-014-9903-7)) | Online movement in a metric among request-dependent feasible sets | A nested hierarchy is a service system on the product of levels with a nesting constraint. We found no MSS result on when the product optimum decomposes into factor optima. |
| **Non-linear paging** (Doron-Arad, Naor, [arXiv 2404.13334](https://arxiv.org/abs/2404.13334)) | Sizes given by a monotone non-linear set function | Non-linearity in **size**, ours in **cost**. Their size function plays the role of our capacity valuation. In our terms their setting departs from (a), not (b). |
| **Multistage matroid optimization** (Gupta, Talwar, Wieder, [arXiv 1404.3768](https://arxiv.org/abs/1404.3768)) | A base per stage; an acquisition cost a(e) for each element added, removal free | Single level, element-weighted acquisition: the §5.1 kind of cost. No hierarchy. |
| **Matroid caching** (Buchbinder, Chen, Naor, ESA 2014, [10.1007/978-3-662-44777-2_18](https://doi.org/10.1007/978-3-662-44777-2_18)) | The cache must be an independent set; a hit is membership | Different hit rule (membership, not span), single level. |
| **Online tree caching** (Bienkowski et al., [arXiv 1602.08563](https://arxiv.org/abs/1602.08563)) | The cache must be a union of subtrees | A distributive (down-set) geometry. Our distributive tests (§6) cover its hierarchical analogue. |
| **Lattice valuations** (Birkhoff, [10.1090/coll/025](https://doi.org/10.1090/coll/025)) | Modularity ⇔ height is a valuation; the lattice metric; distributive sublattices of two chains | F1 and F2. **Classical**, used, not claimed. |
| **Theories of representation and information** (Shannon, "The lattice theory of information", [10.1109/TIT.1953.1188572](https://doi.org/10.1109/TIT.1953.1188572)) | Information elements ordered as a lattice (partitions) | Partition lattices are not modular. In our terms, information represented as partitions would fail (a), while linear (subspace) information satisfies it. This contrast is ours, not Shannon's. |

## 9. Status and open problems

**What is new here, as far as the searches in `NOVELTY.md` reach:**
- Theorem 1 with Corollary 3 as a named condition;
- Lemma 2 in this use. It is elementary lattice theory and probably appears in some form; the claim is only for its use here;
- the q-dichotomy (Proposition 4) with the valuation and point-count reading (Proposition 5);
- the exact family of Proposition 6, with gap equal to the batching discount;
- the computational evidence for Conjecture C.

The ingredients F1 and F2 are classical, and the q = 1 unit-cost case is Mattson et al.

**Open problems:**
- **O1.** Why are top-layer sublinear costs harmless in Boolean lattices but not in GF(2)^5?
- **O2.** Prove Conjecture C, starting with distributive lattices, which are the tree-caching geometry.
- **O3.** Is "closure proportional to d_h at every layer" necessary for exact composition at all rank vectors and all inputs on a modular lattice, once O1 is accounted for?
- **O4.** A quantitative law: is the gap bounded by the batching discounts max_s (s φ_i(1) − φ_i(s)) summed over layers? Proposition 6 attains such a bound with equality.

## 10. Files and reproduction

| File | What it checks | sha256 |
|---|---|---|
| `coincidence_checks.py` | §5.1, §5.2 (bottom family at five values of t, GF(2)^5 top), §6 | `7edba6a6d1fd80cf84852a3b4794c2e0db66de2098f3f68e475e781281f127ae` |
| `results/coincidence_checks.csv` | its output | |
| `threshold_checks.py` | Corollary 3 sanity check; Proposition 6 grid, exhaustive at length ≤ 6 | `75a6dfe5a412724f7c2674f7b0747ee7f13104d3b880cc4f9e49bcb9ce5b3bee` |
| `results/threshold_checks.csv` | its output | |

Both scripts need only numpy and run offline in under a minute each: `python coincidence_checks.py out.csv`.
