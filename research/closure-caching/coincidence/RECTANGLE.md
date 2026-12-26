# The rectangular adversary for nested flag cells

This note checks and extends your rectangular lower-bound technique. It uses the notation of `NESTED.md`: R is the exact adaptive frontier, F the refined allocation of `NESTED.md` §3.3, C the all-"no" covering number, and AF the joint Alon–Füredi bound. `NESTED.md` and all earlier notes are unchanged, apart from the status updates recorded in §6.

Status tags are as before: **Proved**, **Certified** (exact computation, cell by cell), **Observed**, **Open**, **Classical**.

## 0. Results

1. **Rectangular factorization (Proved).** Every membership yes-set is a rectangle Q_0 × … × Q_{h−1} over the level factors. The factors below the queried level are unrestricted.
   - This is the iterate of `NESTED.md` Lemma 3.1. The proof adds one point: every level's canonical basis is reduced at that level's pivot positions.
   - **Checked** against actual subspace membership in every cell run here (at least 515,889 state-query comparisons).
2. **Bounds.** Your rectangular adversary value L satisfies L ≤ R ≤ F (Proved), and L ≥ AF (Proved, by your charging argument, written out in §2).
3. **An exact reduction (Proved).**
   - Against learners restricted to unmixed queries, the rectangular game is exact: L_unmixed = R_unmixed.
   - Hence L ≤ L_unmixed = R_unmixed ≤ F.
   - So the conjecture L = F splits into two statements:
     - (a) mixed queries never help, even against the weaker rectangular adversary;
     - (b) the unmixed frontier equals F.
4. **Your counterexample cell (Certified).** On F_2^5 with (3,4,5) ⊃ (4,5) ⊃ (5), the exact rectangular frontier is L = F at every budget, including L(9) = 6 and L(10) = 4. This confirms your result.
5. **The unresolved 1,024-state cell is still unresolved.** F_2^6 with (3,4,6) ⊃ (4,6) ⊃ (6), budgets 13 and 14.
   - Even with translation canonical forms, the rectangular decision search did not finish: 40 minutes for "L(13) ≥ 6", and 27 minutes for "L(14) ≥ 4".
   - So R(13) ∈ [4, 6] and R(14) ∈ [3, 4] remain open there.
6. **Counterexample search for L = R (Certified where finished).** I used every cell where R is already certified and F departs from AF. There R = F is known, so L < F at any budget would be a counterexample.
   - **Coverage.** I reached 297 of the 386 such cells. The 89 cells not reached are the largest.
   - **Full agreement.** In 272 of them L = F at every budget:
     - 153 by the exact L frontier, 1,310 budget values;
     - 1 more, the 512-state cell, also by the exact frontier;
     - 118 by the decision mode at every budget where F > AF.
   - **Partial agreement.** In the other 25, all 166 budgets decided are FORCES. The larger budgets timed out at 60 s each.
   - **No counterexample:** no decision returned NOT.
7. **Your simplest explicit adversary is not optimal (Certified).** The greedy rule "take the response of largest product" falls below F in 3 cells (F_2^5 (1,4,5) ⊃ (1,5) ⊃ (5), F_2^5 (2,4,5) ⊃ (2,5) ⊃ (5), and the 512-state cell). A proof of L ≥ F therefore needs an adversary that sometimes gives up states now to keep a better rectangle.
8. **L = R fails for arbitrary rectangle systems (Proved).** A 3 × 3 example with only singleton queries gives L(1) = 6 < R(1) = 8. So a proof must use the geometry, as you said.
9. **No proof of L ≥ F (Open).** §4 gives the reduction above, what an invariant would have to satisfy, and the classical techniques this sits beside.

## 1. Rectangular factorization

**Setting.**
- A chain W^(h−1) ⊂ … ⊂ W^(0) with profiles J^(0) ⊃ … ⊃ J^(h−1) is parametrized by Ω_0 × … × Ω_{h−1}.
- Ω_ℓ is the grid of hidden coordinates of W^(ℓ)′, the level-ℓ space written in the canonical basis of W^(ℓ−1) (`SCHUBERT_AF.md`, Lemma 3).
- B_ℓ is the canonical basis of W^(ℓ), as vectors in F_q^n.

