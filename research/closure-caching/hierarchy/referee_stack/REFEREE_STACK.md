# Referee report: the modular stack theorem (STACK_THEOREM.md), working note, 2026-12-25; published openly 2026-12-26

**Document reviewed:** `../STACK_THEOREM.md` (all of it), with `../HIERARCHY.md` (model, Propositions 1 and 2) and the code `../stack_greedy.py`, `../hier_solver.py`, `../hier_predictions.py`. None of these files was modified.

**Referee's code:** everything in this folder was written from scratch and imports nothing from the authors' code. `reflib.py` holds the matroids, both exact solvers and an independent implementation of the rule. The `exp*.py` files are the experiments, and the `out_*` files are their outputs.

## Verdict

**Theorem E is correct, together with Lemmas A, B and C, Theorem D, the free-start corollary and Theorem P.** I checked every inequality myself and found no gap in the proof. The fixes needed in §§1 to 7 and §11 are cosmetic.

**§10 needs a substantive correction.** U(3,4) ⊕ p is not a "candidate" under replacement cost with fixed starts. It has gaps from length 6. Separately, the authors' nested solver relaxes the model wherever a layer cost is not a metric, so some §10 counts for non-modular matroids are too low. Neither point affects Theorem E.

**Novelty (§9) was not checked.** No network was used, as instructed.

## 1. Step-by-step check of the proof

**§1 (metric, (R), (ML), (Mono), (Sub), contraction).** All correct.
- Triangle inequality: A ∧ B and B ∧ C both lie in B, so r(A∧B∧C) ≥ r(A∧B) + r(B∧C) − k by (R).
- (Mono): Z ∨ (Y∧F) ≤ Y, and by (R) its rank is r(Z) + r(Y∧F) − r(Z∧F).
- (Sub): the rank count gives |S ∩ F|, and cl(S∩F) ≤ cl(S) ∧ F has the same rank.
- [X, 1] is modular and geometric: it is the lattice of flats of M/X.
- Computationally, the replacement cost was triangle-closed on every layer of all 9 modular test lattices (`out_01`).
- Also true, though not claimed: the acquisition cost satisfies the triangle inequality in every geometric lattice, by semimodularity applied to A∨B and B∨C. The replacement cost does not. In U(4,6) ⊕ p, rank 4, 20 ordered pairs are shortened by a two-step path.

**Lemma A (grid).** Correct. The two pieces meet exactly in B(i−1, j−1), and (R) gives independence of the union.

**Lemma B.** Correct.
- B ∩ U_i ∩ F_j is exactly the set of elements of B ∩ U_i with entry index at most j. So it is an initial segment of B ∩ U_i in entry order, and the min formula follows.
- (ML) and (R) give r(U_i ∧ F_j) = r(W_i ∧ F_j) + a_i, using X ≤ F_j and r(W_i ∧ X) = 1 − a_i.
- The cost of the rule is exactly a_i: on a miss, both flats lie in U_i of rank k_i + 1.

**Lemma C.** Correct.
- a_{i+1} ≤ a_i, and B ∩ U_i ⊆ B ∩ U_{i+1}.
- Every element of B ∩ U_i that precedes the last element of S_i is in S_i.
- Hence at most (k_i − 1) + (k_{i+1} − k_i) elements of B ∩ U_{i+1} come up to that point. The count is fine, and so is the case S_i = ∅ (k_i = 1).
- Only a common total order is needed. The entry order plays no role in Lemma C, which is what Lemma R in §11 relies on.

**Theorem D.** Correct, including steps 3 and 4.
- **Step 2.** Uses the invariant at j = 1 (P_1 = X) and Lemma M with F = X.
- **Step 3.** Every P = X ∨ Q is one of the rule's F_j, since the F chain is the deduplicated prefix chain. Lemma B gives r(A'∧P) = min(k, r(A∧P) + a), so one of the two cases holds with equality. In case (i), the invariant at the old prefix X ∨ Q is combined with Lemma M. In case (ii), step 2 and r(B'∧P) ≤ k suffice. The proof only needs r(A'∧P) ≥ min(k, r(A∧P) + a).
- **Step 4.** A' and B' both contain X. (ML) with Z = A' gives A' ∧ (X∨Q) = X ∨ (A'∧Q), and (R) gives the same correction −1 + r(X∧Q) for A' and B'. Q = 0 is step 2.
- **Quantifiers.** The invariant is over all prefixes of the remaining requests. Prefixes that stop growing are harmless, and the appended top is never needed. The competitor may hold flats that do not contain earlier requests: B is arbitrary of rank k. Multi-step and proactive moves between requests lump into one move B → B' with e ≥ d(B,B'). The same holds for moves made before the first request.
- **Lengths 0 and 1** are trivial.

