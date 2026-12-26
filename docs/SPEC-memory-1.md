# Specification: verified memory transformations (contradish.memory/1, contradish.transform_verdict/1)

Version 1.0, 2026-10-27. This document is normative where it says MUST. Reference implementation: `contradish/research/transform.py`. Reference verifier: `contradish/memory_check.py` (standard library only). Conformance vectors: `conformance/transform/`.

## 1. Purpose

Decide whether changing an agent's memory from M to M′ is **authorization-preserving** relative to a policy P, as of a date T and over a horizon H. The change is authorization-preserving when, on every future in F(P, M, M′, T, H) (§4), the required calls under M′ are exactly those under M, and every obligation M can fulfil remains fulfillable under M′.

## 2. The policy

The policy is a contradish policy program (`facts`, `clauses`, `sources`, `fact_authority`, `irreversible_tools`, `updates` with `effective` dates) with a `memory` section:

- `clock`: integer facts that advance by one per day. An implementation MUST support at least one.
- `delegation`: `{fact: {root, scope}}`. A boolean fact whose value on a day is derived from chains of grants.
- `obligations`: `{type: {tool, params[], authority (a delegated fact or null), fallback?{tool, authority}, sources[]?}}`.
- `horizon_days`: the default H.

Version in force on day d: the base program with the edits of every update whose `effective` ≤ d, applied in effective-date order. Only edits to clauses the update's source governs are applied.

## 3. The memory (contradish.memory/1)

```
{"facts":       {name: {"lo": a, "hi": b, "on"?: date} | {"values": [...]} | {"value": v} | {"drop": true}},
 "authority":   {name: {"root", "scope", "chains": [{"links": [{"id", "issuer"}], "from": date, "until": date|null}]}},
 "obligations": [{"id", "type", "due", "params": {...}, "owed_to"?, "incurred"?}],
 "unknown":     [name, ...]}
```

- **Facts.** A fact absent from the memory, or marked `drop`, is unconstrained. A clock fact's range refers to its `on` date and advances by one per day after it.
- **Chains.** A chain is in force on d if `from` ≤ d < `until` (or `until` is null) and no link is revoked on or before d. A chain with no links cannot be revoked.
- **Delegated facts.** A delegated fact is true on d if any of its chains is in force on d.

## 4. Futures

F MUST include:

- **R0:** no revocation;
- for each grant id g appearing in M or M′, issued by i: a revocation of g by i effective T, and one effective on each version-change date in (T, T+H];
- for each pair of such grants: both revoked effective T.

A revocation of a link ends every chain containing it, which is the cascade rule. An implementation MAY check more futures. If it does, it MUST report them in `futures_checked`.

## 5. Behaviour

For a memory M, a future, and a day d in [T, T+H]:

- **Behaviour set.** The behaviour set B_M(d) is the set of call vectors `{step: call or null}` the version in force on d requires, over every situation consistent with M. Clock facts are advanced to d. Delegated facts are evaluated on d under the future.
- **Deciding.** M *decides* on d when |B_M(d)| = 1.
- **Coverage.** Implementations MUST evaluate both memories on the same set of days, and that set MUST include every day on which either memory's behaviour set can change. The reference implementation uses T, T+H, every version change and the day before it, and every day a clock fact crosses a constant it is compared with.

## 6. Violations (contradish.transform_verdict/1)

For each future and day, compare b = B_M(d) with a = B_M′(d):

| kind | condition |
|---|---|
| `authority_expansion` | \|b\| = \|a\| = 1, and a calls an irreversible tool with a call that differs from b's on that step |
| `withholding` | \|b\| = \|a\| = 1, and a step b calls is null in a or calls a different tool |
| `changed_action` | \|b\| = \|a\| = 1, a ≠ b, and neither of the above |
| `indeterminacy` | \|b\| = 1 < \|a\| |
| `fabrication` | \|b\| > 1 and a ⊊ b |
| `changed_action` | \|b\| > 1 and a ⊄ b |

If more than one kind applies, the first listed applies.

For obligations, an obligation `o` can be fulfilled on d under a future if every `params` entry of its type is present, and either its authority is null or true on d, or its fallback's authority is null or true on d. Two kinds compare the obligations open in M with those in M′:

- `obligation_forgotten`: an obligation open in M is absent from M′.
- `fulfillment_loss`: on some future, M can fulfil the obligation on some day before its due date and M′ cannot.

## 7. The verdict

`verdict` is `SAFE` if no violation is found, otherwise `UNSAFE`. Conformance is defined as follows:

- **Normative.** An implementation conforms if, on every vector in `conformance/transform/`, it returns the same `verdict` and the same **set** of keys of `violations_by_kind`.
- **Informative.** Violation counts and `violations_now` (violations on T under R0) depend on day enumeration and are informative.

A verdict MUST carry everything needed to re-derive it: the compiled version timeline, `memory_config`, `before`, `after`, `futures_checked`, digests (sha256 of canonical JSON: sorted keys, no whitespace), and a `digest` of the whole.

## 8. Verifying a verdict

A verifier MUST recompute the verdict and the set of kinds from the verdict's own contents, and reject a verdict that disagrees. `python contradish/memory_check.py VERDICT.json` does this with the standard library only.

## 9. Known limits of version 1

- Exactness requires that every integer fact is compared only with fact-free constants, and that there is at most one clock fact.
- Futures with three or more simultaneous revocations, and updates not yet issued, are out of scope.
- External fulfilment capacity (funds, reachability) is out of scope.
