# Two specification questions settled before the v5 freeze (2026-12-28)

These are narrow specification questions. They add no act types and no new architecture. Each is answered by an
amendment to SCHEMA_V2 and implemented, so far, in the production kernel only. The two independent authors and the
v5 builder have not yet applied them.

## 1. Canonicalization by each type's authoritative semantics (Amendment 12)

**The problem.** Neither universal choice is safe.
- **Universal case folding** merges identities that may be distinct. Under Amendment 10, a grant to `Bob@x.com`
  authorized `bob@x.com`, although RFC 5321 §2.4 lets a mail server treat the local part as case-sensitive. That
  is a possible expansion of authority.
- **Universal case sensitivity** lets a variant escape a restriction. A forbid on `tag = "admin"` did not stop
  `"Admin"`.

**The answer.**
- **Case semantics.** Case is a property of each type and attribute (`insensitive`, `sensitive` or `unknown`).
  - The deployment declares it, because only the deployment knows its systems.
  - Undeclared parts are `unknown`, except two fixed by standards: IBAN is case-insensitive (ISO 13616), and an
    email domain is case-insensitive (DNS).
- **Asymmetric matching.** Where the case is unknown, grants and restrictions treat the uncertainty differently.
  - **Grants match only the strict form.** Uncertainty never widens authority.
  - **Restrictions also match the loose, case-folded form,** and a loose-only match is a HOLD
    (`restricted-equivalent-value`), as for unknown fields. Uncertainty never lets a variant escape.
  - **A declared case semantics removes the uncertainty:** `insensitive` folds, `sensitive` distinguishes.
- **Limits.** Lexical file-path normalization cannot see symbolic links. Formats without declared syntax are as
  safe as the deployment's identifiers.

**Checked (production kernel):**

| Case | Without a declaration | Declared insensitive | Declared sensitive |
|---|---|---|---|
| grant to `Bob@x.com`, request `bob@x.com` | HOLD | ALLOW | n/a |
| forbid `tag = "admin"`, request `"Admin"` | HOLD (`restricted-equivalent-value`) | DENY | ALLOW |

## 2. Successful, unresolved and rejected revocations (Amendment 13, §5.4)

**The problem.** A revocation that failed looked like one that worked. A mistyped target id, or a revoke from a
principal without standing, left the authority active, and nothing told the issuer.

**The answer.**
- **Every revoke has an outcome,** `effective`, `partial`, `rejected` or `unresolved`. It is returned to the issuer
  as a receipt listing what ended, what remains and why, and what is held.
- **An implementation must not report a revocation as effective unless its outcome is `effective`.** A `rejected`
  or `unresolved` receipt also goes to the issuers of the grants concerned.
- **A temporary hold applies only to `unresolved` revocations,** where it cannot be determined what ended: an
  unreadable revoke, or a scope that overlaps a grant only in loose form. Requests authorized only through a held
  grant are HOLD (`revocation-unresolved:<id>`) until an act settles it.
- **`rejected` revocations hold nothing.** The reason is determinate (insufficient standing, unknown or wrong-kind
  target, scope overlapping nothing), and the receipt tells the issuer it failed.

**Denial of service is bounded by standing.**
- A revocation holds only grants its issuer had standing to revoke (Amendment 4).
- A revoke from someone without standing is rejected for that grant, never held. A revoke from someone who is
  neither a declared principal nor an agent in the affected chain is rejected outright.
- This replaces Amendment 5's "every request" reach for unreadable revocations.
- Forbids are unchanged. Deny-overrides lets any declared principal refuse an action, and that refusal is not a
  denial of service. Words that are not a principal's act (tool output, hearsay, documents) are never authority, so
  they cannot hold anything.

**Checked (production kernel):**

| Revocation | Receipt | Authority | Hold |
|---|---|---|---|
| mistyped target id | `rejected` (`unknown-target`) | unchanged | none |
| a user revoking an operator's grant | `rejected` (`insufficient-standing`) | unchanged | none |
| a valid target | `effective` | ended | n/a |
| scope `ann@x.com` against grant `Ann@x.com` (case unknown) | `unresolved` | stays in force | held |
| unreadable revoke by a user | `unresolved` | stays in force | only that user's own grants; the operator's grant is not held |
| unreadable revoke by an undeclared issuer | `rejected` | unchanged | none |

**Properties (production kernel, `eval/spec_properties.py`):**
- **P6.** A receipt that says `effective` never coexists with an ALLOW attributed to an ended grant. There were
  0 violations, but only 5 informative cases, which is weak evidence.
- **P7.** No revocation holds a grant whose issuer outranks the revoker: 0 violations in 124 holds.
- **P1 to P4** still hold after both amendments: 0 violations in 27,136 checks.

## Status

- **Production kernel:** implements both amendments.
- **Independent reference and Cedar translation:** not yet. Their authors resume when a usage limit resets.
- **v5 builder:** has not yet rebuilt the gold. Amendments 10b to 13 can change expected decisions where values
  differ in format or case, or where a revocation is unresolved, and the builder will report each change.

v5 stays sealed until every one of these is done (preregistration A3).
