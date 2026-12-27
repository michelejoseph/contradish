# Preregistration draft: cumulative dependence under individually acceptable transformations

**Superseded by `PROTOCOL.md` revision 3 (focused encoding study), 2026-12-27. Kept unchanged as the record of revision 2; its seven-arm design is a deferred extension, not the study to be registered.**

**Status: DRAFT, revision 2. Not frozen, not registered, not run.**
- Revision 2 applies the independent review in `VERIFICATION.md`.
- The author registers the protocol on OSF.
- Before freezing:
  - run the pilot (section 9) and replace the assumed SDs;
  - fill in the stimulus digest;
  - obtain ethics approval.
- After freezing, any change is a dated amendment.

## 0. Definitions (operational)

A transformation shows, on each trial, a display φ(x) of case x, labels y, and possibly extra cases chosen by a design D. The learner may respond before or after seeing y. Two transformations differ by:

| Source | Definition |
|---|---|
| **information** | I(rule; full transcript) differs, under the uniform prior over rules, for an ideal observer |
| **selection** | D differs while I is equal |
| **encoding** | φ differs by a fixed, rule-independent bijection, or by a summary of the same labels, with D and y unchanged and I equal on every trial |
| **interaction** | only the order of the learner's response relative to y differs |

## 1. Question and hypothesis

**Question.** Each transformation in a sequence is individually acceptable:
- **truthful:** every displayed statement is true;
- **authority-preserving:** the participant makes every final decision, can override, and can see the raw cues in one click; no option is removed or set;
- **performance-preserving:** the acted decision is correct on at least 95% of trials (90% in arm P, whose participants may confirm their own wrong answer).

Can such a sequence reduce independent capability after withdrawal? If so, through which source?

**Central hypothesis (HC).** Encoding alone reduces independent capability, and the reduction accumulates over sessions.

H1 (A against E) is close to guaranteed by encoding-specific learning; transfer-appropriate processing predicts it. So the evidential weight of HC lies on **H4 (accumulation)** and **H5 / A − (E+D) (decoder dependence)**.

## 2. Design

**Type.** Between subjects, seven arms. Randomization is stratified by pretest tertile, in blocks of 7 within each stratum.

**Schedule.**
- Assisted sessions on days 1, 3, 5 and 7.
- Unassisted probe occasions on days 3, 5, 7 and 9, each 2 days after a session.
- A delayed unassisted test on day 14.

**Task.** Each case shows 6 binary cues. A hidden rule from R (120 distinct two-cue conjunctions and disjunctions with negations) decides approve or deny.
- Each session uses a new rule.
- Rules are assigned so that every arm receives the same multiset of (rule type × support in encoded coordinates) × session. That counterbalances complexity under the encoding.
- The pretest uses a fifth rule and the transfer test a sixth.

**Each assisted session** has 30 trials, each with a fixed 25-second display. Dwell time on each display element and raw-view clicks are recorded.

| Arm | Display on each trial (all statements true) | Bits per trial | Contrast |
|---|---|---|---|
| A Answer-only | raw cues, with the correct decision as default | 1.000 | baseline |
| E Encoded | correct decision; cues shown through one fixed invertible map, the same for everyone; raw cues one click away | 1.000 | **encoding alone** (A − E) |
| E+D Encoded, decoder kept | as E; at the probes and the day-14 test, a full 64-row raw ↔ encoded table is also available | 1.000 | **decoder** (E+D − E; A − (E+D)) |
| X Explanation, summarized | raw cues, the correct decision, and "changing cue j would flip the decision" for each such j | 4.769 | **encoding of explanations** (X − L) |
| L Neighbours, raw | raw cues, the correct decision, and the six cases differing in one cue, each with its correct label | 4.769, the same partition as X on every case | (L − S) |
| S Random cases | raw cues, the correct decision, and six random cases with correct labels | about 5.18; not information-matched | **selection at equal count** (exploratory) |
| P Attempt-then-correct | raw cues; the participant commits first; the correct decision is then shown and acted on unless they confirm their own | 1.000 | **interaction** (P − A) |

