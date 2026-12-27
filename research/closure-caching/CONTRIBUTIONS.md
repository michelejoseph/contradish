# Closure caching: the strongest original contributions, their status, and the order of review (working note, 2026-12-25; published openly 2026-12-26)

Michele Joseph (contradish research).
- **This file is an index.** It changes no result and edits no source document.
- **Precedence.**
  - For the randomized modular theory, `manuscript/MANUSCRIPT.md` and `manuscript/CONSOLIDATION.md` hold.
  - For hierarchies, `hierarchy/STACK_THEOREM.md` §12 and `defect/DEFECT.md` hold.
- **Novelty.** The searches so far are not systematic. `exact-ratio/PAPER.md` §7 records that no prior paper was found on caching where a request is served when it lies in the span of the cache, and that this absence is unverified. A systematic search should come before any submission (§4).

## 1. Tier A: the strongest original mathematics (review first)

| # | Result | Where | Status |
|---|---|---|---|
| A1 | **The exact randomized ratio on projective geometries.** On PG(m, q) the optimal ratio against an oblivious adversary is the q-harmonic number H_m^{(q)} = Σ_{j≤m} q^{j−1}/[j]_q. It is linear in m for fixed q, so randomization gains only a constant factor, unlike in paging. A unified incidence theorem makes paging (q = 1, ratio H_m) and projective closure caching two endpoints of one theorem, non-Desarguesian planes included. | `exact-ratio/PAPER.md`; `geometry/PROOFS.md` Theorem C1 | Proved; independently verified (PAPER Appendix A); exhaustive computer checks |
| A2 | **The randomized ratio on every modular matroid of rank m + 1:** the clock race. | `manuscript/MANUSCRIPT.md` | Proved analytically except for one inequality with three or more blocks, which is computer-checked on 249 configurations (see A2′) |
| | – The single-segment value is the expected duration of a race of q-weighted exponential clocks, and the optimal hedge is the probability of finishing last. | | |
| | – Segments are not renewals: each segment must start in the block the previous one left deficient. | | |
| | – 1 + g ≤ R ≤ 1 + μ in general. | | |
| | – R = 1 + g for isomorphic blocks and, in closed form, for every two-block sum. | | |
| | – The long-run hedge is a probability distribution. | | |
| | – Monotonicity of that hedge is necessary and sufficient, within span-respecting algorithms (Theorem 8.8). | | |
| | – For PG(2,2) ⊕ point, R = 554/273, which refutes the earlier conjecture. | | |
| A2′ | **The three-way tie inequality** (Lemma T, Theorem X). If it stands, it gives R = 1 + g for every modular matroid of rank m + 1. | `three-way-tie/` | Proved by the author. Two independent referee reports: correct, with wording fixes. **A human expert review is still required** before `MANUSCRIPT.md` changes. |
| A3 | **The modular stack theorem.** In every modular matroid, at any depth, with any weights and any nested start, the nested optimum equals Σ c_i OPT_i, attained by a nested furthest-in-future rule. Its prediction extension, Theorem P, gives OPT_i + 4η per layer, and this is tight. | `hierarchy/STACK_THEOREM.md` §§1–12 | The proof is Michele's. An independent adversarial referee found it correct with cosmetic fixes. Human expert review is advised. |

## 2. Tier B: original results, narrower or elementary