**Lemma 1.1 (reduced canonical bases) [Proved].** For every level ℓ and every state, the matrix of B_ℓ restricted to the positions J^(ℓ) is the identity.
- *Proof*, by induction on ℓ.
  - **ℓ = 0.** The Schubert echelon rows have a 1 at their own pivot. Their free coordinates sit at non-pivot positions, so they are 0 at the other pivots.
  - **Step.** Row l of B_ℓ is Σ_m c_m r_m, a combination of the rows r_m of B_{ℓ−1}. Here c is row l of the relative echelon matrix, which is reduced at the relative pivots P_ℓ.
  - By induction, the entry of this row at position j^(ℓ−1)_p ∈ J^(ℓ−1) is c_p.
  - J^(ℓ) consists of the positions j^(ℓ−1)_p with p ∈ P_ℓ. So the restriction to J^(ℓ) is c restricted to P_ℓ, which is a row of the identity. □

**Theorem 1.2 (factorization) [Proved].** For a query point v and a level j:

  {states : v ∈ W^(j)} = Q_0(v) × Q_1(v) × … × Q_j(v) × Ω_{j+1} × … × Ω_{h−1},

where:
- Q_0(v) = {x ∈ Ω_0 : v ∈ W^(0)(x)};
- for ℓ ≥ 1, Q_ℓ(v) = {y ∈ Ω_ℓ : v|_{J^(ℓ−1)} ∈ W^(ℓ)′(y)}.

Each Q_ℓ(v) is one hyperplane condition in the level-ℓ grid (Theorem Q), and depends only on v.

*Proof.*
- Write the condition v ∈ W^(ℓ) as v ∈ W^(ℓ−1) together with "the coordinate vector of v in B_{ℓ−1} lies in W^(ℓ)′".
- By Lemma 1.1, that coordinate vector is v|_{J^(ℓ−1)}, the same for every state.
- Induct on j. □

**What the geometry adds.** The factors of one query are not independent.
- Q_0 has coefficient vector v|_{J^(0)}.
- Q_ℓ has coefficients v|_{J^(ℓ)} (Theorem Q, inside W^(ℓ)′), and its right-hand side is the embedding of v restricted to J^(ℓ−1) ∖ J^(ℓ).
- So a single vector v fixes every factor. Theorem 4.3's example shows why this coupling has to matter.

**Check.**
- `rect_checks.factors` tests every (state, query) pair: the state lies in the yes-set iff each of its level coordinates lies in the corresponding projection.
- It found 0 mismatches in at least 515,889 comparisons, over every cell run in §3. These include the 512-state cell (34,816 comparisons) and the 1,024-state cell (118,784).

## 2. The rectangular adversary

**The game.**
- The adversary keeps a nonempty rectangle A = A_0 × … × A_{h−1}.
- On a query Q it may answer:
  - **yes**: replace A by A ∩ Q (if nonempty);
  - **no on factor i**: replace A_i by A_i ∖ Q_i, leaving the other factors unchanged (if nonempty).
- The value: L(A, 0) = ∏|A_i|, and L(A, t) = min over queries and "pass" of the max over legal responses of L(A′, t−1).

**Theorem 2.1 (L ≤ R) [Proved].**
- **Every response is truthful.**
  - A ∩ Q is a set of yes-states.
  - Every state of (A_i ∖ Q_i) × ∏_{k≠i} A_k has its i-th coordinate outside Q_i. Since Q is a rectangle, such a state is not in Q, so it answers "no".
- **A legal response always exists.** If A ∩ Q ≠ ∅, "yes" is legal. Otherwise some A_i ∩ Q_i = ∅, and then "no on i" keeps A unchanged.
- **Conclusion.** Fix any learner strategy. The adversary choosing optimal responses keeps A inside the true consistent set. By induction on t, the final consistent set has at least L(A, t) states. □

**Theorem 2.2 (L ≥ AF) [Proved].**
- **The policy.** Answer each query "no" on one factor i where Q_i ≠ Ω_i and A_i ⊄ Q_i. If no such factor exists, answer "yes". In that case A ⊆ Q, so nothing changes.
- **Accounting.** Let t_i be the number of "no" answers charged to factor i.
  - Each charged Q_i is a hyperplane of the grid Ω_i (Theorem 1.2), and A_i stays nonempty.
  - So A_i is a nonempty grid minus t_i hyperplanes, and has at least m(Ω_i; t_i) points by quantitative Alon–Füredi.
- **Bound.** ∏ m(Ω_i; t_i) is at least min over (t_i) with Σ t_i ≤ t of ∏ m(Ω_i; t_i), which equals the joint bound m(Ω_0 × … × Ω_{h−1}; t). □
- **Consequence.** L(t) = F(t) holds automatically wherever F(t) = AF(t). That is 1,408 of the 1,794 cells of `NESTED.md` at every budget, and all other cells at the budgets where F meets AF.

