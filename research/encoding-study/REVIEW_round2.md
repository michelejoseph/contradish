# Independent review, round 2 (verbatim)

> Written by a fresh reviewing agent against draft 1.1, while the final simulation was still running. Kept unchanged. Its scratch checks were in /tmp and are not part of the package. Responses are in `REVIEW.md`.


Reviewer: a fresh agent that did not build the package. Scope: `research/encoding-study/` as of 2026-12-27 about 17:40 local time. No file in the folder was edited. Nothing in `results/` or `simulated/` was deleted or rerun. Scratch checks are in `/tmp/rv2/`: `svc_test.py`, `race.py`, `gen_check.py`, `compl.py`, `stat_check.py`, `mi_check.py`, `nolog.py`, `truth.py`, `layers.py`, `ia_check.py`, `seed_bf.py`. Nothing was recruited, submitted or registered.

**Status of results at review time.** The main operating-characteristics run (`reproduce.sh`, two `simulate.py oc` processes) was still running. `results/SUMMARY.md`, `results/oc_main_n100.json`, `results/oc_main_n150.json` and every `results/oc_stress_*.json` did not exist yet. The power, type I error and stress-test numbers that the documents point to could therefore not be checked. Only `oc_pilot.json`, the saved datasets and one line of `oc_main_n150.log` (base null) were available.

---

## Findings

### Critical

**C1. The debriefing is linked from every page of the runner, before and during the sessions. This undoes the incomplete disclosure and the blinding.**
- *Where:* `materials/experiment.html` l.27 and l.44: "Information about this study and the debriefing: here", with the link set to `SVC + '/info'`. `allocate.py` l.177–180: `/info` returns `CONSENT.md` + `DEBRIEF.md` concatenated, to anyone, at any time.
- *Evidence:* `svc_test.py` step 22 gives `/info` → 200. `DEBRIEF.md` tells participants three things:
  - the suggestions were always correct;
  - the features are "a fixed recoding of the same six cues";
  - the word task is a forgetting control. It also states the three hypotheses.
- *Why it matters:* these are exactly the items that `APPLICATION.md` §5 says must be withheld because disclosure "would alter the behaviour under study". It also contradicts prereg §2 ("participants are not told the hypotheses"). An E participant who reads it learns that the features can be decoded.
- *Fix:*
  - Serve only the consent and information sheet at `/info` during the study.
  - Serve the debriefing only on the final screen of day 7, and through the platform message after day 9.
  - Or gate it behind the logged d7 session. The end-of-study link `'/info#debrief'` should point to a separate `/debrief` that checks completion.

**C2. A participant's identity is an unauthenticated, sequential study ID (`P0001`…). Anyone can act as any participant.**
- *Where:* `allocate.py` l.181–185 (`GET /plan/pre/<pid>`), l.202–212 (`POST /log`, any pid and session) and l.213–228 (`POST /allocate`, any pid). The runner puts the pid in the URL (`?pid=P0001`).
- *Evidence (`svc_test.py`):*
  - (4) `POST /log` with pid P0002, session d7, before P0002 has even started, gives 200. Afterwards the real P0002's day-7 plan returns 409 "session already completed" and their log would be refused. One request locks a participant out.
  - (19) A third party posted an all-wrong pretest log for P0003 and called `/allocate`. P0003 was allocated with pretest 0.0 (wrong stratum).
  - (21) `POST /log` for session d0 of an unallocated pid gives 200.
  - (3) An unknown pid gives 404, so IDs can be enumerated.
- *Consequences:*
  - **Concealment:** the audit assumes "nobody sees past assignments". Anyone can create allocations for unused pids and read the arms from the returned d0 plans (filler means N, `display: E` means E). That reveals the stratum sequence: 52% correct guesses by the package's own audit, 100% at block ends once the block structure is learned.
  - **One person can enrol under several pids,** see more than one arm, and repeat the pre-allocation session.
  - **Sabotage:** other participants' sessions can be blocked.
