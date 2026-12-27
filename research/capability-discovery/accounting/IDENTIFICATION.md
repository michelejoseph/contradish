# Q3 without attribution: what the evidence identifies, and the minimum missing measurements

Public. Part of the offline accounting study, extended 2026-12-27. No experiments, no API spend.

## 1. Q3 does not need the attribution question

Q3 asks whether acquired representations lower the fully accounted cost of later work. That is a comparison between two runs of the same system:
- **adaptive:** acquisition switched on;
- **frozen:** acquisition switched off, on the same tasks, at the same correctness and quality, on the same hardware.

Who originated a representation (a person, the system or both) does not enter this comparison. Human labor is kept as a separate ledger and never converted into compute. So the provenance disagreements in `../census/RELIABILITY.md` leave Q3 untouched. A system whose representations were entirely human-specified could still pass or fail Q3, and so could one whose representations were entirely its own.

## 2. Which sources have a matched frozen baseline at all

| Source | Matched frozen arm in the source | What it reports for both arms | What it lacks for both arms |
|---|---|---|---|
| DreamCoder | ablation without the abstraction phase (library frozen at the base language) | held-out accuracy; search time on solved tasks | compression and training compute per arm; per-task times with censoring; parallelism |
| DreamCoder released log | none; iteration 1 approximates a frozen arm only if it was tested before any learning | per-iteration solves and search times on solved tasks | everything for a real frozen arm; compression time; first search pass |
| Darwin Gödel Machine | "w/o self-improve": the self-modifying meta-agent fixed as the initial agent | quality curves over 80 iterations | cost per arm (only the full run's total of about USD 22,000 and two weeks is given) |
| AlgoEvo | cold start versus warm start, three seeds | quality; evaluations | tokens; wall-clock; cost of producing the warm start |
| OOPS | none (an unmatched run on a different instruction set) | total steps for the incremental run | any frozen run |
| Dream decompiling | none (compared with DreamCoder, which is also adaptive) | solve rates; average search time | a frozen arm |

**Answer to the question asked.** Matched frozen arms exist in three sources: DreamCoder, the Darwin Gödel Machine and AlgoEvo. *Qualified after verification:* only partially, since AlgoEvo's cold start and DreamCoder's no-abstraction ablation each freeze only part of the system; the ablation, for example, still trains a recognition model. None of them reports total cost for both arms. **The existing evidence does not identify the sign of cumulative net savings under matched adaptive and frozen baselines for any source.**

## 3. Identification lemma

Write the net savings over a horizon of H tasks as

NS(H) = Σ_t [c_F(t) − c_A(t)] − A,

where:
- c_F(t) and c_A(t) are the frozen and adaptive costs of task t at matched correctness;
- A is the total acquisition cost: search, compression, training, consolidation, verification of candidates, and storage.

Suppose the evidence gives each quantity only an interval [lo, hi]. Then NS(H) lies in

[ Σ lo(c_F) − Σ hi(c_A) − hi(A) ,  Σ hi(c_F) − Σ lo(c_A) − lo(A) ].

Its sign is identified positive if the left end is above 0, and identified negative if the right end is below 0. **Label: identity** (interval arithmetic on Identity 0). Three consequences follow:

1. **Positive identification needs a finite upper bound on every acquisition cost.** If any component of A has no upper bound (an unlogged compression step, an uncapped training run), the left end is −∞, and no amount of per-task saving identifies a positive sign.
2. **Negative identification is impossible at matched correctness when the frozen arm fails tasks that the adaptive arm solves.** A failed task's cost to solve has no upper bound, so the right end is +∞. Measuring only what the frozen arm spent before its timeout identifies a sign only under the compute-spent reading, at unmatched correctness. So a claim that adaptation does not pay can be supported only on tasks both arms solve, or with an explicit cap on the cost to solve.
3. **The horizon is part of the estimand.** With bounded acquisition cost and a per-task saving with positive lower bound s, the sign is positive exactly when H > hi(A)/s. Without a stated horizon, no sign is defined.

These are elementary consequences of the identity, not new results.

*Corrections after verification:*
- The interval bound is valid but not always sharp.
- **The mirror of consequence 1.** If the adaptive arm fails tasks that the frozen arm solves, its cost to solve those tasks has no upper bound, and that too blocks a positive sign at matched correctness.
- Consequence 2 holds **relative to the evidence**: it concerns what the published bounds allow, not what is true.

## 4. Minimum missing measurements

For each source, these are the smallest additions that would let a sign be identified, given the bounds in `ACCOUNTING.md`. They are reported, not obtained: obtaining them would require new runs.

**DreamCoder, released log (list domain)**
- **Missing:**
  - the time of the first search pass per iteration;
  - compression time per iteration;
  - actual recognition-training time;
  - whether testing preceded learning in iteration 1;
  - the testing timeout.
- **Threshold.** With the logged search lower bound of 21,989 s and the per-task saving under the compute-spent reading, NS > 0 is identified at horizon H if the three missing times together stay under the values below.

  *Conditions, added after verification:*
  - the per-task saving is a point value from one seed and one run, not a bound;
  - "identified" here is conditional on that saving and on the compute-spent reading;
  - the number of CPUs per search in the list domain is a further missing measurement, needed to put search and learning in one unit.

| Horizon | Testing timeout 720 s | Testing timeout 600 s |
|---|---|---|
| 78 tasks | 24,889 s | 16,969 s |
| 200 tasks | 98,211 s | 77,903 s |
| 1,000 tasks | 579,010 s | 477,471 s |

- **Not identifiable from this log:** a negative sign at matched correctness, for the reason in consequence 2.

**DreamCoder, text editing**
- **Missing:**
  - learning compute for this domain;
  - CPUs per search;
  - the per-task distribution with censoring for the frozen-ablation arm on the same tasks.
- **Threshold.** At a horizon of 1,000 tasks under the compute-spent reading, NS > 0 holds if learning took less than 5.0 CPU-days (one CPU per search), 50 CPU-days (10 CPUs) or 500 CPU-days (100 CPUs). The before/after comparison is **unmatched**, as `reanalysis_results.json` records, so this threshold holds only under that label.

**Darwin Gödel Machine**
- **Missing:** API cost and evaluation count per arm, including the "w/o self-improve" arm, over the same 80 iterations, and the per-task cost of using the final agent.
- **Status.** The full run's total cost is reported but the ablation arm's is not, so even a sign at fixed quality cannot be bounded.

**AlgoEvo**
- **Missing:** tokens and wall-clock for cold and warm starts, and the cost of producing and storing the warm start.
- **Status.** Evaluations alone favour the warm start by 8 per run (48 against 40, three seeds).

**OOPS**
- **Missing:** a matched non-incremental run on the same instruction set and task sequence.

## 5. What this does not establish

That the sign is unidentified says nothing about which sign is true. It means that published evidence, read without imputation, is consistent with both.
