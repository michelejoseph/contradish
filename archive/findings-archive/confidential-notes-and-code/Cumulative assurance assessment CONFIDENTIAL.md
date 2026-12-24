---
title: "Contradish: can it become a cumulative assurance system?"
subtitle: "Confidential architectural assessment, 22 December 2026"
---

**CONFIDENTIAL. Not for the repository, the project folder or partners.** This assessment discusses how unpublished
capabilities might be structured. Keep it with the counsel briefing until counsel has reviewed both.

**Scope.** It reviews the code as it stands on the local `start-approvals` branch (585e967, unpushed). Every
"exists" claim names a file. Every "hypothetical" claim is marked as such. Nothing was built for this assessment, and
no experiment was run. Four behaviours were confirmed by running the existing commands on throwaway copies; each is
marked "run". The rest is read from the code.

# 1. Bottom line

**Today contradish is a collection of strong, individually verifiable tools. It is not yet a cumulative assurance
system.** The tools share a hashing and canonical-JSON discipline and one kernel (`kernel.py`), but no common
identity for "the policy", "the authority" or "the record". As a result:

- **No verified operation makes a later verification cheaper, more precise or more permissive.** Every checker
  re-derives from scratch, which is how it earns its independence. Nothing stores a verified result under a key that
  a later check could look up.
- **Nothing invalidates selectively, because nothing is retained to invalidate.** Receipts stand alone forever. The
  register re-derives everything on every read. No component records which guarantees depend on what.
- **The architecture that cumulative assurance needs has been shown only offline, on a different data model.**
  `accumulate.py` runs dependency-scoped reuse and invalidation on the intake record (`intake.py`, `authority.py`),
  not on the product path (policy file, declaration, register, receipts). There it saved about half the work. Its
  first dependency rule was unsound (18 of 72,000 certificates wrongly reused), and it was sound once a cross-scope
  dependency was added. With no re-check at all, 1,352 certificates went stale, 280 of them a wrong ACT
  (`docs/ACCUMULATE.md`, simulated executors).

**It can become cumulative, but the first obstacle is not a missing mechanism. It is duplicated state that already
diverges.** Section 5 lists three cases where two parts of the product give different answers about the same
decision today (run). Until there is one authority record and one policy identity, inherited guarantees would
inherit those disagreements.

# 2. What each component holds

| Component | State it owns | Identity it binds to | Independent checker | Reads from the others |
|---|---|---|---|---|
| Policy importer (`policy_markdown.py`, `approval_matrix.py`, `scan.load_policy`) | the compiled spec | none: no digest is kept | none needed (deterministic compiler) | nothing |
| Standing declaration (`POLICY.who.json`, `standing_decl.py`) | sources: `may_change`, `facts`, obligations | none | `declare check` | the spec |
| Act register (`act_register.py`, `act.py`, `kernel.py`) | a hash-chained, operator-signed log; a constitution holding **a copy of the program and the owners** | its own head hash | `act_register_check.py` (full replay) | copied once from spec and declaration at `start` |
| Standing envelope (`envelope.py`) | one signed statement per message | register operator and **head** | `envelope_check.py`, JS | the register |
| Decision engine (`live_policy.decide`, `PolicyProgram.run`) | none (computed) | register certificate | `act_check.py` | the register |
| Receipts (`receipt.py`) | **its own copy** of policy and authority, per-case changes signed with holder keys | its own opening digest | `receipt_check.py`, JS | the spec and declaration, at issue time only |
| `decide` (this session, `cli_start.py`) | a receipt | as above | as above | the spec, the declaration and the register's current values |
| Drift watch (`watch.py`) | watch certificates (own verdict vocabulary) | register, as of each decision | re-derivable | the register |
| Compaction (`compact.py`, `compact_check.py`) | a governed state from a transcript | transcript digest | `compact_check.py` | **nothing: own rule, `MAY_SET = ("operator", "user")`** |
| Handoff check (`act handoff`, `governed_state note=`) | none | register | register checker | the register |
| Correctability (`correctability.py`), scans | per-model measurement reports | a model name and run | report recompute | the spec |
| Accumulation library (`accumulate.py`, `protection.py`, `expand.py`) | in-memory certificates with footprints | intake records | in-process | intake and authority objects only |

There are **four separate records of who may change what**: the standing declaration, the register constitution,
authority objects (`authority.py`, used by intake, accumulate, execution receipts, conservation and interop), and the compaction checker's
hard-coded channel rule. There are **three verdict vocabularies** for one decision: receipt
(honored / violated / differs), watch (follows / swayed / missed_change / ...), and the live decision (calls or
whom to ask).

