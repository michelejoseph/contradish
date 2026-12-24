# Learning from its own failures: verification, torus split, and a first self-extending prover (CONFIDENTIAL)

Local only, unpushed, no paid calls. 24 December 2026. Code in `mathenv/`: `prover.py` (method M0), `meta.py` (general method family, failure analysis), `verify_indep.py` (independent checker), `oned.py` (word domain). Results in `mathenv/results/`. Earlier results frozen read-only with checksums in `mathenv/frozen_2026-12-24/`.

## 1. Verification of the earlier results

**What was checked.** All 168 certificates: the 101 residual proofs, the four conjectures, and 63 twin-switch pairs. I stored one certificate per pair (`results/certificates.json`) and checked each with a new checker that shares no code with the prover.

| Check | Result |
|---|---|
| Every code entry is a permutation | 168 / 168 |
| All-size soundness (every image edge, all boundary geometries) | 168 / 168 |
| All-size surjectivity (induction on raster order) | 168 / 168, **after two revisions of the checker** (below) |
| Exact counts equal, heights ≤ 5, widths ≤ 8 (transfer matrices, Python integers) | 168 / 168 |
| Brute-force bijection on 3×3 | 168 / 168 |
| Mutation test of the generic checkers: 240 perturbed codes against brute force | 0 accepted wrongly |

**Negative result about my own checker (kept).** The first independent surjectivity induction passed only 20 of 168. Each failure was an "undefined context": the checker's induction state allowed context pairs that no valid array contains, because it omitted the corner cell between two diagonal neighbours. Adding the upper-right neighbour did not help; adding the corner condition did. Both revisions only add true facts to the hypothesis, so the check stays sound. Still, it shows that an "independent" checker can be wrong in the incomplete direction and needs its own controls. These passed: identity F→F accepted, identity onto a larger law rejected, and an extra forbidden pair rejected by the soundness check.

**Correction to the 24 Dec report.** The earlier sweep stopped searching a direction after its first candidate failed (a `break`), so it missed some orientations. Re-running M0 without that bug proves **10 more open pairs** (section 3). All 101 earlier proofs still stand.

The four twin-switch misses of the anchored method are not the same as the known-answer control's four misses. Only 40959/49135 is in both lists.

## 2. Rectangle equivalence vs torus equivalence

| Group | Torus counts (m ≤ 3, n ≤ 5) | Certificate applied periodically on tori |
|---|---|---|
| 63 twin-switch pairs | equal for all 63 | a bijection on every torus tested (63) |
| 105 residual pairs, including the 4 conjectures | different for all 105 | never a bijection at every size: 62 not injective on any tested torus, 43 bijective only on the smallest |
| 13 new proofs (section 3) | different for all 13 | — |

**What accounts for the split.**
- **Torus-equal pairs.** The certificate's local rule is a bijection on its own, with no anchor. It is then a sliding block code, which preserves periodic points, so torus counts agree. These pairs are conjugacies.
- **Torus-different pairs.** The rule collapses distinct periodic arrays. Only the corner anchor, which gives absent neighbours as fixed contexts, lets decoding pick the right preimage. Since torus counts are a conjugacy invariant, unequal torus counts prove these 118 pairs are **not** conjugate, not merely uncertified.
- **One-dimensional analogue.** A sequential transducer that is a bijection on words from a fixed start state, but not on cycles. This is the case that equal word counts with different zeta functions allows (Béal, Lombardy and Sakarovitch 2006, which I read only in summary).

The empirical claim "torus-equal ⇔ the certificate's periodic extension is a bijection" holds in all 181 cases. Only one direction is a theorem.

## 3. The mechanism working on its own failures (33 open classes, 71 cross-component pairs)

I rewrote M0 as one member of a method family: raster codes whose context is any set K of earlier cells. For each K the search constraints are generated **from the all-size soundness argument itself**, so any solution is sound for every size by construction. Surjectivity is a separate general induction. The checkers were mutation-tested (section 1).

### 3a. What it extracts from a failed attempt

1. **Necessary-condition invariants, derived from the method's definition.** A raster code maps the corner cell by a fixed permutation, since the corner has no context. So counts refined by the corner letter must agree up to relabelling.
   - This rules out **12 of 71 pairs for every one-cell-anchored raster code with any context set**. That is a theorem about the whole family, not a search result.
   - Generalised to anchor blocks (1×2, 2×1, 2×2, 1×3, 3×1), the same 12 pairs are ruled out for every block shape tried.
   - Consistency: 0 of the 168 proved pairs violate it.
2. **Where the search first runs out of options.** For M0 unsat attempts: interior 372, top row 123, anchor 16, left column 2.
   - A unary wipe-out in the top row is a proof that only same-row offsets could help. A left-column wipe-out means only same-column offsets could help.
3. **Proposed extensions.** Only offsets that reach every failing location are proposed.
   - Across all M0-failed pairs this keeps every family that later worked, and it cut the 10 extension families to 4 for 35 pairs.

### 3b. What it found

| | Pairs |
|---|---|
| Proved by M0 in the generic form (missed earlier because of the bug) | 10 |
| Proved only by a new family, context {L, U, LL, UU} (second-order context in both directions) | 3: 1530/1950, 1530/1965, 7923/15815 |
| Provably outside all 11 families × 8 orientations (every attempt unsat or not onto; the 1,194 capped searches settled by Z3: 1,191 unsat, 3 sat, of which 1 onto, on an already-proved pair) | 58 |

