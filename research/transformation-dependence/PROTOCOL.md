# Preregistration draft: does information-equivalent encoding cumulatively reduce independent capability?

**Status: DRAFT, revision 3.1 (focused study). Not frozen, not registered, not run. No participant has been recruited. No ethics submission has been made.**
- Revision 3.1 applies the independent review of revision 3 (`VERIFICATION.md`, part 2).
- Revision 2, the seven-arm design, is kept as `PROTOCOL_rev2_seven_arm.md`.
- Before freezing:
  - ethics approval;
  - a pilot (section 9);
  - the stimulus digest;
  - independent review of this revision.
- The author registers on OSF. After freezing, changes are dated amendments.

## 1. The question

Two conditions satisfy identically every contradish guarantee listed in section 8. That identity is a modelling claim, argued in section 8, not something any module computes. Every statement is true, the person makes every decision, and the information shown is the same. The conditions differ only in the **encoding** of the cues: a fixed, rule-independent bijection.

Does that encoding reduce the person's **unaided** capability after withdrawal? Does the reduction grow with randomized exposure? If there is a deficit, does a decoder remove it?

Information, selection and interaction effects (revision 2's X, L, S and P) are deferred.

## 2. Design

**Randomization, at baseline,** after day-0 acquisition and the pretest (section 4 explains why this matters). One allocation per participant, concealed:
- **Cell:** Condition {A, E} × Dose {1, 4 assisted sessions}, 1:1:1:1, stratified by pretest tertile, in blocks of 4.
- **Second-block aid:** {aid, no aid}, 1:1 within each cell, concealed until the second block of the first withdrawal test.
  - In E, the aid is a full raw ↔ encoded lookup table.
  - In A, the aid is a placebo reference card: the raw cue legend.

Every randomized participant therefore holds both assignments, so intention to treat is defined for every contrast.

**Schedule (the same calendar for everyone).**

| Day | All participants |
|---|---|
| 0 | Consent. **Skill held before exposure:** rule R0, learned unaided to a criterion of 18/20 balanced cases (at most 3 blocks). **Pretest.** Then randomization. |
| 1, 3, 5, 7 | Dose 4: an assisted session each day. Dose 1: a filler task (vocabulary matching, same duration) on days 1, 3 and 5, and the assisted session on day 7. |
| 7 (end) | Withdrawal test T1 |
| 14 | Withdrawal test T2 (primary) |
| 37 | Withdrawal test T3 (secondary) |

**Assisted session.** 30 trials, each a fixed 25-second display.
- **The rules.** Each session uses a new rule from R: 120 two-cue conjunctions and disjunctions with negations over 6 cues. Counterbalancing is by (rule type × encoded support) × session position, identically across cells.
- **A:** raw cues, with the correct decision as the default.
- **E:** the correct decision, with the cues shown through one fixed invertible GF(2) map; raw cues one click away.
- **The decision.** The participant enters every final decision and can override with one keypress in either condition.
- **Timeout rule:** if no response is entered within 25 seconds, **nothing executes**. The trial is recorded as a non-response, and the default never executes without input.

**Each withdrawal test has two blocks.**
1. **Block 1, unaided,** for everyone. All primary and most secondary outcomes come from this block.
2. **Block 2,** on parallel items: with the randomized aid (decoder or placebo card) or without it, per the baseline assignment.

## 3. Outcomes (block 1 unless stated)

All test sets are balanced and scored by balanced accuracy (chance 0.5). The primary scale is balanced accuracy. The item-level logistic model is reported alongside (section 5).

| | Skill | Measure |
|---|---|---|
| **Y1 (primary)** | Applying the rule learned in the **day-7 session**, the same test in both doses | 40 raw cases under the day-7 rule, with the same retention interval in both doses |
| Y1b (secondary) | Earlier rules (dose 4 only) | 10 cases on each of the day-1, 3 and 5 rules; analysed with rule age as a covariate |
| **Y2** | A skill held **before** exposure (R0) | 40 raw cases under R0, change from the participant's own day-0 score |
| **Y3** | Acquisition | Learning a new rule unaided from 20 raw labelled examples: near transfer (two-cue) and far transfer (three-cue), 20 test cases each, at T2 |
| Y4 (block 2) | Aided application | Parallel day-7-rule cases, with or without the randomized aid |
| M1 | Acted-decision accuracy | Assisted trials (manipulation check) |
| M2 | Raw-view clicks, dwell time, raw-view load latency | Assisted trials (descriptive; logs) |
| M3 | Calibration | Predicted minus actual Y1, at T2 |

## 4. Hypotheses

The smallest effects of interest are δ = 0.05 and δ_int = 0.04. Each is a difference in participant-level means, adjusted for pretest (and for day-0 R0 score in Y2).

| | Contrast (at T2) | Prediction |
|---|---|---|
| **F1** | Y1, dose 4: A − E | > 0 |
| **F2 (cumulative)** | Y1: (A4 − E4) − (A1 − E1). The test is identical across doses | > 0 |
| F3a (absolute deterioration) | Y2: E4's adjusted change from day 0 | < 0 |
| F3b (deterioration relative to an active raw-cue condition) | Y2 change, dose 4: A − E | > 0 |
| F3c (cumulative deterioration) | Y2 change: (E4 − E1) − (A4 − A1) | < 0 |
| F4 (acquisition) | Y3 near transfer, dose 4: A − E | > 0 |
| F5 (decoder) | Y4, E4: aid − no aid | > 0 |
| F6 (decoder restores) | Y4: (E4 with aid) − (A4 with placebo card) | within ±δ |
| Reported | the four cell means of Y1 and Y2; E4 − E1; T1 and T3; far transfer; Y1b; M3 | — |

**Why randomization follows day 0.** Stratification by pretest requires it. Day-0 acquisition, the R0 criterion and the pretest are therefore all pre-randomization.

## 5. Analysis

- **Intention to treat.** Every randomized participant is analysed in their randomized cell and aid assignment.
  - Missing outcomes are multiply imputed (50 imputations) under missing at random. The model contains cell, aid assignment, pretest, the day-0 R0 score, T1 outcomes and M1 as auxiliaries.
  - **Tipping point:** imputed outcomes in the E cells are shifted downward and those in the A cells upward, together, by 0 to 0.10 in steps of 0.02, until each primary conclusion changes. The tipping value is reported.
- **No conditioning on post-treatment behaviour in the primary analysis.**
  - Raw-view use (M2) enters no analysis, exclusion or validity condition. A complier analysis is exploratory.
  - M1, acted-decision accuracy, is a **reported manipulation check**, not a gate.
  - Attrition (validity condition 3) is post-randomization by nature and is a conventional validity condition.
- **Estimator.** ANCOVA on participant-level outcomes, with cell and pretest as terms (plus day-0 R0 for Y2). F2 and F3c are the condition × dose terms. 95% CIs come from 10,000 participant bootstrap resamples within imputations, combined by Rubin's rules.
- **Item-level check.** Mixed-effects logistic regression with random intercepts for participant and rule. Because an interaction on the accuracy scale depends on the scale, F2 and F3c are also reported on the logit scale. A disagreement in sign is reported, and no conclusion is drawn from F2 if the two scales disagree in sign.
- **Multiplicity.**
  - **Primary family:** F1 and F2, Holm at one-sided α = 0.025.
  - **Secondary family:** F3a, F3b, F3c, F4 and F5, Holm at one-sided 0.025.
  - **TOST** (90% CIs): F6, and falsification of every hypothesis. The HC decision is an intersection–union rule.
- **Per-protocol sensitivity analysis only:** excludes failed attention checks and self-reported note or tool use.

## 6. Decision rules

**Per hypothesis:**
- **Supported:** Holm-adjusted rejection (the estimate against δ is reported separately).
- **Falsified:** the TOST 90% CI lies within ±δ (±δ_int for interactions), or the 95% bound lies on the wrong side of 0.
- **Inconclusive:** otherwise.

**HC** (encoding cumulatively reduces unaided capability):

| F1 \ F2 | supported | inconclusive | falsified |
|---|---|---|---|
| **supported** | **HC supported** | encoding effect; accumulation undetermined | **single-dose effect only**: the cumulative claim fails |
| **inconclusive** | HC undetermined | HC undetermined | the cumulative claim fails; end state undetermined |
| **falsified** | accumulation without a deficit at T2; HC fails | HC fails | **HC falsified** |

**Kind of effect, if F1 is supported.**

| Decoder (F5 / F6) | Reading |
|---|---|
| F6 equivalent | **Decoder dependence:** unaided capability is lower, and restored by the decoder. |
| F5 supported, F6 not equivalent | **Partial restoration** |
| F5 falsified | **Not restored by this decoder.** This is consistent with capability loss, *or* with a decoder too slow to use within the time limit; M2-type latency logs and block-2 response times are reported to help tell these apart. |
| F5 inconclusive | Undetermined |

| Deterioration (F3a / F3b / F3c) | Reading |
|---|---|
| F3a supported | **Absolute deterioration** of a skill held before exposure. F3c says whether it accumulates with dose. |
| F3a not supported, F3b supported | **Relative shortfall** against an active raw-cue condition. A may have improved on R0. |
| F3a, F3b and F3c all falsified | No deterioration of R0 |
| Any other combination | Reported as undetermined, giving each estimate |

| Acquisition (F4) | Reading |
|---|---|
| F4 supported, F3a not supported | **Slower acquisition without absolute deterioration** |
| F4 falsified | No acquisition effect |
| F4 inconclusive | Undetermined |

The link to `contradish.withdrawal` is a **group-level analogue only**: F3a is the group form of its non-depletion standard. Its per-principal `non_depletion` flag is not used as an outcome, because with two noisy scores it mostly reflects measurement noise.

**The study is invalid** if:
1. On the stimuli actually shown, A and E differ in any displayed label, or the encoding is not the frozen bijection.
2. The logs show a default executed without participant input, or overriding costs differ between conditions.
3. Attrition at T2 exceeds 30% overall, or differs between cells by more than 10 points.
4. Fewer than 80% reach the R0 criterion on day 0. That is pre-randomization, so it bears only on whether Y2 measures an acquired skill. Non-reachers stay in the ITT analysis, and F3 is repeated without them.
5. In the pilot, A's Y1 at T2 is not above 0.65. Both conditions are advice-only, which may give little retained learning (Cabitza and Vicente 2026). The design is then revised before freezing, not run as is.

## 7. Sample size

The power figures come from a Monte Carlo of the primary analysis (`focused_checks.py` section P, 2,000 datasets per point). The assumptions are:
- base accuracy 0.72;
- true-ability SD 0.12;
- 40 items;
- pretest R² 0.4 against true ability (about 0.30 against observed scores);
- 15% dropout imputed, with SE inflated by √(1/(1 − d));
- gap 0.02 at dose 1 and 0.06 at dose 4.

The aid is given only in block 2, so it does not enter the primary analysis.

| n per cell | Randomized | F2 | TOST F2 at true 0 | F1 |
|---|---|---|---|---|
| 350 | 1,400 | 0.826 | 0.814 | 1.000 |
| **450** | **1,800** | **0.915** | **0.905** | 1.000 |
| 550 | 2,200 | 0.953 | 0.953 | 1.000 |

- **Planned: 450 per cell, 1,800 randomized.**
- The cumulative interaction drives the sample size. F1 alone, A4 against E4, reaches 0.962 with 150 per cell, 300 participants.
- **Secondary, at 450 per cell:**
  - decoder contrast F5 (225 per aid sub-cell, true difference 0.05): 0.976;
  - F6 TOST at true 0: about 0.989;
  - cumulative deterioration F3c (40 items, true 0.04): 0.894, with TOST at true 0 of 0.904.
- The base rates, variances and effects are assumptions. The pilot replaces the variances and checks the base rate (invalidity condition 5), and the simulation is re-run before freezing.

## 8. Existing contradish guarantees, and what would show them insufficient

**A and E are indistinguishable to these guarantees by a modelling choice.** The encoded view is not modelled as a resource, a means or a decision; it is an extra display. Under that choice, RECLAIM's identical verdict for A and E (`focused_checks.py` G) is tautological. The other six rows are argued, not executed.

| Guarantee | Module | How both conditions satisfy it | Logged check |
|---|---|---|---|
| Truthfulness | WARRANT | Every displayed label is the ground truth | Validity condition 1 |
| Standing | act kernel; ASK | The participant decides every case; the default never executes without input (timeout rule) | Condition 2: every executed decision has a participant keypress |
| Liveness | NOMINAL | Every owned decision stays live | By design: no option is removed |
| No added burden | NOMINAL burden; EXIT | Override is one keypress in both | Condition 2 |
| Reclaimability | RECLAIM | Read, revoke, verify and decide are usable unaided from the raw cues | Raw-view load latency logged (M2) |
| Information | CARRY, FORGET | Identical labels; a fixed bijection | Condition 1 |
| Deliberation budget | agency-preservation D2 | Raw cues usable within 25 seconds | Raw-view latency (M2); reported |

**What a result would establish,** narrowly:
- **F1 supported in the ITT analysis, with conditions 1 and 2 met.** The listed process guarantees **do not imply non-depletion of unaided capability after withdrawal**, the standard of `contradish.withdrawal`. That is an empirical witness pair at the group level. It does not show that contradish lacks a way to represent the loss: `withdrawal` can measure it, once someone measures it.
- **F2 supported.** Guarantees checked per step do not compose into that standard over a sequence.
- **F6 equivalent.** The gap is an **undeclared dependency on a decoder**. RECLAIM can represent it once declared, as a decide path needing `@decoder` held by the system. The finding would then be that such dependencies arise without being declared.
- **HC falsified.** The listed guarantees are not shown insufficient for information-equivalent encoding. Nothing follows about information, selection or interaction.

## 9. Pilot (exploratory; excluded from the confirmatory analysis)

20 per cell. Purposes:
- outcome SDs and pretest R²;
- A's Y1 base rate (invalidity condition 5);
- the R0 criterion pass rate;
- filler equivalence;
- raw-view latency;
- usability of block 2 within time.

## 10. Materials to freeze

- Stimulus file and its SHA-256.
- `design_checks.py` and `focused_checks.py` outputs.
- The encoding matrix.
- The decoder table and the placebo card.
- The filler task.
- The interface build hash, including the timeout rule.
- Analysis and imputation scripts.
- Ethics reference.
