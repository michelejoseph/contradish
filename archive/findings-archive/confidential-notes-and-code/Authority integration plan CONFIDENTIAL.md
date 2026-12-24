---
title: "Contradish: one authority, many derived views"
subtitle: "Confidential audit and integration plan, 22 December 2026"
---

**CONFIDENTIAL. Not for the repository, the project folder or partners.** Sections 6 and 7 describe linkages that
may be claimable. They are marked **[counsel]** and stay unbuilt until counsel has reviewed them. Everything else
uses mechanisms that already exist. The work is on the local, unpushed branch `start-approvals`.

# 1. The defect, and what was corrected today

Contradish asks of every AI system that what governs it change only through acts with standing, that the same
authority give the same answer everywhere, that time be kept honestly, and that mistakes be correctable without
rewriting history. Its own components did not meet that standard. Five representations answered "who may change
what" separately and could disagree. That is a foundational defect, not a feature gap.

Corrected today, locally, with tests (each a change to existing behaviour, not a new mechanism):

| Defect | Now |
|---|---|
| The register's owner keys were made but never installed; the operator's word stood in for the owner's | A register made by `start` lists the owners' public keys, and no channel attests a sender. Only the owner's own signature (`contradish act sign`) makes a change count. The operator's claim, a chat claim, another key and a non-owner are all refused, with the reason. |
| An edited policy silently split from its register | `start` stops and says what differs: an owner, a value as written, the rule's logic. The register is kept as the history of the earlier version; to govern the new version, it is moved aside, never rewritten. |
| A matrix naming a new owner was reported as done while the declaration kept the old one | `start` stops until the declaration and the matrix agree. |
| `decide --at` counted changes recorded after that date | It now counts only changes recorded by the end of that day, using the drift watch's own as-of reading. |
| Demo scene 5 implied the receipt proved the limit change | Scene 5 now shows four attempts with signatures, and says plainly that the receipt proves what the policy in force required, while the register (re-checkable) proves the limit. |

# 2. The four principles, as tests on contradish itself

- **Semantic invariance.** Every component that answers the same question about the same authority gives the same
  answer.
- **Authority preservation.** No component lets anything without standing change what is governed: not the operator,
  not a message, not a summary, not an edit to a file.
- **Temporal integrity.** Every answer is relative to a stated time and to what was recorded by then. Nothing
  recorded later reaches back.
- **Correctability.** An error is corrected by a later act or a new version, never by rewriting history, and
  everything that relied on the error can be found.

# 3. The representations, audited

**What each record is**

| Representation | Written by | Authenticated | History and time |
|---|---|---|---|
| **Act register** (`act_register.py`, `act.py`, `kernel.py`) | the owner signs, the operator records | yes: operator-signed hash chain, owners' signatures (since today) | append-only; recorded, effective and until times; order-independent state |
| **Standing declaration** (`POLICY.who.json`) | a person, by editing | no | none: edited in place |
| **Policy file or matrix** | a person | no | none |
| **Receipt's embedded authority** (`receipt.py`) | the issuer, copied from the declaration and `keys.json` | its per-case changes are signed; the copy is the issuer's word | immutable; `issued_at` only, no register head |
| **Authority objects** (`authority.py`) | owners and holders, domain-anchored | yes | revocations, limits, ends |
| **Compaction rule** (`compact_check.py`) | hard-coded: operator and user may set rules | n/a | n/a |

**Against the principles**

| Representation | Semantic invariance | Authority preservation | Temporal integrity | Correctability |
|---|---|---|---|---|
| Act register | the reference | passes (since today) | passes | passes: later acts, new versions |
| Declaration | checked against the register at every `start` (since today) | only while it agrees | none of its own | an edit erases the earlier one |
| Policy file or matrix | checked against the register (since today) | only while it agrees | none of its own | the same |
| Receipt authority | agrees when issued; never re-checked | the policy it carries is the issuer's word | no basis: can't be dated against the register | can't be superseded, or found by what it relied on |
| Authority objects | not connected to the register | passes within itself | passes within itself | passes within itself |
| Compaction rule | **fails**: keeps a user's rule the register refuses | fails for governed policy | n/a | n/a |

Duplicates as well: the drift watch, `Gate` tables and the CODEOWNERS register each carry their own reading of
authority. The watch and `Gate.from_register` already read it from the register. CODEOWNERS is a separate domain
(repositories) and can stay separate.

# 4. Which record is authoritative

**Proposal for your decision.** For governed policy on the product path, **the act register is the authoritative
record**: its genesis constitution plus every act, signed and hash-chained. It is the only representation that
passes all four principles today. Everything else is either an **authoring input** or a **derived view**:

| Role | Representations | Rule |
|---|---|---|
| Authoritative history | the act register | append-only; a change counts only by its owner's signature; a version ends by moving it aside, never by rewriting it |
| Authoring inputs | policy file, matrix, declaration | compiled into a register's genesis once; afterwards an edit is a proposal for a new version, and `start` stops until it is one (in place today) |
| Derived views | live policy text, `decide`, `governed_state`, envelopes, watch, receipts, handoff notes | must be computable from the register at a stated head and time, and checkable against it |
| Outside the product path, for now | authority objects (delegation between organizations) | the richer model for delegation, quorum and revocation; see section 7 |
| Not an authority | the compaction channel rule | a conversation-level heuristic; never the source of a governed value where a register exists |

Two consequences follow. A receipt is a derived view, so it must say which register state it was derived from.
And the declaration needs no history of its own, because the register is its history.

# 5. Historical validity versus present authorization

These are different questions and need different answers.

- **Historical validity:** *was this decision what the authority in force required, at that time?* It is fixed
  once established. A later revocation does not falsify it, because the receipt states what was true then.
