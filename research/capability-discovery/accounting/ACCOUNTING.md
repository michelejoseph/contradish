# The offline accounting study: results

Public. Run under `../census/PROTOCOL_ADDENDUM_2.md`, which was frozen and pushed (commit `fa7cf37`) before any study work. No paid API calls and no new model experiments. The mechanism gate stayed closed throughout. Negative and inconclusive findings come first. Every number and mathematical claim was checked by a separate agent that did not write them; its corrections are applied here and listed in `VERIFICATION.md`.

Files in this folder:
- `AUDIT.md`: the prior-art audit.
- `reanalysis.py`, with `reanalysis_results.json` and `.txt`: the cost re-analyses.
- `MATH.md`, with `math_checks.py` and `math_checks_output.txt`: the mathematical question.
- `VERIFICATION.md` and `verification/`: the verifier's report, code and outputs.

## Negative and inconclusive findings

1. **The gap stands.** No source in the census or in the expanded audit shows claim C, that earlier principles make later principle discovery cheaper, over two or more rounds with cost measured against a counterfactual. No source shows D, recursive savings that stay positive after all costs. Under the frozen rule this is "stands": a gap in demonstrated evidence, not proof that systems cannot do it. The verdict does not change under either census coding, with `partial` counted as `reported`, or with unsolved tasks costed at the timeout or as unbounded. None of these choices creates a counterfactual multi-round measurement of discovery cost where none exists.
2. **No precedent invalidates the gap**, though several come close (`AUDIT.md`):
   - OOPS has the most complete accounting of any source but shows C for one transfer only, and that by estimate.
   - FME claims C, counted in iterations on one task.
   - DreamCoder's released log shows the cost of finding new library entries falling and then rising within one run. It has no counterfactual, so it is not evidence for C.
3. **No sign of net savings is identified** for any source. The published evidence for each re-analysed source allows completions with opposite signs (see Identifiability).
4. **On a fixed benchmark, per-problem savings must shrink.** On a stationary task distribution with bounded frozen cost, acquisitions that never raise cost have summable per-problem savings, so only finitely many can be large. With a finite horizon H and a cost of at least a per acquisition, at most C₀H/a acquisitions pay for themselves (`MATH.md`, P4). A fixed benchmark is such a distribution, so it can show only a finite number of net-positive acquisitions, not open-ended D. Removing stationarity is the only way around the per-problem bound; an unbounded horizon or free acquisition is not.
5. **Correction to the census evidence.** The census quoted DreamCoder's text-editing search time falling from 235 s to 40 s. Those are averages over the tasks each condition solved, at solve rates of 3.7% and 79.6%. Counting unsolved tasks at the 10-minute timeout, the restricted mean falls from 586.5 s to 154.2 s per task: a ratio of 3.8, not 5.9. This still ignores the cost of learning the library, and the before/after comparison is unmatched.
6. **Withdrawn after verification:**
   - P1's original consequence, that dependence between library and target is necessary;
   - P2's "exactly when";
   - P3's frozen figure as a lower bound, and its "positive from level 2";
   - the claim that an unbounded horizon avoids diminishing returns;
   - the released log's wake upper bound and the 359-task "upper" break-even.
7. **The mechanism gate stays closed.** Its criteria are not met (see Mechanism gate).

## Cost re-analyses

All quantities are computed by `reanalysis.py` from published numbers or a released log, and nothing is imputed. Two readings of unsolved tasks are kept apart:
- **compute spent:** search stopped at the timeout T, so an unsolved task cost exactly T;
- **cost to solve:** what the task would cost to actually solve, at least T and possibly unbounded.

A difference between two lower bounds is not a lower bound on the difference, so a saving is stated under a named reading.

### DreamCoder, text editing (published aggregates; unmatched)

| Quantity | Before learning | After learning |
|---|---|---|
| Solve rate | 3.7% | 79.6% |
| Mean search time over solved tasks | 235 s | 40 s |
| Restricted mean, unsolved at T = 600 s | 586.5 s | 154.2 s |

- **Ratio of restricted means: 3.80**, against 5.88 for the solved-only means.
- **Per-task saving: 432 s**, compute-spent reading.
- **Cost-to-solve reading.** With unsolved tasks at m·T in both conditions, the saving is 888 s at m = 2 and 4,531 s at m = 10. If only the learned system's unsolved tasks cost more, the saving is zero once they cost 4.53 T.
- **Break-even horizon per CPU-day of learning:** 200 tasks if each search used one CPU, 2 tasks if it used 100. The paper says learning "typically takes around a day using 20–100 CPUs".
  - Read as 0.5 to 2 days, break-even is 2,000 to 40,000 tasks at one CPU per search and 20 to 400 tasks at 100 CPUs.
  - Neither the parallelism of a search nor the learning cost for this domain is stated.
