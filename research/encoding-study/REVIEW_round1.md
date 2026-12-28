# Independent review, round 1 (verbatim)

> Written by a separate reviewing agent that did not build the package, against draft 1.0. Kept unchanged. Its scratch checks were in /tmp and are not part of the package; the responses and what changed are in `REVIEW.md`.


Scope: `/home/claude/contradish/research/encoding-study/`. Nothing in the folder was edited, and nothing was run, recruited, registered or submitted. The operating-characteristics jobs were not rerun. Every check was run from the study folder with `python3 -I` and took under 2 minutes. My check scripts are in `/tmp/rv/` (`check_plans.py`, `check_stats.py`, `check_itt.py`, `check_scen.py`).

State of `results/`: `oc_main_n100.json` and `oc_main_n150.json` do not exist, `oc_main_n100.log` is empty (0 bytes), and no `simulate.py` process is running. So every claim that cites the main-study operating characteristics has nothing behind it at present. `README.md`, which both PREREGISTRATION.md (l.152) and GO_NOGO.md (l.59) cite as the summary, does not exist in this folder.

## Findings

### Critical

**1. The probe trials show participants the exact rules R1 and R2 they are later tested on, before the assisted exposure. This contradicts the preregistration.**
- Where: `generate.py` l.160–163 adds `rule_text` to `d0_probe_R1` and `d0_probe_R2`. `experiment.html` l.101 shows it ("Apply this rule to each case: <b>${b.rule_text}</b>"). PREREGISTRATION.md l.54 says "No trial in either arm reveals the rule".
- Evidence (`check_plans.py`): `probe blocks that display the exposed rule's text (R1/R2), per A/E plan: 2; example: ['Approve if C1 is OFF OR C4 is OFF.', 'Approve if C3 is ON OR C4 is ON.']`. The block order is probe_R1, assist_R1, probe_R2, assist_R2.
- Consequence:
  - Y1 measures retention of a rule both arms were told verbatim, not learning from the display.
  - The "impaired learning" and "decoder dependency" verdicts lose their meaning, because there is nothing left to induce from the encoded display.
  - The encoding effect is likely shrunk towards 0, which would make a null (E1, then NO-GO) uninterpretable.
- Fix: run the feasibility probes on two separate practice rules that are never tested. Draw them from the remaining 115 rules and exclude them from R0, P, R1, R2 and Q. Then change l.54 so it is true, and add a `generate.py --check` assertion that no `rule_text` of R0, R1, R2 or Q appears in any participant-facing block before debriefing.

**2. "Capability loss" (H2 = N − E on R0) does not separate an encoding effect from an effect of assisted exposure itself, such as retroactive interference from learning R1 and R2 on the same cues. Yet the verdict and the GO rule credit it to the encoding.**
- Where: PREREGISTRATION.md l.83 and l.103, `analyze.py` l.112–117 and l.242–243, `main_go` l.374.
- Evidence (`check_scen.py`, fast layer, 100 per arm, 150 reps): scenario `exposure_interference` has A and E losing equally on R0 (shift −0.45 logit) and **no encoding effect at all**. Result: `H2 supported 0.93, A−E on R0 significant 0.00, GO 0.93`, with classification `no_deficit/capability_loss` 0.69 and `inconclusive/capability_loss` 0.23.
- Consequence: the design would report "capability loss" and trigger the cumulative study about 93% of the time when the encoding does nothing. It may even run the other way: A's exposure uses the same C1–C6 cue space as R0, so A plausibly suffers *more* interference than E.
- Fix: decompose the R0 change into two contrasts:
  - **N − A**: the effect of assisted exposure, separated from forgetting, regression to the mean and decay;
  - **A − E**: the effect of the encoding.
- Make A − E on Y2 the confirmatory H2 for "loss caused by encoding" (Holm with H3), and report N − A as the exposure effect. "Capability loss due to encoding" should then require A − E > 0. Optionally also require N − E > 0, to show that the loss exceeds natural forgetting.
- `simulate.py` needs a scenario like `exposure_interference`. All current scenarios assume A = N on R0 (l.49), which flatters the design.

