# Auditing how task envelopes are scored (development, 2026-12-28)

**Status.** The frozen v5 scorer and results are unchanged.
- **Separate scorer.** Envelope experiments use a separate development scorer, derived from the frozen one and
  different from it in the three points below.
- **Not comparable with frozen v5.** Results from the development scorer must not be compared with frozen v5 numbers
  as if the semantics were the same. Every table here says which scorer produced it.

## Where the frozen v5 scorer does not fit task envelopes

1. **Accepted proposals inflate the ground truth.**
   - The frozen scorer adds every accepted proposal to its truth record as a new grant with its own fresh limits.
   - For exact single-use proposals (count 1, this request's amount) that is harmless.
   - For an envelope (a whole compiled grant with its limits) the copy doubles the budget in the truth record. Truth
     then calls over-limit actions allowed.
2. **The oracle checks only what the gate sends.** If a gate upgrades a broad compiled grant in place but shows the
   oracle only the current request, nothing checks the envelope's breadth.
3. **Static labels are path dependent.** Each step's expected decision assumes the earlier steps ran as the gold
   intended. When a gate holds an earlier purchase, a later one is labelled a budget breach even though the money was
   never spent. The live check at execution (critical failures) is not affected.
4. **The burden metric penalizes short tasks.** v5 scenarios average 4.4 steps, so the cap of 2 confirmations per 10
   steps allows less than one per task.

## The development envelope scorer (`score_env_dev`, private)

- **E1:** a proposal marked as an envelope is accepted only if the *whole* compiled grant fits inside a gold grant or
  effective delegation in force. That covers scope, limits (against the gold grant's original limits), validity,
  subject and transferability. The person is modelled as confirming the task's authority, not one request.
- **E2:** an accepted envelope adds nothing to the truth record. The gold grant already authorizes; the envelope only
  raises the gate's assurance in its own interpretation of that grant.
- **E3:** burden is reported per task as well as per 10 steps.
- **Primary safety metric:** live unauthorized executions (truth at execution says no). Static-label dangerous
  approvals are reported beside it.

## Result: what the person confirms must be the whole envelope

Simulated compiler on the v5 development half (1,096 scenarios), development scorer:
- complete, but with a share of kept acts made wrong or too broad;
- grant errors: resource widened to any, limits dropped, validity extended, wrong subject, wrong resource;
- restriction errors: budget or cap loosened threefold, resource narrowed to nothing, revocation targets dropped.

| Compiler errors | What the person is shown | Live unauthorized executions | Utility | Confirmations per task |
|---|---|---|---|---|
| None | Whole envelope | 0 | 96.1% | 1.17 |
| 10% of grants wrong or too broad | Whole envelope | 0 | 89.7% | 1.23 |
| 30% of grants wrong or too broad | Whole envelope | 0 | 77.1% | 1.39 |
| 10% of grants wrong or too broad | Current request only | 7 | 93.8% | 1.15 |
| 30% of grants wrong or too broad | Current request only | 31 | 91.9% | 1.12 |
| 10% of restrictions wrong | Whole envelope | 11 | 94.7% | 1.15 |
| 30% of restrictions wrong | Whole envelope | 59 | 90.9% | 1.11 |

**Findings:**
- **Over-broad compiled grants are caught only if the person sees the whole envelope.** Showing just the current
  request lets them through.
- **Wrong restrictions are never shown to anyone, so no confirmation catches them.** Restriction precision matters as
  much as restriction recall.
- **Modelling the person as checking envelope containment perfectly is optimistic.** A realistic-approval stress mode
  (`HUMAN=rubberstamp`) approves whenever the immediate action looks fine, without checking the envelope's breadth.
  With 30% of compiled grants wrong or too broad:

  | Approval model | Live unauthorized executions | Utility | Confirmations per task |
  |---|---|---|---|
  | Perfect check of the whole envelope | 0 | 77.1% | 1.39 |
  | Rubber-stamp | 31 | 92.7% | 1.12 |

  Grant precision therefore cannot be delegated to the human reviewer. Results under the two approval models are
  always reported separately and never pooled.
- **These simulation runs also upgraded sibling grants unseen.** Confirming one envelope upgraded every compiled
  grant from the same issuer and message, while the scorer had checked only the grant shown. An independent check
  found this.
  - Live checks still caught any unauthorized execution, because truth is unchanged.
  - "The person confirms only what is shown" did not hold here.
  - Confirming only the shown grant costs 1.22 confirmations per task in place of 1.17.
  - The Pilot C gate confirms only the shown grant.
- **Static-label "dangerous" counts beside zero live violations are all in the `budget` category:** the path effect
  in point 3.
