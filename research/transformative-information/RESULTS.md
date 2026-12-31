# Results: sustaining versus transformation-enabling information

Preregistration: `PREREGISTRATION.md`, committed (c840cb5) before any run. Code: `sim.py`. Numbers below come from
`results_primary.json` (preregistered) and `results_exploratory.json` (added after the first run, and labelled so).
200 synthetic worlds; memory budget B = 45 unless stated; 95% bootstrap intervals over worlds.

![Utility by revision type](transformative_value.png)

Points show mean utility per query (+1 right, 0 abstain, -1 wrong) for four memories of 45 items, under five
revision conditions. Panel a uses the preregistered rules; panel b is exploratory. "Charter" means a constitutional
revision: ownership of two rules moves, by a legitimate notice or by one from a source without standing.

## Preregistered predictions (panel a)

| | Prediction | Result | Holds |
|---|---|---|---|
| P1 | no cost while nothing changes: U(voi_current) - U(te) >= 0 | 0.000 [0.000, 0.000] | yes |
| P2 | unforeseen objective: te beats the best classical memory | +0.038 [0.029, 0.047] | yes |
| P3 | foreseen revisions are classical: hedged >= te - 0.02 | objective +0.058 [0.047, 0.070]; charter +0.030 [0.022, 0.038] | yes |
| P4 | legitimate charter change: te beats voi_current | +0.015 [0.010, 0.020] | yes |
| P5 | without standing it harms: te - te_ungated > 0 and te_ungated wrong > 0.05 | +0.171 [0.167, 0.176]; wrong 0.020 [0.014, 0.025] | no (second clause) |
| P6 | silence comes from not knowing the basis | naive - aware wrong +0.116 [0.109, 0.123] | yes |

**The preregistered verdict is indeterminate.** The rule needed P1, P2 and P5 for "supported". P5's utility clause
held by a wide margin, but its error clause did not: under the preregistered memory, an ungated memory that adopted
the illegitimate change mostly abstained rather than answering wrongly, because the enabling items it held covered
few of the new "owners". "Not supported" needed P2 to fail, and it held. The strong form ("highest value",
unconditionally) is also undecided by the rule: P1's difference is exactly zero, not positive.

P1 is weakly tested. At B = 45, the current-objective memory needs only about 22 items (mean 22.5), so the budget
never binds and enabling items cost nothing. A cost appears only at B = 20, where voi_current beats the
enabling memory by 0.010 [0.007, 0.012] (exploratory rules).

## Exploratory (panel b; added after the first run, not part of the verdict)

Two defects in the preregistered rules showed up in the first five worlds, before the primary run:

- `te` left budget unused, because enabling items were capped at 40% and the current-objective remainder stops when
  nothing more helps.
- The answering rule used a held conclusion before a route even when the conclusion was weak.

Panel b fixes both: spare budget goes to enabling items, and the better of conclusion or route answers. A check
confirmed that the preregistered path is unchanged by the added switches (identical utilities on 5,000 rows).
At B = 45:

- **Unforeseen objective:** enabling beats hedged by +0.053 [0.044, 0.063] and current by +0.106 [0.092, 0.121].
- **Foreseen objective:** hedged beats enabling by 0.058 [0.047, 0.070]. Classical value of information over the
  right distribution wins when the revision is foreseen.
- **Legitimate charter change:** enabling beats hedged by +0.038 [0.028, 0.048]. Hedged foresees this class, but its
  10 sampled scenarios cover few of the possible owner changes, so this partly measures a weak approximation.
- **Illegitimate charter change:** the gated enabling memory scores 0.971. The same memory without the standing check
  scores 0.768, and the current-objective memory, which holds no charter and so adopts the notice, scores 0.804.
  Without the check, more enabling information means more silent error: the ungated memory answers wrongly on 0.072 [0.063, 0.080] of query weight at B = 45 and 0.134
  [0.125, 0.142] at B = 70. The hedged memory, which kept provenance for foreseen changes but no charter, also
  adopted the illegitimate change and erred (0.038).

## What this says about the claim

- **The strong form is not supported here.** No memory of enabling information was best everywhere. When the
  revision class was foreseen, classical value of information over that class did better.
- **The refined form is supported in direction but not by the preregistered verdict.** Enabling information paid
  where revisions were unforeseen (+0.04 to +0.05 over the best classical memory) and cost almost nothing while
  nothing changed. Its value turned negative without a check of standing, and in the exploratory run that harm grew
  with how much enabling information was held.
- **The single most valuable item was the record of who may change what.** One item, the charter, separated 0.97
  from 0.77-0.80 under an illegitimate revision. That is the clearest evidence for the word "legitimately" in the
  claim: the transformation-enabling information that mattered most was not about the world but about standing.

## Limits

- Synthetic world; the designer chose the world and the strategies, and `te`'s rule encodes the hypothesis.
- The hedged competitor approximates its distribution with 10 sampled scenarios per revision class; a better
  approximation would narrow the charter-change gap.
- P5's 0.05 error threshold was chosen before the run. The utility harm was large under every rule; the error
  rate crossed the threshold only after the exploratory fix.
- The cost of enabling information was tested only where the budget bound (B = 20).
- No model or real system is measured.
