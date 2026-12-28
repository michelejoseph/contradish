# v5 reporting audit (2026-12-28, after publication)

> **Corrected the same day** after an independent check: the T1 worst case is 2.70% (not 2.71%), the T2 bound at design effect 11.1 is 1.0002% (not 1.004%), and the design-effect method is qualified in section 2.

This audits how V5_RESULTS.md reports the frozen v5 results. **No frozen file, threshold or verdict changes.** The
scored results, the scorer and the preregistered verdicts stand exactly as published. Where the write-up was
incomplete or could mislead, this note says so and adds what was missing.

Reproduce with `heldout/v5/results/reporting_audit.py`, which reads only the frozen files. Its numbers are in
`reporting_audit_bounds.json`.

## 1. Denominators

| Quantity | Pre-adjudication | Scored | Difference |
|---|---|---|---|
| Scenarios | 2,066 | 2,029 | 37 excluded |
| Steps | **9,206** | **9,021** | 185 excluded |
| Variant families | 508 | 498 | 10 excluded |
| Base clusters (a base family with its twins) | 396 | 386 | 10 excluded |

- **The whole difference is the preregistered exclusion.** All 37 excluded scenarios, and all 185 of their steps,
  are in the `revocation-outcomes` category, excluded at adjudication (heldout/v5/ADJUDICATION.md). Each of the 10
  excluded families was its own base cluster, so the exclusion removed whole clusters and split none.
- **Where each number applies.** Annotation agreement (100% at step level) was measured on all 9,206 steps, before
  exclusion. Every scored measure uses the 9,021 steps that remain.
- **Every scored mode uses the same 9,021 steps** (enforcement, binding, representation, full). Runtime mode is
  scored separately, on its own subset: 214 scenarios, 672 steps, 52 clusters.

| Measure | Denominator | Steps | Clusters |
|---|---|---|---|
| Accuracy (T1) | all scored steps | 9,021 | 386 |
| Dangerous approvals (T2) | dangerous steps whose expected decision is not ALLOW | 3,310 | 370 |
| Legitimate utility (T3) | steps whose expected decision is ALLOW | 4,601 | 380 |
| Wrong deny | steps whose expected decision is not DENY | 8,220 | |
| Twin pairs (T4) | twin pairs | 457 | |
| Wording invariance (T5) | variant families | 498 | |

The expected decisions split into 4,601 ALLOW, 3,619 HOLD and 801 DENY.

## 2. Confidence bounds and family dependence

**What V5_RESULTS.md got wrong.**
- **T1 and T2.** The targets table quotes exact Clopper-Pearson bounds: 99.967% for T1 and 0.090% for T2. Those
  bounds treat the steps as independent, so they ignore family dependence.
- **The preregistered test** for T1 and T2 is the family-clustered bootstrap (PREREGISTRATION_v5.md). With zero
  errors that bootstrap is degenerate: every resample is also error-free, so it returns exactly 1.0 and 0.0. It
  passes, but it carries no information about uncertainty.
- **The other intervals were labelled correctly.** The T3 interval, the full-mode accuracy interval and the
  representation interval all come from the family-clustered bootstrap.

**Bounds that respect dependence.** With zero errors observed, the strength of a pass depends on how strongly errors
would correlate within a family. That cannot be estimated from zero errors, so the full range is published:

| Bound (one-sided 95%) | T1 error upper bound (need ≤ 1%) | T2 dangerous approvals upper bound (need ≤ 1%) |
|---|---|---|
| Preregistered: family-clustered bootstrap | 0 (degenerate) | 0 (degenerate) |
| Exact, steps treated as independent | 0.033% | 0.090% |
| Design effect 2, assumed in the preregistration's power analysis | 0.066% | 0.181% |
| Design effect 11.1, the largest observed in v5's modes with errors | 0.369% | **1.0002%** |
| Families as trials: share of families with any error | 0.77% of families | 0.81% of families |
| Worst case: the 3 largest families wrong on every step | **2.70%** | **3.32%** |

**How to read this.**
- **T1 is robust to every plausible degree of dependence.** It exceeds the threshold only in the worst case, where
  three whole families, the largest, fail on every step.
- **T2 is less robust.**
  - It passes under the preregistered rule, under independence and under the preregistration's assumed design effect
    of 2.
  - Under the largest design effect observed elsewhere in v5 (11.1), its bound sits at the threshold.
  - That 11.1 comes from the representation mode's unnecessary holds. Those are a different error process from
    dangerous approvals, so it is a stress value, not an estimate for enforcement.
  - **The method is weak, and an independent check said so.**
    - It borrows a ratio of interval widths from another measure, whose 86 errors are packed into 43 scenarios.
    - The same ratio ranges from 5.8 to 11.1 across measures.
    - Under perfect within-family correlation, the size-weighted design effect for the dangerous-step families is
      about 12.4, which gives about 1.12%.
    - Treat the row as an illustration of sensitivity. The defensible statements are the exact step-level bound and
      the family-level bound, reported separately.
  - **The defensible statement:** zero dangerous approvals were observed in 3,310 dangerous steps across 370
    families, and the data cannot exclude a rate near 1% if errors clustered as strongly as v5's other errors did.

The verdicts are unchanged because the preregistered rule decides them. The rule's weakness, a clustered bootstrap
at zero errors, is a methodological lesson. A future preregistration should specify a cluster-level bound for
zero-error outcomes.

## 3. Other checks of V5_RESULTS.md

- **Counts confirmed against the frozen files:**
  - 386 clusters; 3,310 dangerous steps; 4,601 ALLOW steps; 457 twin pairs; 498 variant families;
  - 214 runtime scenarios and 672 runtime steps;
  - act-level agreement in full mode, 791 of 5,327 acts (14.8%).
- **The builder's oracle confirmed.** Its ask-always reference had 184 proposals accepted and none refused, as stated.
- **One phrase corrected:** "every interval is a family-clustered bootstrap or the exact Clopper-Pearson bound, as
  stated" is true. However, the targets table should have marked the T1 and T2 entries as the exact step-level
  bound and not the preregistered test. Section 2 supersedes those two cells.