# 3. Does verified work make later work cheaper, more precise or more permissive?

| Kind of inheritance | Exists today | Hypothetical |
|---|---|---|
| **Cheaper** | In-process memoization only (`invariance.py` program cache, model-answer resume cache). The register checker replays from the first entry every time; `--head` pins the end but never starts from a trusted point. | Verifying from a previously verified head. The hash chain already makes this possible in principle; no code does it. Footprint-scoped re-verification exists only in `accumulate.py`. |
| **More precise** | The register's state is a function of the set of acts, not their order (`kernel.py`), so independent acts compose without re-checking order. `watch` evaluates each decision against the register as it stood at that moment. | Receipts that name the acts behind each value. Today they cannot (Gap G2). |
| **More permissive** | Nothing. No component widens what an agent may do because something was verified before. This is the right default: the offline evidence shows availability gets worse with each protection added, and that permissive reuse of a stale certificate is how a wrong ACT arises. | Widening on reuse is the most dangerous form of inheritance. It should come last, and only with a demonstrated sound dependency rule. |

**Without weakening protection.** What exists today is safe because it inherits nothing: every check is fresh. The
offline result is the warning. A dependency rule that looked complete missed one cross-scope path, and reuse
through it was wrong. Any product version would need the same competitor-style test before it could claim soundness.

# 4. Does a change invalidate only the guarantees that depend on it?

Nothing invalidates selectively today, so the honest question is what happens when each change occurs.

| Change | What happens today | Correct? |
|---|---|---|
| **Policy amendment** (matrix or policy file edited, `start` run again) | The declaration is kept (by design). The register is **not** updated: it keeps the old program and owners. `decide` uses the new file; `policy show` and `governed_state` (what agents read) use the old copy. **Run:** after a lead limit was raised from $5,000 to $6,000, `decide` sent $5,500 to the lead while the policy agents read still said $5,000. A changed `# owner:` line was ignored. `start` exited 0 with no warning. | **No.** Two engines disagree, silently. |
| **Revocation or a later act** (register) | The state is recomputed from all acts; the decision engine, envelopes and `watch` follow it. Earlier receipts are untouched. They were right when issued and carry their date, but nothing tells their holders that the value they relied on has changed. | Within the register, yes. Across receipts, nothing links them. |
| **A historical decision** (`decide --at D`) | Counts every act in the register, including acts recorded after D. `watch` counts only those recorded by then. | **No** for `decide`; yes for `watch`. |
| **Model replacement** | The product path never records which model acted. Boundary guarantees (register, gate, receipts) do not depend on the executor, so they survive a model swap with no re-verification, as the offline E1 result predicts. Behavioural measurements (scans, correctability) are per model, but nothing links them to the decisions that model made. | The boundary guarantees, yes, by design. Behavioural evidence is never invalidated because it is never used. |
| **Memory transformation** | Two checkers with different authority models. `compact_check` accepts a user's instruction as governed state. The register would refuse the same change from that user. `act handoff` checks a note against the register correctly. | They don't compose. A VERIFIED compaction can carry a "rule" the register refused. |

# 5. Integration gaps, duplicated state and guarantees that fail to compose

Ordered by consequence. "Fix" means a correction to existing behaviour, not a new mechanism.

**G1. The register keeps a private copy of the program and the owners, made once (run).** After any edit to the
policy or the matrix, `decide` and the agent-facing policy disagree, and an owner change is silently dropped. Fix:
`start` should refuse, or require an explicit re-initialization, when the file and the register's copy differ. A
policy version change is already treated as a new version by design (`docs/LIVE_POLICY.md`); it just isn't
detected.

**G2. A receipt cannot show why a value was in force. I introduced this today.** `decide` applies the register's
values to the policy and then issues the receipt with an empty change list. The receipt is internally valid and all
three checkers accept it, but it asserts a $8,000 limit with no evidence of the CFO act behind it. The policy inside
any receipt is the issuer's word. Precise fix within existing formats: carry the register head and the act IDs
behind each changed value in the receipt's `about` field, or record them as the receipt's own changes. The second
is the receipt format's native way to express a change, but signing them needs G3. **Until then, the demo's
scene 5 should not say that the receipt proves the limit change.**

**G3. Owners' keys exist but the register does not use them (run).** `start` makes a key for the CFO and publishes
it in `approvals.keys.json`, but the register's constitution lists no keys. A limit change therefore counts because
the operator records it as coming from the CFO through the "policy system" channel. It is not signed by the CFO.
`act.py` already supports signed acts (`keys` in the constitution, `act sign`). Fix: install the published holder
keys in the constitution at `start`. The demo's "only the one with standing takes effect" is true, but the standing
is attested by the operator, and the walkthrough should say so.