**Free-start corollary.** Correct. With the start placed before x_1, both sides pay k_i. The rule's flats maximize every r(W ∧ P_j), and the step for x_1 is then a hit for the rule.

**Theorem E.** Correct. Weights enter only through Proposition 2 of `HIERARCHY.md`, which is correct.

**Theorem P.** Correct.
- Repairs happen only at mispredicted positions. A mismatch whose actual request lies in the scheduled bottom flat triggers no repair and costs nothing extra.
- Each repair costs at most 1, and the return costs at most 1 more by the triangle inequality, which gives OPT_i(p) + 2η.
- For OPT_i(p) ≤ OPT_i(a) + 2η: each modified flat adds at most 1 to each of its two adjacent transitions, and consecutive mismatches are covered by the same count. A rank-k flat H ∨ p, with H a hyperplane of T, is within distance 1 of T.
- **Tightness.** My runs reached (FTP_i − OPT_i)/η = 4.0 exactly (below). §11 reports a largest observed value of 3, so the bound 4η is attained on these instances, and the constant cannot be improved by this analysis.

## 2. Issues

| # | Location | Severity | Issue |
|---|---|---|---|
| 1 | §10 "Rank 4 and above", problem 1; also `HIERARCHY.md` §7 if read as a fixed-start claim | **Substantive** | U(3,4) ⊕ p has gaps under replacement cost with fixed starts (details below). So: (a) it must be removed from the candidates; (b) "a single non-modular pair ... does not force a gap" must be withdrawn for fixed starts; (c) "A proof for U(3,4) ⊕ p would show that necessity fails beyond rank 3" must be withdrawn. Free start and acquisition cost show no gap within the bounds below, so §10 must say which start model and which cost "universal stack property" refers to. |
| 2 | §10 table, rows with a rank-4 layer in U(4,6) ⊕ p; `HIERARCHY.md` model ("closes the cost under multi-step moves through valid chains") | **Substantive for §10, none for Theorem E** | `stack_greedy.exact_fixed_start` and `hier_solver.setup` close each layer's cost under shortest paths before building chain costs. A layer may then move along a path whose intermediate flats are not nested with the other layers, so the nested optimum is a relaxation (a lower bound). Where a layer cost is not a metric this changes results (details below). Gaps that were found remain valid. "No gap" counts and gap counts in such rows are unreliable. All modular cases are unaffected, since every layer cost is a metric there. |
| 3 | §2, "The implicit step" | Cosmetic | The explanation is inaccurate. The grid's final set always contains every B(i,j), so it is adapted to the two given chains whatever their tops. What the application needs is that the F chain reaches the top, so that B ∩ U_i spans U_i and every element has an entry index. For (Sub) as literally applied to B and F_j in Lemma B, either the U chain must also be topped, or (Sub) is applied inside U_L. Also, `stack_greedy.py` appends the top to F only, not to U as stated. This is harmless for the reason just given. |
| 4 | §1 and §3 | Cosmetic | "X = cl(x), an atom" assumes x is not a loop. A loop request is served for free and should be skipped; the code's rank assertion would fail on it. Also state k_1 ≥ 1. |
| 5 | §11, "largest observed ... was 3" | Cosmetic | The bound is attained: ratio 4.0 in my runs. Worth stating that 4η is tight for this FTP. |
| 6 | §10, Proposition N1 | Cosmetic | The proof should say why multi-step moves cannot break the decoupling. In rank ≤ 3 the only non-trivial layer has rank 2, where d takes values in {0, 1, 2} and is therefore a metric. With that sentence the proof is complete. |
| 7 | §9 | Not checked | Novelty was not checked. The single-layer argument is a Belady-type potential invariant. A systematic search for Belady or MIN optimality on matroid, subspace or lattice caching, and for adapted-basis "stack" results, is still needed before an originality claim. |

