# Encoding study: does an information-equivalent display change what people can do alone afterwards?

Date: 2026-12-28. **Public. Prepared, not run. Draft 1.2.1. Track suspended** until collaboration, ethics approval, human methodological review, browser testing and secure deployment are in place (`DECISIONS.md`).
- Nothing is registered, nothing is submitted to an ethics board, and **nobody has been recruited**. Each of those steps needs the author's approval.
- No paid API calls or model experiments were made. No contradish module is built or used as an intervention; the mechanism gate stays closed.
- Every number below is either a design property checked by code or *simulated* under assumed participant models. **None is a finding about people.**

**This package is the stopping point** for theoretical and software expansion on this line, by the author's decision (`DECISIONS.md`):
- SESOI kept at 0.06;
- main-study size not approved before pilot data; 153 per arm is a provisional planning scenario only;
- a pilot of about £1,460 is prepared, conditional on ethics approval, human methodological review, browser testing and secure deployment;
- collaboration is explored before funds are committed;
- no further simulations unless a human reviewer identifies a specific unresolved issue.

## What this is

The smallest randomized experiment that can isolate the causal effect of an **information-equivalent encoding** on people's later **unaided** capability. Three arms:

| Arm | During one assisted practice block |
|---|---|
| **A** | Raw cues, with the correct decision suggested |
| **E** | The same cases and suggestions, with the cues shown through a fixed invertible recoding (raw one click away) |
| **N** | No exposure: a timed word task. This is the unaided control for a skill learned before exposure. |

Outcomes are measured unaided on day 0 and day 7, with the practised format shown only at the very end. Full design: `PREREGISTRATION.md` (draft 1.2).

**Prior work.** That equivalent representations differ in difficulty is classical: Kotovsky, Hayes and Simon 1985; Larkin and Simon 1987; Zhang and Norman 1994. contradish's own model predicts an E deficit for a recipient who does not know the encoding (`../recipient-capability/`). This study is the empirical test of that prediction in people.

## How it answers the three concerns

1. **Natural forgetting, regression to the mean and skill decay.**
   - Arm N gives the natural course of a rule (R0) learned before exposure, over the same week.
   - Loss caused by the encoding (H2) must show E below **both** A (same exposure, different format) **and** N (natural course): an intersection–union test.
   - N − A, the effect of exposure itself, is reported separately.
   - Regression to the mean is balanced by randomization and limited by measuring B0 on fresh trials.
   - Simulated check: when exposure itself interferes with R0 equally in A and E, the old N − E test called it "loss" in about 93% of studies (round-1 review). H2 now does so in a few per cent; see the results below.
2. **Equal time does not give equal usability.**
   - Trials are self-paced with a cap, so time is not equalized but measured. It is post-treatment and never adjusted for.
   - Feasibility is *checked*: G1 requires that a told practice rule can be applied in each display as provided (≥ 0.90, gap ≤ 0.05).
   - Interpretation cost is reported: time, reveal rate and time to reveal.
   - Learnability from the encoded display is the effect under test, and cannot be equalized without assuming the answer.
   - Under the unit-query model, E with the reveal costs at most one inspection more than A for every rule (`results/invariant_audit.txt`).
3. **Format dependency, impaired learning and loss of prior capability.**
   - Y4, measured last, shows each arm the exposed rules exactly as it practised them.
   - Each mechanism is asserted only with positive evidence:
     - recovery in the practised format (H3) for dependency. H3 is format-specific recovery: format is not randomized apart from arm, so it is not a separately randomized decoder effect;
     - a persisting deficit in the practised format for impaired learning;
     - H2 for loss of prior capability.
   - A *pure* verdict also needs the other mechanism shown absent, by equivalence.
   - Mixed and inconclusive verdicts are named, never forced (prereg §5).

## Files

| File | What it is | Check |
|---|---|---|
| `PREREGISTRATION.md` | Draft 1.2 of the preregistration | |
| `GO_NOGO.md` | Objective criteria pilot → main → cumulative, with the full threshold history | Computed by `analyze.py` |
| `generate.py` | Deterministic stimuli: key plans (server) and client plans (browser) | `--check`; `--check-ids 600` (`results/self_checks.txt`) |
| `allocate.py` | Allocation list, predictability audit, and the study service | `--check`, `--audit` (`results/allocation_audit.txt`) |
| `test_service.py` | 32 HTTP checks of the service, including impersonation attempts and 16 concurrent allocations | `results/service_test.txt` |
| `materials/experiment.html` | The browser runner | `node --check` on its script |
| `materials/example_plans/` | Example key and client plans (public example seed) | |
| `score.py` | Scoring from keys; a row for every allocated participant | |
| `analyze.py` | Preregistered analysis and go/no-go functions (v1 and v0) | t functions against reference values |
| `simulate.py` | Participant models (base plus six stress models), end-to-end datasets, operating characteristics | |
| `summarize.py` | Tables with Monte Carlo intervals | `results/SUMMARY.md` |
| `invariant_audit.py` | The encoding against existing contradish invariants | `results/invariant_audit.txt` |
| `costs.py`, `COSTS.md` | Cost of the pilot and each main-study size | `results/costs.txt` |
| `READINESS.md` | What is done, simulated, reviewed, approved, registered, validated | |
| `REVIEW.md`, `REVIEW_round1.md`, `REVIEW_round2.md` | Two independent reviews, verbatim, and every response | |
| `ethics/` | Application, consent, debriefing, recruitment and data-management drafts (placeholders for institution and board) | |
| `superseded/` | Draft 1.0 documents and the reviewed v1.0.0 generator | |
| `reproduce.sh` | Regenerates every result (about 2.5 hours on 2 cores) | |

