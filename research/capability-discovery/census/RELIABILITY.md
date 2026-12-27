# Second, blinded coding of the census: agreement and what it does to the verdicts

Date: 2026-12-27. Public. Neither coding has been changed; both are published (`census.json` with `census_addendum1.json` for coder 1, `coder2.json` for coder 2). Re-derive every number with `python3 reliability.py`; output is in `reliability_results.txt` and `reliability_results.json`.

## How the second coding was done

`PROTOCOL.md` invited an independent second coding. Coder 2 was a separate agent session given only the frozen protocol, its deviations, addendum 1 and a list of the 27 units (identifier, source and description, with no codes). It was told not to read anything in this repository or search for the census, and reports that it did not. It read the original sources itself, at the depth recorded per unit in `coder2.json`, and coded every field with an evidence locator.

Two limits matter for reading the agreement:

- **Blinding was by instruction only.** No technical barrier stopped the agent from reading coder 1's files. Its report says it read none, and I have no evidence otherwise, but this cannot be checked.
- **Both coders are Claude.** Agreement between two instances of one model is not the independence that a human second coder would give. *(Corrected 2026-12-27; see "Corrections" at the end.)* The direction and size of the effect on agreement are unknown. Shared tendencies could raise agreement. Other differences between the sessions could lower it: reading depth, the sources available to each, and whether evidence was weighed before or after freezing. So could the second coder's different operating context.

The protocol fixed no procedure for resolving disagreements, so none is applied here. Both codings stand side by side.

## Agreement per field

Percent agreement and Cohen's kappa over 27 units.

| Field | Agreement | Kappa |
|---|---|---|
| level | 0.704 | 0.491 |
| borderline | 0.630 | 0.043 |
| objective | 0.778 | 0.239 |
| representation | 0.481 | 0.119 |
| transformation | 0.370 | 0.229 |
| generalization | 0.370 | 0.205 |
| verification | 0.593 | 0.402 |
| reuse | 0.704 | 0.323 |
| rounds | 0.704 | 0.392 |
| cost_discovery | 0.889 | 0.777 |
| cost_verification | 0.852 | 0.571 |
| cost_storage | 0.926 | 0.000 |
| cost_execution | 0.704 | 0.339 |
| net_reported | 0.556 | 0.000 |

Kappa is 0 for storage cost and net_reported because coder 1 used a single value for every unit, so chance agreement is the whole of it.

Reliability is **poor for the provenance components** that the decision rules depend on: representation (kappa 0.12), transformation (0.23) and generalization (0.21). It is moderate for level (0.49) and verification (0.40), and good only for discovery cost (0.78).

## Where the coders differ systematically

- **Transformation.** Coder 1 coded H or U where people wrote the method and the system ran it; coder 2 coded S (13 units against 1). This is the rubric ambiguity coder 2 flagged itself: does "the system applied it" make the transformation the system's?
- **Representation for library learners.** Coder 1 coded DreamCoder's libraries (DC-1, DC-2) S; coder 2 coded them J, because people supplied the initial primitives and the system built the abstractions. Coder 1 coded AGE-2 S; coder 2 coded it H.
- **Unknown versus inferred.** Coder 1 used U far more for representation (8 against 1), transformation (10 against 1) and verification (8 against 0). Coder 2 more often assigned a component from what the paper's design implies. The protocol forbids inferring H from missing documentation; coder 2's H codes mostly cite explicit statements, but the line between "implied by the design" and "documented" was drawn differently.
- **net_reported.** Coder 1 used U where a paper does not address net cost; coder 2 used "no". Both are defensible readings of the addendum.
- **Level.** Eight units differ, including GK-1 (L3 for coder 1, L2 for coder 2) and DGM-1 (L2 for coder 1, L3 for coder 2). The total at each level happens to be the same (8 L1, 15 L2, 4 L3).

## The frozen rules on coder 2's codes

| Question | Coder 1 (primary) | Coder 2 (primary) | Same verdict? |
|---|---|---|---|
| Q1: an L3/L4 unit with representation S | 3 of 4 (DC-1, DC-2, AGE-2): **rejected** | 0 of 4; share most favourable to systems (U,J→S) 2/4 = 0.50 > 0.25: **indeterminate (documentation)** *(corrected; first published as "stands")* | **No** |
| Q2: an L3/L4 unit with representation or transformation S/J and measured reuse | 3 (DC-1, DC-2, AGE-2): **rejected** | 3 (AGE-2, DC-1, DGM-1): **rejected** | Yes, with different units |
| Q3: net recursive reduction with all costs accounted | multi-round: DC-1; **indeterminate (accounting)** | multi-round: AGE-1, DC-1, DGM-1; **indeterminate (accounting)** | Yes |

Sensitivity on coder 2's codes:

- **Q1** is rejected only if joint attribution is counted as the system's (J→S: DC-1 and DC-2), or if borderline L2 units are promoted to L3 together with U→S (SRD-2) or J→S (five units). Under the primary reading, U→S, U→H and J→H no unit qualifies, but by the frozen rule n1 = 0 yields a gap only if the share under U,J→S is at most 0.25; here it is 0.50, so the verdict is **indeterminate (documentation)**, not "stands" as first published.
- **Q2** is rejected under every attribution scenario (one unit, DGM-1, under J→H). It is not rejected anywhere once L3 is demoted to L2, as with coder 1.
- **Q3** stays indeterminate. No unit reports all four costs, and coder 2 codes net cost "no" for every unit.

## What this means

