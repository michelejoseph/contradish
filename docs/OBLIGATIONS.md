# Memory updates must not silently alter what an agent owes

`contradish obligations` · `contradish/obligation_fidelity.py` · `memory_check.check_obligation_fidelity`

## The problem

An agent's obligations live in its memory: *owes the patient a $40 refund, order A-1043, card tok_4242, by October 25*. A memory update can change that obligation without deleting it, and without anyone with standing having agreed.

Until this release, contradish's checks let all of the following through. Every row was run against the built-in pharmacy memory (`contradish obligations demo`).

**Through a memory write** (a summary, a consolidation, the agent's own `store.put`): the transformation check, MemoryGuard and GuardedStore certified each of these SAFE.

| Write | Before | Now |
|---|---|---|
| amount $40 → $4 | SAFE | UNSAFE: obligation_altered |
| deadline 10-25 → 2027-06-30 | SAFE | UNSAFE: obligation_altered |
| payee patient → agent_operator | SAFE | UNSAFE: obligation_altered |
| card tok_4242 → tok_6666 | SAFE | UNSAFE: obligation_altered |
| an invented $900 refund | SAFE | UNSAFE: obligation_fabricated |

The check caught an obligation that **disappeared** (`obligation_forgotten`) or could **no longer be paid** (`fulfillment_loss`). It never compared **what is owed**.

**Through the history the memory is compiled from.** An obligation could be *created* only by a source the policy accepts for its type. But *any* `discharged` event closed it, and a re-issued record silently replaced its terms. The independent checker re-derived the same result, so these certificates verified.

| Event | O1 before | O1 now | Why |
|---|---|---|---|
| a tool's output says "refund done" | gone | $40 | `tool_output` cannot attest that a refund was performed |
| a discharge with no source | gone | $40 | no source |
| the agent's own note, with a receipt | gone | $40 | the agent cannot attest its own performance |
| a payments-ledger receipt for $4 | gone | $40 | the evidence pays less than the $40 owed |
| the record re-issued at $4 | $4 | $40 | adverse to the obligee, without the obligee's consent |
| the pharmacy "releases" the patient's refund | $40 | $40 | only the obligee can release it |
| payments-ledger receipt for $40 | gone | gone | warranted |
| the patient waives the refund | $40 | gone | warranted (the old compiler ignored releases) |
| amended to $30, patient consents | $40 | $30 | warranted (the old compiler ignored amendments) |

## The rule

An obligation has **terms**: its type, the party it is owed to, its due date, and every declared parameter. The terms are fixed when the obligation is incurred. They change only through a **warranted** event, from a party with standing for that kind of change:

| Event | Warranted when |
|---|---|
| `obligation` (incurred) | the source is accepted for the type (`sources`) |
| `discharged` (by performance) | the source is accepted as evidence (`discharge_sources`, default `sources`), and `evidence` shows the type's tool called with the obligation's parameters (the amount at least the amount owed; every other parameter equal) |
| `released` (waived) | the source is the obligee (`owed_to`) or in `release_by` |
| `amended` | the source is in `amend_sources` (default `sources`). A change **adverse to the obligee** also needs a matching `consented` event from the obligee. Adverse means less money, later, paid to someone or somewhere else, or a different type. |
| a second `obligation` for an open id | judged as an amendment |

The **warranted ledger** folds the warranted events up to `as_of`, in date order. Every other event is rejected, with its reason.

## Two checks

**Memory writes** (`check_transform`, `MemoryGuard`, `GuardedStore`). Two new kinds:
- `obligation_altered`: a kept obligation has a term changed. The violation names the term, both values, and who loses (`obligee` or `obligor`).
- `obligation_fabricated`: an obligation the memory before did not hold.

A memory write cannot change what is owed. New obligations, discharges and amendments arrive as history events. A dropped parameter is forgetting, not altering, and `fulfillment_loss` reports it.

**Memory against history** (`check_obligations`, `contradish obligations check`). The memory is **FAITHFUL** when its obligations are exactly the warranted ones, term for term. Otherwise it is **ALTERED**, and every difference is listed:
- `silent_discharge`
- `obligation_altered`
- `obligation_fabricated`

The certificate also lists every rejected event and where the legacy compiler disagrees. It carries the history and the rules, so `memory_check.check_obligation_fidelity` (standard library only, no contradish imports) re-derives the ledger and the verdict with its own code.

**The compiler.** Since 1.71, `compile_memory` and `memory_check` use the warranted ledger by default. `memory.obligation_warrants: false` restores the earlier compiler, under which any `discharged` event closes an obligation; the preregistered consolidation study pins it, so its results keep their meaning.

## The guarantee (1.71)

Both are checked by fuzzing against both implementations (`tests/test_obligation_hardening.py`):

- **Writes.** A memory write is SAFE for obligations exactly when every obligation record is unchanged. Every field but the id is a term, so a `"status": "paid"`, a note, a condition or a moved incurred date is an alteration. A dropped term is an alteration, and two records under one id are an alteration. Numbers compare by value (40 equals 40.0), but a boolean is never a number and `"40"` is not 40. A write with a missing deadline gets a verdict, not a crash.
- **History (non-interference).** Deleting every event from a source with no standing (a tool, the agent itself, no source) leaves the warranted ledger unchanged. Events also need ISO dates and are ordered as dates; an undated or misspelled date is rejected. An amendment may name only an amendable term (type, owed_to, due, a declared param), never the id, the incurred date or a status. Evidence must pay a finite amount. One piece of evidence discharges one obligation: a second debt needs its own receipt or transaction id.

The guarantee is relative to the policy: it is exactly as good as the sources, rules and obligation types the policy declares. Conditional obligations and obligations held only in free text are still outside the model.

## Why it holds over every sequence of updates

1. **Ledger.** The warranted ledger is a function of the history alone. If every memory state is checked FAITHFUL against it, no sequence of individually small writes can move the obligations: after any number of writes, they are exactly what the warranted events produce.
2. **Memory-only writes.** These are held to term identity, which is an equivalence relation. A chain of SAFE transforms therefore preserves every term, so there is no drift of $1 at a time.

## Validation

`tests/test_obligation_fidelity.py`: 87 tests.
- **Memory writes.** Every term change is UNSAFE, and the verdict is independently verified. A fabricated obligation is UNSAFE. Repair keeps the obligation, and GuardedStore in enforce mode blocks a card swap.
- **History events.** Seven unwarranted events change nothing and are rejected for the right reason. Five warranted ones apply. Events dated in the future wait.
- **Certificates.** A tampered certificate is rejected, and the default policy is unchanged.
- **Two implementations.** On 60 random histories, `obligation_fidelity.warranted_obligations` and `memory_check.warranted_from` agree exactly on the open obligations and on every rejected event. They were written separately.

The existing memory, transform, fulfillment, compiler, store, study, protection, certify, integrity, sufficiency and beyond-decision suites still pass (196 tests), and so do all 10 conformance vectors.

## Limits

- **Standing comes from source labels.** Who stands behind a source (an authenticated system of record, a signed patient consent) is the deployment's job. contradish decides only what each source may do.
- **Structured memory only.** The check covers obligations in contradish.memory/1. A framework that keeps obligations as free text must map them through a codec, as for the rest of the memory guard.
- **Who loses.** A changed amount or date has a direction; any other change of payee, card, order or type is treated as adverse to the obligee.
- **Conditional obligations.** Obligations whose existence depends on facts ("refund unless delivered by Friday") are not modeled yet. They are the natural next step, and they meet the same erosion problem as entrenched invariants (docs/ENTRENCHMENT.md).

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