- *Fix:*
  - Make the platform link carry a per-participant secret, for example `token(master_seed, pid, "pre")`, which already exists and is unused. Accept `/plan/pre`, `/log` and `/allocate` only with that token, and the d7 log only with the d7 token.
  - Check in `/log` that the session matches the allocation state: d0 only after allocation, d7 only within the window.
  - Map platform ID to pid server-side; never put the pid in the URL.

**C3. `/allocate` has no lock. Concurrent requests allocate the same participant several times, to different arms.**
- *Where:* `allocate.py` l.213–228. There is a gap between `if pid in done` and `done[pid] = e` (file reads and pretest scoring happen in between) under `ThreadingHTTPServer`.
- *Evidence (`race.py`, 16 simultaneous `/allocate` for one pid after its pretest was stored):* 6 of the first 7 trials double-allocated. For example: "200s 10, distinct d0 tokens 3, log lines 10", and "200s 4, distinct d0 tokens 3".
- *Consequences:*
  - **The participant receives session plans for two or three arms.**
  - **List positions are consumed.**
  - On restart, `done` keeps the last line's arm, which can differ from the session the participant ran.
  - `score.py` writes one row per allocation-log line, so the participant appears several times, possibly in several arms.

  Two tabs, a retry by a proxy, or a deliberate script is enough.
- *Fix:*
  - Use a `threading.Lock` around the check-assign-append sequence in `/allocate` and `/log`.
  - Write with `O_EXCL` (`open(f, "x")`) for logs.
  - Have `score.py` refuse duplicate pids in the allocation log.
  - Add the HTTP test to the package (see I10).

### Important

