# Independent verification: accounting/MATH.md and accounting/reanalysis

Verifier: a separate agent that did not write the material. Files read: `accounting/MATH.md`, `accounting/math_checks.py`, `accounting/reanalysis.py`, `accounting/reanalysis_results.json`, `census/PROTOCOL_ADDENDUM_2.md`. No other repository file was read. No paid API calls were made, and none of the files above was edited.

My own code is in this directory and was run with `python3 -I`. It does not import `math_checks.py` or `reanalysis.py`.
- `verify_math.py` checks P1, P3 and P4. Output: `verify_math_output.txt`.
- `load_log.py` is a restricted unpickler. It checks the sha256 first, then replaces every global (all 34 GLOBAL opcodes, including `dill._dill._import_module`, `numpy.*` and `ec.ECResult`) with an inert stub class. Nothing named in the file is imported or called.
- `verify_reanalysis.py` recomputes every number in `reanalysis_results.json`. Output: `verify_reanalysis_output.txt`.

The sha256 of `/tmp/ecdata/kellis_list_exp.pickle` matched: de4beda328c8399ab13b0a27bba242ca072b8510e43d428a95776e25c7f0bb41.

## Summary of verdicts

| Item | Verdict |
|---|---|
| Identity 0 | CONFIRMED WITH CORRECTIONS (minor) |
| P1 statement and proof | CONFIRMED WITH CORRECTIONS |
| P1 "Consequence" (dependence is a necessary condition) | REJECTED as stated (counterexample) |
| P1 non-uniform check | CONFIRMED as computed, but it does not support the claim it is attached to |
| P2 | CONFIRMED WITH CORRECTIONS (the "exactly when" is an overclaim; the Hutter 2002 statement leaves out the factor 5 and the provability restriction) |
| P3 qualitative claims (R2 fails, R1 holds, unbounded cumulative savings) | CONFIRMED |
| P3 frozen cost as a lower bound | REJECTED: it is an overcount, not a lower bound |
| P3 "cumulative net saving positive from level 2" | REJECTED under a valid lower bound: it is level 3 (level 2 holds only in the frozen worst case or with the overcounted figure) |
| P4 (1), (2), (3) | CONFIRMED (proofs correct) |
| P4 title and framing ("forced on a stationary distribution") | CONFIRMED WITH CORRECTIONS (monotonicity is also needed; the result is summability, not monotone decline) |
| Table "When diminishing returns can be avoided" | CONFIRMED WITH CORRECTIONS (rows 2, 3 and 4 and the concluding sentence are wrong in part) |
| Text-editing numbers | All reproduced exactly; CONFIRMED WITH CORRECTIONS on labelling (the "lower bound" needs a stated assumption; "around a day" is imputed as a point value) |
| AlgoEvo ratios | All reproduced (one half-even rounding: 2.625 is shown as 2.62); CONFIRMED WITH CORRECTION: should be labelled **unmatched** |
| Released-log numbers | All 20 rows and every summary number reproduced exactly. Labels: wake "lower bound" CONFIRMED with conditions; wake "upper bound" REJECTED; break-even "lower" valid only under the compute-spent reading; T = 720 for testing is an unlogged assumption |
| Iteration 1 vs 20 as a frozen baseline | Acceptable as a *within-run, single-seed* approximation for claim B only, conditional on testing running before the wake phase; never usable for C |

## 1. Identity 0

The algebra is trivially true. Corrections:
1. Ongoing storage and maintenance costs (protocol `Store`) appear in neither c_L(t) nor a_k as defined. The setup should say that per-period maintenance is charged into c_{L(t)}(t) (or add a term Σ_t m_{L(t)}). Otherwise the identity under-counts the protocol's TC.
2. The identity needs c_{L_0}(t) to be finite at matched correctness. When the frozen system fails a task, c_{L_0}(t) is censored, and the identity has to be read with the section-5 brackets, not as a number.
3. The Tarjan potential-function link is an analogy (the identity is a plain sum, not a potential argument). That is acceptable as worded.

## 2. P1

**Proof check.** In the verifier-only model, the only path that continues is the all-"no" path, so a deterministic adaptive strategy is a query sequence, and a randomized strategy is a mixture of such sequences, independent of the target. The argument is correct. My checks: all permutations for N ≤ 7, exact; randomized mixtures, 100 cases.

