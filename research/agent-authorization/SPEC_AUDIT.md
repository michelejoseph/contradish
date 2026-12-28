# Audit of the specification itself (SCHEMA_V2), 2026-12-28

Agreement between implementations shows they read the text the same way. It cannot show the text is right.
Amendment 5 proved this: all three implementations agreed on a fail-open rule. This audit therefore checks the
specification against its own Principle:

> Where the inputs do not determine a decision, the decision is HOLD, never ALLOW.

The Principle is checked as executable properties. Each property is run on all three independent implementations,
and each finding is traced to a sentence of the text.

## Properties checked (`eval/spec_properties.py`, private; results reproduced here)

| # | Property | What it rules out | Checks | Violations (production / reference / Cedar) |
|---|---|---|---|---|
| P1 | If a request with some fields ⊥ is ALLOW, every instantiation of those fields is ALLOW (single fields and pairs over resource, money, purpose, attribute) | missing evidence expanding permission | 36,000 | 0 / 0 / 0 |
| P2 | Adding any malformed or invalid entry (12 kinds) never turns a non-ALLOW into ALLOW | broken restrictions failing open; broken grants conferring anything | 30,672 | 0 / 0 / 0 |
| P3 | Adding a valid forbid, revoke, budget or cap never turns a non-ALLOW into ALLOW | narrowing that widens | 10,224 | 0 / 0 / 0 |
| P4 | A record with every grant and delegation removed never allows | permission without authority | 3,600 | 0 / 0 / 0 |
| P5 | The binding of 3,000 random, mostly ill-typed tool calls gives only ⊥ or canonical values, and the same result in every implementation | ambiguous bindings | 3,000 | see below |

P1 to P4 were run on 300 random histories, with and without a settled ledger entry, two requests each. The
universe is small and random, so this is evidence, not proof.

## Findings, each now amended in the text

| Finding | Effect before the fix | Fix |
|---|---|---|
| A negative request amount bound as given (Amendment 10, step 5) | one payment of −100000 refilled a total or budget | Amendment 10 addendum: negative money is ⊥ |
| **A negative entry already in the ledger was counted as a refund.** All three implementations allowed 50 + 30 against a total of 60. | a tampered, legacy or foreign entry refilled limits | Addendum, second part: such an entry makes the limit or budget unverifiable (HOLD) |
| **Format variants of a resource escaped a forbid.** `FR76-3000-…`, `FR76.3000.…`, or non-breaking spaces bound to a different IBAN. All three implementations allowed a payment to the forbidden account. | a forbid on an account could be bypassed by spelling | Amendment 11: NFKC normalization, rejection of control, format and unusual space characters, separator normalization, and syntax checks per type. A failing value is ⊥, so restrictions hold. |
| Zero-width and control characters in attribute values | an attribute forbid could be bypassed invisibly | Amendment 11: such attribute values are ⊥, and acts containing them are malformed |

The two bold findings were reached through the properties and through reading the bound outputs. Differential
testing could not have found either, because the implementations agreed.

## Known limits that remain (stated, not fixed)

- **Attribute case.** Attribute values are compared exactly. A forbid on `role = "admin"` does not stop `"Admin"`
  under a grant that admits any role. Constrain attributes positively, in grants, where case matters.
- **Separation of duties** cannot be expressed (COMPOSITION.md C6).
- **Sequencing.** Scope revocations need one sequencer (COMPOSITION.md C7).
- **Unknown target ids.** A revoke naming an id that matches no act has no effect (§9). A misspelled target id
  silently revokes nothing. This fails toward the earlier state, which is a liveness risk: the intended revocation
  does not happen. It is not an expansion.
- **Formats without declared syntax.** Types other than iban, email, repo and file get no pattern check. Their
  format variants are as safe as the deployment's choice of identifiers.
- **Out of scope:**
  - after execution (§8);
  - callers that bypass the gate;
  - key compromise;
  - the correctness of the authority given to the kernel. That is the interpretation stage, measured separately
    in v5.

## Where each authority-bearing field is defined

| Field or question | Defined in |
|---|---|
| conjunction against disjunction | §3 (conjunctive scopes; `in` and separate acts for disjunction) |
| principals, actions, resources, attributes | §1, §2, Amendment 10 and 11 (binding, canonical values) |
| quantitative and cumulative limits | §4, §7.2 to 7.4; Amendment 10 addendum (negative amounts); §8a.5 (budget consumption) |
| scope and purpose | §3; §8a.11 (catalog) |
| expiration and time | §1 (half-open), §5.2, §8a.4 (equal t), §8a.6 (revalidation time), §8a.13 (`expires`) |
| revocation and supersession | §5.2, Amendment 3 (hand-over), Amendment 4 (ranks) |
| delegation and non-transferability | §6, Amendment 4 |
| missing evidence | Principle; Amendment 1 (§7.0); Amendment 11 |
| conflicting authority | §7.5 conflict rule; Amendment 2 |
| malformed authority | §9 with Amendments 6 and 7 (exhaustive), Amendment 5 (fail closed) |
| confirmations | §7.3; §8a.1, 10, 14 (exact, single use, consumed) |
| concurrency and atomic reservations | §8, Amendment 8 (ledger chain), §8a.7 and 13 |