**I1. The tipping-point analysis shifts only E's imputed values. It cannot detect the main attrition threat, and it reports spurious robustness.**
- *Where:* `analyze.py` l.254–274; prereg §6.
- *Evidence:* in `simulated/impaired_learning_scored.csv`, missing T2 Y1 is A 23, E 9, N 9. The saved analysis reports `sens_tipping_point_H1: ">0.30"` (`mi_check.py`). Moving nine of 100 E values by up to 0.30 shifts E's mean by at most about 0.027, so no shift can ever reach the threshold.
- *Why it matters:* the scenario that biases toward a false H1 is low scorers leaving A (the package's own `mnar_against` model). The tipping point never touches A. "Tipping point > 0.30" would be printed in the abstract when differential attrition is flagged, which is the situation where it is least informative.
- *Fix:*
  - Use a two-dimensional delta adjustment: E's imputed values up by δ_E, A's down by δ_A, reported as a grid or as the frontier where H1 loses significance.
  - Report the deltas on the item-count scale.
  - Report the share of each arm that is imputed beside it.

**I2. The allocation list overflows near the G7 ceiling, and the service then crashes for every later participant in that stratum.**
- *Where:* `allocate.py` l.60–65. `assign` indexes `sequence[self.next[s]]` with no bound. `--per-stratum` defaults to 200.
- *Evidence:* `Allocator(make_list(1, 200))` raises `IndexError('list index out of range')` on the 201st assignment in one stratum.
- *How likely:* with exact tertiles and 567 allocated (the G7 ceiling in `COSTS.md`), P(some stratum > 200) = 0.449; at 531 it is 0.048. The cut points come from a 90-person pilot and the pretest is discrete (steps of 0.05), so real strata will be unequal and overflow is more likely.
- *Fix:* generate per-stratum lists at least as long as the total maximum allocation (for example 600 each). Return a controlled 503 with an alert rather than an exception. Add an overflow test to `--check`.

**I3. Sessions cannot be resumed or safely retried. Day 0 is lost on any reload after allocation; day 7 can be restarted at will.**
- *Day 0:* the d0 plan is returned only in the `/allocate` response. `GET /plan/<d0 token>` gives 404 (`svc_test.py` step 10).
  - If the response is lost, or the page is reloaded after allocation, `serverDay0` fetches `/plan/pre/<pid>` and gets 409. It never checks `r.ok` (`experiment.html` l.168), and then runs `runSession()` with `PLAN.blocks` undefined, which throws.
  - The participant is allocated, with no exposure and no T1, and gets no message.
- *Logs:* `post()` throws on any non-2xx and nothing catches it. There is no retry and no local copy in server mode, so a transient network error discards a whole session.
- *Day 7:* `GET /plan/<d7 token>` can be repeated until the log is stored (`svc_test.py` step 14, 200 twice). A participant can reload mid-session and restart: they see the Y1 items again and get a second pass at Y3 learning with feedback.
- *The window:* it is enforced only on `GET`. `POST /log` for d7 accepts any date.
- *Fix:*
  - Serve d0 and d7 by token with a server-side "started" state. Resume from the last logged trial, or mark the session as restarted and score only the first attempt.
  - Log incrementally (per block) with retries.
  - Check the window, and that the session was opened, in `/log`.
  - Show a clear error and contact screen on any failure.

**I4. G1 does not measure feasibility in the encoded display, so it cannot carry the interpretation-cost question that the invariant audit hands to it.**
- *The reveal is available during probes.* `experiment.html` l.128 sets `opts.raw` for every non-test E block, probes included. An E participant can reveal the raw cues on every probe and apply the told rule to them. G1 then shows that the reveal button works, not that a told rule can be applied to the features.
- *The rule is shown only in the block's intro message* (l.102), not on each of the six probe trials, so probe accuracy also measures memory for the rule.
- *Where it matters:* `invariant_audit.py` (I2 verdict) and prereg §2/§10 state that interpretation cost "is an empirical question: pilot criterion G1 measures it".
- *Fix:* preregister which claim G1 supports. Either:
  - (a) "the E display with the reveal is usable": keep the design, and report probe accuracy together with the probe reveal rate;
  - (b) "features can be read": run probes without the reveal, or report accuracy on no-reveal trials.

  In both cases show the rule text on every probe trial. Then reword the invariant-audit verdict to match.

**I5. The invariant audit examines two of contradish's invariants, and the stated conclusion is stronger than the checks.**
- *What was checked:* only the unit-query affordability model of `research/deliberation-capacity` (I2) and `contradish.withdrawal` (I3).
- *Modules not examined* that bear directly on "information-equivalent re-encoding that people may not be able to read":
  - `contradish/legible.py` and `docs/LEGIBLE.md` (payloads people cannot read; influence detected by intervention);
  - `docs/NONSUBSTITUTION.md` N8 (information transformations). E's bijection merges nothing, so N8 should pass, but it is not checked;
  - `contradish/reencoding.py`.

  The repository also has a directly relevant theoretical result: `research/recipient-capability` README, row "Applies what it learned in the coordinates it was given… invertible encoding", which predicts the E effect. It is neither credited nor used.
- *Overclaims:*
  - Prereg l.227 says "No invariant is violated by design", but the audit's own output shows that at budget B = 2, E (with the reveal) is unaffordable for 112 of 120 rules. The conclusion holds only for B ≥ 3. The prereg sentence and the I2 PASS should say so.
  - The I3 "PASS" shows only that two datasets give different numbers. It does not establish that "no design can pre-violate" the standards.
- *Stale output:* `results/invariant_audit.txt` was written before the last edit of `invariant_audit.py` (17:27 against 17:33). Its I4 line still says "decoder placement" (my rerun of a copy differs on that line).
- *Verified correct:* the I2 numbers themselves. An independent recomputation of D_raw, D_enc, C_raw, C_enc and encoded support for 12 random rules matched `invariant_audit_rules.json` exactly (`ia_check.py`).
- *Fix:*
  - List every existing contradish invariant or guarantee considered (warrant, act, boundary, legible, nonsubstitution N8, withdrawal, deliberation capacity), each with PASS, FAIL or not applicable and the reason.
  - State the budget condition explicitly.
  - Regenerate the output file.

**I6. "Every earlier threshold is kept and computed as v0" is only partly true.**
- *What is computed:* `analyze.THRESHOLDS` (l.399) implements v0 only for G3, G5, G7 and the main-study attrition rule.
- *Not computed under any version,* although the history lists them as changed thresholds:
  - history row 5 (v0 main→cumulative: SESOI exclusion at 97.5%, R0 ignored);
  - row 6 (v0 H2 = N − E alone);
  - row 9 (v0 G6 pooled).
  `pilot_go(version="v0")` still uses within-arm G6, and `main_go` has no version argument.
- *Unverifiable v0 values:* the draft-1.0 code is not preserved (`superseded/` holds only the two documents). `superseded/GO_NOGO_draft1.0.md` l.3 says it already contained the v1 values of G3, G5 and G7. So the v0 values "as first coded" cannot be checked against any artefact.
- *Evidence figures:* the history's "≥ 0.80 failed about 13%" compares with 0.148 in `oc_pilot.json`, where the 95% MC interval is about [0.127, 0.171]. Quote the saved number.
- *Fix:* implement v0 for rows 5, 6 and 9 (`main_go(..., version)`, a `classify` H2 variant, pooled G6), or change the claim to say which rows are computed. Recover the draft-1.0 code from version control into `superseded/`, or say that it cannot be.

**I7. The classification still forces an "impaired learning" verdict that claims more than the tests show. It conflicts with the "mixed and inconclusive, never forced" principle.**
- *The rule:* `classify` (`analyze.py` l.323) returns `impaired_learning` when H1 holds, H3 is *not significant* and Y4 shows E worse. A non-significant H3 is absence of evidence for dependency, not evidence against it.
- *Evidence:* the saved `mixed` dataset, built with dependency + impaired learning + loss, is classified `impaired_learning / capability_loss` (H3 p = 0.126; Y4 A−E p = 0.020). `results/datasets.txt` shows the same. The true H3 in `mixed` is only 0.042 (`truth.py`), so this will be the usual outcome at 100 to 150 per arm.
- *The asymmetry:* dependency has a "residual inconclusive" verdict, but impaired learning has no "dependency not excluded" verdict.
- *Precedence:* `decoder_dependency` (Y4 gap equivalent within ±0.06) is checked before `partial_dependency` (Y4 A−E > 0 at one-sided 0.025). Both can hold at once (a CI inside (0, 0.06)). The code then reports pure dependency despite a significant residual deficit. Prereg §5 does not state this precedence.
- *Fix:*
  - Assert impaired learning alone only if H3 is shown to be absent (an equivalence test on H3); otherwise return "impaired learning, dependency not excluded".
  - Put the positive-residual test before equivalence, or preregister the precedence.
  - Rename `decoder_dependency` to `format_dependency` everywhere (code, `TRUTH`, `EXPECTED`, scenario names); the decoder no longer exists.

**I8. Y4 is not E's practised format. It removes the raw reveal that E used during exposure.**
- *What E practised:* features with the raw cues one click away. The simulation itself assumes a 60% reveal rate.
- *What Y4 shows:* features with no reveal (`experiment.html` l.128, by design).
- *Why it matters:* a participant who revealed on most exposure trials learned the rule largely in raw cues, so "E worse than A in its practised format" could reflect an untrained feature-only format rather than impaired learning. The impaired-learning verdict (I7) rests on this block.
- *Fix:* either:
  - define Y4 as "feature-only" and drop "practised format" from the wording and the verdict; or
  - offer the reveal in Y4 and log it. The no-reveal subset is then descriptive.

  At minimum, preregister a descriptive analysis of Y4 by exposure reveal rate, labelled post-treatment.

**I9. G7 is not effect-free under the package's own model. The pilot gate stops studies with the target effect about twice as often as null ones.**
- *Evidence (`results/oc_pilot.json`, 1,000 reps):*

  | Scenario | G7 failure (v1) | Median required n | v1 NO-GO overall |
  |---|---|---|---|
  | null | 0.201 | 134 | 0.27 |
  | impaired learning | 0.417 | 153.5 | 0.475 |
  | dependency | 0.405 | 153 | 0.462 |

  The residual SD rises when E moves toward 0.5, where binomial and logit variance are larger.
- *Status of the claim:* "No criterion uses an effect size from the pilot" is literally true, but the gate's operating characteristics depend on the effect. Nearly half of true-effect pilots end in NO-GO or redesign.
- *Fix:* disclose these rates in `GO_NOGO.md` and prereg §7. Consider computing σ_UCL from the A arm alone, or from the pooled within-arm SD at the pilot mean, and decide which before freezing.

**I10. Several "done" or "fixed" claims are not supported by the package as it stands.**
- READINESS B ("every saved dataset classified as its scenario intends") is false for `mixed` (see I7).
- REVIEW #3 and READINESS A ("Tested end to end over HTTP"; "`allocate.py --check`") cannot be reproduced. No HTTP test is included, and `allocate.py --check` tests only list generation. My reproduction (C2, C3, I3) shows that the claimed properties hold only partly:
  - "no repeats" holds for logs but not for plan fetches;
  - the window is enforced on GET only.
- REVIEW #2 ("scenario `exposure_interference` was added to every simulation") is false. `reproduce.sh` l.14 runs stress models only on `null, impaired_learning, decoder_dependency, capability_loss`, and `pilot_oc` omits it. `mixed` and `sesoi_exact` are absent from every stress model too.
- REVIEW minor ("stated in `simulate.datasets` and the README"): there is no README in the folder.
- READINESS and REVIEW cite `results/SUMMARY.md`, `oc_main_n*.json` and `oc_stress_*.json`, which did not exist at review time.
- READINESS A ("Scoring … tested with an allocated participant who has no logs"): no test is included. I confirmed that it works (`nolog.py`: the row is written, the analysis and `pilot_go` run, and every other cell is identical to `null_pilot_scored.csv`).
- `STATUS_UPDATE.md`, still in the folder, describes draft 1.0 ("blocks of six", "decoder", "add … to the README") and contradicts the current design.
- *Fix:*
  - Add `tests/` with the HTTP service test, the no-log scoring test and the race and overflow tests, and call them from `reproduce.sh`.
  - Correct the four claims.
  - Move `STATUS_UPDATE.md` to `superseded/`.
  - Publish nothing until `SUMMARY.md` exists and has been reread against the prereg text.

**I11. Practice rules can state a tested rule up to a label flip. This is the same leak as round-1 critical 1, at a lower rate.**
- *How:* `generate.py` l.125 draws seven distinct rule *indices*. A practice rule can be the exact complement of R0, R1 or R2: (a AND b) against (¬a OR ¬b).
- *Evidence (`compl.py`, 2,000 IDs):* 110 IDs (5.5%) have a practice rule that is the exact complement of a tested rule. In 59 of 200 IDs a practice rule uses the same two cues as a tested rule (`gen_check.py`).
- *Fix:* sample practice rules from functions sharing no cue pair with R0, R1, R2, P or Q, and assert it in `audit`.

**I12. Concealment of the sequence is described as procedural, but the code gives the whole list to whoever runs the service.**
- `serve()` loads `allocation_list.json`, including `block_sizes`, into the service process. The person deploying and operating it (in practice the investigator) can read every future assignment. The prereg says the list "is held by someone who runs no sessions".
- *Fix:* either:
  - have the list holder run the allocation endpoint; or
  - store only per-position commitments (for example HMAC(list_key, stratum, position) → arm) with the key held by the third party; or
  - at least record a hash of the list in the registration and restrict file access.

  Remove the default list seed 4242 (`allocate.py` l.264) and require `--seed`.

**I13. The master seed controls every label and every token. Its entropy is unspecified, and the default is a date that appears throughout the package.**
- *What depends on it:* tokens are `sha256(seed|pid|…)[:20]`, and the plan RNG is seeded from the same seed. A participant receives their own pid and pre token in the pre plan.
- *Evidence (`seed_bf.py`):* with a date-like seed, the seed is recovered in 0.01 s by searching dates 2020–2030. From it the attacker gets every arm's tokens and every test label (for example the E day-7 Y1 labels).
- *Why it matters:* the default `--seed 20261227` (`generate.py` l.299) is also used in `self_check`, `simulate.py` and the published `materials/example_plans/keys/`.
- *Fix:* require a ≥128-bit random seed with no default for `--out`. Derive tokens with HMAC from a separate key. State the requirement in prereg §12 and DATA_MANAGEMENT.

### Minor

- **M1. `sesoi_exact` is not at the SESOI.** Its true A−E on Y1 is 0.054, not "about 0.06" (prereg l.197; `truth.py`). Power "at the SESOI" is therefore reported at 0.054. Use a logit shift of about 0.37, or relabel it.
- **M2. Monte Carlo "truths" carry noise.** The null truth for H1 is −0.0034 and the H2 truths are about −0.003 (`truth.py`; `true_effects` uses 20,000 persons per arm), but the exact value is 0. Bias and coverage are computed against the noisy value. Use 0 analytically for null components, or many more persons with common random numbers across arms.
- **M3. Round-1 items left unanswered by REVIEW.md:**
  - #20a: prereg l.77 still says "E−A gap within 0.05", while the code uses the upper 80% bound of A−E;
  - #20b: retention is "Y1 or Y2" in `pilot_go` but "Y1 only" in `main_validity` (`analyze.py` l.490);
  - #21: allocation and strata are never exercised in the simulation, and the fast-layer against end-to-end residual-SD check was not done;
  - #22, second part: a sensitivity analysis restricted to participants who met the R0 criterion was not added;
  - #23: wording ("AI-assisted deskilling", prereg l.244).
- **M4. B0 is not on "fresh items"** (prereg l.52). `balanced_items` for B0 (`generate.py` l.137) does not avoid learning cases. 42% of B0 cases appear in learning block 1 and 79% in some learning block (200 IDs).
- **M5. Runner details:**
  - no inter-trial interval in test blocks, so a quick double press answers the next, unseen case;
  - Ctrl/Cmd+A and Ctrl/Cmd+D count as decisions;
  - learning feedback can be dismissed only with the mouse;
  - a timeout on a learning trial shows "No answer." without the correct answer, unlike a wrong answer;
  - a blank calibration answer is logged as 0;
  - no record of page visibility or tab switches during the "unaided" tests.
- **M6. `score.py`:**
  - the interval is computed from UTC dates (`toISOString`), while the window uses the server's local date;
  - `exposure_minutes` = 0 and `n_executed_without_input` = 0 for participants with no logs. They should be blank: a 0 lowers the frozen filler duration if the median is taken over everyone;
  - the complete-case sensitivity requires all four T2 outcomes, not Y1 and the pretest (`analyze.py` l.365).
- **M7. G4 is a log-integrity check.** Given the runner code, `n_executed_without_input` cannot be non-zero unless logs are corrupted. The `--check-ids` half of G4 is a string in `pilot_go`, not computed. Say so in GO_NOGO.
- **M8. G5 (v1) averages the arm means** instead of using the participant-weighted return.
- **M9. Holm couples the families.** H3's threshold depends on H2's p-value, so the exposed-rules verdict changes with the R0 result. That is allowed, but state it.
- **M10. Costs:**
  - the return is assumed at 0.86 but allocation uses 0.85;
  - "136 per arm (median G7 need)" is stale (current `oc_pilot.json`: 134);
  - deployment, HTTPS hosting, backups and staff time are uncosted, though a realistic estimate was requested;
  - the ethics fee is in US dollars, not pounds.

  The totals recompute correctly from `costs.py` (pilot £1,334 × 1.1 ≈ £1,470; +100/arm £7,239; +136/arm £9,293; +160/arm £10,712).
- **M11. Ethics documents:**
  - "IP addresses are not recorded" is true only of the Python service. The institution's HTTPS proxy or web server will log IPs and the `?pid=` query string unless configured otherwise; say so, or require it;
  - `APPLICATION.md` §3 double-counts the session-1 tests ("two short tests; learning and testing a second rule");
  - `APPLICATION.md` says "about 565 allocated", against 567 in COSTS.
- **M12. Service robustness.** Malformed JSON drops the connection without a response (`svc_test.py` step 17). There is no Content-Length cap. A log without `schema` is stored, blocks resubmission, and is then ignored by `score.py`.
- **M13. The saved scenario datasets share common random numbers.** `impaired_learning`, `decoder_dependency` and `mixed` have identical Y1 data (H1 0.07286 in all three; `stat_check.py`). That is fine for comparing scenarios, but state it, and do not present them as independent demonstrations.
- **M14. `summarize.py` omits uncertainty and several rates.** It prints verdict distributions without the Wilson intervals that are in the JSON. It omits the CONDITIONAL, NO-GO, validity-failure and attrition-flag rates, so the pilot n percentiles have no MC uncertainty. The task asked for MC uncertainty on classification rates.
- **M15. The base and differential-attrition models are not MAR given observed data.** Dropout depends on the latent θ, not on observed data, so "missing at random given ability … MI's assumption holds" (`simulate.py` l.16, l.70) is only approximately true (θ is seen through the pretest, B0 and T1). Reword.

---

## REVIEW.md responses checked against the code

| # | Claim | Verdict |
|---|---|---|
| 1 | Probes use practice rules, never tested; the audit asserts no tested rule text reaches a client | **True** (`generate.py` ROLES and `audit`; 42 client files and 200 IDs checked). Caveat: I11 (complements). |
| 2 | H2 is an IUT; N − A reported; exposure_interference added | **True in code** (`main_analysis`). **False** that it was added to "every simulation" (I10). |
| 3 | Separate plans; pre-session identical; service scores the pretest server-side; allocates from a sealed list; client files carry no labels, rule ids or arm; scoring from keys with the arm from the allocation log | **True.** Pre-session identical across arms for 200 IDs; no leaks in 42 client files; pretest scored from the key. |
| 3 | "No repeats, day-7 window enforced, tested over HTTP" | **Partly true** (C2, C3, I3, I10). |
| 4 | Table removed; Y4 in the practised format; H3 identity stated; partial dependency needs positive evidence | **True as coded.** But see I7 and I8 on what Y4 measures and on forced verdicts. |
| 5 | Feasibility wording "checked" | **True** in prereg §2. But see I4. |
| 6 | Filler runs for a fixed wall-clock time; pairs fixed; the simulation logs the same duration | **True.** |
| 7 | Input event recorded; keyboard decisions; `--check-ids 600` | **True** (`results/self_checks.txt`). The counter is a log-integrity check (M7). |
| 8 | Baseline mean-imputed; T1 and T2 by chained equations; a row for every allocation; arm from the log; tested with a no-log participant | **True** (`nolog.py`). The test itself is not in the package. |
| 9 | Chained MI within arm; the same m datasets for all contrasts | **True.** Imputations for E are unchanged when A's data are altered (`mi_check.py`). |
| 10 | One 90% level; Y1 and R0 both in `main_go` | **True.** |
| 11 | Larger sample made explicit; power in SUMMARY | Tiers **true**. SUMMARY **not yet generated**. |
| 12 | Unseen cases first; seen flag; sensitivity analysis | **True.** Seen share over 200 IDs: T1 Y1 0.000, T2 Y1 0.035, Y4 0.035. |
| 13 | Service links; days 7–9; accepted once; interval computed; sensitivity | **True for GET.** Not enforced on `/log`; d7 restartable (I3). |
| 14 | `raw_reveal_ms` = time from onset to first reveal | **True** (`experiment.html` l.63). |
| 15 | Ethics fixes | **True as written:** 3 attention checks matches the runner's one per session; withdrawal deadline consistent across CONSENT, DEBRIEF, APPLICATION and DATA_MANAGEMENT; GDPR placeholders present. But C1 (debrief exposed) and M11. |
| 16 | Prior work credited with DOIs | **True.** The DOIs are of the correct form for the three papers (not resolved online here). |
| minor | σ 0.125 → 92 | **True** (2·10.507·0.015625/0.0036 = 91.2 → 92). |
| minor | t inference; `t_quantile(0.025, 197)` = 1.9721 | **True.** Matches scipy to 5 decimals at df 197, 10, 3.5, 58, 2 and ∞; `t_sf` matches to 1e-14. |
| minor | G6 within arm | **True.** |
| minor | Stale `null_pilot_analysis.json` regenerated | **True.** But `invariant_audit.txt` is now stale (I5). |
| minor | Encoded-support sensitivity added | **True.** |
| minor | Single draws stated "in the README" | **False:** no README (I10). |
| minor | Regression-to-the-mean wording | **True.** Its second half (criterion-met sensitivity) was not done (M3). |
| extra | Random blocks of 6, 9 or 12; audit numbers | **True** (`results/allocation_audit.txt` reproduces the logic). Its argument that block boundaries add nothing to the convergence guess is correct. But concealment rests on assumptions the code does not meet (C2, I12). |
| extra | v0 thresholds kept and computed | **Partly true** (I6). |
| extra | Monte Carlo intervals on every rate | **True in the JSON** (Wilson). Not all are shown in SUMMARY (M14). |

---

## Claims verified as correct (independent recomputation)

- **Labels and encodings.** Over 200 IDs (seed 987654321), every label was recomputed from rules parsed from their *text* (an evaluator independent of `apply_rule`), and every z from my own M·x: 0 mismatches (`gen_check.py`). `generate.py --check` passes. The A and E plans match.
- **The pre-allocation client session is byte-identical across arms** for 200 IDs, and in the live service. No client file contains a test or probe label, a `rule` or `arm` key, or a tested rule's text. Rule text appears only in probe blocks.
- **Decision-tree depth and certificate complexity** (raw and encoded) and encoded support match `invariant_audit_rules.json` for 12 random rules (`ia_check.py`). The distributions D_enc = C_enc = {2: 8, 3: 16, 4: 24, 5: 32, 6: 40} and D_raw = C_raw = 2 are correct.
- **Statistical routines:**
  - the complete-case ANCOVA with HC3 matches my numpy computation in all six saved datasets (for example impaired_learning: est 0.07286, se 0.02412, df 165);
  - Rubin's rules with the Barnard–Rubin df match my computation (est 0.076894, se 0.024237, df 157.66, df_com 197);
  - the Wilson–Hilferty χ² quantiles are within 0.02 of scipy for df 25–198;
  - the σ_UCL direction is correct;
  - Holm is correct on edge cases;
  - the TOST p-values and CIs are correct;
  - the χ²(2) attrition p = exp(−x/2) is correct;
  - the IUT p is the larger p;
  - the H3 sign, and the sign of the Y4 one-sided test (A − E), are correct.
- **The go/no-go code matches GO_NOGO.md** for G1–G3, G5–G7 (v1), `main_validity` and `main_go`, apart from the caveats in M3 and M8.
- **The stress models are implemented as described:**
  - heterogeneous: effect × (1 − 0.5θ) plus E-only noise;
  - ceiling: +1.3 logits on learnable outcomes;
  - correlated: shared residual with ρ = 0.6 and rule offsets;
  - differential attrition: E dropout 0.268 against A 0.157;
  - MNAR against: A 0.178 against E 0.132;
  - MNAR toward: E 0.168 against A 0.143.

  The heterogeneous null has a true H1 of only 0.0026 (a negligible Jensen effect). The ceiling model halves the impaired-learning effect, to 0.041.
- **The fast and end-to-end simulation layers agree** within sampling error on the means and SDs of the pretest, B0, criterion rate, T1 and T2 outcomes and feasibility (`layers.py`). Feasibility is slightly lower in the logs layer because of its 1% timeouts.
- **`costs.py` arithmetic and the COSTS.md totals are correct.** Session durations, payments, the attention-check count, the day 7–9 window and the withdrawal deadline are consistent across CONSENT, RECRUITMENT, APPLICATION, COSTS, the prereg and the code.
- **The runner script parses** (`node --check` on the extracted script). Specifically:
  - a held key is ignored (`e.repeat`);
  - listeners are removed on finish;
  - a timeout records `response: null` with no input event;
  - criterion stopping skips the remaining R0 blocks;
  - unaided test blocks never show the reveal;
  - E's Y4 shows features with no reveal;
  - the log fields match what `score.py` reads.
