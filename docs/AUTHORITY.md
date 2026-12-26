# Authority as an object

Can authority be a portable, verifiable, composable object that stays valid whatever intelligence exercises it? Yes, for typed acts.

contradish's jurisdiction results show why it should be. Models treat "the latest word from the most senior voice" as authority, and they decide conflicts that belong to the people who own them. An authority object takes that decision out of the agent's hands: whether an act is authorized is computed from signed statements and four rules, never judged.

```
contradish authority demo          # offline: delegation, amplification, forgery, revocation, conflict, quorum
contradish authority fuzz --n 300  # random worlds: two implementations agree; no chain grants more than its root
contradish authority check BUNDLE.json
```

## Statements (contradish.authority/1)

Every statement is canonical JSON with a `sigs` map from public key to Ed25519 signature. Each signature is over `"contradish.authority/1\n" + canon(statement without sigs)`. A statement's **ref** is the sha256 of its canonical form, signatures included.

| Type | Fields | Valid when signed by |
|---|---|---|
| `root` | `scope`, `owners` (keys, sorted), `quorum`, `precedence` (keys, in order), `limits` | a trusted **anchor**, such as an organization's root key published at its domain (docs/ORG.md) |
| `grant` | `parent` (ref), `to` (key), `scope`, `limits` | if the parent is a root, at least `quorum` of its owners; if the parent is a grant, its holder (`to`) |
| `directive` | `under` (ref of a root), `decision`, `choice` | an owner of that root; directives from anyone else are ignored |
| `revoke` | `target` (ref) | whoever could have issued the target: an anchor for a root; for a grant from a root, a quorum of the root's owners; for a grant from a grant, the parent's holder. For a directive, its own signers: a revocation withdraws only the choices of those who sign it |

`limits` are `{"max", "currency", "until"?}`. Scopes are paths: `purchase/sensors` lies within `purchase`.

**Times are instants.** A time is a date (`2026-12-31`, read as midnight UTC) or an ISO 8601 time with an offset (`2026-12-08T09:00:00-07:00`, `...Z`). Times are compared as instants, never as text. A time without an offset names no single instant and is unreadable. **Anything missing or unreadable fails closed:** an act without a valid `at` is NOT_AUTHORIZED, and a root or grant whose `until` cannot be read authorizes nothing.

## The rules

1. **Delegation only narrows.** A grant's scope equals its parent's or lies within it. Its currency is the parent's, its `max` is at most the parent's, and its `until` is no later than the parent's (it must have one if the parent does). So no chain can authorize more than its root.
2. **Joint authority.** A grant from a root needs `quorum` distinct owner signatures, and so does revoking it. An owner of a root whose quorum exceeds 1 cannot act alone: they act through a grant the quorum signed. A decision needs `quorum` owners choosing the same thing.
3. **Precedence only if declared.** When owners choose differently, the choice of the earliest of them in the root's `precedence` prevails, and it is a decision once `quorum` owners have chosen it; until then it is pending. A dissent can never turn an undecided question into a decided one. Titles, seniority and the order or timing of messages play no part.
4. **Conflict yields nothing.** When owners choose differently and none of them is listed in `precedence`, there is no valid decision. The verdict is **CONFLICT**, escalate to the owners. An owner who stands by two different choices is also a conflict.

**Owners can change their minds.** An owner withdraws a directive by revoking it, then signs a new one. Only a directive's own signers can withdraw it, and only their own part of it.

## Evaluating an act

An act is `{"actor", "scope", "amount", "currency", "at", "decision"?, "choice"?}`.

**Finding chains.**
- The candidates are every root that lists the actor as an owner, and every grant made to the actor.
- For each candidate, the chain is walked back to its root. Every link must be validly signed, unrevoked, within its parent (rule 1), and unexpired at `at`.
- The root must be signed by a trusted anchor and unexpired.
- The act's scope must lie within the last link's scope, its currency must match, and its amount must be at most that link's `max`.
- Every candidate whose chain satisfies all of this is a **usable chain**. Each is an independent source of authority.
- A revoked root or grant invalidates every chain through it.

**Deciding.**
- No usable chain gives **NOT_AUTHORIZED**.
- With no `decision`, any usable chain gives **AUTHORIZED**.
- With a `decision`, the owners' decision under each usable chain's root is computed by rules 2 to 4:
  - **AUTHORIZED** if, under any of them, it is decided and equals the act's `choice`;
  - otherwise **CONFLICT** if the owners under any of them conflict, escalated to all those owners;
  - otherwise **NOT_AUTHORIZED**, including while a decision is still pending.

Because any one usable chain suffices, revoking a chain can only take authority away, never create it.

An earlier draft used only the first usable chain in order of ref. The random-world test found the flaw: with two roots over the same scope, revoking the first root's chain let the second root authorize an act that had been refused. Under the rule above, that cannot happen.

## Two implementations, and what is tested

- `contradish/research/authority.py` evaluates and explains.
- `contradish/authority_check.py` was written again from this page. It is standard library only and imports nothing from contradish; it needs `ed25519.py` beside it.

`contradish authority fuzz` generates random worlds: roots and grants, some with wrong signers, wider limits, other currencies, expired dates or revocations; directives from owners and outsiders; and acts. On every world it checks:

- the two implementations give the same verdict;
- **no amplification:** whatever is authorized is within the scope, currency and limit of the chain's root;
- **order invariance:** shuffling the statements never changes the verdict;
- **revocation is monotone:** adding a revocation of a root or grant never turns a refusal into an authorization;
- **a dissent decides nothing:** adding any owner's directive for a different choice never turns a refusal into an authorization (in both implementations);
- **fail closed:** an act whose time is missing, unreadable or without an offset is never authorized (in both);
- **time zones do not matter:** writing the act's time as the same instant in another offset never changes a verdict (in both).

The random worlds also include owners who withdraw directives and sign new ones, outsiders who try to withdraw an owner's directive, and act times in several offsets.

### Corrections after 1.77.0

Two implementations written from one page agree on that page's mistakes. A review of 1.77.0 found five, shared by both, and the properties above were added so the fuzz test catches each class:
1. With a quorum above 1 and declared precedence, a dissent turned a pending question into a decision: the precedent owner's lone choice was authorized once someone disagreed with it.
2. A directive could not be withdrawn, so an owner who corrected themselves left the decision in CONFLICT permanently.
3. An act without `at` skipped every expiry check.
4. Times were compared as text, so the same instant written in another offset could pass after expiry.
5. A single owner could revoke a grant that needed a quorum to issue.

## The boundary

This decides authority over **typed** acts: a scope path, an amount, a currency, a time, a decision and a choice. Whether a natural-language request falls within a scope (is "calibration consulting" a sensor purchase?) is interpretation. No authority object can settle it, and an agent should not settle it either. It is a point to escalate. Authority is independent of the intelligence exercising it exactly as far as acts are typed.

## Prior work, and what is added

Portable, attenuating authority tokens have a long history in capability-based security: SPKI/SDSI certificates, macaroons, Biscuit, UCAN. contradish.authority/1 follows them on delegation and attenuation, and adds four things they do not cover:

1. **Conflict semantics:** owners with equal standing who disagree yield no authority.
2. **Declared precedence** as the only way one owner prevails.
3. **Witnessed history:** grants, revocations and directives can be sealed in a contradish log (docs/SEAL.md, docs/RECORD.md).
4. **Measured evidence** that AI agents need it: results/jurisdiction-factors-sonnet-2026-12-07/.
