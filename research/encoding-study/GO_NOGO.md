# Go/no-go criteria

**Status: draft 1.2, part of the preregistration.** Every criterion is computed by code:
- `analyze.pilot_go` decides between the pilot and the main study;
- `analyze.main_validity` and `analyze.main_go` decide between the main study and the cumulative-exposure investigation.

No criterion uses an effect size from the pilot. The author approves each stage before anything is recruited, submitted or registered. **Every earlier threshold is kept:** the original values are computed by the same code as version v0 and reported beside v1 (`results/SUMMARY.md`). This covers G3, G5, G6, G7, the attrition rule, the main → cumulative rule and the original H2. v0 is computed with the current inference engine: t-based where draft 1.0 used normal quantiles. Each change, its reason and its evidence are in the threshold history below.

## Stage 1 → 2: pilot (about 30 per arm) to the main study

All of G1–G7 must pass.

| | Criterion (v1) | Why |
|---|---|---|
| **G1** | Feasibility probes on practice rules (rule shown on every trial; reveal available in E as during exposure): mean ≥ 0.90 in A and in E, and the upper one-sided 80% bound of A−E ≤ 0.05 | Concern 2. It shows a told rule can be applied in both displays as provided. It does not and cannot equalize learnability, which is the effect under test. Interpretation cost (time, reveals) is reported, not gated. |
| **G2** | A's unaided T2 Y1: mean between 0.65 and 0.92, with lower 80% bound ≥ 0.60 | Away from floor and ceiling |
| **G3** | ≥ 75% reach the R0 criterion; mean B0 ≤ 0.95 | H2 needs a skill held before exposure, below ceiling |
| **G4** | (a) `generate.py --check-ids N` passes for every frozen participant ID: labels, encodings, nothing secret in client files. This is run separately, before the pilot. (b) No decision is recorded without an input event (`n_executed_without_input` = 0). Given the runner code, (b) fails only if logs are corrupted or a runner is altered: it is a log-integrity check. | The suggestion never acts for the person, and the materials are what they claim |
| **G5** | Day-7 participant return (the day-7 log holds at least one valid item record; draft 1.2.1) ≥ 75% of participants overall, and no arm more than 20 points below another | Gross problems only. Return is defined the same way in G5 and in the main-study attrition check. |
| **G6** | Split-half reliability of T2 Y1 within arm (Spearman–Brown) ≥ 0.60 | A noisy outcome wastes the sample |
| **G7** | n per arm = 2(1.96+1.2816)²σ_UCL²/0.06², with σ_UCL the upper 80% limit of the H1 residual SD. ≤ 120: **GO**; 121–160: **CONDITIONAL GO** (author approval of the larger sample); > 160: **redesign** | Variance is estimated far more stably than an effect |

**G7 depends on the effect.** In the simulation model, a true deficit raises the residual SD, so G7 asks for more participants under a true effect: median 153 against 136 per arm (`results/SUMMARY.md`, pilot table). Under the null, the v1 rules give GO 28%, CONDITIONAL 42% and NO-GO 29%; under the impaired-learning effect, GO 12%, CONDITIONAL 43% and NO-GO 45%. Pilots stop or need approval more often when the effect is real. This protects power and is disclosed, not hidden.

**If anything other than G7 fails:** NO-GO. Revise that component and re-pilot it. Pilot data never enter the confirmatory analysis.

**Frozen from the pilot before the main study:**
- the tertile cut points;
- the filler duration (the median A/E exposure time);
- the main-study n.

## Stage 2 → 3: main study to the cumulative-exposure investigation

**Validity first (`main_validity`).** If either of these fails, the main study is not interpretable and the decision is NO-GO:
- feasibility ≥ 0.90 in A and E, with gap ≤ 0.05;
- no decision without an input event.

**Differential attrition** is flagged when it exceeds 10 points and a χ² test of equal return gives p < 0.05. A flag is not a failure: the tipping point is then reported beside H1 in the abstract.

**Then (`main_go`).** One confidence level throughout: the 90% two-sided interval, which is one-sided 95%.

| Result | Decision |
|---|---|
| H1 supported, or H2 supported (E below A and below N on R0) | **GO** |
| E1 and E2 both shown (Y1 and R0, A − E, within ±0.06) | **NO-GO**: no cumulative study; the null result is published |
| Neither, and the upper 90% bound of A−E on Y1 or on R0 ≥ 0.06 | **CONDITIONAL**: a SESOI-sized deficit is not excluded; needs the author's approval |
| Neither, and both upper bounds < 0.06 | **NO-GO** |

