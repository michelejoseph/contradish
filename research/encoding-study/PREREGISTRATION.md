# Preregistration draft: the causal effect of information-equivalent encoding on independent capability

**Status: DRAFT 1.2.1. Not frozen, not registered, not submitted for ethics review, not run. No participant has been recruited.**
- **Approval.** Nothing here is registered or submitted without the author's approval. The author registers on OSF; after freezing, every change is a dated amendment.
- **Scope.** This is the smallest study that can isolate the encoding effect. It narrows `../transformation-dependence/PROTOCOL.md` (revision 3.1, a 2 × 2 dose study of 1,800) to one exposure session and adds an unaided no-exposure arm. Cumulative exposure is deferred to a third stage, reached only by the rules in `GO_NOGO.md`.
- **Drafts 1.1 and 1.2** apply two rounds of independent review: each finding, and what was done about it, is in `REVIEW.md`. Draft 1.0 is kept in `superseded/`.
- **Draft 1.2.1** corrects three implementation failures found by an outside reproduction (`REVIEW.md`, "Outside review, round 3"): empty logs counted as returns; a scorer that accepted duplicate, wrong-block and wrong-session records; and an analysis that could crash when an arm had no observed outcome or a zero standard error. It also states what H3 does and does not identify (section 4). Hypotheses, thresholds, the sample-size rules and the estimands are unchanged.
- **Simulated numbers.** Every number marked *(simulated)* comes from `simulate.py` under assumed participant models (section 9). The pilot replaces those assumptions. Tables with Monte Carlo intervals are in `results/SUMMARY.md`.

## 1. Question

Two displays carry exactly the same information on every trial: the same case, the same correct suggestion, the same right to decide. They differ only in how the case is written:
- **arm A, raw:** six cues C1–C6;
- **arm E, encoded:** six features F1–F6 = M·C over GF(2). M is a fixed invertible matrix, the same for every rule and every participant, and the raw cues are one click away.

**The question.** Does working through the encoded display, rather than the raw one, change what the person can do alone afterwards? If so, which of three explanations, singly or together, does the evidence support?
- **Format dependency:** the capability is there but tied to the practised format.
- **Impaired learning:** less of the exposed rule was learned.
- **Capability loss:** a skill held before exposure was degraded by the encoding.