**3. Allocation after the pretest, concealment and stratification are not implemented in the runner as described.**
- Where: PREREGISTRATION.md l.24; `experiment.html` l.168–172; `allocate.py`, which has an `Allocator` class but nothing calls it.
- The problem:
  - The runner loads **one arm-specific plan file for the whole day**, and that file already holds R0 acquisition, B0 and the pretest. So the arm must be chosen before R0 acquisition, not after the pretest. Nothing in the runner pauses, sends the pretest score to an allocation service, or swaps the plan.
  - Stratifying on the pretest tertile is therefore impossible as built.
  - The plan file is named `P0001_E.json`, carries `"arm": "E"`, and contains every item's `label` and every rule's `text` (l.181 of generate.py). The participant holds the answer key, and both participant and staff can see the arm.
- The simulated pipeline hides this. `simulate.py` l.262 writes `"stratum": None, "pretest": None` into the allocation log, and `null_scored.csv` has an empty stratum column, so allocation is never exercised end to end.
- Fix:
  - Split day 0 into a pre-allocation plan (shared by all arms) and a post-allocation plan.
  - Have the runner POST the pretest result to the allocation service and receive only the post-allocation blocks.
  - Strip `label`, `rule`, `spec` and `text` from anything sent to the browser, and score from a server-side key.
  - Use opaque file names.

### Important