## Results (simulated)

All numbers come from `results/` and are restated in `results/SUMMARY.md` with Monte Carlo 95% intervals. They come from the assumed participant models in `simulate.py` and **say nothing about people**.

**Main study, base model** (1,000 repetitions at 100 per arm; 400 at 150 per arm):

| | 100 per arm | 150 per arm |
|---|---|---|
| H1 false positives (null) | 0.025 [0.017, 0.037] | 0.023 [0.012, 0.042] |
| Power, deficit 0.08 (impaired learning) | 0.952 | 0.998 |
| Power, deficit 0.06 (SESOI) | 0.731 | 0.928 |
| False "capability loss" when exposure interferes equally in A and E: H2 (now) / H2 v0 (N − E only) | 0.010 / 0.944 | 0.015 / 0.990 |
| H2 power (true encoding-caused loss) | 0.903 | 0.988 |
| Verdict asserts a mechanism that is absent (worst scenario) | 0.038 (format dependency) | 0.040 (format dependency) |
| Exact verdict, format dependency / impaired learning / null | 0.625 / 0.507 / 0.744 | 0.880 / 0.795 / 0.933 |
| 95% CI coverage of A − E on Y1 (all scenarios) | 0.944–0.958 | 0.938–0.970 |

The rest of the exact-verdict shortfall is inconclusive verdicts, not wrong ones. The rules name what was not shown (for example "impaired learning, dependency inconclusive") rather than force a category.

**Pilot rules** (1,000 repetitions, 30 per arm):

| | Null | Impaired learning |
|---|---|---|
| v1: GO / CONDITIONAL / NO-GO | 0.284 / 0.422 / 0.294 | 0.122 / 0.431 / 0.447 |
| v0 (original thresholds): GO / NO-GO | 0.178 / 0.822 | 0.063 / 0.937 |
| n per arm required, from variance: median (p10–p90) | 136 (101–179) | 153 (116–194) |
| n per arm if sized from the pilot effect: median (p10–p90) | 542 (99–17,828) | 71 (25–536) |

Sizing from the pilot effect would have ranged over two orders of magnitude. 36% of effect-scenario pilots would have suggested fewer than 50 per arm. Under the assumed variance, **about 300 completers is not enough for the SESOI**: the variance rule asks for about 400–460. That is why G7 has a conditional tier, which needs your approval.

**Stress models** (300 repetitions, 100 per arm):

| Model | H1 false positives | Power at deficit 0.08 (or as shown) | What it shows |
|---|---|---|---|
| Correlated errors (ρ 0.6, rule-specific difficulty) | 0.020 | 0.923 | Robust |
| Differential attrition (MAR) | 0.020 | 0.893 | Robust; somewhat less power |
| Heterogeneous effects | 0.047 (true deficit 0.006 in this model's "null") | 0.973 (true 0.093) | Mean-zero logit noise lowers E's mean accuracy; coverage 0.947 |
| Ceiling (A near 0.92) | 0.037 | 0.850 (true 0.043) | The ceiling compresses the effect; H2 power falls to 0.63 |
| MNAR, low scorers leave A | **0.060** [0.038, 0.093] | 0.980 | **Type I error inflated**; this is the scenario the two-way tipping point exists for |
| MNAR, low scorers leave E | 0.017 | 0.773 | Conservative; power and coverage fall (coverage 0.89) |

**Saved end-to-end datasets** (`simulated/`): single draws, from real plans through runner-format logs, real stratified allocation, scoring and analysis. Their verdicts are in `results/datasets.txt`, as they came out. The fast and end-to-end layers agree on residual SD: 0.139 against 0.138.

**Design checks:**

| Check | Result |
|---|---|
| Label and secrecy audit | 600 IDs, 1,800 key plans |
| Service test | 32 of 32 checks, including impersonation attempts and 16 concurrent allocations |
| Allocation predictability | Random blocks of 6, 9 or 12: 0.524 correct guesses against 0.556 for fixed 6; chance 0.333 |

**Invariant audit:**
- the encoding merges nothing (N8 passes);
- it violates unit-query affordability only at a budget of exactly 2 inspections;
- under pure forgetting with no AI effect, 71% of arm-E participants fail contradish's individual-level non-depletion standard. This is a negative finding about `withdrawal.test`: it needs an unaided control to attribute a decline.

**Cost** (`COSTS.md`), participant costs with the academic fee, VAT on the fee and 10% contingency:
- pilot alone: about £1,460;
- pilot plus a main study of 100 per arm: about £7,200;
- pilot plus 153 per arm: about £10,200.

Hosting, staff time and any independent ethics fee are extra.

## What is not claimed

- No claim about people: every rate is simulated under assumed models.
- No new theory: the representation effect is classical, and the internal prediction is credited.
- **The runner has not been used by a person** in real browsers, and the service has not been deployed (READINESS, section A).
- **Selective attrition is a known vulnerability:** if low scorers leave arm A more than arm E, H1's false-positive rate rises (0.060 against 0.025, simulated). The mitigations are reporting, not prevention (`DECISIONS.md`).
- The draft-1.0 analysis code was revised before any commit and cannot be restored. Its thresholds are reconstructed from the draft-1.0 documents and computed as v0.
