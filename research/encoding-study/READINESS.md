# Readiness checklist

Status as of 2026-12-28. Each item says what it is, its status, and the evidence. "Done" means done and checked. Nothing in sections D–F has been started, and none of it is started without the author's approval.

## A. Engineering (done; checked by code)

| Item | Status | Evidence |
|---|---|---|
| Deterministic stimulus generator: key plans (server) and client plans (browser); practice rules for probes; test items take unseen cases first | Done | `python3 -I generate.py --check` |
| Label and secrecy audit over every planned participant ID: labels, encodings, no tested rule text, no test labels, no arm or rule identity in client files | Done for 600 IDs (1,800 key plans) | `results/self_checks.txt` |
| Study service: secret token credentials, allocation after the pretest from a sealed list, pretest scored server-side, a lock around every state change, idempotent resumption, sessions accepted once, day-7 window on fetch and log, debriefing released after session 2, size and schema checks, list exhaustion handled | Done; 34 checks pass, including 16 concurrent allocations | `results/service_test.txt` (`test_service.py`) |
| High-entropy master seed; tokens by HMAC; the generator refuses short seeds | Done | `generate.py` |
| Allocation concealment and predictability audit | Done; random blocks of 6, 9 or 12 adopted, and the limits stated | `results/allocation_audit.txt` |
| Runner: token links, resumption, retried log posts, keyboard and click decisions with the input event recorded, modifier and held keys ignored, a 400 ms blank between trials, timeout rule, timed filler, time to reveal, tab-switch counts | Done; script parses (`node --check`) | `materials/experiment.html` |
| Scoring from keys, arm from the allocation log, a row for every allocated participant, fidelity count that can fail | Done; tested with an allocated participant who has no logs | `score.py`; `REVIEW.md`, finding 8 |
| Log integrity (v1.2.1): the service refuses empty, duplicated, wrong-block and wrong-session logs; the scorer counts only valid first records; explicit timeouts score as incorrect, absent records as missing; incomplete blocks go to imputation, with no exclusions; non-estimable contrasts (including arms with under 10 observed values) are reported as such, never as a decision | Done; 39 regression checks pass (19 of the first 25 failed on draft 1.2); independently verified | `results/integrity_test.txt` (`test_integrity.py`); `REVIEW.md`, round 3 |
| Analysis: ANCOVA with HC3, t inference, chained-equation multiple imputation, Rubin's rules, H2 intersection–union test, TOST, Holm, tipping point, sensitivity analyses, classification with mixed and inconclusive verdicts | Done | `analyze.py`; t functions checked against reference values |
| Go/no-go functions, with v0 thresholds kept and computed | Done | `analyze.pilot_go`, `main_validity`, `main_go`; `GO_NOGO.md` |
| Invariant audit (interpretation cost against existing contradish invariants) | Done | `results/invariant_audit.txt` |
| One-command reproduction of every result | Done | `reproduce.sh` |
| **Not done:** runner exercised by a person in real browsers and devices | **Open** | Needed before the pilot: a staff dry run on 2–3 browsers, with timing |
| **Not done:** service deployment behind HTTPS (proxy configured not to log IP addresses or URLs), backups, platform integration (token links, completion codes, the day-10 debriefing message) | **Open** | Institutional infrastructure |

## B. Simulation evidence (done; assumptions, not estimates)

| Item | Status | Evidence |
|---|---|---|
| End-to-end datasets (plans → runner-format logs → real stratified allocation → score → analysis) for six main-study scenarios and a pilot-size null | Done. These are single draws with common random numbers, and their verdicts are reported as they came out (several are inconclusive, as the rules allow). | `simulated/`, `results/datasets.txt` |
| The fast simulation layer agrees with the end-to-end layer | Done: residual SD 0.139 against 0.138 | `simulated/LOGS_MANIFEST.json` |
| Operating characteristics: type I error, power, equivalence, GO rates, verdict accuracy, with Monte Carlo 95% intervals; base model at 100 and 150 per arm | Done | `results/SUMMARY.md`, `results/oc_main_n*.json` |
| Stress models: heterogeneous effects, ceiling, correlated errors, differential attrition, missing not at random in both directions | Done | `results/oc_stress_*.json`, `results/SUMMARY.md` |
| Pilot rules under v1 and v0 thresholds; variance-based against effect-based sizing | Done | `results/oc_pilot.json` |
| **Limit:** every simulated number depends on an assumed participant model. They show how the rules behave, not what people will do. | Stated | Preregistration §9 |

## C. Independent review

| Item | Status | Evidence |
|---|---|---|
| Round 1 by a separate agent: 3 critical, 13 important and 7 minor findings | Done; all answered | `REVIEW_round1.md`, `REVIEW.md` |
| Round 2 by a fresh agent: 3 critical, 13 important and 15 minor findings | Done; all answered in draft 1.2 | `REVIEW_round2.md`, `REVIEW.md` |
| Round 3, an outside reproduction relayed by the author: stored analyses, pilot scoring, ID audit and service tests reproduced; three implementation failures reported | Done; all three reproduced and fixed in draft 1.2.1, with regression tests | `REVIEW.md`, round 3; `results/integrity_before_fix_v1.2.txt` |
| **Not done:** review by a human methodologist or statistician, and by the author | **Open** | Recommended before freezing. **Flagged items:** (1) the estimability floor of 10 observed values per arm per outcome (draft 1.2.1, prereg §6), its value and whether a floor is the right remedy; (2) the selective-attrition vulnerability (`DECISIONS.md`) |

## D. Ethics approval (not started)

| Item | Status |
|---|---|
| Choose the institution and board; fill the placeholders (institution, board, DPO, repository, platform) | Open: author's decision |
| Submit `ethics/APPLICATION.md` with its attachments | **Not submitted** (requires the author's approval) |
| Approval received | No |

## E. Preregistration (not registered)

| Item | Status |
|---|---|
| Author's decisions: SESOI, the G7 bands, pilot size, payment rates | Open (`GO_NOGO.md`, `COSTS.md`) |
| Freeze code and documents; record SHA-256 hashes; set and secure the master seed and the allocation-list seed | Open |
| Register on OSF | **Not registered** (the author registers) |

## F. Empirical validation (none yet)

| Item | Status |
|---|---|
| Pilot (about 90 participants) | **Not run; nobody recruited** |
| Pilot go/no-go decision | Not made |
| Main study | Not run |
| Any claim about real people | **None is made.** Every number in this package is simulated or a design property. |

**Author's decisions (2026-12-27, `DECISIONS.md`):**
- this package is the stopping point;
- the pilot (about £1,460) is conditional on sections C (human review), D (ethics), and A's open items (browser testing, secure deployment), and on explicit approval;
- the main-study size is not approved before pilot data;
- the academic platform rate needs an institutional email address, which an academic collaborator would provide.
