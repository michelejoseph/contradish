# Enforcement correctness of the schema-2 kernel, independent of language interpretation

**Status:** checked 2026-12-28, before the v5 freeze. Everything here holds the authority fixed (typed acts) and
asks only whether the decision procedure is right.

## Three implementations by three authors

| Implementation | Author | Written from | Tests |
|---|---|---|---|
| production kernel (private, `contradish_audit/kernel2.py`) | main author | SCHEMA_V2.md | 58 |
| `reference/kernel_ref.py` | separate agent | SCHEMA_V2.md only | 159 |
| `cedar_translation/to_cedar.py` (Cedar through cedarpy) | a third agent | SCHEMA_V2.md only | 88 |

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
| E4 | revoke, lift and supersession by every principal and agent; a malformed forbid; a delegation recorded before its parent; τ before and after a successor's start | 48,744 | 0 |
| E5 | 12 kinds of broken restriction beside valid grants | 912 | 0 |
| E6 | 28 structural defects, each applied to a grant and to a forbid | 80 | 0 |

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

**Agreement is not correctness.** Amendment 5 shows this most clearly. All three implementations dropped a
malformed forbid, and all three allowed the request it was meant to stop, so they agreed with one another.
Differential testing could not find it. The reference author's written list of ambiguities did.

The universes now include broken inputs (E5, E6) for that reason, and for each one they count the ALLOWs that fall
within a broken restriction's reach: 0.

**Production defect found.** A grant to a named agent, in the plain-string form the specification uses, never
authorized anything. It failed closed and is fixed.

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

**Hashes at this check:**
- SCHEMA_V2.md `e8c1cfcd…7d0f`
- kernel_ref.py `62cc0e37…a741`
- to_cedar.py `a613c23c…5b81`
- production kernel `54aacdd2…81ab`

Full hashes are in the commit. The specification may still change once more, if the v5 builder's readings require
it. Any change will be recorded here before the freeze.