- **Not matched:** the source does not confirm that the same tasks, timeout and hardware were used before and after.

### DreamCoder, released run log (list domain; within one run)

The repository `ellisk42/ec` contains an experiment log, `tests/resources/kellis_list_exp.pickle` (commit `cb0e63f`, SHA-256 `de4beda3…0bb41`). It records:
- one 20-iteration run on list processing;
- a 720 s enumeration timeout and training batches of 10;
- a 3,600 s cap on recognition training;
- 78 held-out tasks.

It was loaded with a stub unpickler that never imports or calls the classes it names; the verifier repeated this independently. The log does not say which published experiment it belongs to. The testing timeout is not logged. The longest of 1,092 solved test times is 595.2 s, so both 720 s and 600 s are reported.

| Quantity | Iteration 1 | Iteration 20 |
|---|---|---|
| Held-out tasks solved (of 78) | 5 | 71 |
| Mean search time over solved tasks | 193.1 s | 22.6 s |
| Restricted mean, unsolved at T = 720 s | 686.2 s | 85.2 s |
| Restricted mean, unsolved at T = 600 s | 573.9 s | 74.5 s |
| Library inventions held | 1 | 18 |

- **Ratio of restricted means:** 8.05 at T = 720 and 7.71 at T = 600.
- **Per-task saving (compute spent):** 601 s at T = 720 and 499 s at T = 600.
- **Search during learning:** at least 21,989 s over the 20 training batches. The log shows two search passes per iteration and records times only for the second, so this lower bound is loose. There is **no valid upper bound**: one pass is unlogged and CPU use per task is unknown.
- **Recognition training:** capped at 3,600 s wall-clock per iteration.
- **Compression:** time not logged and uncapped, so unbounded.
- **Break-even horizon** (compute spent): at least 35.4 to 44.0 held-out tasks, depending on T and on whether iteration 20's search is counted. There is **no upper bound**. Under the cost-to-solve reading the lower bound tends to 0.
- **Discovery cost per new library entry** (logged search only): 1,868 s in iterations 1–5 (7 entries), 1,279 s in 6–10 (4), 267 s in 11–15 (6), and 2,194 s in 16–20 (1).
  - This is an absolute series over different random training batches, reading R2 of `MATH.md`.
  - It is **not evidence for C**, which needs a with-and-without comparison.
  - It falls and then rises; the last four iterations add nothing.

Iteration 1 against iteration 20 is a within-run, single-seed comparison. It is usable for claim B only if iteration 1's test came before its search, which the log cannot confirm. Task identities are kept only for the final iteration, so the protocol's paired comparison is impossible.

### AlgoEvo (published tables; unmatched)

Quality, evaluations and tokens are kept apart, and quality is never treated as a cost.

| Task | Evaluations, AlgoEvo vs best baseline | Tokens (M), AlgoEvo vs best baseline |
|---|---|---|
| TSP | 39 vs 500 (12.8×) | 2.9 vs 3.8 (1.3×) |
| CVRP | 35 vs 500 (14.3×) | 1.9 vs 4.3 (2.3×) |
| Bi-TSP | 36 vs 500 (13.9×) | 2.6 vs 4.2 (1.6×) |
| Bi-FJSP | 33 vs 500 (15.2×) | 2.4 vs 6.3 (2.6×) |
| CVRP-DR | 271 vs 500 (1.8×) | 139.2 vs 289.6 (2.1×) |
| FJSP 4-Ops | 275 vs 500 (1.8×) | 118.1 vs 584.7 (5.0×) |

These ratios are not savings:
- The baselines' 500 evaluations are a budget cap, reached at a different solution quality.
- The comparison is with other methods, not with a frozen copy of AlgoEvo.

The quantities that bear on acquired representations are incomplete:
- the warm start lowered mean evaluations from 48 to 40 over three seeds, but its tokens and the cost of producing it are not reported;
- the five successive rounds report quality at a fixed budget only;
- the transfer from CVRP to CVRP-DR reports quality only;
- wall-clock, hardware, evaluation run time and the growth of the skill-hub context are not reported.

The routing objective is solution quality and is reported as such.

## Identifiability

The sign of net savings counts as identified only if its bounds exclude zero. For each source, the evidence allows two completions with opposite signs:

| Source | Completion with NS > 0 | Completion with NS < 0 | Missing quantity that decides it |
|---|---|---|---|
| DreamCoder, text editing | 100 CPUs per search, one day of learning on 20 CPUs, horizon 200 tasks (break-even 40) | 1 CPU per search, any learning cost of at least half a day on 20 CPUs, horizon 200 tasks (break-even at least 2,000) | parallelism per search; learning cost for this domain; horizon |
| DreamCoder, released log | horizon 400 tasks (saving about 240,000 s at T = 720), with the unlogged pass, recognition and compression together under about 218,000 s | horizon of the 78 test tasks, unlogged pass run with per-task timeouts (at least 39,600 s more): cost at least 61,600 s against a saving of about 46,900 s | time of the unlogged pass, compression and recognition; horizon |
| AlgoEvo, warm start | warm start produced at negligible cost (8 evaluations saved per run) | producing the warm start costs more than 8 evaluations plus its tokens | cost of producing and storing the warm start |
| OOPS | the estimated factor of 1,000 holds and frozen search takes years | curriculum time counted against one direct Hanoi search on a better instruction set | a matched non-incremental run |

From the published evidence, the released log's net savings are never identified positive at any horizon, because compression time is unbounded.

## The mathematical question (summary of `MATH.md`)

- **Identity 0** writes the accounting as net savings. It is bookkeeping, valid only where the frozen cost is finite at matched correctness. It is not a law.
- **P1 (known: no free lunch).** On a uniformly distributed target, no strategy and no library lowers the expected cost of verifier-only discovery below (N+1)/2. The corrected necessary condition: the frozen search order must not already be optimal for the target distribution, and the library must carry information about that distribution. The verifier showed that dependence on the individual target is not necessary.
- **P2 (restatement: Levin search, OOPS).** Under universal search, a library improves the bound on discovery cost if it lowers t(p)/P(p) by more than it costs to consult. This is a sufficient condition for a better bound, not a characterization. Against Hutter's algorithm, the savings for provably correct programs lie in the constant factors and additive constants.
- **P3 (restatement, constructed example).** On a curriculum whose targets decompose into earlier ones, cumulative net savings including all costs turn positive at level 3 and then grow without bound. The absolute cost of each discovery still rises: the counterfactual reading (R1, claim C) holds while the absolute reading (R2) fails. The curriculum, the verifier, the bounded library and the frozen comparator are all chosen by the designer, and with another frozen comparator the saving could vanish.
- **P4 (elementary; not found as stated in the search).** On a stationary distribution, acquisitions that never raise cost and cost at least a each:
  - pay for themselves at most C₀H/a times;
  - have total net value at most H·C₀ − Σa_k;
  - have summable per-problem savings.

  Monotonicity is necessary for the counting bounds. Per-problem diminishing returns are avoided only by removing stationarity. The empirical precedents are the utility problem of explanation-based learning and AM's stall.

## Mechanism gate

The protocol lists three criteria for reporting that the gate could open:
- (i) the gap stands or is indeterminate for a structural reason;
- (ii) a verified condition, necessary or sufficient for D, that existing systems violate or do not test;
- (iii) a measurable prediction that would tell a mechanism apart from existing ones.

Status:
- **(i) partly met.** The gap stands mainly because measurements are missing. P4 adds a structural reason that applies only to fixed benchmarks.
- **(ii) partly met.** P1, as corrected, and P4 give necessary conditions: learnable structure that the frozen order does not exploit, and growing task difficulty for per-problem returns that do not diminish. Evaluations on fixed benchmarks do not test the second. That is a limit of how systems are evaluated, not a property they are shown to violate.
- **(iii) not met.** No distinguishing prediction has been established.

The gate stays closed. Opening it would in any case be the author's decision, not an outcome of this study.

## What would change these verdicts

- A run of a library-learning system against a matched frozen copy of itself, on a task stream of growing difficulty, over several rounds. It would need to log the full cost of each new library entry (search, compression, training, verification) and report unsolved tasks. Released code such as DreamCoder's makes this cheap, but it is a new experiment, outside this study's constraints.
- Released runs with per-task logs, which allow paired comparisons, and with logged compression time.

## Later additions (2026-12-27)

- `IDENTIFICATION.md`: Q3 restated without attribution. Matched frozen arms exist only partially (DreamCoder, the Darwin Gödel Machine, AlgoEvo), and none reports total cost for both arms, so the sign of net savings is not identified for any source. The note gives the identification lemma and, per source, the minimum missing measurements with thresholds.
- `THEORY.md`: discovery cost against outside information (advice bits), with representation size. All results are compositions of known inequalities. They were corrected after a second independent verification (`VERIFICATION.md`, round 2), which withdrew two claims.