**Proposition 2.3 (unmixed learners make the game exact) [Proved].**
- **Unmixed queries.** Call a query unmixed for A if A_i ⊆ Q_i for all factors but at most one, say i_0.
- **The responses coincide.** For such a query the true outcomes are:
  - yes: (A_{i_0} ∩ Q_{i_0}) × ∏ A_k;
  - no: (A_{i_0} ∖ Q_{i_0}) × ∏ A_k.

  These are exactly the legal rectangular responses. "No" on any other factor would empty A, so it is not legal.
- **Consequence.** Against learners restricted to unmixed queries the true consistent set stays a rectangle, and L_unmixed = R_unmixed.
- **Combined.** Since F is an unmixed strategy, L ≤ L_unmixed = R_unmixed ≤ F.
- **Mode 2.** `rect.c` mode 2 computes L_unmixed directly.

**Corollary 2.4.** L = F at a budget implies R = R_unmixed = F there. So the conjecture is the conjunction of (a) L = L_unmixed and (b) R_unmixed = F. Statement (b) is a game in which each query is a coupled hyperplane condition on one factor: an inner query is available only once the outer linear form it uses is constant on A_0.

**Proposition 2.5 (arbitrary rectangle systems) [Proved].** Take Ω_0 = Ω_1 = {1, 2, 3}, and only the 9 singleton queries.
- **R.** Each "no" removes one state, so R(t) = 9 − t.
- **L.** A singleton query {(a, b)} has three responses: "yes" leaves 1 state, "no on factor 0" leaves 2 × 3 = 6, "no on factor 1" leaves 3 × 2 = 6. So L(1) = 6 < R(1) = 8.
- **What separates this from geometry.** Every query here is mixed. In nested cells the learner's useful queries are, in every certified cell, unmixed.

## 3. Computations

**Solver.** `csrc/rect.c` is a depth-first search with memoisation over rectangles.
- **Canonical form.** Rectangles are stored modulo the translation group of Ω_0.
  - The map g: e_{j_m} ↦ e_{j_m} + Σ δ_{m,c} e_c, fixing non-pivot basis vectors, preserves the flag and sends the canonical rows r_m(x) to r_m(x + δ).
  - It fixes every position of J^(0), so it fixes every inner factor Q_ℓ (ℓ ≥ 1), and permutes the outer factors Q_0.
  - `rect_checks.py` asserts this invariance for every cell before use.
  - The canonical form of A_0 is the least of its translates A_0 − a, over a ∈ A_0. On F_2^5, (2,4,5) ⊃ (4), this cut the memo from 159,517 states to 6,832, with identical values.
- **Modes.**
  - 0: the exact frontier L(t);
  - 1: the greedy adversary;
  - 2: L_unmixed;
  - 3: the decision "does the adversary force K after t?".
- **Validation.** It reproduces the known frontiers of F_2^4 (2,4) ⊃ (4), (3,4) ⊃ (4), and F_2^5 (2,4,5) ⊃ (4). On the 512-state cell, mode 3 gives FORCES at K = 6, t = 9 and K = 4, t = 10, and NOT at K = 7, t = 9 and K = 5, t = 10. Those are the exact values. The mode-3 memo for L(9) ≥ 6 holds 213,577 rectangles, close to the 259,371 you reported.

| Computation | Cells | Result |
|---|---|---|
| Exact L frontier, mode 0 (`results/rect_nontrivial.csv`, `results/rect_open.csv`) | 154 | L = F at all 1,323 budgets |
| Decision at every budget with F > AF, mode 3, 60 s each (`results/rect_decide.csv`) | 144 | 658 FORCES, 0 NOT, 25 timeouts (larger budgets of those cells skipped) |
| 512-state cell, mode 3 (`csrc/rect_decision.txt`) | 1 | FORCES at K = 6, t = 9 and K = 4, t = 10; NOT at K = 7 and K = 5. Exact |
| 1,024-state cell, mode 3 (`csrc/rect_decision.txt`, `csrc/rect_decision_1024.txt`) | 1 | No verdict at t = 13 (40 min) or t = 14 (27 min) |
| Greedy adversary, mode 1 | 154 | Below F in 3 cells, for example on the 512-state cell 512, 384, 256, 128, 64, **32, 24**, … against F's 48, 32 |

- **The timeouts.** Three of the long-budget timeouts are prefix-family cells: F_2^6 (2,6) ⊃ (6), F_3^5 (1,5) ⊃ (5), and F_5^4 (1,4) ⊃ (4).
  - R = F is proved there (`NESTED.md` Theorem 2.2), but L = F is not.
  - Their L frontiers agree with F up to the budget reached: 13, 13 and 16 respectively.
- **The unmixed reduction.** Corollary 2.4 gives L = L_unmixed = R_unmixed = F in every cell where L = F was established. Mode 2 is therefore needed only if a cell with L < F turns up.