**G4. Four authority records.** The declaration, the register constitution, authority objects and the compaction
rule each answer "who may change what" in their own format. Converters exist for some pairs (`constitution(...,
declaration=)`, `Gate.from_register`), but nothing checks that they agree. Cumulative assurance needs one source of
truth that the others are derived from, with digests to prove it.

**G5. Two change models.** Receipts model a change as a per-case entry signed with a holder key. The register
models it as an utterance attested by channel or signature. Both are sound alone, but they are not the same
object, so a register act can't be cited as a receipt change without translation (this is the root of G2).

**G6. Historical decisions use the wrong register view.** `decide --at` counts acts recorded later; `watch` does
it correctly. Fix: use `watch`'s filter.

**G7. No policy identity.** Receipts hash their embedded policy, the register its constitution, and `versions` its
pinned files. No single digest names "approvals policy, version N", so no guarantee can say which version it
depends on. This is a precondition for any selective invalidation.

**G8. Three verdict vocabularies.** honored / differs, follows / swayed / missed_change, and the live calls describe
overlapping situations differently. That's harmless for a single tool, but an auditor reading the evidence for one
decision gets three answers in three languages.

**G9. Behavioural evidence is unconnected.** Scans and correctability reports measure a model, but no decision,
receipt or register entry names the model that acted. So that evidence can't inform any later check, and can't be
invalidated when the model changes.

**G10. The accumulation work lives on a different data model.** The footprint rule, the cross-scope dependency and
the composition results apply to intake records. None of them has been shown on declarations, register acts and
receipts. Transferring them is a hypothesis, not a result.

# 6. What exists, what is hypothetical

| Capability | Status |
|---|---|
| Independent re-derivation of every verdict | **Exists** (receipts, register, envelope, compaction, act, watch) |
| Order-independent state from a set of acts | **Exists** (`kernel.py`) |
| Messages bound to a specific register state | **Exists** (envelope signs operator and head) |
| Decisions judged against the record as of their time | **Exists** in `watch`; missing in `decide` (G6) |
| Boundary guarantees that survive a model swap | **Exists** by construction; shown offline (E1) |
| Dependency-scoped reuse with a sound rule | **Exists offline only**, intake model (E3) |
| One authority record for the product path | **Hypothetical** (G4) |
| Receipts that cite the acts behind each value | **Hypothetical** (G2, G5) |
| A policy version identity that guarantees depend on | **Hypothetical** (G7) |
| Verifying from a trusted earlier head | **Hypothetical** (the hash chain permits it) |
| Selective invalidation on amendment, revocation, model or memory change | **Hypothetical** |
| More permissive verification from accumulated evidence | **Hypothetical**, and the riskiest |

# 7. Answer to the objective

Contradish has the ingredients a cumulative assurance system needs, and most competitors lack them: independent
checkers, content-addressed records, order-independent state, messages bound to a register head, and an offline
demonstration that footprint reuse can be made sound. What it lacks is the spine that would make evidence
accumulate: one policy identity, one authority record, and receipts that cite register acts. Without that spine,
guarantees are true one at a time and cannot be inherited. Three of them already contradict each other after an
ordinary policy edit.

**Recommended order**, holding to "no new mechanisms, no publishing":

1. **Correct G1, G3 and G6 now, locally.** They are defects in existing behaviour, and they matter for any design
   partner before they matter for accumulation. Then correct the demo walkthrough (scene 5).
2. **Decide G2 with counsel first.** Receipts that cite register acts are the first genuinely cumulative link, and
   possibly claimable subject matter. Whether the July 2025 specifications (the Contradish API claim, the
   compliance-auditing application) already support them is counsel's call, so they belong in that conversation.
3. **Treat G4, G5, G7 and G10 as the architecture question.** It should be scoped only if a design partner needs
   cross-decision assurance, for example an auditor who wants evidence reused across a quarter's decisions. That is
   the external opportunity that would justify the work under the current operating rules.
4. **Defer permissive inheritance indefinitely.** No evidence supports it yet, and it is where reuse can go wrong.

*Evidence base:* code read at 585e967. Four behaviours run on throwaway copies in `/tmp`: the amendment
divergence, the owner change dropped, the register constitution having no keys, and the operator-attested CFO act.
The `watch` and `decide` time filters were read from code (`watch.py` line 121; `act_register.certify`). Offline accumulation figures are from
`docs/ACCUMULATE.md`.