Corrections:
1. **"has expected cost (N+1)/2" should be "has expected cost at least (N+1)/2, with equality exactly for strategies that never re-query and always find the target".** A strategy that re-queries a candidate costs more, as the exhaustive sequences for N ≤ 4 show. A strategy allowed to give up costs less but does not solve the problem, so the statement must restrict to strategies that always succeed.
2. **The off-by-one convention needs to be stated.** The proof requires the final candidate to be confirmed by a "yes". If identifying the target is enough (exactly one candidate is the target, so after N−1 "no" answers it is known), the optimum is (N+1)/2 − 1/N. The statement should say that discovery requires a verified "yes".
3. Independence must include the strategy's internal randomness, not only L and the history. This is implicit in the proof, but the statement should say it.
4. "Whatever L contains" is correct under uniformity, because every non-redundant strategy is already optimal.

**The "Consequence" is REJECTED as stated.** It claims that statistical or algorithmic dependence between the acquired state and later targets is *necessary* for (R1). Counterexample (exact, in `verify_math.py`):
- Targets are i.i.d. from a *fixed* non-uniform p = (1/2, 1/4, 1/8, 1/8).
- L_0 is a fixed order (increasing probability).
- L_1 orders the candidates by empirical frequency over the first 3 targets. It is a function of past targets only, so it is independent of target 4.
- Result: E[cost | L_0] = 25/8 and E[cost | L_1] = 1047/512 ≈ 2.045.

P1's no-help conclusion comes from **uniformity** (L_0 is already Bayes-optimal), not from independence alone. The attached non-uniform check ("the optimum is by decreasing probability whatever L holds") is true but beside the point: a library helps by moving a sub-optimal L_0 towards that optimum. A correct necessary condition is roughly: "L_0 is not already optimal for the task distribution, and L carries information about the distribution (not about the individual target)". Under a Bayesian reading in which p is unknown and random, past and future targets become dependent and the original wording can be rescued, but only under that explicit assumption.

The Consequence also extends past the proof's black-box model. When the solver sees a task specification (white box), a library can save computation (for example, by holding a solver for the problem class), and "dependence with the target" is then either trivially satisfied or undefined.

**Label.** "Known" is acceptable. Schumacher, Vose and Whitley (2001), the sharpened no-free-lunch theorem for permutation-closed classes, fits more exactly than Wolpert and Macready 1997. I could not verify the OOPS "section 5" locator.

## 3. P2

It is honestly labelled a restatement. Statements of the cited results:
- **Levin search.** O(t(p)/P(p)) time for any solving p, with t(p) including verification time, up to the time-sharing constant. Correct. However, "the cost of the (k+1)-th discovery is governed by −log P_{L_k}(r_{k+1})" drops t(p), which the library also changes (calls to library routines alter run time). The bound is t·2^{K(r|L)}, not K alone.
- **"(R1) holds for that discovery exactly when the library raises the target's prior by more than the library costs to consult": overclaim.** The Levin bound is an upper bound on cost, and the first solution found may be a different program. Comparing two upper bounds gives a sufficient condition for a better *bound*, not "exactly when" for the actual cost. The sentence also mixes a multiplicative quantity (a prior ratio) with an additive one (consult cost). Correct form: the bound improves iff t_L(p)/P_L(p) + consult cost < t_0(p)/P_0(p), minimized over solving p.
- **OOPS.** Correct in substance: earlier solutions become callable, which shifts probability onto later programs, and the search is bias-optimal. DOI correct.
- **Hutter 2002: misstated.** The theorem says M_p* is at most a **factor of 5** slower than any program whose correctness and time bound are **provable** in the formal system used, plus an additive constant (and lower-order terms). The text mentions only the additive constant and leaves out the provability restriction. Corrected sentence: "up to a factor 5 and a huge additive constant, no algorithm with provable correctness and time bound beats it". The conclusion "recursive savings live in the constants" stays defensible.
- **Blum 1967.** Correct: some computable functions have no fastest program, and the speed-up is not effective in general. DOI correct.

## 4. P3

**Hand computation, b = 2.** The adaptive cost is m²·n + (library total length before level k), with m = k+1 and n = 2^k.

| k | n | m | adaptive | frozen as in math_checks.py, (Σ_{l<n}2^l + 1)·n | frozen true best case, Σ_{l<n} l·2^l + n | frozen true worst case, Σ l·2^l + 2^n·n |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 10 | 6 | 4 | 10 |
| 2 | 4 | 3 | 40 | 60 | 38 | 98 |
| 3 | 8 | 4 | 136 | 2,040 | 1,546 | 3,586 |
| 4 | 16 | 5 | 416 | 1,048,560 | 917,522 | 1,966,082 |

