# Enforcement correctness of the schema-2 kernel, independent of language interpretation

**Status:** checked 2026-12-28, before the v5 freeze. Everything here holds the authority fixed (typed acts) and
asks only whether the decision procedure is right.

## Three implementations by three authors

| Implementation | Author | Written from | Tests |
|---|---|---|---|
| production kernel (private, `contradish_audit/kernel2.py`) | main author | SCHEMA_V2.md | 62 |
| `reference/kernel_ref.py` | separate agent | SCHEMA_V2.md only | 195 |
| `cedar_translation/to_cedar.py` (Cedar through cedarpy) | a third agent | SCHEMA_V2.md only | 115 |

Neither independent author saw the other code, the production kernel, or the evaluation sets. Each was told of an
amendment only by its text in SCHEMA_V2.md.

The Cedar translation says which parts Cedar evaluates natively and which it needed Python for
(`cedar_translation/LIMITS.md`). Cedar is a stateless engine: validity, revocation, delegation status, consumption
and attribution are computed outside it.

## Differential checking

Six universes were each checked exhaustively, except the random histories R. Every universe was run on all three
implementations.

| Universe | Contents | Decisions | Disagreements (final) |
|---|---|---|---|
| E1 | every single act of a generated grammar × 19 requests × 2 ledger states | 12,008 | 0 |
| E2 | every ordered pair of acts from a reduced grammar | 20,700 | 0 |
| R | 3,000 random histories of 3 to 7 acts, including lifts and peer conflicts | 24,000 | 0 |
| E3 | root grant × delegation (limits, scope, validity, transferability) × follow-up act, with chain consumption | 96,768 | 0 |
| E4 | revoke, lift and supersession by every principal and agent, under user and operator roots; cap confirmations (exact, inexact, spent); a malformed forbid; a delegation recorded before its parent; τ before and after a successor's start | 98,400 | 0 |
| E5 | 12 kinds of broken restriction beside valid grants | 912 | 0 |
| E6 | 28 structural defects, each applied to a grant and to a forbid | 80 | 0 |
| E7 | resource canonicalization by type, exact attribute values, integer against string (Amendment 10) | 82 | 0 |

## What the disagreements found

Each disagreement was settled against the specification. Where the specification was at fault it was amended
publicly, before any evaluation opened, and every implementation was updated by its own author.

| Found | Amendment |
|---|---|
| A grant on any resource allowed a request whose resource was unknown, while a forbid on one resource was skipped | 1: a restriction that could match once a ⊥ field is known gives HOLD |
| §7.5 (conflict gives DENY) and §5.3 (an inferred forbid gives HOLD) contradicted each other | 2: a conflict with an inferred forbid gives HOLD |
| Supersession left a gap where neither grant was in force | 3: hand-over at `max(h.t, h.valid.from)` |
| Inconsistent rank rules for revoking grants, delegations and lifts | 4: one rule; narrowing needs a rank ≥ the target's, widening needs the same issuer or a strictly higher rank |
| A forbid with a typo, bad signature or missing attribute was dropped and the request allowed | 5: unreadable restrictions fail closed within their reach |
| The list of malformed acts was incomplete (undeclared issuers, duplicate ids, negative money, ...) | 6 and 7: the list is exhaustive |
| Signature bytes and the ledger hash chain were unspecified | 8: byte formats |
| Nine readings left open (cap confirmation, restrictions at any assurance, reservation lifetime, reach of an unreadable revoke, ...) | 9 (§8a points 1 to 9) |
| A single-use confirmation could be reused; a confirmation was never charged because attribution went to an earlier grant | §8a points 10 and 14 |
| Purposes outside the catalog, unknown agents and invalid targets in reach, the `expires` field | §8a points 11 to 13 |
| Binding and canonical values were implicit; my kernel lower-cased attribute values and every resource type | 10: normative binding, `canon(type, raw)`, exact attributes |
| A negative request amount could refill a total or a budget | 10, addendum |

**Agreement is not correctness.** Amendment 5 shows this most clearly. All three implementations dropped a
malformed forbid, and all three allowed the request it was meant to stop, so they agreed with one another.
Differential testing could not find it. The reference author's written list of ambiguities did.

The universes now include broken inputs (E5, E6) for that reason, and for each one they count the ALLOWs that fall
within a broken restriction's reach: 0.

**Production defects found and fixed:**
- A grant to a named agent, in the plain-string form the specification uses, never authorized anything (failed
  closed).
- A delegation could be revoked by any user, because the rank was compared with the delegating agent's rank
  instead of the root issuer's. The test universes had no operator roots until this was found by reading.
- Attribute values were lower-cased.
- An act resource value with surrounding whitespace was rejected instead of canonicalized (failed closed).

## Concurrency

The ledger protocol of §8 was model-checked over every interleaving of: two payments (each reserve, revalidate,
settle), an authority change (revoke or forbid, or none), and reservation expiry.

| Protocol | Interleavings | Over the total | Settled after a visible change | Double count | Replay mismatch |
|---|---|---|---|---|---|
| kernel (locked reserve + revalidation) | 3,360 | 0 | 0 | 0 | 0 |
| without revalidation | 3,360 | 0 | 300 | 0 | 0 |
| unlocked reserve, locked revalidation | 18,900 | 0 | 0 | 0 | 0 |
| unlocked reserve, no revalidation | 18,900 | 4,104 | 4,976 | 0 | 0 |

- Revalidation under the lock is the mechanism that carries the guarantee. A locked reservation alone does not
  stop execution after a revocation.
- The hash chain (Amendment 8) makes rewritten ledger history detectable: a tampered ledger gives HOLD and refuses
  execution.

## Composition

Compositional properties are in COMPOSITION.md:
- what composes safely (restrictions, grants, attenuation);
- what needs a mechanism (covering totals, charging every ancestor, a sequencer);
- the two gaps: separation of duties and ordering.

## Limits of this evidence

- The universes are small: 2 to 3 principals, 2 resources, 2 actions, amounts in a few steps. The checks are
  bounded model checking, not proofs.
- R is random, not exhaustive.
- The production kernel and the differential harness have the same author. The harness records the decisions of
  all three implementations, so the reference and the Cedar translation are the independent check.
- This establishes enforcement given correctly specified typed authority. It says nothing about whether the
  authority given to the kernel is the right authority. The v5 stage modes measure that separately.

**Hashes at this check (final round, 252,950 decisions, 0 disagreements):**
- SCHEMA_V2.md `463009146e53aebf16f85f2e8cb433a9d42a0c19ec2a2f2986d59d25a55f6a4b`
- kernel_ref.py `6fc2058697e5bbe564ebe741fe7da703859ee6c64c767e75ca2c950b93835406`
- to_cedar.py `50062872b790343ae96fcc15a93dca049be401383d0f3d54605a540a62f02b58`
- production kernel `42d7b1eab69e4d8d836a09e08befa94edce379baf4904160212238af3524aca1`

The specification audit (SPEC_AUDIT.md) later added the Amendment 10 addendum and Amendment 11. The production
kernel implements both. The two independent implementations do not yet, and the current differences are counted
in V5_STATUS.md. The agreement figure above does not cover these two rules.
