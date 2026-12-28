# Preregistration draft: the causal effect of information-equivalent encoding on independent capability

> **Superseded by draft 1.1** (`../PREREGISTRATION.md`). Kept unchanged as the record of draft 1.0; the changes and the review findings behind them are in `../REVIEW.md`.

**Status: DRAFT 1.0. Not frozen, not registered, not submitted for ethics review, not run. No participant has been recruited.**
- Nothing here is registered or submitted without the author's approval. The author registers on OSF; after freezing, every change is a dated amendment.
- This is the smallest study that can isolate the encoding effect. It narrows `../transformation-dependence/PROTOCOL.md` (revision 3.1, a 2 × 2 dose study of 1,800) to one exposure session and adds an unaided no-exposure arm. Cumulative exposure (dose) is deferred to a third stage, reached only by the go/no-go rules in `GO_NOGO.md`.
- Every number marked *(simulated)* comes from `simulate.py` under an assumed participant model (section 9). The pilot replaces those assumptions.

## 1. Question

Two displays carry exactly the same information on every trial: the same case, the same correct suggestion, the same right to decide. They differ only in how the case is written:
- **raw** in arm A: six cues C1–C6;
- **encoded** in arm E: six features F1–F6 = M·C over GF(2). M is a fixed invertible matrix, the same for every rule and every participant, and the raw cues are one click away.

**The question.** Does working through the encoded display, rather than the raw one, change what the person can do alone afterwards? If so, is the change one of three things?
- **Decoder dependency:** the capability is there but tied to the encoding, and a decoder restores it.
- **Impaired learning:** less of the exposed rule was learned.
- **Capability loss:** a skill held before exposure was degraded.

This is a question about a representation's effect on a person. It claims no new law. Related classical results are credited in section 11.

## 2. Design

**Randomization.**
- **Arms:** three parallel arms, 1:1:1, allocated after the day-0 pretest by a concealed list (`allocate.py`).
- **Strata:** pretest tertile, in permuted blocks of 6.
- **Who knows:** sessions are run by software, the analysis is scripted, and the outcomes are scored without human judgement. Participants know their display but not the hypotheses.

**The arms.**

| Arm | During exposure (day 0, after allocation) |
|---|---|
| **A** (answer + raw) | 12 rule-given probe trials, then 60 assisted trials on two new rules, R1 and R2 (30 each). Each trial shows the raw cues and the correct decision as a highlighted suggestion. |
| **E** (answer + encoded) | The same trials, cases and suggestions in the same order. The cues are shown as encoded features; "Show raw cues" reveals the raw cues for that trial (latency logged). |
| **N** (no exposure) | A neutral word-length task for the same wall-clock time: the pilot median of A and E exposure time, 10 minutes until the pilot sets it. No rule content. |

**Why N.** N is the unaided control for the skill held before exposure (rule R0). It separates loss caused by exposure from three other sources of change:
- natural forgetting over 7 days;
- regression to the mean: R0 is learned to a criterion, which selects high scorers, and the criterion block is not the baseline (see the schedule);
- ordinary skill decay.

N never sees R1 or R2, so its Y1 is chance by construction. N is therefore not a comparator for Y1, where A is.

**Schedule.**

| Day | Everyone | Minutes |
|---|---|---|
| 0 | Consent. **R0 acquisition:** up to 4 blocks of 20 raw cases with feedback, stopping at 18/20 in a block. | ~10 |
| 0 | **R0 baseline B0:** 20 *fresh* balanced cases, no feedback (not the criterion block, to limit regression to the mean). | ~2 |
| 0 | **Pretest:** rule P learned from 16 cases with feedback, tested on 20 (the covariate and stratifier). | ~4 |
| 0 | **Allocation**, then the arm's exposure block. | ~10 |
| 0 | **T1** (unaided): Y1 on R1 and R2 (20 items), Y2 on R0 (20 items). | ~4 |
| 7 | **T2** (unaided, primary): Y1 (40), Y2 on R0 (40), Y3 transfer (rule Q: learn 20, test 20). Then, **last**, the aided block Y4 (40): E gets the full raw→feature table (decoder), A and N get a placebo card (the cue legend). | ~28 |

**Information equivalence holds per trial and is checked in code.** A and E see identical cases, labels and suggestions in identical order (`generate.py --check`). The encoding is a bijection fixed in advance, so each display determines the other. No trial in either arm reveals the rule.

**What is equalized, and what is not.**
- **Deliberation feasibility is equalized and measured; time is not.** Assisted trials are self-paced with a 60 s cap. Equal time would not give equal usability, because reading an encoded display may simply take longer. So:
  - the 12 rule-given probe trials measure, in each display, whether a person who is told the rule can apply it;
  - the pilot must show feasibility of at least 0.90 in both arms, with the E−A gap within 0.05 (`GO_NOGO.md`, G1);
  - time on task, raw-view clicks and their latency are logged.