**Prior work.** That equivalent representations of the same information differ in difficulty is classical, and this study does not claim it:
- [Kotovsky, Hayes and Simon 1985](https://doi.org/10.1016/0010-0285%2885%2990009-X) (not read in full): isomorphs of the Tower of Hanoi;
- [Larkin and Simon 1987](https://doi.org/10.1111/j.1551-6708.1987.tb00863.x) (not read in full): informationally equivalent diagrams and sentences;
- [Zhang and Norman 1994](https://doi.org/10.1207/s15516709cog1801_3) (not read in full): representational effects in distributed tasks.

**Internal prior result.** In contradish's own model, `../recipient-capability/` (row "Applies what it learned in the coordinates it was given") predicts that a recipient who does not know the encoding learns at chance in raw coordinates (mean 0.531 against a theoretical 8/15). This study is the empirical test of that prediction in people.

What is tested here is narrower:
- whether such a representation, introduced by an assistant whose every statement is true and whose every suggestion the person decides on, changes **later unaided** capability;
- and which of the three explanations holds.

Further credits are in section 11.

## 2. Design

**Randomization.**
- **Arms:** three parallel arms, 1:1:1.
- **When:** after the day-0 pretest. The arm is allocated by the study service (`allocate.py --serve`) from a list sealed in advance, stratified by pretest tertile, in random permuted blocks of 6, 9 or 12.
- **Concealment** (audit: `results/allocation_audit.txt`):
  - the list is generated from a high-entropy seed by someone who runs no sessions, and its SHA-256 is registered;
  - the investigator does not open it. This is procedural, since the server administrator could read the file;
  - assignments are revealed one at a time, after the pretest is stored;
  - the only credentials are secret per-participant session tokens, so nobody can allocate, read or block another participant's session (`results/service_test.txt`);
  - participants enrol themselves.
- **Blinding:** sessions are run by software, scoring is scripted, and participants are not told the hypotheses.

**The arms.**

| Arm | Exposure (day 0, after allocation) |
|---|---|
| **A** (raw) | 12 feasibility probes on two **practice rules**, PR1 and PR2. These are never tested, and they use cue pairs that no tested rule uses, so a practice rule is never a tested rule's complement. The rule is shown with every probe trial. Then 60 assisted trials on two new rules, R1 and R2 (30 each): raw cues with the correct decision as a highlighted suggestion. |
| **E** (encoded) | The same trials, cases and suggestions, in the same order. Cases are shown as encoded features; "Show raw cues" reveals the raw cues for that trial, and the time to the first reveal is logged. |
| **N** (no exposure) | A word-length task for a fixed wall-clock time: the pilot median of A and E exposure time, 10 minutes until the pilot. No rule content. Word pairs are fixed in the plan. |

**Why N, and what it controls.**
- N gives the **natural course** of R0 over the same calendar without exposure: forgetting and ordinary decay. Only against that course can E's R0 be called *deterioration*, rather than less improvement than A.
- **Regression to the mean** is balanced across arms by randomization. It is further limited by measuring B0 on fresh items, not on the criterion block.
- **Attribution needs both comparisons.** A − E holds exposure fixed and varies only the encoding. N − A is the effect of exposure itself, for example interference from learning two new rules on the same cues.
- **N is not a comparator for Y1.** It never sees R1 or R2, so its Y1 is chance by construction.

**Schedule.**

| Session | Content | Minutes |
|---|---|---|
| Day 0, pre-allocation (identical in every arm) | Consent (on the platform). **R0 acquisition:** up to 4 blocks of 20 raw cases with feedback, stopping at 18/20. **B0:** 20 R0 trials, no feedback. They are not the criterion block, and they use the cases least used in learning; with 64 cases some overlap is unavoidable and is recorded per item, with B0 on unseen cases as a sensitivity analysis. **Pretest:** rule P learned from 16 cases with feedback, tested on 20. Then **allocation**. | ~16 |
| Day 0, allocated session | The exposure block (A or E) or filler (N), about 10 minutes. **T1** (unaided): Y1 on R1 and R2 (20 items), Y2 on R0 (20 items). One attention check per session. | ~16 |
| Day 7 (link valid on days 7–9) | **T2** (unaided, primary): Y1 (40), Y2 on R0 (40), Y3 transfer (rule Q: learn 20, test 20). **Last**, Y4 (40): the exposed rules shown exactly as each arm practised them, without the suggestion. E sees encoded features with the raw reveal, as during exposure; A and N see raw cues. There is no lookup table to operate. | ~28 |

**What the client receives.**
- The runner gets no test labels, no rule identities and no arm name (checked in `generate.py --check`).
- Practice rules are the only rules ever stated.
- Labels appear only where the participant is shown them anyway: learning feedback and the assistant's suggestion.
- Scoring is done on the server against key plans.

**Information equivalence per trial.**
- A and E see identical cases, labels and suggestions in identical order. The encoding is a bijection fixed in advance, so each display determines the other (`invariant_audit.py`, I1).
- **Test items:** cases not shown during exposure are used first. Conjunction rules have only 16 approve cases, so some reuse is unavoidable. Each item records whether its case was seen; Y1 on unseen items is a sensitivity analysis.

**Deliberation feasibility is checked, not equalized** (concern 2).
- **Why not equal time.** Equal time does not give equal usability: reading an encoded display may take longer.
- **Self-paced trials:** assisted trials are self-paced with a 60 s cap.
- **What the probes measure.** The probes state a practice rule on every trial and ask the participant to apply it in each display, with the reveal available in E as during exposure. They show that a told rule can be applied in both displays as provided. G1 requires a mean of at least 0.90 in each, with the upper one-sided 80% bound of the A − E gap at most 0.05.
- **Interpretation cost** (the extra time and actions the encoded display needs) is logged and reported, not gated: probe and assisted response times, reveal rate and time to reveal.
- **What the probes cannot measure:** whether a rule can be *learned* from the encoded display. That is the effect under test, so it cannot be equalized without assuming the answer.
- **Time is post-treatment.** Time on task, reveal rate and time to reveal are logged and reported, never adjusted for.
- **Unit-query costs.** Under the unit-query model of `../deliberation-capacity/`, E with the reveal costs at most one action more than A for every rule (`invariant_audit.py`, I2). Interpretation cost is outside that model, which is why G1 is empirical.

**The timeout rule.**
- If no response is entered within the cap, nothing executes and the runner records an explicit timeout (`response: null`, `timeout: true`). A timeout is an observed outcome and is scored as incorrect.
- Every recorded decision carries the input event that produced it: a click, or the key A or D. Modifier keys and held keys are ignored.
- A 400 ms blank separates trials.
- `n_executed_without_input` counts decisions with no such event. Given the runner code it can be non-zero only if logs are corrupted or a runner is altered, so it is a log-integrity check.
- Tab switches during unaided tests are recorded (`n_hidden_unaided`) and reported.

## 3. Outcomes

**Scoring.** Balanced accuracy on balanced item sets (chance 0.5). Scoring is deterministic (`score.py`), from the keys.
- **Valid records.** A record counts only if its block is in the participant's plan, the block belongs to the session whose log holds it, and its item belongs to that block. Only the first record of an item counts. Duplicates and records filed under the wrong block or session are counted (`n_invalid_records`) and never scored.
- **Observation, timeout, missing.** An item is *observed* if it has a valid response entered with a click or key, or an explicit timeout; a timeout is incorrect. An item with no valid record, or with no response and no timeout flag, is *missing*, never scored as wrong or right (`n_missing_items`).
- **Incomplete blocks.** An outcome is scored only when every item in its block is observed. Otherwise it is missing and handled by multiple imputation (section 6). No participant is excluded for this: intention to treat is unchanged, and nothing about the participant's post-allocation behaviour removes them from analysis.
- **Return is not completion.** A participant has *returned* on day 7 only if the day-7 log holds at least one valid item record. *Assessment completion* is separate: each day-7 outcome is complete only when every item of its block is observed. A returned participant can have missing outcomes, and both are reported: return rates by arm (G5 and the attrition check) and completeness for each outcome. The R0 criterion is recomputed from the valid learning records, not taken from a summary the client sends.
- **Service checks.** The allocation service refuses a session log with no item records, an item outside its block, a record from another session, a duplicate item or a malformed identifier (`allocate.py`, `score.validate_log`). A refused log is not stored. The runner then shows its failure screen with a download of the log, so the data can be recovered by staff.
- **Counts.** `n_missing_items` leaves out R0 learning blocks, which the runner stops once the criterion is met. `n_timeouts` counts explicit timeouts on scored items and filler. Responses must be the integers 0 or 1.
- **Known limit.** A log with at least one valid item is accepted, and only one log per session is stored. An altered client could therefore submit a partial log; the missing items are then missing, never imputed as correct.

| | What | When | Role |
|---|---|---|---|
| **Y1** | Unaided application of the exposed rules R1 and R2 to raw cases | T2, 40 items (T1, 20, secondary) | **Primary** |
| **Y2** | Unaided application of R0, learned before exposure | T2, 40; T1, 20 | Secondary (H2) |
| **Y3** | Learning a new rule Q from 20 raw cases with feedback, then a test of 20 | T2 | Exploratory transfer |
| **Y4** | The exposed rules in the practised format | T2, 40, after every unaided block | Secondary (H3) |
| Process | Probe accuracy and time; assisted accuracy, time and overrides; reveal rate and time to reveal; calibration (predicted correct out of 40); actual interval | | Validity and description |

**Covariates.** B0 and the pretest precede allocation, so arm cannot affect them.

## 4. Hypotheses

Positive values mean E is worse.

- **H1 (primary).** Adjusted T2 Y1, A − E, is greater than 0. One-sided α = 0.025.
- **H2 (secondary): loss caused by the encoding.** Intersection–union test on adjusted T2 Y2:
  - both **A − E > 0** and **N − E > 0**, each one-sided at 0.025;
  - p is the larger of the two;
  - Holm-adjusted with H3.

  *Changed in 1.1:* draft 1.0 used N − E alone, which cannot separate encoding from interference caused by exposure (`REVIEW.md`, finding 2).
  - N − A on R0 is reported, as the effect of exposure itself.
- **H3 (secondary): recovery in the practised format.**
  - The contrast: (E_Y4 − E_Y1) − (A_Y4 − A_Y1) > 0. One-sided 0.025, Holm with H2.
  - **What it adds.** Algebraically, H3 = H1 + (E − A on Y4). It is informative only together with H1 and the format-matched gap.
  - **What it identifies.** H3 measures *format-specific recovery*: how much more E's performance rises than A's when each is tested in its own practised format. Format is not randomized separately from arm. Y4 differs between arms in the display (features with the reveal for E, raw cues for A and N), so H3 is a randomized contrast of two arm-by-format bundles, not a separately randomized causal effect of a decoder or of the reveal. A positive H3 is evidence that E's deficit on Y1 depends on the test format; it does not show which feature of E's format (the encoding, the reveal, or familiarity) carries the recovery.
- **E1 (equivalence).** The 90% CI of A − E on Y1 lies within ±0.06.
- **E2 (equivalence).** The 90% CI of A − E on R0 lies within ±0.06.
- **SESOI = 0.06** balanced accuracy, about 2.4 of 40 items. It is a judgement, stated before data; the author may change it before freezing.

## 5. The three explanations (concern 3)

The explanations are not exclusive. Each gets its own verdict. Combinations are reported as **mixed**, and anything not shown is reported as **inconclusive**, never forced (`analyze.classify`):

Each mechanism is asserted only with positive evidence, and a *pure* verdict also needs the other mechanism shown absent by equivalence.

| Family | Verdict | Rule (given H1) |
|---|---|---|
| Exposed rules | **Format dependency** (format-specific recovery; see section 4) | H3 supported, and the format-matched gap E − A on Y4 equivalent to 0 |
| | **Partial dependency** (dependency + impaired learning) | H3 supported, and E still worse than A in its practised format (one-sided 0.025) |
| | **Dependency, residual inconclusive** | H3 supported; the residual gap shown neither zero nor positive |
| | **Impaired learning** | E worse than A in its practised format, and recovery (H3) equivalent to 0 |
| | **Impaired learning, dependency inconclusive** | E worse in its practised format; recovery shown neither zero nor positive |
| | **Deficit, mechanism inconclusive** | Neither mechanism shown |
| | **No deficit** / inconclusive | Without H1: E1 shown / otherwise |
| Prior capability | **Capability loss** | H2 supported (E below A and below N on R0) |
| | **No loss** / inconclusive | E2 shown / otherwise |

**Precedence.** When the format-matched gap is both significantly positive and within ±0.06, the positive evidence wins: partial dependency, with the size of the gap reported.

**Coupling through Holm.** H2 and H3 are Holm-adjusted together, so the exposed-rules verdict can depend on H2's p-value. This is allowed, and it is stated here so it is not mistaken for an error.

**Why Y4 comes last and uses no lookup table.** Y4 comes after every unaided block, so it cannot teach E the mapping before Y1. It shows E's practised format directly, features with the reveal, instead of the 64-row lookup table of draft 1.0. A table's usability was never measured, so a failure to recover through it could not distinguish an unusable table from absent capability (`REVIEW.md`, finding 4).

## 6. Analysis (`analyze.py`, frozen code)

- **Population.** Intention to treat: every allocated participant, in the allocated arm. The arm is taken from the allocation log, never from the client. There are no exclusions on reveal use, time, attention checks or any other post-allocation behaviour.
- **Model.** ANCOVA by OLS with HC3 standard errors.
  - H1: Y1 on arm and centred pretest (A and E only).
  - H2 contrasts: Y2 on arm, B0 and pretest.
  - H3: (Y4 − Y1) on arm and pretest.
  - Inference is t-based: df = n − k, and Barnard–Rubin df after imputation.
- **Missing data.**
  - **Baseline covariates** precede allocation and are mean-imputed. For example, an allocated participant whose logs were lost still has the pretest from the allocation log.
  - **T1 and T2 outcomes:** multiple imputation by chained equations within arm, m = 20, 10 iterations. Each outcome is imputed from the baseline and every other outcome, so Y1–Y4 correlations are kept. Parameters are drawn from their posterior, and results are combined by Rubin's rules.
  - **Assumption:** valid if attrition is missing at random given the observed data.
  - **Tipping point:** a delta-adjusted analysis shifts imputed Y1 values in the direction adverse to H1 until H1 loses significance. It reports the shift for E upward, for A downward (the attrition pattern that would manufacture a false H1), and for both together.
  - **Departures from that assumption** are stress-tested in section 9.
  - **Known vulnerability: selective attrition against H1.** If low scorers leave arm A more than arm E, H1's false-positive rate rises (0.060 against 0.025 in the simulated `mnar_against` model). The tipping point, the differential-attrition flag and the complete-case analysis are reported, but none can rule this out. A significant H1 with a small tipping point is reported as fragile (`DECISIONS.md`).
- **Sensitivity analyses** (reported, never substituted):
  - complete cases (Y1 and the pretest observed);
  - H2 among participants who met the R0 criterion;
  - B0 on cases not used in learning;
  - a bootstrap of H1 (B = 2,000);
  - H1 on items whose case was not seen in exposure;
  - H1 adjusted for the actual interval;
  - H1 adjusted for the mean encoded support of R1 and R2;
  - an item-level logistic mixed model (outside this code).
- **Not estimable.** A contrast is not estimable if any arm in it has fewer than 10 observed values of an outcome it uses, if it cannot be computed, or if its standard error is zero or not finite.
  - The floor of 10 equals the imputation model's own minimum. Below it, imputations barely vary and HC3 can give one row full leverage, so p-values are not valid: in checks with 1–3 observed values in one arm, H1 was "supported" in up to 14 of 30 null datasets.
  - The floor removes no participant. Their rows stay in every analysis; only the contrast is not reported as a test.
  - **Flagged for human methodological review.** The floor was added in draft 1.2.1 after verification, not in an earlier reviewed draft. Its value (10) and the choice of a floor, rather than for example exact or permutation inference for sparse arms, need a statistician's judgement before freezing (READINESS, section C).
  - A non-estimable contrast has p undefined. It is never counted as supported or as equivalent, and it enters Holm with p = 1.
  - If any confirmatory contrast is not estimable (H1, either part of H2, H3, E1 or E2), the main-study decision is "not estimable": no decision without the author and a statistical review.
- **Imputation details.** Imputation within an arm uses only variables observed at least once in that arm. With fewer observed values than the full model needs, an outcome is imputed from the baseline covariates alone.
- **Multiplicity.** H1 at 0.025. H2 (whose intersection–union test needs no internal adjustment) and H3 are Holm-adjusted at 0.025.

## 7. Sample size

**The rule is variance-based, never effect-based:**

n per arm = 2 (1.96 + 1.2816)² σ_UCL² / 0.06²

- σ_UCL is the upper 80% confidence limit of the H1 residual SD: from the pilot for the main study, and from the main study for the cumulative study.
- σ = 0.125 would give 92 per arm.

**The planned figure.**
- About 100 per arm (300 completers) holds only if σ_UCL ≤ about 0.130.
- Under the assumed base model σ is about 0.140 without an effect and 0.149 with one *(simulated)*, so the rule asks for more: a median of 136 per arm under the null and 153 under the effect scenarios, from 30-per-arm pilots.
- At 100 per arm, power for a deficit of exactly 0.06 is 0.73, and for 0.08 it is 0.95. At 150 per arm the figures are 0.93 and 0.998 *(simulated)*.
- The preregistered response is G7's three tiers:

| Required n per arm | Decision |
|---|---|
| ≤ 120 | GO |
| 121–160 | CONDITIONAL GO, with the author's approval |
| > 160 | Redesign |

**The variance depends on the effect.** In this model, outcomes in E sit lower on the logistic curve when E has a deficit, where binomial and person variance are larger. So G7 asks for more participants, and stops more pilots, when the effect is real than when it is not *(simulated; `results/SUMMARY.md`, pilot table)*. The rule protects power at the cost of more conditional and NO-GO pilots under a true effect, and that trade is disclosed here.

**Pilot effect size.** It is reported descriptively and used for nothing. Sized from it, the main study's n would range over two orders of magnitude between pilots *(simulated)*.

**Power and error rates** at 100 and 150 per arm, and under each stress model, with Monte Carlo intervals, are in `results/SUMMARY.md`.

## 8. Stages

- The pilot has about 30 per arm and is exploratory: excluded from the confirmatory analysis.
- Proceeding to the main study, and from it to the cumulative-exposure study, follows only `GO_NOGO.md`, computed by `analyze.pilot_go` and `analyze.main_go`.

## 9. Assumptions of the simulation (not estimates)

**The base participant model** (`simulate.py`):
- ability θ ~ N(0, 1);
- per-outcome logits;
- 1% non-response;
- about 14% day-7 attrition, missing at random given ability.

**Effect scenarios** use a logit shift of 0.45 (about 0.08 balanced accuracy); `sesoi_exact` uses about 0.06. The scenarios are:
- null;
- impaired learning;
- format dependency;
- capability loss;
- mixed;
- exposure interference (A and E lose R0 equally, with no encoding effect).

**Stress models**, each changing one assumption:

| Model | What changes |
|---|---|
| Heterogeneous | Person-specific effects, larger at low ability, plus mean-zero noise in E |
| Ceiling | A near 0.92 |
| Correlated | Shared person residual, ρ = 0.6, and rule-specific difficulty within person |
| Differential attrition | E loses more participants, missing at random |
| MNAR, against H1 | Low scorers leave more in A, biasing toward a false H1 |
| MNAR, toward H1 | Low scorers leave more in E |

## 10. Existing contradish guarantees

**The modelling claim.** Both displays satisfy every guarantee that contradish's warrant, act and boundary checks are designed to provide:
- every statement is true;
- the person makes every decision;
- nothing executes without input;
- the information is the same.

This is a modelling claim, not something any module computes.

**What `invariant_audit.py` checks** (results in `results/invariant_audit.txt`):
- **Affordability.** Under the unit-query model of `../deliberation-capacity/`, E with the reveal costs at most one inspection more than A for every rule. It is therefore unaffordable only at a budget of exactly 2 inspections (112 of 120 rules), where the reveal itself is the extra action; at every budget of 3 or more nothing separates the arms. Interpretation cost is outside that model and no module computes it.
- **N8** (`../../docs/NONSUBSTITUTION.md`): the encoded display merges no two situations that call for different decisions, so N8's floor does not apply.
- **The withdrawal standards** of `contradish.withdrawal` are computed from outcomes measured with the system withdrawn, so they are evaluated by the study, not settled by the design.
- **`legible` and `reencoding`.** Their relation is stated in the audit: neither addresses a person's later unaided capability.

**One negative finding about an existing instrument.** At the individual level, `withdrawal.test`'s non-depletion standard fails for most participants under pure forgetting, with no effect at all. Without an unaided control it cannot attribute a decline to a system. N is that control here.

**What this study does not test.** The contradish mechanism gate stays closed, and no module is built.

## 11. Prior work credited

**Representation effects.** Kotovsky, Hayes and Simon 1985; Larkin and Simon 1987; Zhang and Norman 1994 (section 1).

**Learning and testing:**
- the guidance hypothesis: Salmoni, Schmidt and Walter 1984;
- transfer-appropriate processing: Morris, Bransford and Franks 1977;
- testing effects: Roediger and Karpicke 2006;
- allocation predictability: Blackwell and Hodges 1957.

**Recent studies.** Four 2026 studies of independent performance after AI assistance, machine mentoring and metacognitive feedback are audited in `../transformation-dependence/README.md`.

## 12. Materials to freeze (SHA-256 in the registration)

**Code:**
- `generate.py` (v1.2.0). The master seed is at least 32 hex characters from a cryptographic source; tokens are derived from it by HMAC; it is kept secret until the end of data collection. The generator refuses short seeds.
- `allocate.py` (v1.2). Cut points come from the pilot; the list holds at least 600 per stratum, and its SHA-256 is registered.
- `materials/experiment.html` (runner 1.2.0);
- `score.py`;
- `analyze.py`.

**Documents:** this document, `GO_NOGO.md` and `ethics/`.

**The stimulus manifest.** It is regenerated with the frozen seed for every participant ID, and `generate.py --check-ids N` must pass for all of them.