| # | Result | Where | Status |
|---|---|---|---|
| B1 | The deterministic ratio is exactly m in every matroid of rank > m, attained by FIFO-basis. LRU that refreshes on hits is not competitive at all (a periodic counterexample in F₂⁴, m = 3). | `PAPER.md`; `PROOFS.md`; `geometry/PROOFS.md` A2 | Proved; the counterexample is computer-verified |
| B2 | Randomized lower bounds: H_m in every matroid; m − (m − 1)/q from fresh directions, so Θ(m) even over F₂. Matroids containing PG(m, q) give Ω(m); uniform matroids give Θ(log m). | `README.md`; `geometry/PROOFS.md` A3, F1 | Proved |
| B3 | Graphic M(K_n) at corank 1: the ratio is Θ(log m), attained by the isolate-a-random-component algorithm (IRC). This is the matroid analogue of marking; the uniform-hyperplane algorithm is linear there. | `geometry/PROOFS.md` E1 | Proved |
| B4 | Hierarchies in any matroid. | `defect/DEFECT.md` | Proved; the counterexamples are independently re-verified |
| | – Recency-greedy is nested and k_i-competitive at every layer, which is optimal (Theorem 6). | | |
| | – The coordination ratio is at most k_L (Theorem 3). | | |
| | – Truncations of modular matroids have the stack property, which covers every uniform matroid (Theorem 4). | | |
| | – The property fails for M(K5) and is not closed under restriction or direct sum. | | |
| | – A modular extension lowers every layer's cost (Theorem 5). | | |
| | – No bound on the gap by trajectory defects is possible (Theorem 1). | | |
| B5 | Batching and rewriting. | `batching/BATCHING.md` | Proved; the counterexamples are re-verified. B6 is likely known in some form. |
| | – The tight lazy-to-batched ratio ρ(s) = s(1 − 1/q)/(1 − q^{−s}) (B1). | | |
| | – Postponement for any cost satisfying the triangle inequality (B2). | | |
| | – The stack theorem fails for rewrite costs in modular geometries (B4: GF(2)^5 and GF(3)^4). | | |
| | – A rewriting lower bound for any loss-tolerant store (B6). | | |
| B6 | Redundancy across abstraction levels. | `graded/GRADED_REDUNDANCY.md` | Proved |
| | – The hyperplane criterion for rebuilding a level after losses (Theorem 1). | | |
| | – Read-optimality holds exactly for the local architecture (Theorem 3). | | |
| | – Exact storage in the three architectures: 17 independent, 12 local, 7 global. | | |
| | – A complexity separation for verification (Proposition 5). | | |
| | – What can and cannot be achieved together (Theorems 6 and 7). | | |

## 3. Tier C: known mathematics, framing or synthetic evidence (do not lead with these)

- **`foundations/`.** T1, the nullity ceiling, is classical. T7 is information theory. L1 to L7 rest on synthetic learning curves.
- **`composition/`, `structure/` (its modular parts are superseded), `modular/` (superseded by `MANUSCRIPT.md`).**
- **`compounding/`, now closed (`compounding/CLOSURE.md`).** Its surviving original pieces are small:
  - the Rényi-slack families F1 and F2;
  - the locality characterization, with the √k lower bound and logarithmic checkpoints;
  - the observation-regime checks.

## 4. What to do next, in order

1. **Human expert review of A2′ and A3.** The material is ready: `three-way-tie/THREE_WAY_TIE.md` with both referee reports, and `hierarchy/STACK_THEOREM.md` with its referee report. A2′ settles R = 1 + g for all modular matroids of rank m + 1.
2. **A systematic novelty search** before any submission. It should cover:
   - metrical service systems and metrical task systems;
   - caching with dependencies, subspace caching and coded caching;
   - matroid online problems;
   - q-analogues of paging;
   - hierarchical and multi-level caching, and stack algorithms beyond Mattson et al.
3. **Packaging.** Three papers are possible:
   - **Paper 1:** A1 with B1 to B3, on the single block, the unified theorem, the deterministic ratio, LRU and the graphic case;
   - **Paper 2:** A2 with A2′, after review;
   - **Paper 3:** A3 with Theorem P, B4 and B5, on hierarchies, coordination and rewriting.
4. **Open problems, by value:**
   - whether the ratio on F_q^N with N > m + 1 equals H_m^{(q)}. This needs a q-analogue of the partition or equitable algorithms;
   - the randomized ratio for general graphic matroids, and the converse of the dichotomy (are classes without large projective restrictions O(log m)?);
   - Conjecture T (universal stack ⇔ truncation of a modular matroid), Conjecture D, and the case M(K4) ⊕ p;
   - Problems 8.10 to 8.12 of the manuscript;
   - whether the batching price factor is bounded independently of k (`compounding/COMPOUNDING.md` O1);
   - a polynomial-time Pareto frontier (Proposition B3).
