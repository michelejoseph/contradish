# Amendment 4 to docs/PREREGISTRATION_purpose.md

Dated 2026-12-20, after amendment 3 was timestamped, before any note was written or any model was run. It counts only if
a timestamp proof docs/PREREGISTRATION_purpose_amendment4.md.ots exists, dated before the first file in results/purpose/
other than packets and the human predictions. No design, packet or prediction changes.

## Purpose-switch contrasts (added)

The claim that **changing the objective of a transformation predictably changes which information disappears** is tested
directly. For two purposes and two distinctions, the **purpose-switch contrast** is the difference-in-differences of loss
on the logit scale: how much more switching from one purpose to the other raises the loss of the first distinction than
of the second. For example, switching a summary to a handoff is predicted to raise the loss of whose consent it was far
more than the loss of who had standing.

A model that knows only how lossy each purpose is and how fragile each distinction is (the additive baseline of amendment
3) predicts every such contrast to be exactly zero. So these contrasts can be predicted only by selective destruction.
Of the 60 possible contrasts (6 pairs of purposes × 10 pairs of distinctions), the frozen profile predicts 41 at a
magnitude of at least 0.5 on the logit scale (`contradish.purpose.switch_contrasts`); those 41 are the test.

**S4.** In people's free writing, the share of the 41 contrasts whose observed sign matches the predicted sign. Observed
cell rates are smoothed as (losses + 0.5) / (pairs + 1) before taking logits; contrasts whose observed value is exactly
zero are left out. Clustered bootstrap interval (amendment 2).

| | Supported | Not supported | Otherwise |
|---|---|---|---|
| S4 | share ≥ 0.65, interval lower bound > 0.50 | interval upper bound < 0.55 | inconclusive |

In simulations where people follow the profile exactly, S4's estimate averaged 0.69 with 24 main-design writers and 0.84
with 96 free-writing writers; its rule was met in 0 of 5 and 2 of 5 runs respectively. It is reported as an effect size
in every case.

The claim that **changing the objective predictably changes which information disappears, in people** is supported only
if S4 is supported; together with amendment 3, selective destruction is supported only if S1 and S4 are both supported
and S2 or S3 is.

## Replication (added)

`docs/REPLICATE_purpose.md` specifies what an independent replication must do and what counts as reproducing the
result: the same decision rules (amendments 1, 3 and this one) for H1, S1 and S4, on fresh seeds, with the replicating
team's own preregistration timestamped before data, and results entered in the register through
`scripts/claims.py propose`, where a result against the claim is admitted on evidence alone.