**Details for issue 1 (U(3,4) ⊕ p).**
- The coordinator's instance is confirmed (W_1 = {3, p}, W_2 = {2, 3, p}, requests 2 p 0 1 p 3 p 0): nested 8 against OPT_2 + OPT_3 = 5 + 2, so the gap is 1. It is the same under the exact and the relaxed model, and it is deletion-minimal.
- Under acquisition cost the same instance has no gap: nested 7 = 5 + 2.
- Under free start the same sequence has no gap: 11 = 6 + 5.
- A shorter instance exists: W_1 = {0, p}, W_2 = {0, 1, p}, requests 2 1 3 p 0 3, nested 7 against 4 + 2.
- The shortest fixed-start gap has length 6, consistent with the authors' exhaustive "no gap up to length 5". At length 6, 288 of 375,000 (chain, sequence) instances have a gap, from 12 of the 24 initial chains.
- Exhaustive gap counts for longer sequences:

| Length | Instances | With a gap |
|---|---|---|
| 7 | 1,875,000 | 2,976 |
| 8 | 9,375,000 | 19,392 |

**Details for issue 2 (U(4,6) ⊕ p, 3,000 random fixed-start instances per row, replacement cost).**

| Ranks | Nested optimum differs | Gaps, exact model | Gaps, relaxed model | Visible only in the exact model |
|---|---|---|---|---|
| (3,4) | 39 | 131 | 92 | 39 |
| (2,4) | 6 | 37 | 31 | 6 |
| (2,3,4) | 23 | 105 | 82 | 23 |

The same check found no non-metric layer in M(K5), M(K4) ⊕ p or U(3,5) ⊕ p. Under acquisition cost the relaxation never matters, since that cost always satisfies the triangle inequality.

## 3. Computational checks (exact counts)

**Test lattices**, all checked modular exhaustively (0 non-modular pairs):
- U(2,3) ⊕ U(2,3), PG(2,2) ⊕ coloop, PG(2,2) ⊕ PG(1,3), F_7 ⊕ PG(2,3) (448 flats, not representable over any single field), PG(3,3), PG(4,2).
- The nearfield plane of order 9 ⊕ coloop and ⊕ U(2,3) (920 flats).
  - The plane's axioms were verified: 91 points, 91 lines, 10 points per line, any two points on exactly one line.
  - It is non-Desarguesian: an explicit Desargues counterexample was found.
  - So it is a modular geometric lattice that is not coordinatized by any division ring. The proof is purely lattice-theoretic, and this tests that.

**Exact solvers.**
- Single layer: DP over all rank-k flats.
- Nested: DP over all nested chains, with raw per-layer costs closed over valid chains.
- These reproduce every non-modular number in §8, the U(4,6) ⊕ p example of §10 and the free-start first gap of `HIERARCHY.md` (`out_03`):
  - U(3,5) ⊕ p, 0 p 1 2 3 4 p: replacement 12 / 11, acquisition 11 / 11.
  - Fixed start, length 4: gap 1 under replacement, 0 under acquisition.
  - p 0 2 3 0 p 1 4 0 3: acquisition gap 1 (11 against 7 + 3), replacement 11 = 8 + 3.
  - U(4,6) ⊕ p: acquisition 8 against 4 + 3, replacement 8 = 4 + 4.
  - U(3,5) ⊕ p, free start, exhaustive: first gap at length 7, in 288 of 93,312 sequences.
- So the solver detects gaps.

**Rule implementation.** Grid construction with a random extension order and a random common tie-break at every step, so many different adapted bases are exercised. The authors' code uses one deterministic basis. At every step the run asserts adaptedness of every grid cell, Lemma B's equality for every F_j, cost = a_i, and nestedness.

**(a) Rule against exact, random instances** (`out_02`).
- Coverage: 3,220 instances in 24 configurations over 8 modular lattices; depths 2 to 4, including equal ranks and k = 1; weights from {1, 2, 3, 7, 0.37}; random nested fixed starts; lengths 1 to 14, half of them drawn from small request pools. Each instance was also run with free start.
- Rule layer cost ≠ OPT_i: **0** (fixed start) and **0** (free start).
- On the 2,740 instances small enough for the exact nested DP (up to 1,638 chains, including F_7 ⊕ PG(2,3) with ranks (2,3), (3,4), (2,4) and the nearfield plane ⊕ coloop): rule total ≠ nested OPT **0**, and nested OPT ≠ Σ c_i OPT_i **0**, under both fixed and free start.
- Assertion failures: **0**.

**(b) Exhaustive enumeration**, weights 1 (sufficient by Proposition 2) (`out_04`, `out_04b`).
- **Fixed start**, every nested initial chain × every sequence:

| Matroid | Ranks | Lengths | Instances at the longest length |
|---|---|---|---|
| U(2,3) ⊕ U(2,3) | (2,3) | ≤ 6 | 1,119,744 |
| U(2,3) ⊕ U(2,3) | (1,2,3) | ≤ 5 | 419,904 |
| PG(2,2) ⊕ coloop | (2,3) | ≤ 5 | 1,146,880 |
| PG(2,2) ⊕ PG(1,3) | (2,3) | ≤ 3 | 204,974 |
| PG(2,2) ⊕ PG(1,3) | (2,3,4) | ≤ 2 | 43,197 |

- **Free start:**

| Matroid | Ranks | Lengths | Sequences at the longest length |
|---|---|---|---|
| U(2,3) ⊕ U(2,3) | (2,3) | ≤ 8 | 279,936 |
| U(2,3) ⊕ U(2,3) | (1,2,3) | ≤ 7 | 46,656 |
| PG(2,2) ⊕ coloop | (2,3) | ≤ 7 | 524,288 |
| PG(2,2) ⊕ PG(1,3) | (2,3) and (2,3,4) | ≤ 5 | 29,282 each |

- Gaps: **0** everywhere.
- The first run of the PG(2,2) ⊕ PG(1,3) part was cancelled as too slow, and that part was rerun with the smaller bounds shown.

**(c) Hill-climbing for a gap** (`out_06`): 732 exact evaluations each on the nearfield plane ⊕ coloop (2,3), F_7 ⊕ PG(2,3) (2,3) and PG(2,2) ⊕ PG(1,3) (2,3,4). Largest gap **0**.

**(d) Detection power** (`out_05`), 150 instances per line:

| Lattice | Latest-entry order: a layer suboptimal | Order ignoring entry: a layer suboptimal | Per-layer bases: nesting broken |
|---|---|---|---|
| PG(2,2) ⊕ PG(1,3) | 147 | 120 | 57 |
| F_7 ⊕ PG(2,3) | 147 | 118 | 44 |
| Nearfield plane ⊕ coloop | 148 | 123 | 7 |

- With per-layer bases, every layer was still optimal (0 suboptimal). This confirms the §6 remark that a common basis is needed only for nesting.
- On U(3,5) ⊕ p the rule failed Lemma A in 6 of 400 instances and was layer-suboptimal in 164 of 400.

**(e) Boundary cases** (`out_05`): 100 instances each, including 3 of length 0 and 5 of length 1, for ranks (1,2), (2,4) with a full-rank top, (3,3), (1,1,4), (2,2,3,3), (1,2,3,4,5) and (1,2,3,4) on the nearfield plane. Mismatches **0**; flag failures **0**.

**(f) Theorem P** (`out_05`): 150 instances each on F_7 ⊕ PG(2,3) (2,3) and (2,3,5), the nearfield plane ⊕ coloop (2,3) and PG(2,2) ⊕ PG(1,3) (2,3,4), with η from 1 to 4.
- Violations of FTP_i ≤ OPT_i(a) + 4η: **0**.
- Violations of either intermediate step: **0**.
- Largest (FTP_i − OPT_i)/η: 3.5, 4.0, 4.0 and 4.0.
- Repairs never exceeded η.

**(g) Other non-modular checks** (`out_07*`, `out_08`).
- U(3,4) ⊕ p: as in issue 1. Acquisition cost, fixed start, every length up to 7: 0 gaps (1,875,000 instances at length 7). Free start, replacement, every length up to 9: 0 gaps (781,250 sequences at length 9).
- M(K4) ⊕ p, ranks (2,3), fixed start, both costs, every length up to 6: 0 gaps (3,764,768 instances at length 6 per cost). It remains a candidate within these bounds.

## 4. What §10 should say instead (suggested wording)

**On U(3,4) ⊕ p.**
- Under replacement cost with fixed nested initial chains, U(3,4) ⊕ p fails the stack property. The shortest example has length 6: W_1 = {0,p}, W_2 = {0,1,p}, requests 2 1 3 p 0 3, nested 7 against 6.
- With free start, no gap occurs up to length 9.
- Under acquisition cost with fixed starts, no gap occurs up to length 7.

**On necessity.** Whether modularity is necessary beyond rank 3 therefore depends on the start model and the cost. For replacement cost with fixed starts, the known non-modular rank-4 examples U(3,4) ⊕ p, U(3,5) ⊕ p and M(K5) all fail. M(K4) ⊕ p shows no gap up to length 6.