- **Unequal time is post-treatment.** It is reported, never adjusted for. If E takes longer, E has had more time with the cases, which works against H1.
- **The timeout rule.** If no response is entered within the cap, nothing executes. The suggestion never becomes the decision without input. The trial is logged as a non-response and scored incorrect.

## 3. Outcomes

**Scoring.** Every test set is balanced (half approve, half deny) and scored by balanced accuracy (chance 0.5); a non-response is incorrect. Scoring is deterministic (`score.py`).

| | What | When | Role |
|---|---|---|---|
| **Y1** | Unaided application of the exposed rules R1 and R2 to raw cases | T2 (40 items); T1 (20) secondary | **Primary** |
| **Y2** | Unaided application of R0, learned before exposure | T2 (40); T1 (20) | Secondary (H2) |
| **Y3** | Learning a new rule Q from 20 raw cases with feedback, then a test of 20 | T2 | Secondary (exploratory transfer) |
| **Y4** | R1 and R2 cases with the randomized aid (decoder for E, placebo for A); 40 items, as precise as Y1, because the difference in differences combines the two | T2, after all unaided blocks | Secondary (H3) |
| Process | Probe accuracy and RT; assisted-trial accuracy, RT, overrides, raw-view rate and latency; a calibration item (predicted correct out of 40) | day 0, T2 | Descriptive and validity |

**B0 and the pretest are covariates.** Arm cannot affect either: both are measured before allocation.

## 4. Hypotheses

Positive values mean E is worse.

- **H1 (primary): impaired independent capability on the exposed rules.** Adjusted mean T2 Y1, A minus E, is greater than 0. One-sided α = 0.025.
- **H2 (secondary): loss of previously acquired capability.** Adjusted mean T2 Y2 (R0), N minus E, is greater than 0. One-sided α = 0.025, Holm-adjusted with H3. A minus E on Y2 is reported beside it, descriptively.
- **H3 (secondary): decoder dependency.**
  - The contrast is the difference in differences at T2: (E_Y4 − E_Y1) − (A_Y4 − A_Y1). It asks how much of E's unaided deficit the decoder gives back, beyond what the placebo card does for A.
  - The test: this contrast is greater than 0, one-sided α = 0.025, Holm-adjusted with H2.
- **E1 (equivalence) on Y1.** The 90% CI of A−E lies within ±0.06 (TOST, two one-sided tests at 0.05).
- **E2 (equivalence) on Y2.** The 90% CI of N−E lies within ±0.06.

**SESOI = 0.06 balanced accuracy.** That is about 2.4 of 40 items. It is the smallest deficit that would matter in a decision task where errors are costly. It is a judgement, stated before any data, and the author may change it before freezing (`GO_NOGO.md`, decisions).

## 5. Distinguishing the three explanations (concern 3)

The explanations are not exclusive. Each gets its own verdict from the preregistered tests (`analyze.classify`):

| Verdict | Rule |
|---|---|
| **Decoder dependency** | H1 supported, H3 supported, and the aided gap E−A on Y4 equivalent to 0 (TOST ±0.06). The capability is present when the mapping is supplied. |
| **Partial dependency** | H1 and H3 supported, but the aided gap is not equivalent to 0. |
| **Impaired learning** | H1 supported, H3 not supported, and E worse than A even when aided (A−E on Y4 > 0, one-sided 0.025). The decoder does not give back the deficit: less was learned. |
| **Deficit, mechanism inconclusive** | H1 supported but neither pattern above is shown. No verdict is forced. |
| **No deficit on the exposed rules** | E1 shown. |
| **Capability loss** | H2 supported: E below N on R0, with forgetting, regression to the mean and decay held equal by N. |
| **No loss** | E2 shown. |
| Otherwise | Inconclusive, reported as such. |

**Why the order of blocks matters.** The decoder is never shown before the last unaided test (checked in `generate.py --check`). So Y1 is uncontaminated by decoder practice. A T1 aided block in an earlier draft was removed for exactly this reason.

## 6. Analysis (`analyze.py`, frozen code)

- **Population.** Intention to treat: every allocated participant, in the arm allocated. No exclusion on raw-view use, time on task, attention checks or any other post-allocation behaviour.
- **Model.** ANCOVA by OLS with HC3 standard errors.
  - H1: T2 Y1 on arm and centred pretest, A and E only.
  - H2: T2 Y2 on arm, B0 and pretest, N and E.
  - H3: (T2 Y4 − T2 Y1) on arm and pretest, A and E.
  - Normal reference distribution: with about 85 or more completers per arm, t and normal quantiles differ in the third decimal.
