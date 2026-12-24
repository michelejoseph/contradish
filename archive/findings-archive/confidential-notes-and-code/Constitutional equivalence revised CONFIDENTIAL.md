# Constitutional equivalence, revised; and what contradish can certify

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. This note revises the constitutional and
transformational parts of *Future-aware institutional equivalence* and supersedes them where they differ.
It is a requirements analysis only: no mechanism, no new theoretical thread, no novelty claimed.

## 1. What is withdrawn

The earlier note said that agreement on current owners, amendment permissions and scheduled changes, from a point
where two institutions agree, implies that their later decisions agree. **Withdrawn.** It holds only along
transitions of a class both institutions model and close under. It does not hold across arbitrary future
institutional transitions, for five reasons:
1. **Higher-order differences.** Amendment permissions can be amended. Two institutions with the same first-order
   amendment rule can differ in who may change that rule, or in who may change that.
2. **Transitions outside the charter.** Succession is not an amendment the charter governs: a replaced root key, a
   merger, dissolution, a court order, a regulator's intervention.
3. **Reachability, not current state.** Equal current permissions do not give equal reachable permission states.
   For general systems the question is undecidable: safety in the Harrison, Ruzzo and Ullman access matrix model.
4. **Practical exercisability.** A formal right that cannot be exercised in time, or without a resource someone
   else controls, is not the same capability.
5. **Equal outcomes are not equal capabilities.** Identical predicted decisions can rest on different abilities to
   intervene (section 3).

The earlier note also said some requirements were "unsupported everywhere". **Qualified.** The comparison examined:
- policy engines (OPA, Cedar);
- bitemporal databases;
- PKI revocation;
- usage control and XACML obligations;
- transparency logs.

It shows only that these do not explicitly provide those requirements. Literatures it did not examine as systems do
address parts of them:
- administrative RBAC safety analysis addresses reachability of administrative states;
- alternating simulation addresses equivalence of capabilities;
- supervisory control addresses which events an intervener can disable.

## 2. Five kinds of authority

| Authority | It decides | Example | Contradish represents it as |
|---|---|---|---|
| **Operational** | performing acts under the rules in force | the agent buys sensors within a grant | authority/1 grants; ask/1 decisions; execution receipts |
| **Administrative** | assigning and withdrawing operational authority, under fixed rules of administration | the budget owner grants or revokes a delegation | grants and revocations in authority/1; owners in the kernel's law |
| **Constitutional** | the rules of administration themselves: procedures, quorums, review periods, entrenched invariants | changing the approval procedure for purchases | charters with amendment rules (CHANGE.md, ENTRENCHMENT.md) |
| **Recursive** | the rules for changing constitutional authority, including the amendment rule itself | changing who may change the amendment procedure (self-amendment) | partly: the charter's amendment rule is a target of the closure analysis; higher orders are not separately represented |
| **Successional** | who the institution is after a discontinuity: replacing its root, transferring to a successor, recovery after key loss, dissolution | a merger; a compromised root key replaced | **not represented**: a domain's root key may not change within a bundle, and succession and key recovery are counsel-gated and not implemented |

Holding one does not give another:
- an administrator may grant without being able to change the procedure;
- a constitutional majority may amend without controlling succession;
- a successor may inherit the keys without inheriting standing the original charter did not give.

Each pair has a witness of the ladder's kind: two institutions that agree on one kind of authority and differ on the
other.

## 3. Equivalence of outcomes against equivalence of intervention capability

| | Equivalence of outcomes | Equivalence of intervention capability |
|---|---|---|
| Compares | the decisions the two institutions produce, now or along predicted futures | what each entitled party, or coalition, can force or block, against whatever the others do |
| Precedent | trace and bisimulation equivalence | alternating simulation (Alur, Henzinger, Kupferman and Vardi, 1998; general knowledge): B alternating-simulates A for a player if every outcome the player can force in A it can force in B |
| Example of divergence | none: both approve every purchase | in A the CFO can veto; in B silence for seven days counts as approval. Every predicted decision is the same, because the CFO never vetoes, yet in B the CFO cannot block anything after seven days |

**Requirement [revised].** A guarantee that human authority is preserved must be stated as capability preservation:
each entitled party, or coalition, can still force or block whatever it could before. Agreement of outcomes,
including perfectly predicted ones, does not establish this.

## 4. Formal right against practical exercisability