Cumulative net saving (frozen minus adaptive):

| k | code | true best case | true worst case |
|---|---|---|---|
| 1 | −4 | −6 | 0 |
| 2 | **+16** | **−8** | +58 |
| 3 | +1,920 | +1,402 | +3,508 |
| 4 | +1,050,064 | +918,508 | +1,969,174 |

**The frozen figure is not a valid lower bound.** Under the stated cost model ("verifying a candidate of length n costs n"), each shorter candidate of length l costs l, not n. `math_checks.py` multiplies every shorter candidate by the final length n, which **overcounts**. The code comment says "(undercount)", which is wrong. MATH.md's sentence "at least the number of shorter strings … times the final verification" is wrong in the same way. A valid lower bound is the best case, Σ_{l=1}^{n−1} l·b^l + n, which for b = 2 is (n−2)·2^n + 2 + n (checked). That best case is also the actual cost here, because w_k = a^{2^k} is the first string of its length when 'a' sorts first.

**Consequence.** The printed claim "cumulative net saving positive from level 2" (math_checks.py output) is **wrong under a valid lower bound**: with the true best case the cumulative saving is −8 at level 2 and turns positive at **level 3**. Level 2 holds only in the frozen worst case (target last in its length). The qualitative claims all survive, because the overcount changes the frozen cost only by a factor ≈ n/(n−2):
- the adaptive marginal cost rises (R2 fails): CONFIRMED;
- the adaptive/frozen ratio falls to 0: CONFIRMED (2.5, 1.05, 0.088, 4.5e-4, … with the true best case);
- cumulative savings are unbounded: CONFIRMED.

MATH.md's sentence "positive from the first level where frozen search costs more" happens to hold in both computations (code: level 2; true: level 3). It is not a general implication, because an accumulated deficit can outlast the first level where the frozen cost is higher. Reword or drop it.

Further notes:
- The adaptive figure is a valid upper bound: every pair has length ≤ n.
- The frozen comparator is not the protocol's matched baseline. The matched baseline would be the same pair-search system with acquisition switched off, which never finds w_k for k ≥ 2. Under section 4, P3's comparison is "unmatched".
- The curriculum makes every target a^{2^k}. A different frozen enumerator (for example, by doubling) would be cheap. The result depends entirely on the choice of frozen baseline. MATH.md's assumption (i) partly says this.

## 5. P4

**Proofs.**
- (1): if m acquisitions have Δ_k > a/H, then m·a/H < Σ Δ_k ≤ C_0, so m < C_0·H/a. Correct, and strict when m ≥ 1. The set {HΔ_k > a} contains every acquisition with HΔ_k > a_k (because a_k ≥ a), so the bound covers the worthwhile ones. Correct.
- (2): correct but weak. A sharper bound is net ≤ H·C_0 − Σ a_k.
- (3): m·δ ≤ Σ Δ_k ≤ C_0. Correct.

My checks: 20,000 random monotone instances, exact; a near-tight instance with 142 worthwhile acquisitions against a bound of 142.86.

**Hidden assumptions:**
- the same H is used for every acquisition (it should be H = the maximum number of remaining problems);
- c_k must include retrieval and maintenance (the setup says so);
- costs are ≥ 0.

**Is "acquisitions never raise expected cost" needed? Yes, for (1) and (3); not for (2).** Counterexample: c = C_0, 0, C_0, 0, … over 400 acquisitions. 200 acquisitions satisfy HΔ_k > a, against the bound C_0·H/a = 142.9, and 200 satisfy Δ_k ≥ C_0, against C_0/δ = 1. Without monotonicity, alternately breaking and repairing gives unboundedly many individually "worthwhile" acquisitions. (2) still holds, because the signed sum telescopes to C_0 − c_K ≤ C_0.

**Framing corrections:**
- The title "diminishing returns are forced on a stationary task distribution" leaves out monotonicity, which (1) and (3) need.
- P4 gives summability (Δ_k → 0, and only finitely many large Δ_k), not decline in k. A large saving can come late, for example Δ = 1, 1, 1, 87.
- Applying P4 to claim C ("a stationary stream of find-the-next-representation problems") is doubtful. The next-representation problem depends on the library held, so stationarity is an assumption, not a property of that stream.

