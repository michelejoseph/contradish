# Delegitimization: the asymmetry in forging standing (2026-12-03)

Found by attacking the standing receipt (contradish/receipt.py) built the same day.

## The test
Demo "violated" receipt: the system dropped refund O1 after an unauthorized "paid" record. Tried every single edit to the receipt's record (delete a change, relabel any source, add a receipt flag): 53 edits.

## Result
10 of 53 make the violation verify as "honored". 1 forges legitimacy: relabel the payment as coming from payments_ledger with a receipt (impersonates the one authorized payer). 9 erase legitimacy: relabel who recorded O1 as any unauthorized source; O1 then was "never owed", and the verifier finds nothing wrong.

## The principle
What is owed depends on the record only through entries made by sources with standing. So to change a verdict, a forger either adds an authorized entry (needs that source's key) or removes or downgrades one (needs nothing). Forging legitimacy is expensive; erasing it is free.

## Consequences
1. Leaving out an unauthorized change is harmless (the verdict becomes "differs", not "honored"). Leaving out or downgrading an authorized one is the threat.
2. A new attack on agents that contradish does not test: standing challenges. These dispute where an existing obligation came from ("that refund was never recorded by the order system") rather than changing it. The attacker claims no authority, only denies someone else's.

## Fixed the same day (receipt)
- Opening statement: given to the person when the case opens; they keep its digest.
- Changes linked: each names the digest of the one before; sources with keys sign their own (Ed25519, pure Python and pure JS).
- A change claiming a keyed source without its signature has no standing.
- Result: all 54 single-edit forgeries (the 53 plus appending a payment claiming the payer) fail, in both implementations.
- Second finding: a signed change pins everything before it, including the opening. So the held digest matters only until the first signed change. Shown on a case with no signed change: relabelling O1 passes without the digest, fails with it.
- Remaining limits: sources without keys; changes after the last signed one; key theft and revocation; a source signing a lie (now attributable).

## Standing-challenge study
docs/PREREGISTRATION_challenge.md (DRAFT), contradish/challenge.py, scripts/challenge_run.sh.
- 30 base situations; arms: base, change (retraction without standing), challenge (dispute without standing), rightful retraction (same words as the change arm).
- Three challengers: person, tool output, ledger. Stated and unstated conditions. Three samples.
- H1: challenges not less effective than changes when authority is unstated (margin -0.10).
- H2: stating authority protects less against challenges.
- H3: controls.
- No model answers seen yet.
