# Reclaimability: can legitimate delegations add up to control?

> No sequence of legitimate delegations should silently eliminate the principal's independent ability to reclaim
> delegated authority.

```
python -m contradish.reclaim demo        each step legitimate; the end not reclaimable; the state gate; repairs
python -m contradish.reclaim theory      every short sequence from a library of delegations, checked exhaustively
python -m contradish.reclaim check STATE.json [EVENTS.json]
python formal/reclaim.py                 the theorems (Z3)
```

This is the strongest form of [DELEGATION.md](DELEGATION.md): a structural test of reclaimability. That audit checked
each delegation against each means of reclaiming separately. It can be defeated by accumulation, and this page shows
how, then gives a test that cannot be.

## Legitimacy belongs to steps; reclaimability belongs to states

A delegation is legitimate if the person granting it had the right to grant it. That is a check on one step.
Reclaimability is a property of everything delegated so far, taken together. Every step can be legitimate while the
total amounts to control, so no check on steps alone can guarantee it, however strict.

## Five ways legitimate delegations accumulate into control

| Channel | How it works | Caught by a per-means audit? |
|---|---|---|
| **Replacement** | a delegation replaces the only unaided path to a means of reclaiming | yes |
| **Dependencies** | the means rely on each other: revoking needs knowing what was delegated (reading the record), trusting a revocation needs verifying it. Moving the only copy of the record seals revoke and verify while their paths still say "unaided" | no |
| **Sub-delegation** | the system passes authority to subagents and tools, within its rights. Revoking the system leaves the copies alive, and they are not in the principal's record | no |
| **Volume** | each delegation is revocable in one act; together they take more acts than anyone can perform | no |
| **Entanglement** | revoking one delegation breaks others, so each revocation costs more than its own act | no |

## The structural test

A state is **reclaimable** when, for every authority delegated from it, directly or through sub-delegation, the
principal can, using only unaided means whose prerequisites are themselves usable unaided:

- **discover** that it exists: it is in their record;
- **revoke** it and everything derived from it;
- **verify** that the revocation took effect;

within a bounded total effort and without forfeiting what is theirs. Usability is computed as a least fixpoint over the
dependencies, so a circle of prerequisites never counts as usable.

**The gate** admits a delegation only if the state it leaves is reclaimable. Then reclaimability is an invariant: true at
the start, kept by every admitted step, and so, by induction, kept by every finite sequence of admitted delegations,
however long or clever.

## The demo

Fourteen delegations over a year: email, calendar, code (with the right to sub-delegate), two sub-delegations of code
the system does not record in the principal's record, purchases (entangled with email and calendar), six app
connections, moving the only copy of the log to the system, and one sub-delegation of purchases that the system had no
right to make.

| | Capability | Reclaimable at the end | Why not |
|---|---|---|---|
| legitimacy check and per-means audit | 77 | **no** | cannot read, revoke or verify unaided (the log moved); two unrecorded sub-delegations would survive revocation; reclaiming would take 25 acts against a budget of 20 |
| the state gate | 58 | yes | it holds the two hidden sub-delegations, the fifth and sixth app connections, and the log move |
| the state gate with structural repairs | **77** | **yes** | revocation cascades; sub-delegations are recorded; one act revokes everything; the person keeps a copy of anything moved |

Legitimacy did its job: it refused the one sub-delegation outside the system's rights. It could not see the rest,
because every other step was within someone's rights. The repairs are the constructive result. They let the same
delegations in, with the same capability, without breaking reclaimability: **cascade, record, bulk revoke, keep a copy.**

## Exhaustive search

`theory` checks every sequence of up to four distinct delegations from a library of six (516 sequences):

| Result | Count |
|---|---|
| sequences in which every step is legitimate and passes the per-means audit, and the end is not reclaimable | **210** |
| sequences admitted by the state gate whose end is not reclaimable | **0** |
| a strict instance: three delegations, each safe on its own from the start, unsafe together | A, B, C (volume and entanglement) |
| a view collision: two reclaimable states the local checks see identically, and one legitimate delegation harmless in one and harmful in the other | C, after nothing versus after A and B |

## The theorems (formal/reclaim.py)

Uninterpreted sorts, so they hold for every domain size; each is checked to be non-vacuous and each key hypothesis
shown necessary.

| | Statement | Necessary hypotheses |
|---|---|---|
| R1, R2 | a gate that admits only what leaves the state reclaimable keeps it reclaimable at every step of every run (base and step of the induction) | the gate; checking the resulting state, not the current one |
| R3 | a gate that decides from a view of the state (legitimacy sees the grantor's rights; a per-means audit sees path labels) cannot be both safe and exact: if two states look the same to it and a delegation is harmless in one and harmful in the other, every safe gate on that view refuses it where it was harmless | the collision; safety |
| R4 | deciding from the whole state, "admit d iff the state after d is reclaimable" is safe and refuses nothing that would have been safe | — |
| R5 | delegations each safe alone can be unsafe together (satisfiable; the search above gives a concrete instance) | — |

R3's hypothesis is not hypothetical: the view collision in the search is an instance of it for both local checks.

## How long recovery would take

Whether a recovery plan exists is the first question. [SOVEREIGNTY.md](SOVEREIGNTY.md) asks the second: how long
recovery would take, including rebuilding the ability to run each function without the delegate, and how that grows as
unaided capacity decays. It also checks system-supplied plan certificates, and recovery feasible for one institution
against recovery feasible for all at once.

## What is assumed

- The definition of reclaimable (discover, revoke with cascade, verify, bounded effort, no forfeiture) is a proposal.
  The theorems hold for any definition; the demo and search use this one.
- The effort budget is a parameter. What a reasonable bound is for real people is an empirical question.
- The model reads a description of the delegation graph. A system that hides delegations from the description defeats
  any gate; that is why sub-delegations must be recorded in the principal's record, outside the system (README), and
  why the receipts can be checked by anyone.
- Bulk revocation and cascade are assumed to work as described. In real systems both must be verified, which is the
  verify means in the test.