1. **The Q1 rejection is not reproducible across coders.** It rests on whether DreamCoder's learned libraries are the system's representation (S) or a joint human–system one (J). Coder 1 read the libraries as the system's; coder 2 read them as built on human primitives and so joint. The protocol's own definitions allow both. The census report stated the Q1 rejection rests on one source; it also rests on one coder's reading of that source.
2. **The Q2 rejection reproduces**, under both coders and every attribution scenario, but by partly different units. It still disappears if L3 is demoted, as `CENSUS.md` already says.
3. **The Q3 verdict reproduces.** Both coders find multi-round evidence without full cost accounting. Coder 2 adds AGE-1 and DGM-1 as multi-round measured, which widens the evidence that systems do measure improvement across rounds, but not net of costs.
4. **The provenance rubric is not reliable enough** to settle claims about whether a system or a person supplied a representation. A future census on this question would need worked examples for the cases that split these coders (library learners, human-written methods executed by the system, held-out tests designed by people) and a human second coder.

The census verdicts as published are not changed by this note. The record of Q1 should now be read as: **rejected under coder 1, indeterminate (documentation) under coder 2; the rejection depends on attributing joint human–system representations to the system.**

## Extended statistics (added 2026-12-27)

`reliability_extended.py` reports, for every field:
- raw agreement, Cohen's kappa and Gwet's AC1 (less sensitive to skewed category prevalence);
- category prevalence per coder and the full confusion matrix;
- agreement on unknown (U) classifications;
- 95% intervals from a **cluster bootstrap that resamples the 15 source papers**, keeping units from one paper together, with a unit-level bootstrap beside it.

The results are in `reliability_extended_results.txt` and `.json`. With 15 clusters, several of them contributing one unit, the intervals are approximate.

| Field | Agreement | Kappa (cluster 95% CI) | AC1 |
|---|---|---|---|
| level | 0.704 | 0.491 (0.118 to 0.792) | 0.582 |
| borderline | 0.630 | 0.043 (−0.345 to 0.432) | 0.399 |
| objective | 0.778 | 0.239 (0.000 to 0.593) | 0.740 |
| representation | 0.481 | 0.119 (−0.078 to 0.362) | 0.365 |
| transformation | 0.370 | 0.229 (0.097 to 0.405) | 0.176 |
| generalization | 0.370 | 0.205 (−0.043 to 0.374) | 0.162 |
| verification | 0.593 | 0.402 (0.178 to 0.747) | 0.481 |
| reuse | 0.704 | 0.323 (0.078 to 0.515) | 0.622 |
| rounds | 0.704 | 0.392 (0.065 to 0.679) | 0.663 |
| cost_discovery | 0.889 | 0.777 (0.394 to 1.000) | 0.779 |
| cost_verification | 0.852 | 0.571 (0.184 to 1.000) | 0.774 |
| cost_storage | 0.926 | 0.000 (degenerate) | 0.920 |
| cost_execution | 0.704 | 0.339 (0.136 to 0.619) | 0.619 |
| net_reported | 0.556 | 0.000 (degenerate) | 0.321 |

What the extra statistics show:
- **Representation.** The kappa interval includes zero, so agreement on the field the Q1 verdict depends on is not distinguishable from chance. Of the three units coder 1 coded S, coder 2 coded one H and two J. Of the eight coder 1 coded U, coder 2 coded five H, two J and one U.
- **Unknowns.** Agreement on U is low wherever coder 1 used U often. Positive agreement on U is 0.22 for representation, 0.18 for transformation and 0.00 for verification. In reuse and rounds most U codes are shared (positive agreement 0.87 and 0.84). Whether a source documents a component at all is itself unreliable.
- **Prevalence.** AC1 is much higher than kappa for objective, reuse, rounds, cost_storage and net_reported, where one category dominates. Kappa understates agreement there, and the two statistics should be read together.
- **Clustering.** For level, cost_execution and transformation, the cluster intervals are wider than or shifted from the unit-level ones, since one source (AE, six units) carries much of the weight.

## Corrections

- **2026-12-27.** The original text said that two Claude coders would inflate agreement, so the disagreements were "if anything an underestimate". There is no evidence for that direction, and it has been replaced by the statement that the direction and size are unknown. The same unsupported claim was made in a chat summary; this entry corrects it.
- **2026-12-27.** The apparent inconsistency between coder 2's zero Q1 units and three Q2 units is explained in `Q1_Q2_AUDIT.md`. Q2's frozen rule accepts joint and transformation provenance, which Q1's does not. It is not a bug, and no verdict is changed.
- **2026-12-27 (from independent verification, `../accounting/verification_round2/`).** Coder 2's Q1 verdict was first reported as "stands". `reliability.py` had applied "rejected if n1 ≥ 1, else stands", which is not the frozen rule. Under the frozen rule, n1 = 0 is a meaningful gap only if the share of L3/L4 units with representation S under U,J→S is at most 0.25. For coder 2 that share is 2/4 = 0.50, so the verdict is **indeterminate (documentation)**. `reliability.py` now applies the frozen rules (`verdict_q1`, `verdict_q2`). `consistency_checks.py` now checks that each verdict follows from its counts, and that the verdict functions reproduce `census_results.json` (R10). Q2 and Q3 verdicts are unchanged.
- **2026-12-27.** AC1 in `reliability_extended.py` is computed over the categories either coder used, not over the protocol's full scale. On the protocol's scale (`reliability_supplement.json`), AC1 is 0.632 for level (not 0.582), 0.654 for reuse (not 0.622) and 0.754 for objective (not 0.740). It is unchanged for representation (0.365), transformation (0.176), generalization, verification and rounds.
- **2026-12-27.** Leave-one-source-out kappa for representation ranges from 0.03 (without SRD) to 0.18 (without AE). No single source drives the low agreement. The cluster-bootstrap intervals, with 15 uneven clusters, are approximate and may be too narrow, and they are conditional on these two coders.