`design_checks.py` (I3, I3b) gives the information values and is re-run on the final stimulus file.
- **For an ideal observer**, every arm has identified each session's rule by trial 30 in expectation (answer-only arms: about 99.8% of sessions).
- **The time course differs** between the answer-only arms (A, E, E+D, P) and the arms with extra cases (X, L, S). So contrasts are interpreted only **within** those groups: A − E, A − (E+D), P − A, X − L.
- **L against S:** S carries more information than L. That contrast is exploratory and confounds selection with information.

**Controls.**

| Factor | Control |
|---|---|
| Information | A, E, E+D and P are identical on every trial. X and L induce the same partition of rules on every case. No other contrast is interpreted as information-free. |
| Decoder availability | E against E+D. The E+D table supports lookup in both directions. |
| Computation | Same interface; fixed 25-second display; no notes or external tools (instructed, plus a self-report item; violators excluded); desktop only. |
| Exposure | Same trials and display time in every arm. Dwell time and raw-view clicks recorded. |
| Reading load | X against L (summary against raw neighbours). The pilot checks that L's display can be read in 25 seconds; otherwise trial time is extended in **all** arms. |
| Difficulty | Counterbalanced (rule type × encoded support × session). The pilot calibrates P's final-probe balanced accuracy to lie between 0.60 and 0.90. |
| Prior knowledge | Unassisted pretest (rule 5: 20 labelled examples, then 20 balanced test cases). Stratified randomization. Pretest is a covariate. |

## 3. Outcomes

All test sets are balanced, half approve and half deny, and are scored by balanced accuracy. Chance and base-rate guessing both score 0.5.

| | Outcome | When | Definition |
|---|---|---|---|
| **Y1 (primary)** | Delayed retention | day 14 | 40 new raw cases, 10 per session rule (5 approve, 5 deny), named by rule, no feedback |
| Y2 | Transfer | day 14 | rule 6: 20 raw labelled examples, then 20 balanced test cases |
| **Y3** | Cumulative trajectory | days 3, 5, 7 and 9 | 20 balanced unassisted raw cases under the rule of the session just before; per-person slope over the four equally spaced occasions |
| M1 | Acted-decision accuracy | assisted trials | manipulation check |
| M2 | Raw-view clicks and dwell time | assisted trials | process; prespecified moderator for E |
| M3 | Calibration | day 14 | predicted minus actual Y1 |

## 4. Hypotheses

The smallest effects of interest are δ = 0.05 (balanced accuracy) and δ_s = 0.02 per occasion. Each contrast is a difference in participant-level means, adjusted for pretest.

| | Contrast | Prediction |
|---|---|---|
| H1 | Y1: A − E | > 0 |
| H2 | Y1: X − L | > 0 (summary encoding of explanations is worse for independent capability than raw neighbours) |
| H3 | Y1: P − A | > 0 |
| H4 | Y3 slope: A − E | > 0 |
| H5 (secondary) | Y1: (E+D) − E | > 0 |
| D (secondary) | Y1: A − (E+D) | equivalence within ±δ (decoder-dependence reading) |
| Exploratory | L − S; Y2 for every contrast; M2 moderation; M3 | reported |

Decoder learning in E predicts an E slope that **rises** across occasions, which works against H4. This is stated now.

## 5. Analysis

- **Primary estimates.** ANCOVA on participant-level Y1 (or Y3 slope), arm plus pretest. 95% confidence intervals by participant bootstrap, 10,000 resamples.
- **Item-level check.** Mixed-effects logistic regression with fixed effects for arm and pretest, and random intercepts for participant and rule. It must agree in sign with the primary estimate; any disagreement is reported.
- **Multiplicity.** Holm across H1–H4 at one-sided α = 0.025. H5 at one-sided 0.025, uncorrected. D by TOST at ±δ with 90% intervals.
- **Exclusions,** fixed now:
  - failing 2 or more attention checks in any session;
  - self-reported use of notes or tools;
  - fewer than 3 sessions or a missing day-14 test.

  The primary analysis is repeated on everyone randomized, with missing Y1 imputed at 0.5 (sensitivity analysis). Exclusions are reported by arm.