**Table "When diminishing returns can be avoided":**
- Row 1 (bounded C_0): CONFIRMED.
- **Row 2 (finite H): incorrect as a way around P4.** Part (3) does not involve H. With H unbounded, every positive saving eventually repays its cost and (1) becomes vacuous, but per-problem savings still satisfy (3) (Δ_k → 0). Diminishing returns in the per-problem sense remain.
- **Row 3 (a > 0):** the same point. (3) does not involve a.
- **Row 4 (monotonicity):** the stated effect ("make matters worse, not better") is incomplete. Removing monotonicity voids the counting bounds (1) and (3), as the counterexample shows. Only the total-value bound (2) survives.
- **The concluding sentence** ("either … growing difficulty … or an unbounded horizon, diminishing returns in the P4 sense are avoidable") should drop "or an unbounded horizon" for the per-problem sense. Only non-stationarity or unbounded frozen cost removes (3).
- "Neither can be shown by a finite experiment on a fixed benchmark" overstates. A finite curriculum (as P3 itself, K = 12) can show savings that do not diminish over the measured range. What no finite experiment can show is "without bound".

## 6. Re-analysis: numbers

**Text editing.** Every value reproduced to machine precision:
- RMST before = 586.495;
- RMST after = 154.24;
- ratio = 3.80248;
- saving = 432.255 s/task;
- naive ratio = 5.875;
- break-even at c = 1: 3,997.6 to 19,988.2 tasks;
- break-even at c = 100: 39.98 to 199.88 tasks.

**AlgoEvo.** All ratios reproduced from the input table in the script. Bi-FJSP tokens: 6.3/2.4 = 2.625, shown as 2.62 because Python's round() works on the binary float (half-up would give 2.63). This is cosmetic. I did not check the inputs against arXiv:2609.15820, because that would have meant reading beyond the permitted files.

**Released log.** All 20 rows (test_solved, rmst_at_T, train_batch_solved, wake lower bound) and every summary number reproduced exactly:
- solve counts: 5, 28, 41, 42, 37, 40, 50, 50, 51, 55, 60, 60, 73, 73, 70, 72, 71, 71, 72, 71;
- RMST(T = 720, n = 78): first 686.226, last 85.227, ratio 8.0517, saving 600.999;
- cumulative wake lower bound 21,988.97 s;
- break-even 36.587 and 359.402;
- inventions per iteration recomputed independently from the 21 grammars (0, 1, 2, 5, 5, 7, 8, 8, 9, 11, 11, 13, 14, 17, 17, 17, 18, 18, 18, 18, 18): they match;
- block sums match.

There are **no numeric discrepancies** between the published JSON and my recomputation. The discrepancies below concern labels and assumptions, with alternative numbers.

## 7. Re-analysis: labels, bounds and protocol compliance

**Text editing**
1. "Per-task saving at T … lower bound" is a lower bound only if unsolved tasks in *both* conditions are costed with the same multiplier m ≥ 1. With m = 1, 2 and 10 the saving is 432, 888 and 4,531 s, so it rises with m. Under an adversarial completion (frozen unsolved at exactly T, adaptive unsolved at m_a·T), the saving reaches zero at m_a = 4.53. The difference of two lower bounds is not a lower bound on the difference. The assumption has to be stated (or the measure read as "compute actually spent, search stopped at T", in which case it is exact but at unmatched correctness).
2. **The break-even interval's lower end is not a lower bound under the cost-to-solve reading.** With unsolved tasks at m·T in both conditions, the c = 1 lower end falls from 3,998 (m = 1) to 1,947, 381 and 38 (m = 2, 10, 100), and it tends to 0. Section 5.4 of the protocol asks for exactly this bracket.
3. **"Around a day" is imputed as exactly one day** (U = 86,400 s × 20 to 100 CPUs). Section 5 forbids point imputation. The duration should be bracketed, or the brackets labelled conditional on "one day".
4. The timeout after learning is assumed equal to 600 s (the code says so). Whether the before and after conditions were run on the same tasks and hardware cannot be checked from these files. The comparison should be labelled unmatched unless the source confirms it.

**AlgoEvo.** Quality is kept apart from cost, and evaluations and tokens are kept apart: compliant. However, the baselines' 500 evaluations are a budget cap, at a different solution quality, so the comparison is **unmatched** under section 4. The ratios are not savings and should be labelled that way.