- **Present authorization:** *may anyone rely on this decision now?* For example, treating an approval as still
  standing, reusing it, or acting on it later. It depends on everything recorded since.

**What already exists:**

- Receipts are immutable and dated, so historical validity holds.
- The register answers "as of" any time, and since today `decide` does too.
- **`stale.py` already makes exactly this distinction**, with four separate times (when it happened, when it took
  effect, when it was known, when it was decided). Given a stamped decision and later events, it returns: STANDS;
  STALE (it should have been different given what was true then but known later); SUPERSEDED (right when made,
  decided otherwise now, nobody erred); SHOULD_HAVE_ASKED; or MISRECORDED. `act_register.events()` already supplies
  the register's acts to it as kernel events.
- The envelope already binds a message to a register head.

**What is missing:** a receipt records no basis. It names neither the register head nor the acts its values came
from, so `stale` cannot revalidate it and a relying party cannot ask "does this still stand?". The rule should be:

- **A receipt is valid forever as history and is never invalidated.**
- **Reliance on it is a fresh question**, answered by revalidating its basis against the register now: STANDS
  permits reliance; SUPERSEDED forbids it without blaming anyone; STALE flags a decision that was wrong given what
  was true then.
- Only the decisions whose basis a change touches need revalidating. That is the footprint rule shown offline in
  `accumulate.py`, including its warning that a dependency crossing scopes was the one the first rule missed.

**[counsel]** Binding a receipt to its register basis, and revalidating reliance through `stale`, is the first link
that makes assurance cumulative. It may also be claimable. It is built from existing parts (receipt `about` or
changes, register head, `stale.stamp` and `revalidate`), but the combination is new, so it waits for counsel.

# 6. Model-independent verification versus model-independent enforcement

**Verification** asks whether a decision is what the authority required. It is model-independent today: no model
decides any verdict, and every verdict is re-derived by an independent checker.

**Enforcement** asks whether only such decisions take effect. That needs two further things, which a verifier
cannot supply:

1. **Trustworthy inputs.** `decide` labels the amount "as recorded by erp", but the amount is whatever the caller
   typed. The receipt is honest about this (facts are the issuer's word), but the wording overstates it. Existing
   remedies: receipt changes of kind `fact` can be signed with the fact source's key (erp already has one), and
   register facts are governed components with their own owners.
2. **Complete mediation.** A consequential action must pass a gate the agent cannot route around. The pieces exist:
   the approval `Gate`, the MCP gateway that envelopes every result (`envelope proxy`), execution receipts that
   check authority where the action happens (`execution.py`), and `survive audit`, which reports any undeclared
   effect channel as a mediation failure. For purchases, **nothing mediates today**: `decide` is advisory, and an
   agent with ERP access can bypass it. Enforcement exists only where the system of record calls the gate before
   committing.

The product claim must stay **"verifiable"** until a deployment shows both. Then it can say "enforced at the
boundary
named in `survive audit`".

# 7. Integration plan

Every item names the existing mechanism it reuses. Phase 1 needs no counsel; phase 2 waits for counsel; phase 3 is
architectural and also waits for counsel.

**Phase 1: consistency, from existing parts (local, now)**

| # | Change | Existing mechanism | Principle |
|---|---|---|---|
| 1.1 | `decide` labels facts as supplied by the caller ("amount 7000, attributed to erp, not signed") unless signed | wording only | preservation |
| 1.2 | Where a register exists, handoff and memory checks use `act handoff` and treat `compact_check`'s governed state as conversational only; `start`'s next steps point there | `act handoff`, `governed_state note=` | invariance |
| 1.3 | `start` checks at every run that the receipt's embedded authority (from the declaration and `keys.json`) equals the register's owners and keys, and stops if not | today's divergence check | invariance |
| 1.4 | `survive audit --acts` runs on every matrix register and reports purchases as unmediated until an effect channel is declared | `survive audit` | enforcement honesty |
| 1.5 | One verdict glossary across receipt, watch and live decision in the product guide, with a mapping table | docs only | invariance |

**Phase 2: cumulative links [counsel]**

| # | Link | Existing parts |
|---|---|---|
| 2.1 | A receipt records its basis: the register head and the act IDs behind each value | receipt `about` or changes; register head |
| 2.2 | Reliance = revalidate the basis through `stale`: STANDS, SUPERSEDED or STALE | `stale.stamp` and `revalidate`; `act_register.events` |
| 2.3 | Revalidate only the receipts whose basis a new act touches, with the cross-scope dependency | footprint rule (`accumulate.py`) |
| 2.4 | Facts at decision time signed by their source | receipt `fact` changes with holder keys |

**Phase 3: one authority model [counsel]**

| # | Question | Option |
|---|---|---|
| 3.1 | Register and authority objects | derive a register's owners and keys from an organization's authority root (domain-anchored), so delegation, quorum and revocation govern who may sign register changes |
| 3.2 | A policy version identity | the register genesis digest is the version; every derived view names it |
| 3.3 | Enforcement at the system of record | a design partner's ERP or P2P calls the gate before committing; `survive audit` certifies mediation |

# 8. What this does not claim

- That any of phase 2 or 3 works on the product path. The footprint rule is shown only offline, on a different
  record type and with simulated executors.
- That signatures make identities authentic. Whether a key belongs to the person it names is the organization's to
  establish; in the demo, all keys sit on one machine.
- That contradish enforces anything in a deployment today. It verifies. Enforcement depends on mediation by the
  deployment.

*Evidence base:* code at `start-approvals` (585e967 plus today's local fixes). The behaviour corrected in section 1
is covered by new tests in `tests/test_approval_matrix.py` and `tests/test_live_policy.py`.
