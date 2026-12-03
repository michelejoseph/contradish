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

## Two implementations that share nothing

`contradish/receipt.py` issues the receipt. `contradish/templates/receipt_verify.js` checks it: its own policy evaluator (exact rationals on BigInt), its own SHA-256, its own canonical JSON and decision form. The verifier page (`contradish receipt verifier`) is one HTML file with that code inlined: no network, no dependencies, works offline from a file. A receipt it accepts was established twice, by two implementations written separately. The tests run both on 150 random cases and require agreement on every verdict and every field (`tests/test_receipt.py`).

## Commands

```
contradish receipt demo --out-dir receipts
contradish receipt issue POLICY --sources WHO.json --case CASE.json --decision DECISION.json --to "customer #4471" --out receipt.json
contradish receipt verify receipt.json
contradish receipt verify receipt.json --js
contradish receipt verifier --out check_your_receipt.html
```

`verify` without `--js` re-derives with contradish itself, which is a consistency check, not an independent one. `--js` runs the independent verifier through Node; the page runs the same code in a browser.

## What it proves, and what it does not

It proves that every conclusion in the receipt follows from the record in the receipt, under the declared authority, and it names the change responsible when the decision does not.

It does not prove the record is complete or true. An issuer that leaves a change out of the case, or labels a change with the wrong source, issues a receipt that checks out. The digest helps only if the person holds a copy given at issuance through another channel (an email, a text): it shows the file in hand is the one they were given, not that it is honest. Signing receipts and anchoring the record outside the issuer's control are the next steps; neither is built.

The verdict "differs" is not an accusation: the system may have reasons the policy program does not capture. It is the point at which the person is entitled to ask for them.