## 4. Toward a proof of L ≥ F

**What an invariant must satisfy.**
- **The induction.** A potential Φ(A, t) with Φ(Ω, t) = F(t) proves L ≥ F if:
  - Φ(A, 0) ≤ ∏|A_i|;
  - for every A, t and query Q, some legal response A′ has Φ(A′, t−1) ≥ Φ(A, t).
- **Hyperplane removals break the grid shape.** Φ must be defined on rectangles whose outer factor is no longer a grid. Theorem 2.2 shows the right ingredient within one factor is the quantitative Alon–Füredi count.
- **Greedy fails.** The greedy failures (§3) show Φ cannot be ∏|A_i|. The optimal adversary sometimes answers "yes" and loses states, to commit an inner value whose vector needs an undetermined outer form (`NESTED.md` Proposition 3.8).
- **A candidate.** Φ(A, t) = the refined allocation F evaluated on A, with each factor's "number of remaining values" replaced by its Alon–Füredi-effective size. An inner row's test is counted as available only when the forms it needs are constant on A_0. I have not verified this candidate. It is the natural common generalization of Theorem 2.2 (one factor) and `NESTED.md` Theorem 2.2 (the prefix family).

**Relation to classical techniques (Classical).**
- **The restriction adversary.** The adversary that maintains a product set and charges each answer to one coordinate is the restriction (subcube) adversary of decision-tree complexity. Direct-sum results for decision trees use the same product structure ([Jain–Klauck–Santha 2010](https://doi.org/10.1016/j.ipl.2010.07.020), not read in full).
- **Combinatorial rectangles** are the basic objects of communication complexity.
- **What is not classical.**
  - The factorization of nested-flag membership into algebraically coupled hyperplane rectangles (Theorem 1.2).
  - The reduction to unmixed play (Proposition 2.3).
  - The observation that in these geometric families the restriction adversary is tight in every cell tested, whereas it is far from tight for arbitrary rectangle systems (Proposition 2.5).
  - Your contribution is the technique's application here and the empirical tightness. The technique itself is a standard adversary pattern.

## 5. Files

All files are in `research/closure-caching/coincidence/`.

| File | sha256 | Role |
|---|---|---|
| `csrc/rect.c` | 28429037321ea1172c2a0ec4ba88344bb8571028568df7bedd9a5c2d1450623d | The rectangular game, modes 0 to 3, with translation canonical forms |
| `rect_checks.py` | 3bf62c44cb5d180ec2826ea40a130767e925e03e236358d9b8ff3f30eebb250d | Factorization and invariance checks; exact L and greedy frontiers |
| `rect_decide.py` | 55b49a9fce0b913a81bc0462f3c043e3c54c550c83d60933e3b491e15faec671 | The decision at the budgets where F > AF |
| `results/rect_nontrivial.csv`, `results/rect_open.csv` | | Mode 0 and mode 1 frontiers |
| `results/rect_decide.csv` | | Mode 3 decisions |
| `results/milp_limit_cell.json` | | C at t = 14 to 17 for the F_3^5 cell |
| `csrc/rect_decision.txt`, `csrc/rect_decision_1024.txt`, `csrc/*_rect.txt` | | Decision logs and the rectangle inputs |

**Provenance of the mode 0 and mode 1 rows.** They were produced by the previous build of `rect.c` (sha 4f3242d6…). The current file only adds modes 2 and 3; the code paths of modes 0 and 1 are unchanged.

**Reproduce.**
- Build: `gcc -O3 -DW=4 -o rect4 csrc/rect.c`. Use W = 8, 16 or 24 for larger factors.
- Run: `python rect_checks.py out.csv BIN --cells nontrivial`, and `python rect_decide.py out.csv BIN`.
- Single decision: `./rect4 csrc/f25_345_45_5_rect.txt 9 3 6` prints FORCES.

**Limitations.**
- The memo table can evict entries. That costs time, not correctness.
- I read no paper in full for this note.

## 6. Status updates for `NESTED.md` (that file is unchanged)

- **The F_3^5 cell (2,4,5) ⊃ (2,5) ⊃ (2).** It had hit the integer-program time limit at t = 14 to 17. A rerun with a 900-second cap gives C = F = 12, 10, 8, 6 there (`results/milp_limit_cell.json`), so the cell is certified. That makes 1,793 of 1,794 cells settled before this note.
- **The 1,024-state cell (3,4,6) ⊃ (4,6) ⊃ (6).** Budgets 13 and 14 are still open. Neither the game search of `NESTED.md` nor the rectangular decision finished. This is the only cell of the 1,794 that is not settled.
