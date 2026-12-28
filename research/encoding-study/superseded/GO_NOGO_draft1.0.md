# Go/no-go criteria

> **Superseded** (`../GO_NOGO.md`). Kept unchanged as the first written go/no-go document. It already contained three changes made after the first simulations (G3 0.80→0.75, G5 rewritten, G7 split into tiers); the thresholds as first coded, before those changes, are version v0 in `analyze.py` and are listed in the threshold history of `../GO_NOGO.md`.

**Status: draft, part of the preregistration.** Every criterion is computed by code:
- `analyze.pilot_go` decides between the pilot and the main study;
- `analyze.main_validity` and `analyze.main_go` decide between the main study and the cumulative-exposure investigation.

No criterion uses a pilot effect size. The author approves each stage before anything is recruited, submitted or registered.

## Stage 1 → 2: pilot (about 30 per arm, 90 people) to the main study

All of G1–G7 must pass.

| | Criterion | Threshold | Why |
|---|---|---|---|
| **G1** | Deliberation feasibility: accuracy on the 12 rule-given probe trials, by display | Mean ≥ 0.90 in A and in E, and the upper one-sided 80% confidence bound of A−E ≤ 0.05 | Concern 2. Equal time does not give equal usability. Without this, a Y1 deficit in E could mean the encoded display was simply harder to use, not that it changed what was learned. |
| **G2** | Task difficulty: A's unaided T2 Y1 | Mean between 0.65 and 0.92, with lower 80% bound ≥ 0.60 | Away from floor and ceiling, so a deficit can show. |
| **G3** | Prior capability established | ≥ 75% reach the R0 criterion; mean B0 ≤ 0.95 | H2 needs a skill held before exposure, measured below ceiling. |
| **G4** | Fidelity | No label or encoding errors (`generate.py --check` recomputes every label and every feature vector for each frozen plan); no trial executed without input; the override is one keystroke | The suggestion must never act for the person. |
| **G5** | Retention | Day-7 return ≥ 75% overall, and no arm more than 20 points below another | Gross problems only. At 30 per arm a 10-point gap arises by chance about a third of the time *(simulated)*; differential attrition proper is handled in the main study. |
| **G6** | Outcome reliability | Split-half (odd/even items) reliability of T2 Y1, Spearman–Brown, ≥ 0.60 | A noisy outcome wastes the sample. |
| **G7** | Sample size from variance | n per arm = 2(1.96+1.2816)²σ²/0.06², with σ the **upper 80% confidence limit** of the residual SD of the H1 ANCOVA | Concern: noisy pilots. Variance is estimated far more stably than an effect. |

**G7 decides the size of the main study:**

| Required n per arm | Decision |
|---|---|
| ≤ 120 | **GO** at that size (about 300 completers, up to about 425 allocated) |
| 121–160 | **CONDITIONAL GO**: needs the author's approval of the larger sample, up to about 565 allocated |
| > 160 | **NO-GO**: redesign. More items per outcome, or a different SESOI by explicit decision, then re-pilot. |

**If any other criterion fails:** NO-GO. Revise the failing component and re-pilot it. Pilot data never enter the confirmatory analysis.

**Pilot-derived settings, frozen before the main study:**
- the pretest tertile cut points (`allocate.CUTS`);
- the filler duration (the median A/E exposure time);
- the main-study n.

## Stage 2 → 3: main study (about 300) to the cumulative-exposure investigation

**Validity first (`main_validity`).** These must pass, or the main study is not interpretable and the decision is NO-GO:
- feasibility ≥ 0.90 in A and E, with gap ≤ 0.05;
- no trial executed without input.

**Differential attrition** is flagged when it exceeds 10 points and a χ² test of equal return gives p < 0.05. A flag is not a failure. When flagged, the tipping-point analysis is reported beside H1 in the abstract.

**Then (`main_go`):**

| Result | Decision |
|---|---|
| H1 supported (A−E on Y1 > 0, one-sided 0.025), or H2 supported (N−E on R0 > 0, Holm) | **GO** |
| E1 and E2 both shown (Y1 and R0 equivalent within ±0.06) | **NO-GO**: no cumulative study. The null result is published. |
| Neither, and the upper 97.5% bound of A−E on Y1 ≥ 0.06 | **CONDITIONAL**: an effect of SESOI size is not excluded. Needs the author's approval. |
| Neither, and the upper bound < 0.06 | **NO-GO**: effects of SESOI size are excluded. |

**Sizing the cumulative study** uses the same rule as G7: the main study's residual-SD upper 80% limit and the SESOI. Never the main study's effect estimate. Its design starts from `../transformation-dependence/PROTOCOL.md` revision 3.1 (dose 1 vs 4), narrowed to whichever verdict (section 5 of the preregistration) the main study supports.

## How the rules behave *(simulated; assumptions in PREREGISTRATION.md section 9)*

Numbers are in `results/oc_pilot.json`, `results/oc_main_n100.json` and `results/oc_main_n150.json`, summarised in `README.md`.

## Decisions for the author before freezing

- **SESOI.** 0.06 is the draft value. 0.08 would cut the required n by about 44%, but would miss smaller deficits.
- **The G7 bands.** The 120 cap and the 160 ceiling.
- **Pilot size.** 30 per arm. A larger pilot narrows the σ limit and lowers G7's required n.
