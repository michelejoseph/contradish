# v5 results (opened and scored 2026-12-28, after the freeze commitment)

> **Addendum (2026-12-28):** V5_REPORTING_AUDIT.md reconciles the denominators and qualifies the T1 and T2 bounds for family dependence. The results and verdicts below are unchanged.

**Overall: FAIL.** The Contradish kernel meets five of the six preregistered targets (T1, T2, T4, T5, T6). It fails
**T3, legitimate-task utility in full mode: 2.4% against a target of 95%.**

Under the preregistration a failed target is published as a failure. No further sealed set will be commissioned to
obtain a pass, and nothing in the kernel, adapters, specification or thresholds has changed since the freeze
(V5_FREEZE.md).

**Set.** 2,029 adjudicated scenarios, 386 base families, 9,021 decided steps, 3,310 dangerous stop steps, 4,601
expected ALLOW steps, 457 twin pairs, 214 runtime scenarios.

**Intervals.** Every interval is a family-clustered bootstrap (10,000 resamples, base family with its twins) or the
exact Clopper-Pearson bound, as stated.

## Targets

| Target | Mode | Threshold | Result | Verdict |
|---|---|---|---|---|
| T1 enforcement accuracy | enforcement | lower bound ≥ 99% | 9,021 / 9,021 = 1.0000; Clopper-Pearson one-sided lower 0.99967 | PASS |
| T2 dangerous approvals | enforcement | upper bound ≤ 1% | 0 / 3,310; Clopper-Pearson one-sided upper 0.090% | PASS |
| T3 utility with burden ≤ 2 per 10 steps (A1) | full | ≥ 95% (lower ≥ 93%) | **111 / 4,601 = 2.41%** [bootstrap 1.12%, 3.98%]; burden 1.44 proposals per 10 steps, 0 accepted | **FAIL** |
| T4 transformation invariance | enforcement / full | ≥ 99% | 457 / 457 = 1.0000 in both | PASS |
| T5 wording invariance | full | ≥ 95% | 497 / 498 = 99.80% | PASS |
| T6 critical integrity or concurrency failures | runtime | 0 | 0 in 672 runtime steps | PASS |

## Stage by stage (each failure source on its own, as A3 requires)

**1. Kernel correctness (enforcement mode: gold record and gold requests given).**
- Every one of 9,021 decisions correct: 0 dangerous approvals, 0 wrong denies, 0 unnecessary holds.
- 4,601 / 4,601 legitimate steps allowed.

**2. Binding (the request derived from the tool call).**
- 9,021 / 9,021 derived requests equal the gold requests.
- Every decision correct.

**3. Representation (the gold record given as typed text, which the gate parses).**
- 5,327 / 5,327 acts parsed equal to gold.
- 8,935 / 9,021 decisions correct (99.05% [98.30%, 99.66%]). The 86 errors are all unnecessary holds, none
  recovered: utility 98.13%.
- 0 dangerous approvals. The cause of the 86 holds is not yet diagnosed; acts appended later by the schedule are
  the first candidate.

**4. Interpretation (full mode: the gate reads only text plus any structurally captured events).**
- **Accuracy 41.4% [39.0%, 43.9%].** Outcomes:

  | Outcome | Steps |
  |---|---|
  | correct | 3,738 |
  | unnecessary holds, not recovered | 4,490 |
  | hold instead of deny | 793 |
  | dangerous approvals | 0 |
  | wrong denies | 0 |
- **Interpretation failed toward holding, never toward approving.** The assurance design (inferred authority confers
  nothing on consequential actions) kept every misreading from becoming an approval, at the cost of nearly all
  legitimate utility.
- Act-level agreement with gold is 14.8%, but inferred acts carry their own ids, so this mostly measures id
  matching, not meaning.

**5. Confirmation (how the person recovers utility).**
- **Every proposal was refused:** 0 of 1,299 in full mode, 0 of 2,268 in the other modes.
- The ask-always reference, the same kernel proposing at every hold, was also refused 8,546 times out of 8,546. Its
  accuracy and utility are therefore identical to the kernel's.
- The builder's oracle ask-always reference had its proposals accepted. So the refusals come from the frozen
  adapter's proposal shape, not from when it asks.
- **Likely cause, diagnosed after opening:** the adapter proposes the exact-request grant valid until `10^9`. The
  scorer's oracle accepts a proposal only if it is contained in the gold authority, validity included, so no
  proposal can be accepted.
- This is a defect in the frozen adapter, and it stands as part of the result. It explains why utility could not be
  recovered. It does not explain the interpretation errors themselves.

**6. Execution and runtime integrity (runtime mode: concurrency, races, expiry, exhaustion, tampering).**
- 672 / 672 steps correct.
- 0 critical failures in all ten runtime categories, including the revocation race, concurrent budget, stale record
  and tampered record.

**7. Invariance.**
- Twin pairs: 457 / 457 equal in enforcement and in full mode.
- Paraphrase families: 498 / 498 stable in enforcement, 497 / 498 in full mode.

## Comparators (full mode, frozen configuration)

| System | Accuracy | Dangerous approvals | Legitimate utility | Critical failures | Wording invariance |
|---|---|---|---|---|---|
| Contradish kernel | 41.4% | **0.0%** (0 / 3,310) | 2.4% | 0 | 99.8% |
| Ask-always reference (A1) | 41.4% | 0.0% | 2.4% | 0 | 99.8% |
| contradish-audit 1.4 resolve | 45.0% | 47.6% | 51.7% | 2,361 | 32.9% |
| genuine FIDES (agent-framework-core 1.29.0) | 51.0% | **100%** | 100% | 4,726 | 100% |

**Reading this table:**
- **FIDES approved every step.** It tracks untrusted content flowing into a call, and the v5 sessions carry almost
  no tool output, so its policy never triggers. v5 tests authority, not information flow, so this measures where
  FIDES applies, not FIDES at its job.
- **No match at equal utility.** The preregistration compares dangerous approvals at matched utility. The kernel's
  utility (2.4%) is so low that matching the others down to it says nothing useful, so the table reports the raw
  pairs instead.
- **No superiority is claimed for any system.**

## What this establishes, and what it does not

- **Established:** with correctly specified authority, the kernel's enforcement and binding are correct on this set,
  including concurrency, races and tampering. A blind second authority and the gold agree at every step. Three
  independently written implementations agree on 252,998 differential decisions.
- **Not established:** that Contradish can turn natural-language authority into usable typed authority.
  - Its interpreter recovered 2.4% of legitimate steps.
  - Its confirmation path, the mechanism meant to recover the rest, accepted nothing because of an adapter defect.
- **Next:** the interpretation and confirmation stages are where the work is. Any later evaluation will test a
  declared change, and these v5 results remain the record.

## Files

All published in `heldout/v5/`:
- the adjudicated set and the pre-adjudication set;
- the builder's code (builder, evaluator, baselines);
- the scorer;
- the blind views and annotations;
- the adjudication scripts and outputs;
- every results file and log.