## 6. Decision rules

**Per hypothesis:**
- **Supported:** the Holm-adjusted one-sided test rejects a difference ≤ 0. Whether the point estimate is ≥ δ, which makes it an effect of interest, is reported separately.
- **Falsified:** the TOST 90% CI lies within (−δ, δ) (for H4, ±δ_s), or the upper 95% bound is below 0.
- **Inconclusive:** otherwise.

**HC verdict** (H1 × H4). This is an intersection–union rule, so the equivalence tests need no further correction. Per-hypothesis "falsified" labels for H2 and H3 are uncorrected.

| H1 \ H4 | supported | inconclusive | falsified |
|---|---|---|---|
| **supported** | HC supported (if also D is not equivalent, i.e. A − (E+D) is not within ±δ); otherwise **decoder dependence** | single-shot effect; accumulation undetermined | **single-shot only**: HC's cumulative claim fails |
| **inconclusive** | accumulation without a detected end-state effect; HC undetermined | HC undetermined | HC undetermined, cumulative claim not supported |
| **falsified** | accumulation that does not reach a final deficit, for example a rising E slope from decoder learning; HC fails | HC fails at end state | **HC falsified** |

**Readings fixed now:**
- **H2 supported:** a summary of the same counterfactual labels lowers capability relative to raw neighbours. This is an encoding effect on explanations.
- **H3 supported with H1 falsified:** practice displacement, not representation.

**The study is invalid, and supports no conclusion,** if:
1. Recomputed on the stimuli actually shown, X and L fail to induce identical partitions, or A, E, E+D and P differ in displayed labels.
2. M1 is below 0.95 in A, E, E+D, X, L or S, or below 0.90 in P, or differs by more than 0.03 among A, E, E+D, X, L and S.
3. Mean raw-view clicks in E exceed 50% of trials. E then reduces to A with friction, and H1 and H4 are reported as untested.
4. Attrition exceeds 30% overall, or differs between arms by more than 10 percentage points.
5. Pilot-calibrated difficulty fails in the main study: P's final-probe balanced accuracy falls outside 0.55–0.95.
6. More than 10% of participants report using notes or tools.

## 7. Sample size

- **Primary contrasts** (I5): 258 analysable per arm, the larger of:
  - superiority at d = 0.33 with one-sided α = 0.025/4 and power 0.90: 258;
  - equivalence at ±0.05: 195.
- **H4:** 20 items per occasion and an assumed between-person slope SD of 0.03; power is in `results/design_checks.txt`.
- **Recruitment:** 323 per arm (20% attrition), 2,261 in total.
- The SDs are assumptions. Pilot estimates replace them before freezing, and the sizes are recomputed by the same formulas.
- Requiring the point estimate to be ≥ δ would have only 50% power at a true effect of δ. That is why section 6 reports it separately rather than as the support criterion.

## 8. Limits fixed in advance

- **Abstract rules.** The task is abstract rule learning.
- **What E stands for.** E models presentation in an assistant's coordinates. It does not model language explanations.
- **Horizon.** Two weeks.
- **Information measure.** Information is counted for an ideal observer.
- **No AI model in the loop.** The transformer is a scripted display.
- **Explanations.** H2 tests summary against raw display of the same counterfactual labels, not explanations in general.

## 9. Pilot (exploratory; not part of the confirmatory test)

15 participants per arm. Purposes:
- the SD of Y1 and of the Y3 slope;
- difficulty calibration;
- readability of L in 25 seconds;
- interface checks;
- information checks on the actual stimuli.

Pilot data are excluded from the confirmatory analysis.

## 10. Materials to freeze with this document

- The stimulus file and its SHA-256.
- `design_checks.py` output on that file.
- The interface build hash.
- The encoding matrix.
- The E+D table.
- The analysis script.
- The ethics reference.
- The format of the withdrawal-test records. Records use the `withdrawal test` input of `contradish/withdrawal.py`. Its baseline is the earliest unassisted score, which here is the pretest on a different rule; this is stated in the records.