**Released log**
1. **Testing timeout.** `testingTimeout` is not among the logged parameters, and T = 720 (the enumeration timeout) is assumed. Across 1,092 solved test times the maximum is 595.2 s, while wake times reach 701.3 s. That pattern suggests the testing timeout may have been 600 s. At T = 600: RMST first 573.918, last 74.458, ratio 7.708, saving 499.46 s, break-even (wake lower bound) 44.03. If the true timeout was 600, the T = 720 RMST does not guarantee a lower bound: under the compute-spent reading it overstates what unsolved tasks spent. The assumption should be stated and the T = 600 values shown.
2. **Wake "lower bound": CONFIRMED with conditions.** It is valid in per-task wall-clock seconds if each task in the logged pass had its own timeout. The log also shows a **second enumeration pass per iteration** not counted in `searchTimes`: `hitsAtEachWake` has 40 entries, two per iteration, and len(searchTimes[i]) always equals the second. The lower bound is therefore valid but loose. If the first pass also ran with a per-task timeout, its unsolved tasks add a further 39,600 s. If that pass enumerated tasks jointly (DreamCoder groups tasks by request type, as I recall; not checked here), the addition is smaller.
3. **Wake "upper bound" = batch × T: REJECTED as an upper bound.** There are two passes per iteration (so at least 2·batch·T = 288,000 s over 20 iterations, not 144,000 s), and CPU parallelism per task is not logged. In consequence, `break_even_tasks_if_compression_zero_upper` = 359.4 is not an upper bound. With two passes it is at least 599.0 even before CPU multiplicity. It should be withdrawn or relabelled as conditional on one pass and one CPU per task.
4. **`break_even_tasks_lower` = 36.59.** This is a valid lower bound only under the compute-spent reading (unsolved tasks cost exactly T, with T correct). Under the cost-to-solve reading it falls to 18.2 at 2T and 3.6 at 10T, and tends to 0. If testing comes before the wake phase within an iteration, iteration 20's wake (728 s lower bound) was spent after the final test and does not belong to the library that was tested. Removing it gives 21,260.75 s and 35.38 tasks, so the published 36.59 slightly overstates the lower bound.
5. **Within-run comparison, iteration 1 vs 20, as a frozen baseline.** Points in its favour: the same 78 test tasks, run, configuration and (presumably) machine; the iteration-1 test plausibly used the base grammar (0 inventions) and no recognition model. Limitations:
   - (a) The log cannot confirm that testing came before the first wake. If it came after, iteration 1 is not frozen.
   - (b) It is one seed, with no replication.
   - (c) Per-task identities exist only for the final iteration (`testSearchTime`, 71 tasks), so the paired comparison of protocol 5.3 is impossible. That limitation is correct but should be stated.
   - (d) Wall-clock times can differ with machine load between iterations.

   It can support B as measured within the run, labelled matched-within-run, single seed. It **cannot** support C or D. The block table (wake lower bound per invention: 1,868, 1,279, 267 and 2,194 s) is an absolute, R2-type series over different random training batches (`taskReranker = randomShuffle`), not a counterfactual comparison. It is also non-monotone. It should carry an explicit "not evidence for C" label.
6. Identifiability (section 5) is not stated as a verdict in these files (it may be elsewhere, in files I was not permitted to read). From the brackets here:
   - Text editing: NS is identified positive only for H above the upper break-even, under stated assumptions (compute-spent reading, U conditional on one day).
   - Log: NS is never identified positive for any H, because compression time is unbounded. It is identified negative only under the compute-spent reading for H < 36.6 (or < 35.4).

## 8. Numeric discrepancies (complete list)

None in arithmetic: every number in `reanalysis_results.json` was reproduced. Discrepancies in claims and bounds:
1. P3 frozen "best case" figures are overcounts: 6, 60, 2,040 and 1,048,560 for k = 1 to 4, where the true best case is 4, 38, 1,546 and 917,522. The first level with positive cumulative saving is 3, not 2.
2. Released log: the wake upper bound of 144,000 s should be at least 288,000 s (two passes). The break-even "upper, compression zero" of 359.4 should be at least 599.0.
3. Released log: with T_test = 600 (consistent with the data), RMST is 573.918 / 74.458, the ratio 7.708, the saving 499.46 and the break-even lower bound 44.03, against the published 686.226 / 85.227, 8.0517, 600.999 and 36.59.
4. Released log: with iteration 20's wake excluded, the cumulative wake lower bound is 21,260.75 s and the break-even 35.38, against 21,988.97 and 36.59.
5. AlgoEvo Bi-FJSP token ratio: 2.625 (shown as 2.62; cosmetic).
6. P1: under the identification convention the optimum is (N+1)/2 − 1/N, not (N+1)/2. This is a convention issue; state it.