**Sizing the cumulative study** uses the G7 formula with the main study's σ_UCL, never its effect estimate. It starts from `../transformation-dependence/PROTOCOL.md` revision 3.1 (dose 1 vs 4), narrowed to the verdicts the main study supports.

## Threshold history (every change, its reason and its evidence)

| # | Rule | v0 (as first coded) | v1 (now) | Why it changed | Evidence |
|---|---|---|---|---|---|
| 1 | G3 criterion rate | ≥ 0.80 | ≥ 0.75 | With a true rate near 0.84 and 90 people, ≥ 0.80 failed about 13% of null pilots for sampling reasons alone | Early pilot simulation; v0 vs v1 failure rates in `results/SUMMARY.md` |
| 2 | G5 retention | every arm ≥ 0.75 and gap ≤ 0.10 | overall ≥ 0.75 and gap ≤ 0.20 | At 30 per arm a 10-point gap arises by chance in about 39% of null pilots | Same |
| 3 | G7 | pass iff n ≤ 120, else NO-GO | three tiers: 120 / 160 | Under the assumed variance the rule asks for about 135–155 per arm, so a single cap of 120 would stop nearly every pilot without saying what would be needed. The tiers make the larger sample an explicit decision for the author. | `results/SUMMARY.md`, pilot table |
| 4 | Main validity: attrition | any gap > 10 points = validity failure | flag only (gap > 10 points and χ² p < 0.05) | With 100 per arm, a 10-point range across three arms occurs often by chance. Multiple imputation handles attrition that is missing at random; the tipping point addresses the rest. | Same; stress tests: differential attrition, MNAR |
| 5 | Main → cumulative | E1 at 90%, but SESOI exclusion at 97.5%; ignored R0 when H2 was inconclusive | one level (90% two-sided) for both; Y1 and R0 both considered | Review, finding 10 | `REVIEW.md` |
| 6 | H2 definition | N − E > 0 | intersection–union: A − E > 0 and N − E > 0 | N − E alone called interference caused by exposure "capability loss" in 93% of simulated studies with no encoding effect | Review, finding 2; scenario `exposure_interference` |
| 7 | G1 probes | stated the tested rules R1 and R2 | state practice rules only | The probes told participants the rules later tested | Review, finding 1 |
| 8 | G4 fidelity | could not fail (`executed` meant "a response was given"); audited 5 IDs | counts decisions without an input event; audits every frozen ID | Review, finding 7 | `generate.py --check-ids 600` in `results/self_checks.txt` |
| 9 | G6 | split-half pooled over A and E | within arm | Pooling arms inflates reliability when arms differ | Review round 1, minor |
| 10 | G5 overall return | mean of the three arm rates | participant-weighted; "returned" means a day-7 log exists, the same in G5 and in main validity. Draft 1.2.1: the log must hold at least one valid item record (an empty log is not a return) | Review round 2, M8 and M3 | `analyze.returned` |
| 11 | Verdict rules | impaired learning when H3 was merely non-significant | each mechanism needs positive evidence, and a pure verdict needs the other shown absent | Review round 2, I7 | Prereg §5 |
| 12 | Tipping point | E's imputed values shifted up only | E up, A down, and both | Review round 2, I1 | `analyze.tipping_point` |

**v0 is computed for every changed rule:** G3, G5, G6 and G7 in `pilot_go(version="v0")`; the attrition rule in `main_validity(version="v0")`; the main → cumulative rule and the N − E-only H2 in `main_go(version="v0")` and `H2_v0_N_minus_E_only`. The draft-1.0 *code* for the analysis was not kept, because it was revised before the first commit. Its thresholds are reconstructed from draft 1.0's documents (`superseded/`) and from this history. The draft-1.0 generator is kept as `superseded/generate_v1.0.0.py`.

**Thresholds never changed:**
- G1's 0.90 and 0.05;
- G2;
- G7's formula, the SESOI and the 120 cap;
- every α.

## Decisions for the author before freezing

- **SESOI.** 0.06 is the draft value. 0.08 would cut the required n by about 44%, but would miss smaller deficits.
- **The G7 bands.** The 120 cap and the 160 ceiling.
- **Pilot size.** 30 per arm. A larger pilot narrows σ_UCL and lowers G7's required n. The cost of each size is in `COSTS.md`.
