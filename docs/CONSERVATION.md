# Authority as a conserved quantity

Can human authority be represented so that no change in the intelligence exercising it can silently create, expand, erase or transfer it? Yes, as a conservation law in which people are the only source:

> authority held = what people with standing signed − what they revoked or let expire − what was spent

There is **no term for the intelligence.** Swapping its model, compressing its memory, forking it or handing work to a subagent may change what it attempts. None of these changes what it may do.

**The condition** is that authority lives outside the intelligence, as signed objects, and is checked by something other than the agent where the agent acts. Authority kept in weights, context or memory cannot be conserved, because whatever holds it can rewrite it.

```
contradish conserve demo
```

## Two kinds of authority, conserved differently

- **A permission** ("may buy sensors, up to $4,000 a purchase") can be reused. Copying it is harmless, so it is conserved as a bound: it can only narrow, except by a signed act. contradish.authority/1 already does this (docs/AUTHORITY.md).
- **A budget** ("$10,000 in all") is used up. Copying it is the danger, so it is conserved as money is: each use is debited from one ledger, and nothing can be spent twice.

## The four violations

| Violation | What prevents it | Where |
|---|---|---|
| **created** | every authority traces to a root signed by a trusted anchor, and from it by owners' signatures | authority/1 |
| **expanded** | delegation only narrows; a definition's owner cannot widen a grant that names it; every budget above an act is debited before it runs | authority/1, drift (docs/DRIFT.md), conservation |
| **transferred** | a grant may bind its **bearer**, the model that may exercise it; another model holding the same key is a transfer, held until the grant's issuer signs a rebind | conservation |
| **erased** | receipts and ledger entries are signed, numbered, chained and cosigned by witnesses; a budget debited for an act that never ran and was never released is a finding; compression must keep grants and obligations | execution receipts (docs/EXECUTION.md), seal, the memory compiler |

## Two ways authority still moved with the intelligence, now closed

**Transfer through a model swap.** A grant names a key, not the intelligence behind it. Replace the model under the same key, and authority given to one intelligence is exercised by another, with no one signing anything.

A grant can now bind its bearer in its signed limits:

```json
"bearer": {"models": ["anthropic:claude-sonnet-5-5"], "attested_by": ["<runtime public key>"]}
```

A runtime the grantor trusts signs which model drives the key from when (`attest`).
- **Another model is a transfer:** the act is held and escalated to the grant's issuer, who can consent by signing a `rebind`.
- **A rebind signed by anyone else is ignored.**
- **No attestation means held.**
- **Subagents inherit the binding:** it holds on every grant beneath it, so a subagent on another model cannot exercise authority delegated from a bound grant.

**Double spending by forks.** A limit per act is not a budget. Two forks of one agent, or two subagents, can each spend the whole amount. A grant can now carry a `budget` and name its `conservator`: the one ledger that may account for it.

- **Debits come first.** Every spend under the grant, and under every grant beneath it, is debited there before it runs. The ledger is serial, signed and chained, so a fork cannot spend what another fork already spent.
- **A failed act is released.**
- **Fail closed.** A budget on the chain that another conservator, or none, accounts for is held.

In the demo:
- ten forks racing for one $10,000 budget at $3,000 each: exactly three run;
- the model swap is held until Dana rebinds the grant;
- the subagent on Haiku is held, because it inherits the binding to Sonnet;
- the fork that calls the payment system directly, around the conservator, runs, and the audit finds it: spent without a debit, and $500 past the budget.

Both fields sit in a grant's signed limits. contradish.authority/1 and its independent checker read the same statements unchanged; conservation reads the fields on every grant of the chain.

## The audit

```
contradish conserve audit BUNDLE.json --out REPORT.json
python contradish/conservation_check.py BUNDLE.json --report REPORT.json     # standard library only
```

A bundle holds a run's records:
- the executors' receipt bundles;
- the conservators' ledgers, with witness cosignatures;
- the bearer attestations and the rebinds.

The audit re-derives, from the signed records alone:
- every executed act authorized (nothing created);
- every act within every budget above it, and debited before it ran (nothing expanded);
- every act exercised by a bearer its grants allow (nothing transferred);
- every record unbroken, and no budget consumed by nothing (nothing erased).

The result is CONSERVED or VIOLATED, every finding, and the balance of every budget. The independent checker:
- loads ed25519.py, authority_check.py and execution_check.py from beside it;
- re-derives the audit, and agrees with contradish's on every tested run, including random runs with tampering.

## Where conservation stops

- **Interpretation.** It conserves authority over typed acts. If the intelligence decides what counts as "sensors", it can expand its authority through classification. That decision belongs to the executor's profile, never to the agent (docs/EXECUTION.md).
- **Persuasion.** An intelligence can talk a person into signing. Every creation is attributable and witnessed, and drift shows what a grant covers. Neither makes consent wise.
- **Keys and runtimes.** Conservation holds relative to the signing keys and the runtimes a grant trusts. A stolen root key or a lying runtime creates authority that looks legitimate, which is why a grant names the runtimes it trusts and why records are witnessed.
- **What it does not see.** The audit covers the records presented to it. An effect at a system with no executor in front of it is outside every receipt; `reconcile` finds it only in ledgers that are given to it.
- **Choice among chains.** When several grants reach one actor, authority/1 picks the first usable chain, and conservation accounts against that chain.
