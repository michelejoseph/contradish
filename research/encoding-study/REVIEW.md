# Independent review: findings and what was done

**Round 1** was carried out by a separate agent that did not build the package, against draft 1.0. Its report is kept verbatim in `REVIEW_round1.md`. Every finding is answered below, with the change or the reason for no change. **Round 2**, a re-review of draft 1.1 by a fresh agent (`REVIEW_round2.md`), is answered at the end; draft 1.2 is the result.

## Critical

| # | Finding | Response | Where |
|---|---|---|---|
| 1 | The probes stated the exact rules R1 and R2 later tested | **Fixed.** Probes now use two practice rules, PR1 and PR2, drawn separately and never tested. The audit asserts that no tested rule's text reaches any client file. | `generate.py` (ROLES, `audit`); prereg §2 |
| 2 | H2 = N − E cannot separate encoding from interference caused by exposure (93% false "loss" in the reviewer's scenario) | **Fixed.** H2 is now an intersection–union test: A − E > 0 *and* N − E > 0. N − A is reported as the exposure effect. Scenario `exposure_interference` was added to every simulation. | `analyze.main_analysis`; `simulate.SCENARIOS`; prereg §4 |
| 3 | Allocation after the pretest was not implemented; the arm-named plan carried the answer key | **Fixed.** See below. | `generate.py`, `allocate.py`, `materials/experiment.html`, `score.py` |

Details of the fix for finding 3:
- **Separate plans.** There is a pre-allocation session (identical in every arm) and per-arm day-0 and day-7 sessions.
- **The study service** (`allocate.py --serve`):
  - scores the pretest from a server-side key;
  - allocates from the sealed list;
  - returns the arm's session under an unguessable token.
- **Client files** carry no test labels, rule identities or arm name.
- **Scoring** uses the server-side keys, and takes the arm from the allocation log.
- **Tested** end to end over HTTP: no allocation before the pretest is stored, no repeats, and the day-7 window is enforced.

## Important

| # | Finding | Response |
|---|---|---|
| 4 | The decoder verdict depended on an unmeasured lookup-table usability; H3 is algebraically H1 + (E − A on Y4) | **Fixed.** The table is removed. Y4 shows each arm the cases in its practised format: features for E, raw cues for A and N. The H3 identity is stated in the preregistration and `analyze.py`. A residual deficit now needs positive evidence ("partial dependency"); otherwise the verdict is "dependency, residual inconclusive". This was found in the round-1 smoke run: draft 1.1's first rule made 20% false "impaired" claims under pure dependency. |
| 5 | "Deliberation feasibility is equalized" overstated; the probe cannot measure learnability | **Wording fixed.** Feasibility is *checked*: a told practice rule must be applicable in both displays. Learnability from the encoded display is the effect under test and cannot be equalized without assuming the answer (prereg §2). |
| 6 | The filler was not time-matched (200 items or 10 minutes) and was not reproducible | **Fixed.** The filler runs for a fixed wall-clock time, cycling items. Word pairs are fixed in the plan. The simulation logs the same duration. |
| 7 | G4 could not fail; there was no keyboard override; only 5 IDs were audited | **Fixed.** Every decision records its input event (click, or the key A/D), and `n_executed_without_input` counts decisions without one. Keyboard decisions are implemented. `generate.py --check-ids N` audits every planned ID: 600 IDs, 1,800 key plans passed (`results/self_checks.txt`). |
| 8 | ITT crashed for allocated-but-unlogged participants; the arm came from the client log; a missing T1 value dropped a predictor for the whole arm | **Fixed.** Baseline covariates are mean-imputed. T1 and T2 outcomes are imputed by chained equations. score.py writes a row for every allocation-log entry, with the arm from that log. Tested with an allocated participant who has no logs. |
| 9 | Imputing each outcome separately broke the Y4–Y1 correlation | **Fixed.** Chained-equation multiple imputation within arm: each outcome is imputed from the baseline and every other outcome. The m imputed datasets are made once and shared by all contrasts. |
| 10 | Main → cumulative ignored R0 when H2 was inconclusive, and mixed confidence levels | **Fixed.** One level (90% two-sided) for equivalence and for SESOI exclusion; Y1 and R0 are both considered (`main_go`). |
| 11 | About 100 per arm is too small under the package's own model | **Agreed; disclosed.** The G7 tiers make the larger sample an explicit decision. Power at 100 and 150 per arm and the costs of each size are in `results/SUMMARY.md` and `COSTS.md`. |
| 12 | About 70% of test cases were seen during exposure | **Reduced and measured.** Test items take unseen, least-used cases first (P0001: 0 of 40 day-7 Y1 items seen). Conjunctions have only 16 approve cases, so some reuse remains. Every item records `seen_in_exposure`, and Y1 on unseen items is a preregistered sensitivity analysis. |
| 13 | A day dropdown; no protection against repeats or out-of-window sessions; interval not analysed | **Fixed.** Sessions are links issued by the service: day 7 opens only on days 7–9, each session is accepted once, and there is no dropdown. score.py computes the actual interval, and H1 adjusted for it is a sensitivity analysis. |
| 14 | `raw_latency_ms` measured repaint time | **Fixed.** `raw_reveal_ms` is the time from trial onset to the first reveal. |
| 15 | Ethics inaccuracies (deception wording, debrief rationale, no debrief for non-returners, attention-check count, withdrawal deadline, identifiability, UK/EU data-protection items) | **Fixed** in `ethics/`. Incomplete disclosure is named and justified. The debrief gives the true reason. The debrief is sent through the platform to every session-1 participant who does not finish, by day 10. The count is now 3 attention checks (one per session). The withdrawal deadline is the key deletion date. Timestamps are coarsened to the date before publication. Controller, lawful basis, DPO and rights placeholders are added. |
| 16 | Prior work on representation effects not credited | **Fixed.** Kotovsky, Hayes and Simon 1985; Larkin and Simon 1987; Zhang and Norman 1994, with DOIs resolved through Crossref (prereg §1). |

## Minor

| Finding | Response |
|---|---|
| σ = 0.125 gives 92 per arm, not 91 | Corrected everywhere. |
| t and normal differ in the second decimal | Inference is now t-based: `t_sf` and `t_quantile`, checked against reference values (`t_quantile(0.025, 197)` = 1.9721). |
| G6 pooled arms | Now within arm. |
| A stale `null_pilot_analysis.json` | All results regenerated by `reproduce.sh`. |
| "H1 by encoded support" was not in the code | Added as a sensitivity analysis (adjusted for the mean encoded support of R1 and R2). |
| The saved datasets are single draws | Stated in `simulate.datasets` and the README. Rates come from the operating characteristics. |
| Regression to the mean is balanced by randomization, so N is not uniquely needed for it | Wording corrected (prereg §2). N is needed for the natural course of forgetting and decay, and to attribute deterioration. |

## Changes beyond the review, asked for by the author

- **Stress models:**
  - heterogeneous effects;
  - ceiling;
  - correlated errors;
  - differential attrition;
  - missing not at random in either direction.
- **Monte Carlo 95% intervals** on every rate.
- **Mixed and inconclusive verdicts**, scored against the mechanisms truly present.
- **The allocation-predictability audit.** It showed that random block sizes alone barely help, because completed blocks are balanced. Allocation now uses random blocks of 6, 9 or 12, and concealment rests on how the sequence is held.
- **Threshold versions** (v0 kept and computed).
- **The invariant audit.**
- **The cost estimate.**
- **The readiness checklist.**

## Round 2

A fresh agent reviewed draft 1.1. Its report is kept verbatim in `REVIEW_round2.md`. It verified most round-1 responses as true and found the following. Draft 1.2 answers each one.

| # | Finding | Response |
|---|---|---|
| C1 | The debriefing was readable during the study (`/info`) | **Fixed.** `/info` serves the information sheet only. The debriefing is served only at `/debrief/<session-2 token>`, after that session is logged, and is sent through the platform to non-completers by day 10 (`test_service.py`). |
| C2 | Anyone could act as any participant: sequential IDs were the only credential | **Fixed.** Links carry only secret per-participant session tokens (HMAC under the master seed); study IDs never appear in a URL. The server derives the participant and session from the token, and checks each session against the allocation state. Tested: unknown tokens, wrong-arm tokens, the old ID paths. |
| C3 | Concurrent requests could allocate one participant to several arms | **Fixed.** One lock around every state change, and exclusive file creation. `/allocate` is idempotent. score.py refuses an allocation log that lists a participant twice. Tested: 16 concurrent allocations give exactly one. |
| I1 | The tipping point shifted only E and missed attrition in A | **Fixed.** It reports E upward, A downward, and both. |
| I2 | The allocation list could run out | **Fixed.** `--make` requires at least 600 per stratum, and an exhausted stratum answers 503 instead of failing (tested). |
| I3 | No resumption or retry; the day-7 window was not enforced on the log | **Fixed.** Reopening the session-1 link resumes the allocated session. The runner retries log posts with backoff and offers the record if saving fails. A day-7 log is accepted only within 6 hours of opening a day-7 session inside the window, and restarts are recorded. |
| I4 | The probes don't test the encoded display without the reveal, and the rule appears only in the intro | **Partly changed.** The rule is now shown on every probe trial. The reveal stays available in E's probes, because exposure has it: G1 checks feasibility of the display as provided. Interpretation cost is reported (time, reveal rate, time to reveal) and explicitly not gated (prereg §2). |
| I5 | The invariant audit was too narrow and overreached | **Fixed.** N8 is checked (no merges). The relation to `legible` and `reencoding` is stated. The internal recipient-capability prediction is credited. The B = 2 exception is stated, and the I3 wording is narrowed. The output is regenerated. |
| I6 | Old thresholds only partly preserved | **Fixed in code.** v0 is computed for the main → cumulative rule, the N − E-only H2 and pooled G6 as well. The draft-1.0 analysis code was revised before any commit and cannot be restored; that is stated. The draft-1.0 generator is kept. |
| I7 | "Impaired learning" was asserted on missing evidence; the precedence was not preregistered | **Fixed.** Each mechanism needs positive evidence, and a pure verdict needs the other shown absent (TOST on H3 or on the format-matched gap). Mixed and inconclusive combinations are named, and the precedence is preregistered (§5). READINESS no longer claims every saved dataset matched its scenario: they are single draws and the verdicts are reported as they came out. |
| I8 | Y4 removed E's reveal, so it was not E's practised format | **Fixed.** Y4 for E shows features with the reveal, exactly as during exposure, minus the suggestion. |
| I9 | G7 depends on the effect | **Disclosed** in the preregistration §7 and in `GO_NOGO.md`. |
| I10 | "Done" claims unsupported: no HTTP test script; stress runs lacked exposure interference; no README; a stale status file | **Fixed.** `test_service.py` (32 checks) is in the package. Exposure interference is in every stress run and the pilot simulation. README written. The stale status file was removed. |
| I11 | Practice rules could be complements of tested rules (5.5% of IDs) | **Fixed.** Practice rules use cue pairs no tested rule uses; the audit asserts it for every ID. |
| I12 | The service operator can read the allocation list | **Stated honestly.** Concealment from the server administrator is procedural, not technical. The list's SHA-256 is registered, so any change is detectable (allocate.py and prereg §2). |
| I13 | The master seed was guessable | **Fixed.** Tokens are HMACs under the master seed. The generator refuses to write participant plans unless the seed has at least 32 hex characters, and example plans use a public example seed and are marked as such. |

**Minor items (round 2):**
- **M1:** `sesoi_exact` recalibrated, true A − E = 0.0597.
- **M2:** common random numbers, so null truths are exactly 0.
- **M3:** G1 wording; one return definition; strata exercised in the simulation (real allocator); the layer check is in `simulated/LOGS_MANIFEST.json`; the criterion-met H2 sensitivity added; the wording point fixed.
- **M4:** B0 uses the cases least used in learning, with a seen flag and a sensitivity analysis.
- **M5:** runner inter-trial blank, modifier keys ignored, keyboard dismissal, the correct answer after a timeout, a required calibration answer, tab switches recorded.
- **M6:** UTC dates throughout; blank process columns for participants with no logs; the complete-case analysis needs only Y1 and the pretest.
- **M7:** G4 described as a log-integrity check plus the separate audit.
- **M8:** participant-weighted G5.
- **M9:** the Holm coupling is stated.
- **M10:** costs use one return rate, read the sizes from the final simulation, keep the ethics fee in US dollars, and include hosting and staff time.
- **M11:** proxy logging is made a deployment requirement; the double count and the 565 are fixed.
- **M12:** malformed and oversized requests are answered, and logs without a schema are refused.
- **M13:** the saved datasets are stated to share common random numbers.
- **M14:** SUMMARY shows every rate with its interval, and pilot medians with order-statistic intervals.
- **M15:** the MAR wording is corrected.

Two items remain open, as reported in the reviewer's own scope: the runner has not been used by a person in real browsers, and the service has not been deployed (READINESS, section A).