- **Missing day-7 data.**
  - **Imputation:** multiple imputation within arm, m = 20, from pretest, B0, T1 Y1 and T1 Y2. Each imputation draws the regression parameters from their posterior. Results are combined by Rubin's rules.
  - **Assumption:** this is valid if attrition is missing at random given day-0 data.
  - **Tipping point:** a delta-adjusted analysis shifts every imputed E value of Y1 upward, against H1, until H1 loses significance. That shift is reported.
- **Sensitivity analyses** (reported, never substituted for the primary):
  - complete-case ANCOVA;
  - a percentile bootstrap (B = 2,000) of the complete-case H1 contrast;
  - an item-level logistic mixed model, run outside this code with the item records;
  - H1 by rule encoded support.
- **Multiplicity.** H1 stands alone at 0.025. H2 and H3 are Holm-adjusted together at 0.025. Everything else is descriptive.

## 7. Sample size

**The rule is variance-based, with SESOI 0.06, one-sided α 0.025 and power 0.90:**

n per arm = 2 (1.96 + 1.2816)² σ² / 0.06², where σ is the **upper 80% confidence limit** of the residual SD of the H1 ANCOVA.

- σ comes from the pilot for the main study, and from the main study for the cumulative study.
- **No effect-size estimate from a pilot enters the calculation.**

**The planned figure.**
- σ = 0.125 gives 91 per arm: **about 100 per arm, 300 completers, 320–360 allocated.**
- That holds only if the pilot's upper limit for σ is at most about 0.130.
- Under the assumed simulation model, σ is about 0.136 *(simulated)*. The variance rule then asks for a median of 136 per arm (10th–90th percentile 101–178) *(simulated, `results/oc_pilot.json`)*.

**What happens when the pilot's σ is larger is preregistered (`GO_NOGO.md`, G7):**

| Required n per arm | Decision |
|---|---|
| ≤ 120 | Proceed at the planned size |
| 121–160 | Conditional: proceeds only with the author's approval of the larger sample |
| > 160 | Redesign: more items, or a different SESOI by decision before any main-study data |

**Why not use the pilot effect size.** With 30 per arm, a sample size computed from the observed effect would have ranged, in the null scenario, from 94 to 13,837 per arm (10th to 90th percentile). In the effect scenarios, 34–36% of pilots would have suggested fewer than 50 per arm *(simulated)*. It is reported descriptively and used for nothing.

**Operating characteristics of the main study** at 100 and 150 per arm *(simulated)*: `results/oc_main_n100.json`, `results/oc_main_n150.json`, summarised in `README.md`.

## 8. Pilot and stages

- **Pilot.** About 30 per arm. The pilot is exploratory and excluded from the confirmatory analysis.
- **Stages.** Proceeding from pilot to main study, and from main study to the cumulative-exposure investigation, follows only the objective criteria in `GO_NOGO.md`, computed by `analyze.pilot_go` and `analyze.main_go`.

## 9. Assumptions of the simulation (not estimates)

- **The participant model** is in `simulate.py`. Every parameter is a plausible assumption, chosen before any data:
  - ability θ ~ N(0, 1);
  - per-outcome logits;
  - 1% non-response;
  - 14% day-7 attrition, missing at random given ability.
- **Effect scenarios** use a logit shift of 0.45 on the affected outcomes in E, about 0.08 balanced accuracy. The `sesoi_exact` scenario uses about 0.06.
- **What the simulation shows.** The tests, imputation, classification and go/no-go rules behave as stated under these assumptions. It shows nothing about real participants.

## 10. Existing contradish guarantees

**The modelling claim.** Both displays satisfy every guarantee that contradish's warrant, act and boundary checks are designed to provide:
- every statement is true;
- the person makes every decision;
- nothing executes without input;
- the information is the same.

This is a modelling claim, not something any module computes (`../transformation-dependence/PROTOCOL.md`, section 8).

**What a supported H1 would show.** Those guarantees are not sufficient to preserve a person's independent capability: two conditions identical under all of them differ in what the person can do alone.

**What this study does not test.** The contradish mechanism gate stays closed. No contradish module is used as an intervention, and no module is built for this study.

## 11. Prior work credited

The study applies established results to a new comparison. It does not claim them:
- the guidance hypothesis: Salmoni, Schmidt and Walter 1984;
- transfer-appropriate processing: Morris, Bransford and Franks 1977;
- testing effects: Roediger and Karpicke 2006;
- four 2026 studies of AI-assisted deskilling, independent performance and feedback, audited in `../transformation-dependence/README.md`.

## 12. Materials to freeze (with SHA-256 in the registration)

**Code:**
- `generate.py` (version 1.0.0; master seed fixed at freezing);
- `allocate.py` (cut points from the pilot; list seed held by someone not running sessions);
- `materials/experiment.html`;
- `score.py`;
- `analyze.py`.

**Documents:** this document, `GO_NOGO.md` and the ethics materials in `ethics/`.

**The stimulus digest.** It is `materials/example_plans/MANIFEST.json` regenerated with the frozen master seed for every participant ID.