A formal intervention right is practically exercisable only if four things hold:
- **Notice:** the entitled party learns, in time, that there is something to intervene on.
- **Time:** the window for acting exceeds what acting takes (review periods, quorums to assemble).
- **Resources:** acting needs nothing the party lacks, or that someone else controls.
- **Dependencies:** acting needs no other institution's cooperation (a key vendor, a registrar, a court, an inbox
  that is actually delivered).

| Condition | Where contradish touches it | Status |
|---|---|---|
| Notice | the exchange routes questions to inboxes, but inboxes are pulled; delivery is not built (EXCHANGE.md) | not established |
| Time | entrenchment's review periods are sequential and give a lower bound on calendar time under the hardened rules (ENTRENCHMENT.md); fulfilment computes "act by" deadlines from grant expiries (FULFILLMENT.md) | partial: dates are signers' statements |
| Resources | not modelled | open |
| Dependencies | who holds a key is outside the entrenchment model; a key held by a vendor is not visible | open |

**Requirement [revised].** A capability claim states the bounds it assumes: notice, time, resources and the
dependencies it relies on. A claim without them is a claim about formal rights only.

## 5. Comparison

| Field | What it provides | Relation to these requirements |
|---|---|---|
| **Dynamic access-control safety** (Harrison, Ruzzo and Ullman 1976; general knowledge) | the safety question: can a right ever leak to a subject through legal commands | **undecidable for general systems**. So no checker can certify equivalence across arbitrary transitions in general. Only restricted classes can be certified |
| **Administrative RBAC** (ARBAC97, Sandhu and colleagues; safety analysis by Li and Tripunitara, Jha and colleagues; general knowledge) | rules for who may assign and revoke roles; reachability analysis, decidable under restrictions | covers administrative authority, and reachability of administrative states, explicitly. Constitutional and recursive authority are usually outside the model |
| **Behavioural equivalence** (bisimulation; Milner; general knowledge) | agreement under every continuation | equivalence of outcomes along a modelled transition system |
| **Alternating simulation** (Alur, Henzinger, Kupferman and Vardi 1998; alternating-time temporal logic; general knowledge) | preservation of what each player can force | equivalence of intervention capability, explicitly |
| **Supervisory control** (Ramadge and Wonham 1987; general knowledge) | controllable and uncontrollable events; a supervisor can only disable controllable ones | which interventions are possible at all; an intervention right over an uncontrollable event is not exercisable |
| **Constitutional entrenchment** (Suber, *The Paradox of Self-Amendment*, 1990, cited in ENTRENCHMENT.md; Hart's rules of change; general knowledge) | entrenchment, self-amendment and disentrenchment | recursive authority, and why entrenchment can be eroded around |

**Verdict.**
- **Explicit coverage elsewhere:** each requirement above has an explicit treatment in at least one of these fields.
- **Not combined in any examined system:** none combines them for agent records, as far as the earlier comparison
  examined. That is a claim about the systems examined, not about every possible system.
- **No novelty:** nothing here supports a novelty claim.

## 6. What contradish's existing mechanisms can certify, precisely

Each guarantee holds only within the stated class. None is general.

| Mechanism | What it certifies | Within what class | Not certified |
|---|---|---|---|
| **ask/1 and the exchange** (ASK.md, EXCHANGE.md) | at a recorded point, the decision is the same under every combination of the declared possible answers to its open questions (owners' positions, or values the signed law declares) | finite declared answers, at most 100,000 combinations; the signed events in the record; trust roots external (TRUST.md) | answers outside the declared set; anything after the recorded point; intervention capability |
| **Memory compiler, `certify`, change certificates (memory layer)** (MEMORY.md, CERTIFY.md, CHANGE.md) | the agent is required, permitted and forbidden exactly as before, and owes exactly what it owed, on each day of a finite horizon | the futures the policy file and history already make possible: time passing, updates already issued, revocations by those with standing, with cascades | amendments not yet made, new grants, changes of owners or keys, succession, anything past the horizon |
| **Change certificates (policy layer)** (CHANGE.md) | per change: each edit lies in a clause its source governs; the charter's invariants hold over the whole finite situation space of the two versions | one change between two given versions | later changes |
| **Entrenchment closure** (ENTRENCHMENT.md, `closure_check.py`) | soundly: a coalition **cannot** reach a governance target through any chain of certified changes; minimal coalitions per target, so a party in every minimal coalition holds a veto over it; a lower bound on calendar time under the hardened rules | an abstract model of roles, listed keys and whether the charter has changed; targets of kind charter, keys or act; "can" is an over-approximation | once a coalition can change the charter, the model allows it everything, so no bound is given for it; who actually holds a key; real dates; operational capability; succession |
| **Foreclosure** (FORECLOSE.md) | an action proceeds only if every answer the owners could still give to a declared open question stays achievable | declared open questions, declared answers, and foreclosures the action declares honestly | undeclared side effects; questions nobody has asked; answers not listed |
| **authority/1** (AUTHORITY.md) | at one instant: delegation only narrows, quorum, declared precedence, conflict yields no authority; tested against a second implementation on generated cases | the supplied statements and anchors; one evaluation time | historical authorization after revocation (undated); omitted revocations; succession |
| **Seal, certificate log, registry** (SEAL.md, LOG.md) | the record is append-only and an entry belongs to it | relative to checkpoints held by witnesses, a published anchor, or Bitcoin | that the record is complete about the world; correctness of decisions without re-derivation |
| **Institutional-state and invariance theorems** (INSTITUTIONAL_STATE.md, INVARIANCE.md) | proved statements about arbitrary transformations of the **executing system's internal state**: authority is preserved only by a gate deciding from protected institutional state | the executor, with the record outside it | nothing about transitions of the institution itself |

**Closest to capability equivalence.** The entrenchment closure is the nearest contradish comes. It certifies, soundly
and within its abstract model, which coalitions can force governance outcomes and therefore who holds a veto over
them. It does not compare two institutions, does not cover operational decisions, and does not address practical
exercisability beyond review-time lower bounds.

**Tested, not general.** Every mechanism above has been tested only on bounded cases:
- built-in charters (17 targets for the returns charter);
- generated authority cases;
- the twelve hand-built comparison cases.

None has been shown to hold across arbitrary institutional transitions, and section 5 explains why no checker could
in general.

## 7. Revised requirements

These replace Q1 and the constitutional and transformational parts of *Future-aware institutional equivalence*
(section 8). Status as found; all need counsel unless marked.

| ID | Requirement | Status | Counsel |
|---|---|---|---|
| C1 | Every guarantee names the class of transitions it covers (horizon, kinds of change, authorities), and claims nothing outside it | partial: the code states it (memory compiler); some docs say "every future the policy permits" without the class | no (documentation) |
| C2 | Equivalence claims say whether they are of outcomes or of intervention capability | open | yes |
| C3 | Capability claims are stated per party or coalition, as what it can force and what it can block | partial: entrenchment closure, for governance targets in its model | yes |
| C4 | Capability claims state their exercisability bounds: notice, time, resources, dependencies | open (review-time lower bound only) | yes |
| C5 | The five kinds of authority are distinguished; holding one never implies another | operational and administrative met; constitutional partial; recursive partial; successional open | yes |
| C6 | Successional transitions are recorded as transitions of their own kind, outside the amendment procedure | open; counsel-gated (succession, key recovery) | yes |
| C7 | Transitions outside every modelled class are reported as outside, not as preserving | open | yes |

## 8. Documentation corrections made with this note

Local commit on start-approvals, not pushed. The user-facing documents now state the class of futures covered:
- GUIDE.md, CHANGE.md, CERTIFY.md, MEMORY.md and POSITIONING.md: "every future the policy permits" now says which
  futures (a finite horizon, updates already issued, revocations by those with standing) and which are not covered
  (amendments not yet made, new grants, changes of owners or keys, succession).
- ENTRENCHMENT.md, limits: no bound for a coalition able to change the charter; practical exercisability, who holds
  keys, and succession are outside the model.

Sources (not web results):
- Repository files at local commit 38ee742: docs/ENTRENCHMENT.md (claim, Theorems 2 and 3, limits), docs/FORECLOSE.md,
  docs/MEMORY.md, `contradish/memory_compiler.py` (docstring), docs/CHANGE.md, docs/GUIDE.md, docs/CERTIFY.md,
  docs/POSITIONING.md, docs/AUTHORITY.md, docs/EXCHANGE.md, docs/FULFILLMENT.md, docs/INSTITUTIONAL_STATE.md,
  docs/INVARIANCE.md.
- Literature in section 5 is from general knowledge, not checked in this session.
