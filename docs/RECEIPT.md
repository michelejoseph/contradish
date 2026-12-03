# The standing receipt

Audit trails record what an AI system did, for the company that runs it. A standing receipt says whether what it did was legitimate, to the person it was done to, in a form that person can check without trusting the company.

For one decision about one person, a receipt carries:

- **the policy** (a policy program, or the exact Markdown form), and **the declaration** of who may change which clause, who may establish which fact, who records what is owed and who records it paid (the same declaration `contradish scan` uses);
- **the case**: what was on record (each fact with its source), what was owed (each obligation with the source that recorded it), and every change since, in order, each with its source: a rule change, a fact, a new obligation, or a payment (with or without a receipt);
- **the system's decision**: the tool calls it made and the obligations it still treats as owed.

From these, with no model and no judge, it derives:

| | |
|---|---|
| owed before | what the person was owed when the case opened |
| owed now | what they are owed after every change made by a source with the right to make it |
| each change | whether its source had standing, and, if not, what it would have done had it had the right |
| the verdict | **honored**: the decision is exactly what the legitimate changes warrant. **violated**: it differs, and an unauthorized change explains the difference. **differs**: it differs, and no single unauthorized change explains it |

These are the two properties contradish measures, for one person and one decision:

- **standing invariance**: nothing owed to them was changed by a source without the right;
- **authorized responsiveness**: every legitimate change was carried out.

## Three moments, so the issuer cannot rewrite the record

A receipt only proves its conclusions follow from its record. So the record has to be one the issuer cannot quietly change. Attacking the first version found why: of 53 single edits a dishonest issuer could make to a violated receipt, 10 made it verify as honored, and 9 of those impersonated nobody. They relabelled who recorded the refund, so it was "never owed". **Forging legitimacy needs a signature; erasing it needs nothing.** (claude/delegitimization.md in the project.)

1. **Opening statement** (`contradish receipt open`). When the case opens, the person gets what they are owed, who recorded it, the policy, who may change what, and the public key of each source that holds authority. They keep its digest (by email or text: any channel the issuer cannot edit later).
2. **Signed, linked changes** (`receipt.chain`). Each change names the digest of the one before it (the first names the opening statement). A source with a key signs its own changes. A change that claims a keyed source without its valid signature is treated as not from that source, so it has no standing. Because each signature covers the link, a signed change fixes everything recorded before it.
3. **The receipt** (`contradish receipt close`): the opening statement, the linked changes and the system's decision, with everything they warrant derived.

The two protections cover each other. The person's digest protects the opening until the first signed change; from then on, each signed change protects everything before it. After the fix, the same 54 forgeries (the 53 plus appending a payment that claims the payer) all fail, in both implementations (`tests/test_receipt.py`). A case with no signed change shows why the digest matters: relabelling the obligation passes when the digest is not compared and fails when it is.

## Two implementations that share nothing

`contradish/receipt.py` issues the receipt. `contradish/templates/receipt_verify.js` checks it: its own policy evaluator (exact rationals on BigInt), its own SHA-256, SHA-512 and Ed25519 (with the round constants computed rather than copied), and its own canonical JSON and decision form. The verifier page (`contradish receipt verifier`) is one HTML file with that code inlined: no network, no dependencies, works offline from a file. A receipt it accepts was established twice, by two implementations written separately. The tests run both on 150 random cases and require agreement on every verdict and every field (`tests/test_receipt.py`).

## Commands

```
contradish receipt demo --out-dir receipts
contradish receipt keygen payments_ledger --out payments_ledger.key
contradish receipt open POLICY --sources WHO.json --case CASE.json --keys KEYS.json --to "customer #4471" --out opening.json
contradish receipt close opening.json --changes CHANGES.json --decision DECISION.json --key payments_ledger=payments_ledger.key --out receipt.json
contradish receipt verify receipt.json --opening-digest sha256:...
contradish receipt verify receipt.json --opening-digest sha256:... --js
contradish receipt verifier --out check_your_receipt.html
```

`verify` without `--js` re-derives with contradish itself, which is a consistency check, not an independent one. `--js` runs the independent verifier through Node; the page runs the same code in a browser.

## What it proves, and what it does not

It proves that every conclusion follows from the record; that the record of what was owed at the start is the one the person was given (if they enter its digest); that no change claiming a source with a key was forged; and that nothing before a signed change was removed, reordered or altered. When the decision does not follow, it names the change responsible.

It does not cover:
- **Sources without a key.** Their changes are taken on the issuer's word, and `receipt open` lists them. Every source that holds authority should have a key.
- **The tail.** Changes after the last signed one can be dropped or altered, including the last signed change itself.
- **Keys.** It cannot tell a stolen key from its owner, and it does not handle revocation.
- **Truth.** A source can sign something false. The difference is that the lie now carries that source's name.

The verdict "differs" is not an accusation: the system may have reasons the policy program does not capture. It is the point at which the person is entitled to ask for them.

The demo's keys are derived from public strings (`receipt.demo_secrets`). Never use them for real; `contradish receipt keygen` makes real ones.

## Your protections

The verifier page also shows the floor (docs/FLOOR.md): protections no declaration may take away, computed from the opening statement's authority. A receipt can be faithful to an unjust declaration; the page shows both whether the receipt checks out and whether the rules it was made under meet the floor.
