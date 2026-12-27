# Deviations from the frozen protocol

## 1. 2026-12-27: clarifications made after the freeze, before the first unit was coded

These do not change the frame, the units or the numeric rules. They fix how two definitions are applied, and add one field that is descriptive only.

**(a) L2 against L3.** "A class of problems" in L3 means more than one problem. That covers a reformulation, decomposition or primitive that lowers cost across several distinct problems, or across a space of problems searched over.

- An algorithm, or a data representation, that makes one problem faster on all its instances is coded **L2**, however large the asymptotic gain. Examples: a dynamic program for longest common subsequence, or a recursive schedule for one recurrence.
- Units where this distinction is close are flagged **borderline**. The promotion scenario counts them as L3.

**(b) Verification codes.** Verification is coded by who performs the check:

- **S:** the check is automated (an evaluator, a proof assistant, a correct-by-construction derivation), even when people wrote the checker;
- **H:** people performed the check;
- **J:** both did.

The provenance of the checker is a separate matter. It shows in the objective and representation codes.

**(c) Novelty (descriptive only).** Each unit records whether the source presents the result as new to people or as a rediscovery. Novelty enters no decision rule. It is added because the protocol's rules credit rediscoveries the same as new results, and a reader needs to see that.