All 13 new proofs passed brute force on eight sizes and exact counts. The 10 M0 proofs also passed the independent checker. The 3 second-order proofs have **no second independent all-size checker yet**. All 13 are torus-different.

Classes: 7 of the 33 are now fully resolved (4 of them among the 21 that had been untouched); 4 more are newly partly merged; 22 are unchanged.

### 3c. Did failure analysis make discovery cheaper?

Node cost to the first proof for the three second-order pairs:
- Failure-guided proposal: **2.5× cheaper** (209k vs 523k nodes) on 1530/1965 and **2.8× cheaper** (419k vs 1,160k) on 7923/15815.
- **No gain** on 1530/1950, whose failure profile gave no direction.

## 4. Inherited methods vs none, at equal per-problem budget

Offline replay over the 71 open pairs, 30 random orders, using the recorded cost of every attempt (nodes plus 100 per attempt):

| Per-problem budget (nodes) | No inheritance | Inherited library (reordered by past success) | Library + failure pruning |
|---|---|---|---|
| 20k | 7.0 proved, 0.94M spent | 7.0, 0.94M | 7.0, **0.80M** |
| 200k | 11.0, 9.73M | **12.33**, 9.71M | **12.33**, **7.70M** |
| 10M | 13.0, 54.5M | 13.0, 52.8M | 13.0, **35.9M** |

No proof was lost to pruning. The gains are real but small. The library helps only at intermediate budgets, and pruning saves 15–35% of the cost. This measures capacity on new problems, not theorems accumulated; but the method space is small and was defined by me, so the ceiling (13) is fixed by my grammar.

## 5. Baselines

- **SMT (Z3 5.5)** on the same constraint systems: equal on easy instances (my backtracking was faster in wall time). On the instances my search capped at 50k nodes, Z3 settled 40 of 40 as unsat in about 0.02 s each. **Z3 is strictly stronger for the search step.** The right architectural move was to adopt it, and it is what turned 1,194 inconclusive searches into proofs of impossibility.
- **Data-driven invariant mining** (cell-refined counts at each of nine positions, accepted as necessary only if no proved pair violates it): from 181 proved pairs it singles out the corner cell (0 violations) and rejects the other eight (123–136 violations). **The derived invariant was rediscoverable from data.** The derivation adds a proof that it is necessary, which the mining does not.
- **First-order ATPs** (Vampire, E) and lemma-discovery tools (QuickSpec, Daikon) were **not run**: none is installed here and I made no attempt to fetch them. No comparison is claimed against them.

## 6. Transfer to an unrelated-looking domain

**The domain.** Words over 4 letters avoiding a set of forbidden letter pairs. Of the 65,536 laws, 64,993 are non-empty at length 12. Up to relabelling and reversal they form 1,718 orbits, in 183 word-count classes that contain more than one orbit: **932 problem pairs**. Equal counts for all lengths are certain here, because each count sequence satisfies a recurrence of order at most 4, so their difference has order at most 8, and the counts were compared up to length 12.

**What was carried over.** The method family became sequential codes with k previous letters (k = 1 is M0's row part). The checkers are exact by induction along the word. The derived first-letter invariant was carried over unchanged. This is a near domain: one row of the 2D problem, with no vertical constraints. It is not an unrelated field.

| | Pairs |
|---|---|
| Proved (k = 1: 535, k = 2: 1); 0 accepted wrongly against brute force on lengths ≤ 7 | 536 |
| Ruled out for every sequential code with a one-letter anchor, by the inherited invariant (0 proved pairs violate it) | 342 |
| Neither (806 attempts capped; Z3 not yet applied here) | 54 |

**Cost.** Skipping orientations that fail the inherited invariant would have saved **81% of the total search cost** with **no proof lost**. Of the transferred tools, the invariant is the one that pays.

**External check of the diagnosis.** In 1D, the Béal–Lombardy–Sakarovitch theorem (summary only) guarantees that a letter-to-letter rational bijection exists for **all 932** pairs. So the 342 invariant-blocked pairs do have bijections, just not sequential ones: they need non-anchored (unambiguous, non-deterministic) transducers. This independently confirms the system's 2D diagnosis that the blocked cases need a method that is not anchored at a corner. It does not supply that method in 2D, where no such theorem is available.

## 7. Assessment against the central objective

What the system did on its own:
- searched a grammar of proof rules;
- generated the search constraints and both certificates from a general soundness argument, then mutation-tested the checkers;
- derived a family-level impossibility invariant;
- located its failures and used them to prune and order extensions;
- adopted an external solver when its own search hit its limit.

What I supplied:
- the grammar (context offsets);
- the principle that "what a method fixes locally, it preserves globally" (from which the invariant is derived);
- the rule mapping failure location to offsets;
- the decision to bring in Z3.

So the architecture **overcomes limits within a space I defined**, and measures cost and capacity honestly within it. It did **not** invent a proof method outside the raster-code family. The 12 invariant-blocked pairs and the 46 others outside every family need one: an anchor-free method, for example a transfer-operator intertwiner. The failure analysis says what such a method must do (it must not map the corner letter by a fixed relabelling), but it did not build one.

Accumulating theorems (13 new) is reported separately from accumulating capacity (small gains in section 4, and the adoption of Z3).