**4. The decoder dependency versus impaired learning verdict depends on whether the 64-row decoder table is usable. That usability is never measured: concern 2 comes back at Y4.**
- Where: `experiment.html` l.43–51 and l.133; PREREGISTRATION.md §5.
- Y4 shows raw cues and a scrollable 64-row text table (`C1+ C2− …` → `F1+ …`). To use what was learned in feature coordinates, a participant has to find their case among 64 rows on every item.
- Evidence (`check_scen.py`, 150 reps): scenario `dependency_costly_decoder` is true dependency (E's Y1 −0.45) where the lookup costs E 80% of the restoration on Y4. It is classified `impaired_learning` 0.75, `deficit_mechanism_inconclusive` 0.13, `decoder_dependency` 0.01.
- Also, H3 adds no information beyond H1 and the aided gap. It is algebraically H1 − (A−E aided), and I verified the identity numerically: `identity H3 = H1 + (E−A aided): -0.0153 -0.0153`.
- Fixes:
  - (a) In Y4 for E, show the encoded features computed for the case (the trained display) next to the raw cues, instead of a lookup table. For A, show the raw display with the placebo card.
  - (b) Add a decoder or aided-display feasibility probe with a stated practice rule, gated like G1.
  - (c) Describe "impaired learning" as "the deficit is not restored by the aid". It is an inference from a failure to restore, and the preregistration should say so.

**5. Concern 2 is gated, not met: "Deliberation feasibility is equalized" is an overstatement, and the probe measures the wrong thing.**
- Where: PREREGISTRATION.md l.57; G1.
- The probe asks whether a person *told the rule in raw-cue terms* can apply it. In E, that reduces to clicking "Show raw cues". It does not measure whether the encoded evidence is usable for *inducing* a rule, which is the deliberation in question.
- The simulated probe accuracy sits near ceiling (0.96), so G1 has little power to detect usability gaps.
- The 60 s cap may bind more often in E. Those trials become non-responses, a dose difference that the preregistration calls "post-treatment" but does not monitor against a threshold.
- Fix:
  - Change the wording to "measured and gated".
  - Add an induction-feasibility check in the pilot: a practice rule learned from 20 trials with feedback in each display, with a preregistered maximum E−A gap.
  - Gate the per-arm share of capped trials, for example E − A ≤ 5 points.
  - Report time on task by arm against a preregistered threshold.

**6. N's filler is not matched in time and can end early, so the B0→T1 interval and load differ by arm.**
- Where: `experiment.html` l.108–118; `generate.py` l.170–171.
- The filler stops at **200 items or** 10 minutes, whichever comes first. At about 2 s per word judgement, 200 items take about 7 minutes, so N goes to T1 earlier and with less load than A or E.
- A and E exposure is self-paced, so their interval varies by person, while N's is fixed.
- The filler also uses `Math.random()` (not from the plan, so not reproducible), includes equal-length word pairs that make "longer" ambiguous, and has no rule content or cue display (no interference).
- The simulation logs N filler time at about 29 minutes (`exposure_minutes` 28.9–29.3 in `null_scored.csv`; `simulate.py` l.216), which contradicts the 10-minute cap. So the end-to-end layer does not model the filler either.
- At T2 (7 days) these differences matter less, but T1 Y2 (N vs E) is confounded.
- Fix:
  - Make the filler strictly time-bound with an unbounded item stream generated from the plan seed.
  - Yoke each N participant's filler duration to the exposure time of the preceding A/E participant in the same stratum (or to the pilot median).
  - Log the B0→T1 interval and use it in a sensitivity analysis.
  - Consider a filler that shows C1–C6 cue patterns without rules, to separate interference from display exposure.

**7. G4 "no trial executed without input" is a tautology, and the rest of G4 is not computed.**
- Where: `experiment.html` l.139 sets `executed: res.response !== null`. `score.py` l.72 counts `executed and response is None`, which is always 0 (it is 0 in every simulated row). `analyze.py` l.321–323: G4's `pass` is `nexec == 0` only, with `label_errors` a string.
- GO_NOGO.md l.18 also requires the override to be "one keystroke". The runner has no keyboard handler at all; responses are mouse clicks.
- The claim that `generate.py --check` "recomputes every label … for each frozen plan" is false. `self_check` (l.210) audits P0001–P0005 at the default seed only, and `main()` never audits the plans it writes.
- Fix:
  - Describe G4 honestly as a structural property verified by code inspection, plus a runtime assertion that no decision record exists without a click event.
  - Add `generate.py --audit DIR` to recompute labels and encodings for every written plan against the MANIFEST, and have `pilot_go` read its result.
  - Implement keyboard responses or correct the document.
  - My independent audit found 0 mismatches over 200 participant IDs × 3 arms. The generator is correct; the gate is what is not real.

**8. Intention to treat fails in code: an allocated-but-unlogged participant crashes the analysis, and the arm comes from the log, not the allocation.**
- Where: `score.py` l.95–97 and l.56; `analyze.py` l.54–61 and l.76.
- Evidence (`check_itt.py`): adding the row `score.py` would write (`arm` E, `pretest` 0.7, everything else blank) gives `main_analysis fails -> LinAlgError SVD did not converge`, because `b0_r0` is None in the H2 design.
- Also, one E participant missing `t1_y1` silently drops `t1_y1` as an imputation predictor for the whole arm: `predictors used for arm E after one missing t1_y1: ['pretest', 'b0_r0', 't1_y2']`.
- `score_participant` takes `arm` from the log. A participant who ran the wrong plan file is analysed in the arm they ran, not the arm allocated, contrary to PREREGISTRATION.md l.111.
- Fix:
  - Write pretest, B0 and criterion_met into the allocation log (they are pre-allocation) and fill ITT rows from it.
  - Take `arm` from the allocation log and flag mismatches.
  - Handle missing baseline covariates explicitly, for example mean imputation of baseline covariates (White & Thompson 2005).
  - Impute missing T1 values rather than dropping the predictor.

**9. The multiple imputation is proper for each outcome separately, but it is not congenial for H3 and the other derived contrasts.**
- Where: `analyze.py` l.65–90.
- Each day-7 outcome is imputed independently from day-0 predictors. The draws of (β, σ²) are correct: σ² = RSS/χ²_df and β ~ N(b, (X'X)⁻¹σ²).
- But imputed Y4 and Y1 are conditionally independent, while observed Y4 and Y1 are strongly correlated (same rules, same session). Imputed rows therefore carry too much variance in Y4−Y1 for H3 and the aided gap.
- "Day-0 only" is also inaccurate: T1 is day 0 but post-randomization. That is acceptable within arm, but should be stated.
- Fix: impute jointly (chained equations including the other T2 outcomes, within arm), or impute the derived outcome Y4−Y1 directly for H3.

**10. The main_go rule ignores R0 when H2 is inconclusive.**
- Where: `analyze.py` l.376–381; GO_NOGO.md l.52–53.
- When neither H1 nor H2 is supported and E2 is not shown, the CONDITIONAL versus NO-GO split looks only at the Y1 upper bound. A study with E1 shown, H2 inconclusive and an R0 upper bound above 0.06 gets "NO-GO: effects of SESOI size excluded", although an R0 loss of SESOI size is not excluded.
- E1 (90% CI) can also coexist with a 97.5% upper bound ≥ 0.06, so "equivalent" and "SESOI not excluded" can both be returned.
- Fix: apply the SESOI-exclusion test to both Y1 and the (redefined) R0 contrast, and use the same confidence level for equivalence and exclusion.

**11. The planned size of about 100 per arm is inconsistent with the package's own participant model. The pilot rule usually returns CONDITIONAL or NO-GO even under the null.**
- Evidence:
  - `results/oc_pilot.json`, null scenario: p_go 0.263, p_conditional 0.437, G7 fail 0.2155. The simulated null pilot dataset itself is NO-GO (`null_pilot_analysis.json`: G7 needs 162 per arm).
  - Fast-layer null residual SD 0.1385, which needs 112 per arm. At about 86 completers per arm, power at SESOI is 0.81, not 0.90 (`check_stats.py` and inline).
  - The end-to-end datasets give SD 0.147 to 0.157 (`null` 0.1472, `impaired_learning` 0.1571), which would need about 130 to 144 per arm.
- Fix:
  - Lengthen Y1 now (for example 60 to 80 items at T2), or preregister 150 per arm as the planned size.
  - Treat 100 as the floor.
  - Rerun the main operating characteristics at the size actually planned.

**12. Instance-memory confound: most test cases were seen, with their correct label, during exposure.**
- Evidence (`check_plans.py`): `mean share of T2 Y1 test cases also seen during exposure: 0.695`. There are only 64 cases, and Y4 reuses the cases just seen in Y1.
- In A, the raw pattern and label were shown together, so case memory can carry Y1. In E, the same cases were shown encoded. Part of any H1 effect may therefore be case-memory transfer rather than rule capability.
- Fix: report Y1 separately for seen and unseen cases (preregistered), or hold out cases from exposure. With 64 cases and balanced sets, holding out 16 to 24 cases per rule is feasible for most rules. Check this in `generate.py`.

**13. The runner allows the participant to choose the day, and the day-7 window is not analysed as promised.**
- Where: `experiment.html` l.25 (a dropdown); RECRUITMENT.md l.26 ("analysed with the actual interval recorded").
- Nothing stops a participant running "Day 7" on day 0, or running day 0 twice. `score.py` would then concatenate the duplicated records.
- `score.py` and `analyze.py` never compute or use the interval. The preregistration says "day 7" while the window is days 7 to 9.
- Fix:
  - Have the server set the day and refuse runs outside the window or repeats.
  - Add an `interval_days` column in `score.py` (from `t_wall`).
  - State the window and an interval sensitivity analysis in the preregistration.

**14. `raw_latency_ms` measures rendering time, not latency to look.**
- Where: `experiment.html` l.66–69.
- Latency is the time from the click to the next animation frame (about 16 ms). `simulate.py` l.241 models it as N(40, 8) ms, consistent with that. What PREREGISTRATION.md l.60 and l.74 imply as meaningful is time from trial onset to the first raw view, a measure of reliance.
- Fix: log `rt_to_first_raw_ms = c0 − t0`, and keep the render time if wanted.

**15. Ethics materials are inaccurate or incomplete.**
- **Deception** (APPLICATION.md l.43): "There is none in the sense that matters to review boards" is an overstatement. Withholding that the suggestions are always correct, withholding the hypotheses, and labelling the encoded display "Assistant features" are incomplete disclosure, which most boards require to be named and justified.
- **Debrief rationale** (DEBRIEF.md l.19): the reason given ("we wanted to see how people use an assistant whose reliability they cannot know") is not an aim of this study. Replace it with the true reason.
- **Debrief delivery**: the runner has no consent or debrief screen. "Or on withdrawal" (DEBRIEF.md l.1) cannot happen when withdrawal means closing the page. Session-1 completers who do not return (simulated about 14%) are never debriefed. Send the debrief through the platform to every session-1 participant by day 10.
- **Attention checks** (APPLICATION.md l.33): the runner runs **two per session (four in total)**, not two.
- **Withdrawal versus key deletion**: CONSENT.md l.38 and DATA_MANAGEMENT.md promise withdrawal "until published". But the key file is deleted within 30 days of payment, after which withdrawal is impossible even if the data are not yet published. State the real deadline.
- **"Cannot identify you"** is overstated. The logs keep ISO timestamps, and if logs are collected through the platform's file-submission feature, the platform links each file to the platform ID. Coarsen timestamps before publication and name the repository in the consent.
- **Missing for a UK or EU board** (fees are in £): data controller, lawful basis, data protection officer and a rights statement; what happens to partial sessions; whether the participant must handle a JSON plan file (a usability and integrity problem, finding 3).
- **Durations**: session 2 "about 28 minutes" is untested. Test blocks have no time cap, and with the 64-row lookup table E's Y4 may take much longer. Set durations from the pilot and pay by the measured median.

**16. Missing prior work on the core manipulation.**
- Where: PREREGISTRATION.md §11.
- "Information-equivalent but computationally different representations" is the subject of Larkin & Simon (1987, *Cognitive Science*: informational versus computational equivalence), Kotovsky, Hayes & Simon (1985, problem isomorphs) and Zhang & Norman (1994, representational effects).
- Also relevant: retroactive interference (for H2), and work on cognitive offloading and automation-induced skill loss.
- The "four 2026 studies" are cited only by pointer to another folder.
- Fix: credit these. The originality claim in §11 ("applies established results to a new comparison") is otherwise reasonably modest.

### Minor

**17. Wrong figure: "σ = 0.125 gives 91 per arm" should be 92.**
- Where: PREREGISTRATION.md l.138.
- Evidence: `sd 0.125: formula 91.210 -> ceil 92 (analyze: 92)`. The code is right; the document is wrong.

**18. "t and normal quantiles differ in the third decimal" is wrong at the main-study size.**
- Where: PREREGISTRATION.md l.116; analyze.py docstring.
- t₀.₉₇₅ with 197 df is 1.9721 against z = 1.9600, a difference in the second decimal. In the pilot, t₀.₈₀ with 29 df is 0.854 against 0.842.
- The effect is small, but a p-value near 0.025 could flip. Use t with the residual df, or state the approximation correctly.

**19. G6 split-half reliability pools arms A and E.**
- Where: analyze.py l.335–340.
- A between-arm mean difference inflates the correlation. Compute it within arm (or on residuals after the arm effect) and average.

**20. The documents disagree with the code in several places.**
- G1 in the preregistration (l.59, "E−A gap within 0.05") versus the code (upper 80% bound of A−E ≤ 0.05, E being better is unbounded). This matches GO_NOGO.md but not the preregistration's wording.
- G5 in the pilot counts a return when Y1 *or* Y2 is present; `main_validity` counts Y1 only.
- `se_gap` in G1 divides by n including None values.
- `simulated/null_pilot_analysis.json` reads `"label_errors": "checked by audit_plans()"`, but the current code writes "checked by generate.py --check". The saved output came from a different `analyze.py` version, so regenerate all saved outputs and record code hashes.
- The sensitivity analysis "H1 by rule encoded support" (PREREGISTRATION.md l.125) is not in `analyze.py`, and `encoded_support` is not a column in the scored CSV.

**21. The simulation flatters the design in specific ways.**
- No scenario has an R0 effect in A (finding 2), a costly decoder (finding 4), the probe revealing the rule (finding 1), or MNAR attrition.
- Allocation and strata are never exercised.
- Each saved end-to-end dataset is a single realization with common random numbers. For example, H1 is 0.066 (p 0.0023) in both effect datasets. Those datasets demonstrate that the pipeline runs, not operating characteristics.
- Y4 and Y1 have independent noise, which makes H3 noisier, so that part is conservative.
- The fast-layer residual SD (0.1385, 200 reps) is lower than all four end-to-end datasets (0.147 to 0.157). This is plausibly noise at n = 174, but it has not been checked. Run 50 or more end-to-end replicates at a small n and compare.

**22. "Regression to the mean" is not something N uniquely controls.**
- Where: PREREGISTRATION.md l.36–39.
- Any randomized comparator, together with the B0 covariate, balances regression to the mean between arms. What N uniquely supplies is a reference without exposure, which matters for the N − A decomposition in finding 2.
- Also, ITT includes participants who never reached the R0 criterion (G3 allows up to 25%), for whom "a skill held before exposure" is not established. Preregister a sensitivity analysis restricted to those who met the criterion (a baseline subgroup, so it is valid).

**23. Wording and anthropomorphism.**
- No AI is involved: the "assistant" is a scripted correct-label display, and the debrief says so.
- Phrases such as "AI-induced deterioration" (from the brief) and "AI-assisted deskilling" should be framed as inferences about decision aids generally. PREREGISTRATION.md §10's "not sufficient to preserve a person's independent capability" is properly conditional on H1 and is fine.
- The APPLICATION's statement that negative results will be published is good.

## Claims verified as correct

- The encoding matrix M is invertible over GF(2). My independent Gauss–Jordan elimination gives M⁻¹ = [[1,1,1,1,1,0],[0,1,1,1,1,1],[0,0,1,1,1,1],[0,0,0,1,1,1],[0,0,0,0,1,1],[0,0,0,0,0,1]], and the round trip holds on all 64 cases.
- Over 200 participant IDs (`check_plans.py`):
  - A and E plans have identical block names, cases, encoded vectors, labels, rule IDs and order;
  - the non-exposure blocks of A are identical to N's;
  - every label, recomputed with an independent rule evaluator, matches, and every `z` equals M·x: 0 mismatches;
  - arm N has no R1 or R2 exposure, and the aided block comes after all unaided tests and only on day 7.
- The rule class has 120 distinct functions. The encoded support of the 120 rules is {2: 8, 3: 16, 4: 24, 5: 32, 6: 40}, so a third of rules depend on all six features in E.
- The six example plans match the generator byte for byte, and the MANIFEST hashes verify.
- The decoder table in `experiment.html` computes F with the same XOR as `generate.encode`. The runner's JavaScript passes `node --check`.
- The ANCOVA contrast, HC3 variance and residual SD in `analyze.h1_contrast` match an independent numpy computation on the complete cases of `impaired_learning_scored.csv`: est 0.061575, var 0.00058463, sd 0.157075.
- Statistical routines:
  - TOST p-value and CI logic are correct (est 0, se 0.03 gives 90% CI ±0.0493, equivalent);
  - Holm is correct;
  - the tipping-point direction (shifting imputed E values of Y1 upward, against H1) is correct;
  - the χ² test for differential attrition (Pearson statistic for 2×3, survival function exp(−x/2) for 2 df) is correct;
  - Rubin's rules (with a normal reference) are correct;
  - the imputation draws σ² and β from their posterior correctly.
- The Wilson–Hilferty χ² quantile is accurate: 47.8819 against an exact 47.8755 at df 57 (error below 0.1% for df ≥ 10). The upper-confidence-limit formula sd·√(df/χ²₀.₂₀,df) has the correct direction. The `required_n_per_arm` formula matches GO_NOGO.md.
- `score.py` balanced accuracy is the mean of the hit rate and the correct-rejection rate, with non-responses scored incorrect, as described.
- The timeout rule as coded is sound: a timeout records `response: null` and nothing is decided for the participant. The criterion stopping logic skips the remaining R0 learning blocks once 18/20 is reached. Attention checks never land on a skipped block for the current block counts.
- The G7 tier arithmetic matches GO_NOGO.md: 120 per arm → about 425 allocated; 160 → about 565.
- The claim that sizing from a pilot effect size is unreliable is supported by `results/oc_pilot.json`:
  - null scenario, 10th to 90th percentile 94 to 13,837 per arm;
  - effect scenarios, 34% to 36% of pilots would suggest fewer than 50 per arm.
- The G5 statement that "a 10-point gap arises by chance about a third of the time at 30 per arm" is roughly right (my Monte Carlo: P(max gap > 0.10) = 0.39 at 86% return). It is not in any saved result file.
