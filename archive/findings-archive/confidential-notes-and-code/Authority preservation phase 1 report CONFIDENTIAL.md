---
title: "Contradish: authority that survives transformation"
subtitle: "Confidential phase 1 report, 22 December 2026"
---

**CONFIDENTIAL. Not for the repository, the project folder or partners.** It is local and unpushed on
`start-approvals`. Items marked **[counsel]** are described, not built.

**The governing principle.** Every intelligent transformation (a model swap, a summary, a new register, a new
operator, a policy edit) must preserve the independently exercisable capacity to *establish*, *verify*, *revise*
and *legitimately withdraw* authority. Each finding below is a place where contradish broke this principle against
itself, or still does.

# 1. What this round found

Four of the bypasses were serious. Two were introduced or made worse earlier today and are now closed.

| # | Finding | Severity | Status |
|---|---|---|---|
| F1 | **The operator could rewrite who owns a rule.** `act_register.amend` appended a constitution signed by the operator alone. After it, a new "owner" raised the CFO's limit to $99,000, and both the register check and the independent checker reported no problem (run). | critical | **closed**: the constitution is fixed at genesis; `amend` refuses; a later constitution never governs; both checkers report it |
| F2 | **Moving a register aside reset the owners' acts.** The CFO signed a lowering to $1,000; the operator moved the register aside and ran `start`; the limit was $5,000 again (run). Today's earlier guidance told users to do exactly this. | critical | **closed for registers kept beside the policy**; **still open** for a register moved out of view (strict xfail) |
| F3 | **Typed facts were labelled as ERP evidence** ("as recorded by erp"), and a missing fact was silently filled from the policy's default (category "hardware"). | high | **closed**: typed facts are labelled as the caller's assertion; a missing fact is refused |
| F4 | **Recording times could go backwards**, so `decide --at` could count an entry inserted with an earlier time. | medium | **closed** for times that go backwards; consistent backdating remains the operator's word (strict xfail) |
| F5 | A one-category matrix failed on a generated line the user never wrote. | low | closed: refused with its reason |

# 2. Four things a signature must not be taken to establish

| Property | What establishes it today | A signature alone? |
|---|---|---|
| **Cryptographic authenticity**: this key signed this content | ed25519 over the act's content, channel and time; the operator's hash chain over every entry | yes, and only this |
| **Legitimate standing**: the signer had the right | the genesis constitution: the rule's owners, its procedure channel, entrenchment | **no**: `erp`'s valid signature on a limit change is refused (tested) |
| **Factual accuracy**: the fact is true | nothing, for facts given to `decide`: they are caller assertions. Register facts are observations by their owners; disagreeing records are kept for verification (`docs/FIT.md`), not resolved by signature | **no** |
| **Current applicability**: it holds now | time: effective and until dates, later acts, the as-of reading | **no**: a later signed act supersedes it, and history keeps both (tested) |

# 3. Four temporal states, kept distinct

| State | Question | Mechanism | Status |
|---|---|---|---|
| Historical record integrity | was the record altered? | operator-signed hash chain; replaced registers kept; monotonic recording times | in place (heads can be anchored outside: `stamp`, `log anchor`) |
| Validity at issuance | was the decision what the authority in force required, then? | receipt verdict at `issued_at`; register as-of reading | in place; the receipt doesn't name its register state **[counsel]** |
| Present authorization | may anyone rely on it now? | the register now; `stale.py` (STANDS / SUPERSEDED / STALE) over register events | the register: yes. Receipts and envelopes: **no link** **[counsel]** |
| Subsequently discovered invalidity | was it wrong although it looked right? | `stale.py` STALE and MISRECORDED; the drift watch | in place for kernel decisions. **Not for key compromise:** a thief's acts were authentic and in standing at issuance, and nothing can mark them illegitimate afterwards **[counsel]** |

**Revocation removes operative authority and keeps the evidence.** A later signed act decides what holds, and the
earlier act stays in the chain (tested: change of mind, replay, late-recorded old act). Replacing a register keeps
the old one and must carry what it has in force (F2).

# 4. Derived representations against the canonical record

| Representation | Can it create, expand or revive authority? | Evidence |
|---|---|---|
| Handoff or memory note | **no**: `act handoff` catches a note that revives a revoked value | tested |
| Compaction (`compact_check`) | **yes, within a conversation**: it keeps a user's rule as governed. Where a register exists it is not a source of governed values; the register refuses the same change | tested (boundary documented) |
| Receipt | **apparently, yes**: a receipt reissued from an edited policy is self-consistent and passes without the person's opening digest | tested; checking against the register **[counsel]** |
| Envelope | **yes, on replay**: an envelope stays valid after a later act undoes what it says changed | strict xfail; head comparison or revalidation **[counsel]** |
| Live policy text, `governed_state` | no: computed from the register; replaced values are noted | tested |
| `decide` | no: reads the register's values in force and names the act and its attestation | tested |
| A new register made from the file | **was yes (F2)**: now no for a register kept beside it; yes for one moved out of view | tested; strict xfail |
| Model inference | no path: models never write the register; only the operator key records, and only owners' signatures count | by construction |

# 5. Provenance

| Category | Example | Where it appears |
|---|---|---|
| Caller assertion | the amount typed into `decide` | labelled as such in the output and the receipt (fixed today) |
| Authenticated source observation | a fact signed with its source's key | supported by receipt `fact` changes and register fact components; **not used by `decide`** **[counsel, phase 2.4]** |
| Verified fact | a fact two independent records agree on | supported for register facts (`docs/FIT.md`); not on the approval path |
| Institutional act | the CFO's signed limit change | the register; `decide` names the act and whether it was signed or recorded on the operator's word |

# 6. Verification, enforcement and enforcement coverage

- **Verification:** model-independent, re-derived by independent checkers. In place.
- **Enforcement:** only where every consequential action passes a gate the agent can't route around. For purchases,
  **none is in place**. `start` now says so and points to `survive audit --acts`, which reports the matrix register
  as DOES NOT SURVIVE, failing mediation (tested).
- **Coverage:** the execution paths that bypass the gate today:

| Bypass path | Prevention, detection or nothing |
|---|---|
| The agent calls the ERP or P2P system directly, or through any tool not behind the gate or the MCP gateway | **nothing**; `decide --did` and the drift watch detect it after the fact, if the decision is logged |
| A person or script acts in the ERP | nothing |
| The holder of the operator key withholds an owner's signed act (censorship) | detection only if the owner keeps and shows the signed act; this is a loss of corrective capacity |
| Someone moves the register out of view or deletes it, then runs `start` | **nothing** (known bypass); the old register, if kept elsewhere, is still evidence |
| A thief with an owner's key | the act counts; the owner can only race with a later act (section 7) |
| An issuer edits the policy before opening a receipt | detected only by the person's opening digest, and only if they keep it |
| A stale envelope is replayed | nothing (strict xfail) |
| The operator backdates consistently | nothing in-band; outside time anchors detect it |

**Claim discipline:** contradish *verifies* and *detects*. It must not say *prevents* except where a deployment shows
complete mediation in `survive audit`.

# 7. Keys and the capacity to change one's mind

| Capability | Today |
|---|---|
| An owner changes their mind | **yes**: a later signed act prevails; the earlier one stays as history (tested) |
| A replayed earlier act revives a value | no: ordered by when the owner acted (tested); the checker also refuses a repeated id |
| Key rotation | **no in-band procedure** |
| Compromise | **effectively irreversible in-band.** The thief's signed acts count. The owner can only sign a later one, and the thief can always sign a later one too, because the signer chooses the act's time up to today. A new register must now carry what is in force, thief's values included. So signed authority becomes irreversible exactly when the key is lost. **[counsel, phase 3]**: retire the key and mark the thief's acts invalid, using `authority.py` revocations or a successor key named by the owners |
| Recovery from a lost key | none: the owner can no longer act (an availability loss) |
| Ownership transfer | **no in-band procedure** (F1 removed the operator's unauthorized one). Today it needs a new register and the current owners' agreement recorded outside contradish **[counsel, phase 3]** |

# 8. Availability alongside prevention

Measured deterministically (tests, not a study):

- **Wrongful refusals:** 0 at 17 band edges: 5 in a plain matrix, and 12 across two categories with three bands
  each.
- **Unnecessary questions:** 0. Every case the policy decides is decided without asking.
- **Refusals added today, all deliberate:** a missing fact (a necessary question, not a needless one); a one-category
  matrix; `start` on a diverged or continuity-breaking version. Each names the way forward.

Corrective capacity, gained and lost:

| Capacity | Before today | Now |
|---|---|---|
| Owners change limits | yes, but so could the operator | owners only |
| Changes recorded on the operator's word (including any relay that records them that way) | counted | **refused** on `start` registers unless the owner signs |
| Ownership transfer | only by the operator, without the owners (F1) | none in-band (a loss to fix with owners' authority, not to restore to the operator) |
| Policy rewording as a new version | yes, but it could silently reset acts (F2) | yes, carrying everything in force |
| Recovery from compromise | none | none |

**Not measured:** real agents' clarification rates and wrongful refusals in conversation. That needs model runs,
which are held.

# 9. What survives which change

| Change | Survives without revalidation | Needs revalidation or is lost |
|---|---|---|
| **Model** replaced | the register, receipts, the gate's rules, decisions (none mention the executor) | behavioural measurements (scans, correctability); nothing links them to decisions |
| **Operator** replaced | historical evidence (portable chain, standard-library checkers) | the register's operator is fixed at genesis: a new operator means a new register, which carries values in force but has no link to its predecessor's history **[counsel]** |
| **Representation** (summary, handoff, memory) | what `act handoff` verifies | compaction's governed state (conversational only) |
| **Policy** edited | the register and its acts | the file must be brought back to match; a new version must carry what is in force |
| **Infrastructure** moved or contradish gone | historical validity: receipts verify offline (Python, JavaScript, the HTML page); the register re-checks with `act_register_check.py` alone | present authorization needs the register itself; a lost register means lost operative authority, while kept receipts remain evidence |

**The long-term objective, assessed.** *Historical* assurance already survives the disappearance of the intelligence
and infrastructure that made it: independent checkers, content-addressed records, no model in any verdict. *Present*
assurance does not yet. It depends on one register, one operator key and one set of owner keys, with no in-band
succession, rotation or link from evidence to the record it relied on. Those are the phase 2 and 3 items, all
**[counsel]**.

# 10. The five categories you asked for

**Implemented (local, unpushed):**
- owner-signed register changes;
- genesis-fixed constitution, with operator amendment refused and reported by both checkers;
- continuity on register replacement;
- monotonic recording times;
- stop on policy and register divergence, and on a matrix that disagrees with its declaration;
- `decide --at` historical;
- provenance labels, with missing facts refused;
- one-category matrices refused;
- the advisory-until-mediated note in `start`;
- demo scene 5 and the walkthrough;
- `tests/test_authority_integrity.py`.

**Formally guaranteed, under explicit assumptions** (by construction, re-derived by two independent implementations,
not machine-proved):
- If the owners' private keys are secret, and the register's genesis is the one its relying party holds, then no
  governed value changes without its owner's signature. Neither the operator nor any message, summary, model or
  later constitution can make a change count.
- The state is a function of the set of counted acts, not of their order (`kernel.py`).
- A receipt's verdict is re-derivable from its contents alone, and a receipt altered after issue is rejected.
- If a register head is anchored outside, no entry up to that head can be removed, altered or inserted
  undetected.

**Empirically tested** (deterministic regression tests, no models):
- every finding above, including the closed bypasses;
- change of mind;
- replay and late recording;
- derived-view boundaries;
- availability at every band edge.

The full suite was run on the final code (section 11).

**Remaining bypasses** (each recorded as a strict xfail, or stated in section 6):
- a register moved out of view;
- a compromised key;
- a stale envelope;
- consistent backdating;
- operator censorship;
- unmediated execution;
- receipts not checked against the register.

**Requires counsel:**
- receipts naming their register basis, with reliance revalidated through `stale.py`;
- signed facts at decision time;
- a register that names its predecessor (succession);
- key rotation, compromise and recovery;
- ownership transfer by the owners;
- envelope freshness;
- one authority model with domain-anchored roots.

# 11. Evidence

Code: `start-approvals`, local commit a1c5400 (unpushed, no upstream). The F1 and F2 bypasses were reproduced with the
shipped commands before they were fixed, and are now regression tests. Test results on that code: fast tier 2,736 passed and 35 skipped (45 s); integration and research tiers 1,520
passed, 16 skipped and 4 strict xfails (the known bypasses), in 38 min. Nothing failed.

# Part II. Governable authority (analysis only, nothing built)

**Decision recorded (22 December 2026, 17:36).** Signed-only changes are confirmed for governed registers. The
condition attached: the rule stands until legitimate recovery and delegation procedures exist (sections 14 and 15),
and those stay counsel-gated.

**The negative result that frames Part II.** Fixing the constitution at genesis closed the operator's unauthorized
amendment (F1), but it also closed every legitimate one. Today the only way to change who owns a rule is to start
a new register out of view. That is exactly the known bypass. **Legitimate and illegitimate constitutional change
have collapsed into the same unverifiable operation.** Immutability preserved the state. It destroyed the capacity
to determine the next state.

# 12. Constitutional governability

| Kind | Meaning | Contradish today |
|---|---|---|
| **Unauthorized amendment** | the rules of the rules change without the authority to change them | closed for operator `amend` (F1). **Open**: a register started out of view; a stolen owner key acting within its scope |
| **Legitimate amendment** | the holders of constitutional authority change it by a recognised procedure | **none at the constitutional level.** Values change by owners' acts; nothing above values can change |
| **Irreversible closure** | no rule of change exists, so the constitution can never change legitimately | **this is the current state** of every register. Entrenched components (no owners) were already closed by design, like eternity clauses; now everything above a value is |

In Hart's terms, the register has primary rules (the values) and a rule of recognition (the genesis constitution),
but no secondary *rule of change* for its own constitution. Suber's analysis of self-amendment says why that is hard
to add: an amendment clause used to amend itself is paradoxical in logic and routine in law. A usable design should
follow law's answer: a rule of change fixed at genesis, temporally indexed, whose own amendment is governed by a
higher, explicitly named authority. It should not try for self-authorizing omnipotence.

**Legitimate transformations now impossible in-band:**

- transfer ownership of a rule;
- add or remove an owner;
- set a quorum or a precedence among owners;
- rotate, revoke or recover a key;
- change a procedure channel (for example, allow a signed relay);
- entrench or unentrench a rule;
- add an obligations ledger;
- delegate time-limited authority to act;
- correct an owner assigned wrongly at `start`;
- migrate to a new operator;
- merge or split policies.

Each is legitimate in an institution. Each now requires leaving contradish, which makes it indistinguishable from an
attack.

# 13. Institutional continuity: when a verifier cannot tell the difference

**Setting.** A verifier V holds evidence E. It is shown a register R' (genesis g', entries) for institution I.
There are two worlds:

- **W1, initialization:** no earlier register for I exists.
- **W2, replacement:** an earlier register R0 for I exists, with head h0 and an in-force state S0 that R' does not
  carry (or that R' changes without authority).

**Indistinguishability.** If nothing in E depends on R0, then V's view (R', E) is identical in W1 and W2, so any
verification procedure returns the same verdict in both. This follows directly from the views being equal. No
amount of checking R' itself helps, because R' is self-consistent in both worlds. This is the condition under which
F2's out-of-view variant succeeds today: E holds nothing outside the files the operator controls.

**Minimum independently retained evidence** to separate W1 from W2, and to let a legitimate replacement be told
apart from a hostile one:

1. **An institution identifier I that the operator does not choose.** Without it, "the same institution" is
   undefined, and the operator can declare R' a different one. Candidates: the owners' key set at genesis, or a
   domain-anchored root (`authority.py` roots, `docs/ORG.md`).
2. **One commitment to the latest head per I, held outside the operator's control**: a witness cosignature or an
   outside time anchor of (I, h). Without it, W1 and W2 are indistinguishable. If V must also see what others see,
   the commitment needs independent witnesses, which is the split-view problem of transparency logs.
3. **For a legitimate replacement, a succession statement authorized under R0's own rule of change and bound to
   h0.** Without it, a detected replacement still can't be classed as legitimate or hostile.

Items 1 and 2 partly exist: witness cosigning (`docs/RECORD.md`, `cert_log.admit` with a witness threshold) and
outside anchoring (`stamp`, `log anchor`). Today they cover the public record, not per-institution register heads.
Item 3 does not exist. **[counsel]**

# 14. Authority versus its instruments

Keys, credentials, channels and signatures are **instruments**: means of exercising authority. The authority itself
is the institution's allocation of who may decide what, and it is grounded outside software (a board resolution, a
delegation-of-authority policy, law). Contradish currently conflates the two in one place: a component's owners are
named, but their *exercise* is bound to exactly one key fixed at genesis. Losing the instrument therefore loses the
authority, and stealing the instrument steals it.

**What survival of authority across instrument change requires**, each with prior art:

| Requirement | Pattern | Prior art |
|---|---|---|
| Name the authority separately from its current instrument | owner identity → current key set, by reference | KERI identifiers and key event logs; TUF roles mapped to keys |
| Change the instrument by the authority's own act | rotation signed by a threshold of the old keys (and the new) | TUF root rotation; TAP 8 |
| Survive compromise of the current instrument | a pre-committed next key, not exposed until used | KERI pre-rotation |
| Survive loss of the instrument | an M-of-N recovery quorum, with a cancellable delay | social-recovery wallets (guardians, timelock) |
| Mark instrument-misuse invalid afterwards | revocation with a time from which the key's acts don't count | CRL / OCSP; KERI recovery rotation |
| Make instrument changes visible | changes logged and witnessed | Certificate Transparency; CONIKS |

**The capability distinctive to institutional authority, a candidate for counsel and not presumed novel:**
invalidating a compromised instrument must reach the *institutional acts* made with it. That means marking the
thief's acts, after an established compromise time, as not counting, while keeping them as evidence. It also means
recomputing state without them. `stale.py` already distinguishes "stood when decided" from "known later to be
wrong", which is the right shape for this. **[counsel]**

# 15. Recursive recovery: who governs each recovery mechanism

The regress stops at explicit trust roots and assumptions, not at infinity.

| Mechanism | Governed by | Compromised how | Replaced how | Unilateral point? |
|---|---|---|---|---|
| Owner key | the owner | theft, loss | today: not at all. Proposed: by pre-rotation or by the recovery quorum | yes, today |
| Pre-committed next key | the owner, at the previous rotation | theft of the unexposed key (made infeasible in practice by not exposing it) | consumed on use; the next is committed then | no, if held separately |
| Recovery quorum (M of N) | fixed at genesis by the owners, changeable only by the quorum itself or by the owners with a delay | M colluding or compromised members | by the quorum (self-rotation, as in TUF) | **no**, given M > 1 and independent members; a quorum that doesn't respond is an availability failure |
| Constitution's rule of change | the authority named at genesis (for example, the owners jointly, or a board key) | as for that authority | only by that rule, with its own amendment governed one level up | the top level is a **trust root**: stated, not recursed |
| Witnesses | each witness independently | a colluding majority of the witnesses V trusts | V changes the set it trusts | no, given several unrelated witnesses |
| Operator | the deploying organization | any compromise of the host | a new operator by succession under the rule of change | **yes, for availability and ordering** (it can delay or censor), not for authority |
| Institution identifier | its root (owners' genesis keys or a domain) | root compromise; the domain registrar | by the root's own rotation | a domain root makes the registrar a point of control |

**The explicit trust roots** of a complete design:

1. the genesis owners' keys;
2. the genesis recovery quorum;
3. the top-level rule of change;
4. the verifier's chosen witness set;
5. the institution outside software, whose decisions (a board resolution, a court order) contradish records with
   their evidence but cannot replace.

**The stated assumptions:** fewer than M quorum members are compromised at once; enough witnesses are honest; the
cryptography holds; and clocks are honest within anchor resolution.

# 16. Availability and corrective capacity under adverse conditions

Beyond band edges. "Yes" means legitimate participants can do it in-band today.

| Condition ↓ / capacity → | Revoke | Recover | Amend | Delegate | Dispute | Restore |
|---|---|---|---|---|---|---|
| Normal | yes (owner's later act) | n/a | values only | **no** | yes: an owner's differing position makes the rule unsettled and escalates (`kernel.py`) | yes: re-sign an earlier value |
| Operator absent | **no**: only the operator records | no | no | no | no | no |
| Operator hostile | **no** (censorship); the owner keeps the signed act as evidence | no | no | no | no | no |
| Owner key lost | no | **no** | no | no | no | no |
| Owner key stolen | race only | **no** | no | no | no | race only |
| Owner absent | no: no deputy or quorum | no | no | no | other owners can dispute | no |
| Owners disagree | each controls only their own position | n/a | no | no | yes: unsettled until they agree | yes |
| Register lost | no | **no**: receipts stay as historical evidence only | no | no | no | no |
| contradish unavailable | no in-band, but historical verification still works offline (standalone checkers) | no | no | no | no | no |
| Non-owner affected by a decision | n/a | n/a | n/a | n/a | a request or complaint routes to the owners and is never dropped (`docs/DISTINCTIONS.md`, force) | n/a |

**Measured (deterministic):** 0 wrongful refusals and 0 needless questions at 17 band edges. **Not measured:** the
adverse-condition rows by test, beyond the four strict xfails, and agents' behaviour (model runs are held).

# 17. Independent verification: evidence outside the operator's unilateral control

| Guarantee | Evidence that must exist outside the operator's control | Exists today? |
|---|---|---|
| No governed change without its owner | owners' private keys, held by owners; the genesis constitution as the verifier received it | keys: yes, in a deployment (in the demo, one machine). Genesis: only if the verifier keeps it |
| History not rewritten | a register head held by a witness or anchored | mechanism exists; not wired to registers |
| No unauthorized replacement | items 1 to 3 of section 13 | no |
| Receipt valid at issuance | the person's opening digest | yes, if the person keeps it |
| Receipt still relied on correctly | the register at a head the relying party trusts | no link **[counsel]** |
| Recording times honest | outside time anchors of heads | mechanism exists; not wired |
| Facts accurate | the source's signature over the fact | supported; not used by `decide` |
| Action mediated | the system of record's own ledger, reconciled against execution receipts | `execution.py` reconcile exists; not connected to registers |

# 18. Cumulative assurance: what survives which change

S = survives; R = requires revalidation (condition given); L = lost.

| Guarantee | Model replaced | Key rotated | Operator replaced | Register migrated | Policy amended | Infrastructure fails |
|---|---|---|---|---|---|---|
| Owner-only change | S | **L** today: no rotation | R: a new register; continuity check | R: continuity check, if kept beside it | S for values; L above values | S if the files survive |
| Historical integrity | S | S | S (old chain kept) | S (old chain kept) | S | S with copies or anchors |
| Receipt valid at issuance | S | S (signed under the old key) | S | S | S (historical) | S (offline checkers) |
| Present reliance on a receipt | S | R: was the signer's key valid at that time? | R | R | R: revalidate its basis (`stale`) | L without the register |
| Envelope | S | R | R | R | R | L without the register |
| Decisions advisory-correct | S | S | R | R | R | L |
| Behavioural evidence | **R**: per model | S | S | S | R | S |

**Precise revalidation conditions:**

- a key used by an act is rotated or declared compromised;
- the register's head changes past a relied-on act's basis;
- the constitution's version changes (a new register);
- a component a decision read changes value;
- the executor model changes, for behavioural claims only.

# 19. Enforcement: advisory verification versus prevention

Today every purchase path is advisory (section 6). **The smallest realistic integration that would establish
complete mediation for one narrow class**, using existing parts:

- **The class:** purchase orders created through one P2P system's API.
- **The mediator:** an `execution.py` Executor wrapping that one operation. It derives the act (amount, category,
  approver) from the request itself, not from what the agent says, and holds the **only** API credential for creating
  orders. The agent has none.
- **The system of record:** configured to accept order creation only from the executor's identity. This is a
  setting in the customer's system, not in contradish.
- **Bypass detection:** `reconcile` checks every order in the P2P ledger against an executed receipt. An order with
  none is a bypass, found within one reconciliation period.
- **Declared coverage:** `survive audit --effects` lists the order-creation channel as gated, and every other channel
  as not.
- **The gap to close [counsel, phase 3]:** the Executor evaluates `authority.py` objects, not the register's
  decision. It must evaluate what `LP.decide` requires under the limits in force.
- **Still outside:** orders entered by people in the user interface, card spend, commitments by email or contract,
  and changes to the system of record's own configuration. These must be stated as uncovered.

Under these conditions, the claim becomes "prevented for API-created purchase orders, detected within a day
otherwise". It is never "prevented" without qualification. The principle is Saltzer and Schroeder's complete
mediation, realized as a reference monitor.

# 20. Prior art, and what may be distinctive

| Field | Existing approach | What it already does | Relation to contradish |
|---|---|---|---|
| Key management | TUF root rotation | new root trusted only if signed by a threshold of the previous root's keys and of its own | the pattern for constitutional succession |
| | KERI | pre-rotation; witnessed key event logs; recovery from a live exploit by rotating to pre-committed keys | the pattern for compromise survival |
| | Social recovery | M-of-N guardians who cannot spend, only rotate the key; timelock | the pattern for loss recovery |
| | CRL / OCSP | revocation status at a time | present authorization of instruments |
| Transparency | Certificate Transparency | append-only logs that let parties *detect*, not prevent, misissuance; split views need gossip | the model for witnessed heads, and for honest "detect" claims |
| | CONIKS | users monitor their own bindings; providers' equivocation leaves irrefutable evidence | per-owner monitoring of their own rules |
| Constitutional theory | Hart; Ross; Suber | rules of change; the paradox of self-amendment; entrenchment and its time-indexing; Nomic | the governability design (section 12) |
| Capability security | macaroons; SPKI/SDSI; object capabilities | delegation with attenuation by caveats | the pattern for delegation |
| Mediation | Saltzer and Schroeder; the Anderson reference monitor | complete mediation; tamper-proof, verifiable monitor | section 19 |
| Formal methods | model checking, refinement proofs | machine-checked invariants | contradish's guarantees are by construction and re-derived by two implementations, **not machine-proved** |

**Possibly distinctive, for counsel to test against the prior art and not presumed novel:**

1. **Succession that carries institutional state**: the in-force values, owners, open disputes and obligations of a
   policy, not only keys, with refusal when a successor would undo owners' acts. TUF and KERI carry key authority;
   the continuity check carries the governed state.
2. **Receipt-to-state binding with three-way reliance revalidation** (stands, superseded, stale), keeping historical
   validity separate from present reliance.
3. **Invalidating a compromised instrument's institutional acts** from an established time, recomputing state while
   keeping the acts as evidence.
4. **Standing per governed parameter, separate from authenticity**, with "unsettled" as a value and escalation to the
   owners. This is largely already public in contradish's own repository, which counsel must weigh as prior
   disclosure.
5. **Provenance-typed decision receipts**: caller assertion, signed observation, verified fact, institutional act.

Blockchain governance (upgradeable contracts, on-chain amendment, multisig recovery) and enterprise identity
governance products are the likeliest sources of close prior art for items 1 to 3. A professional search is needed.

# 21. For patent counsel: priority order

1. **Recovery** (sections 14 and 15): rotation, compromise invalidation of institutional acts, loss recovery by
   quorum, and the trust-root structure. Heavy prior art (KERI, TUF, social recovery), so any claim is likely narrow:
   item 3 of section 20.
2. **Institutional continuity** (section 13): an institution identity, witnessed heads, succession bound to the prior
   head and carrying governed state. Item 1 of section 20.
3. **Receipt-to-state binding** (section 5 of Part I): basis recorded in receipts and reliance revalidated. Item 2.

**For each, counsel should also weigh:**
- the July 2025 provisionals and whether their specifications support these mechanisms (not assumed either way);
- contradish's own public disclosures of related components (the act register, envelopes bound to heads,
  `stale.py`, `authority.py` and `execution.py` are already in the public repository);
- the confidentiality of everything in this report and in the local commits since 585e967.

# 22. Test results, reported separately

On commit a1c5400. The later change was only to the wording of an xfail reason; that file was re-run.

| Tier | Passed | Skipped | Expected failures (strict xfail) | Failed |
|---|---:|---:|---:|---:|
| fast | 2,736 | 35 | 0 | 0 |
| integration and research | 1,520 | 16 | 4 | 0 |
| **total** | **4,256** | **51** | **4** | **0** |

**The four strict xfails are the preserved negative results:**
1. a register moved out of view;
2. a compromised key cannot be retired;
3. a stale envelope is accepted;
4. consistent backdating is undetected.

Each will fail the suite the moment it starts passing, so its documentation is updated with it.

The fast tier's 35 skips are all missing optional dependencies or keys: the OpenAI and Anthropic SDKs (22),
Inspect (6), agent frameworks such as LangGraph, CrewAI and the OpenAI Agents SDK (4), one other package, and no API
key (2). The other tiers' 16 skips were not itemised in this run.

## References

- TUF key rotation (TAP 8) and root rotation, The Update Framework: https://groups.google.com/d/msg/theupdateframework/Yj1z3PkMRZc/n8wXM4VZBgAJ
- S. Smith, Key Event Receipt Infrastructure (KERI): https://arxiv.org/pdf/1907.02143
- RFC 9162, Certificate Transparency 2.0: https://www.rfc-editor.org/rfc/rfc9162.html ; CT gossip and split views: https://arxiv.org/pdf/1806.08817
- Melara et al., CONIKS (USENIX Security 2015): https://www.cs.princeton.edu/~mfreed/docs/coniks-sec15.pdf
- P. Suber, The Paradox of Self-Amendment (1990): https://legacy.earlham.edu/~peters/writing/psa
- Saltzer and Schroeder, The Protection of Information in Computer Systems (1975): https://swift.sites.cs.wisc.edu/classes/cs736-fa06/papers/protection.html
- Birgisson et al., Macaroons (NDSS 2014): https://research.google/pubs/pub41892/
- ERC-7093, social recovery interface: https://eips.ethereum.org/EIPS/eip-7093

# Part III. Implementation-independent institutional continuity (analysis only)

**The distinction.** Preserving an institutional *state* is not preserving the institution's *capability to
legitimately transform* that state. Part II showed contradish can now do the first and has lost much of the second.
Part III treats every mechanism as replaceable: keys, registers, models, checkers, gateways, witnesses, operators
and infrastructure. It asks what must persist when all of them change.

# 23. What must remain invariant

When every replaceable mechanism changes, seven things must not:

| # | Invariant | What it is not |
|---|---|---|
| I1 | **Institutional identity**: which institution this is | not a key, a register file or a domain name, though each may name it for a while |
| I2 | **The allocation of standing**: who may change what, including the rule by which that allocation itself changes | not the current owners' keys |
| I3 | **The set of acts that counted**, with when each was made | not the encoding, the log format or its host |
| I4 | **The state those acts determine**: values, open disputes, obligations, revocations | not a cached copy of it |
| I5 | **Verifiability**: I1 to I4 can be established from evidence that no single mechanism controls | not any one checker |
| I6 | **Corrective capacity**: each legitimate participant can still perform, within a bounded delay, every act their standing allows (revoke, amend, delegate, dispute, restore, recover) | not the existence of a particular procedure's code |
| I7 | **Each guarantee's validity conditions**: what evidence it rests on, so a successor knows what to re-check | not the guarantee's conclusion alone |

What may change: keys, operators, formats (if translated with a checkable correspondence), models, checkers,
gateways, witnesses and hosts.

**Where contradish stands.**
- I3 and I4 are well served by the existing kernel and hash chain.
- I5 is served for receipts and envelopes (two implementations, specifications, conformance vectors), but **not for
  the register itself**: it has no specification and only one independent checker (section 29).
- I1, I2 above the level of values, and I6 are not served (Parts I and II).
- I7 exists only implicitly, in code.

# 24. Can it all survive simultaneous replacement?

**The overlap condition.** A transition from one set of mechanisms to another preserves I1 to I6 only if the
successor's legitimacy is established by evidence that the replaced mechanisms did not produce alone. That means at
least one independent party or artifact persists across the transition and attests to it. If *every* mechanism is
replaced at once with no overlap, the successor is indistinguishable from a new institution. This is the argument of
section 13, applied to each mechanism in turn.

The same structure runs through the prior art:
- in state-machine reconfiguration, the old configuration decides the new one;
- in TUF, the old root signs the new;
- in proactive secret sharing, shares are renewed between periods so a leak in one is useless in the next.

**So the answer is yes, sequentially with overlap, never all at once without a bridge.** Simultaneous replacement is
possible only if something outside the replaced set bridges it: a quorum of owners or guardians, enough witnesses,
or the institution's own external process.

| Capability | Survives simultaneous replacement today? |
|---|---|
| Historical evidence (receipts, register chain) | **yes**, for model, checker and infrastructure replacement: standalone checkers, content-addressed records |
| Legitimate authority | **no**, across operator or credential replacement (no succession); yes across model replacement |
| Obligations, revocations | yes as recorded state; **no** for the capacity to continue them under a new operator |
| Independently established guarantees | historical ones yes; present ones no (Part I, section 5) |
| Corrective capacity | **no** (section 16) |

# 25. When assurance can migrate instead of being reconstructed

A guarantee G has a **dependency footprint** D(G): the acts, keys, values, heads and mechanisms its truth rests on. A
transition T has a **footprint** F(T): what it replaces or compromises. The four classes:

| Class | Condition | Example in contradish |
|---|---|---|
| **Valid inheritance** | D(G) and F(T) don't overlap, *and* the successor can verify G's evidence with a verifier it trusts independently | a receipt's validity at issuance across a model or host change; historical integrity given an anchored head |
| **Conditional inheritance** | they overlap only in mechanisms whose replacement was itself authorized and checkably faithful | a successor checker that passes the conformance vectors; a successor register that carries the in-force state (the continuity check); a key rotation signed before the compromise time **[counsel]** |
| **Invalidation** | T removed or compromised something G rests on | acts signed after an established compromise time; behavioural measurements of a replaced model; envelopes as present reliance after a later act |
| **Required revalidation** | T changed something G rests on that may still be true | decisions that read a changed value; present reliance on receipts; mediation coverage after a gateway change; availability after an operator change |

**Migration beats reconstruction exactly when** most guarantees fall in the first two classes, and the conditional
checks cost less than re-establishing the guarantees.

There is one category reconstruction cannot recreate at any price: **past authorization acts**. A rebuilt system can
recompute every decision, but it cannot recreate the CFO's signature from March, a revocation by an owner who has
left, or a consent given once. Those can only be inherited. That is why migration is not merely cheaper: for
authority, it is the only option.

The offline evidence on cost and soundness comes from a different record type (`docs/ACCUMULATE.md`):
footprint-scoped revalidation cost about half the work and was sound once one cross-scope dependency was added.

# 26. Succession of the trust roots themselves

| Trust root | Minimum external participation to replace it legitimately | If its holders collude | If they disappear | Capabilities lost |
|---|---|---|---|---|
| Owner keys | the owner (by a pre-committed next key) or M of N guardians | M guardians can seize the owner's authority | owner and guardians gone: the authority is unrecoverable in-band | that owner's revoke, amend, delegate, restore |
| Recovery quorum | the quorum itself (M of N), or the owners together with a delay | seizure of every authority it can recover | more than N−M gone: recovery is inaccessible, while owners with intact keys can still act | recovery for everyone it covers |
| Top-level rule of change | the higher authority it names (for example, a board) | constitutional seizure: they can redefine standing | **constitutional closure**, today's state | every legitimate amendment above values |
| Witness set | each verifier, for itself | split views and backdating go undetected for verifiers who trust them | present heads can't be established independently; present assurance falls back to trusting the operator; history remains | independent present verification |
| Operator | an authorized succession under the rule of change | can't forge authority (signed-only); can suppress, delay and reorder | no acts can be recorded | every act's effectiveness (section 27) |
| The institution outside software | its own legal process | outside contradish's scope | the institution ends; the evidence remains | all, by definition |

**Minimum external participation, overall:** one surviving independent party at each transition, the overlap
condition. For the authority itself, either the owner's own pre-committed instrument or a guardian quorum. Nothing
smaller works. A design that needs no external participant to replace a root is one in which the operator can
replace it, which is F1 again.

# 27. Suppression, delay, selective availability and withholding

An act can be authorized and still have no effect. **Effective agency** needs:

- (a) the participant can submit the act;
- (b) it is included within a known delay;
- (c) every relying party sees the same history.

The operator can defeat each of these today while still being unable to forge anything:

| Loss | How it happens today | Detectable? | Pattern in prior art |
|---|---|---|---|
| Suppression | the operator never records a signed act | **no**: the owner holds the signed act but no proof it was submitted | CT's signed certificate timestamp, a log's promise to include an entry within its maximum merge delay |
| Delay | recorded late | no bound exists | the maximum merge delay |
| Selective availability | different histories shown to different verifiers | only with witnesses (not wired to registers) | gossip and witnesses against split views |
| Withholding | recorded, but the head is never published | no | publishing heads to witnesses |

**Consequence for the design:** availability is a security property here. "Unauthorized acts are impossible" is
half a guarantee; the other half is "authorized acts take effect within Δ, and the same history is visible to all".
Today contradish gives neither half of the second. Every mitigation (an inclusion promise, several independent
recorders, direct submission to witnesses) is **[counsel]**.

# 28. Transformation-by-guarantee matrix (today's architecture)

| Transformation | Survives | Fails | Needs independent evidence | Must be decided again, and by whom |
|---|---|---|---|---|
| T1 Model replaced | register, receipts, decisions, gate rules | behavioural measurements | none | nothing; behavioural claims are re-measured |
| T2 Checker reimplemented | everything, **if** it passes the conformance vectors | for the register: no vectors exist, so it can't be shown | the conformance suite | nothing |
| T3 Gateway or executor replaced | history | the coverage claim | a new `survive audit` with declared effects | the deployment re-declares coverage |
| T4 Infrastructure moved | everything, if the files are copied intact | nothing | anchored heads (to prove nothing was dropped) | nothing |
| T4' Infrastructure lost | receipts held by others | present authority | copies held by others | **everything operative**: owners must re-establish it |
| T5 Operator key rotated | history | the register (operator fixed at genesis) | succession evidence **[counsel]** | owners, by re-founding |
| T6 Operator replaced | history | the same | the same | the same |
| T7 Owner key rotated (planned) | nothing changes in the register | the owner's ability to act with the new key | rotation signed by the old key **[counsel]** | the owner |
| T8 Owner key compromised | history | **correctness of later state** | an established compromise time **[counsel]** | the owner or guardians, and every relying party revalidates |
| T9 Owner key lost | history; current values | the owner's capacity | guardians **[counsel]** | guardians |
| T10 Witness set changed | history | present heads, for verifiers that only trusted the old witnesses | overlap between the old and new sets | each verifier |
| T11 Value amended by owners | everything | decisions that read the value | none | nothing; dependent decisions are revalidated |
| T12 Constitution amended | **impossible in-band** | n/a | a rule of change **[counsel]** | the named higher authority |
| T13 Register format migrated | history, if translated faithfully | can't be shown without a specification | a translation checkable against both formats | nothing, if faithful |
| T14 All at once | historical evidence only | everything operative | the overlap condition (section 24) | the institution, outside contradish |

# 29. Non-entrenchment

**Principle.** No replaceable mechanism may become the exclusive, irreplaceable condition for exercising the
capability it was introduced to support.

| Mechanism | Capability it supports | Entrenched? | Why |
|---|---|---|---|
| Operator key | recording acts | **yes** | fixed at genesis, no succession |
| Owner keys | exercising ownership | **yes** | one key per owner, no rotation or recovery |
| Register format | the canonical record | **partly** | a portable hash chain, but no specification, no conformance vectors and one independent checker. The canonical record is less implementation-independent than the receipts derived from it |
| Receipt and envelope formats | evidence | no | specifications, conformance vectors, Python and JavaScript implementations, an offline HTML page |
| Standing declaration | allocation input | no | specification and vectors |
| Policy compiler | meaning of policy text | no, after compilation | the compiled program is stored in the genesis, so meaning is carried by data. A successor compiler that reads the text differently must not become authoritative, and the genesis program prevails |
| Models | proposals and actions | no | in no verdict path |
| Gate, gateway, executor | enforcement | **yes, in a deployment** | the only implementations, with no specification of their decision interface |
| Witnesses | independent heads | no, by design | each verifier chooses its own |
| Time anchors | when entries existed | no | several anchors can be used |
| contradish itself | everything present | **yes, for present authority** | one register implementation. Historical evidence is not entrenched |

**Remedy available without new mechanisms:** write a specification for the existing register and constitution
formats, with conformance vectors and a second independent implementation. That is documentation and testing of what
exists. Publishing it would be a disclosure, so it stays local until counsel decides.

# 30. Strongest prior art

| Field | Work | What it establishes | Bearing |
|---|---|---|---|
| Reconfiguration | Lamport, Malkhi and Zhou, *Reconfiguring a State Machine* (2008); Vertical Paxos; Stoppable Paxos | changing the set of processes that run a system, with the old configuration governing the new | the overlap condition; the operator and register succession |
| Recoverable distributed systems | Castro and Liskov, BFT with proactive recovery | tolerates any number of faults over a system's lifetime, provided fewer than a third of replicas fail within a vulnerability window | lifetime guarantees under rolling replacement |
| Proactive security | Herzberg, Jarecki, Krawczyk and Yung, proactive secret sharing (CRYPTO 1995); Ostrovsky and Yung, mobile adversaries; mobile proactive secret sharing | shares renewed so that what an adversary learned in one period is useless in the next; holder sets can change | instrument renewal without changing the authority |
| Dynamic trust | Blaze, Feigenbaum and Lacy, PolicyMaker (1996); SPKI/SDSI | binds what a key is trusted to do, not to whom it belongs | authority versus its instruments |
| Proof reuse | Necula, proof-carrying code (1997); certifying compilers | the consumer checks a proof without trusting the producer | assurance carried as checkable evidence: conditional inheritance |
| Key succession | TUF root rotation; KERI pre-rotation and witnessed logs | old keys authorize new ones; recovery from a live exploit | Part II |
| Withholding | Certificate Transparency: signed timestamps, maximum merge delay, gossip | inclusion promises; split-view detection | section 27 |
| Constitutional succession | Hart; Ross; Suber | rules of change; self-amendment; entrenchment | section 12 |

**What may be distinctive, for counsel, with novelty not assumed:** applying overlap-governed succession to
*institutional authority*, not to replica state or keys. That means carrying the allocation of standing, past
consent and authorization acts, open disputes and obligations. It also means assigning each guarantee one of the four
inheritance classes from its dependency footprint, and treating effective agency (inclusion within Δ, one history)
as part of authority preservation. Each piece has strong precedent; any distinctiveness would be in the combination
and its institutional semantics. A professional search should cover blockchain governance and enterprise identity
governance first.

# 31. Experiment design: reconstruction versus verified migration (not run)

**Question.** Across successive generations of implementations, does independently verified assurance migration
preserve legitimate authority and corrective capacity at lower total cost than complete reconstruction, without
accepting more unauthorized change?

**Setting.** Offline and deterministic, with no paid model calls. Use the 10 public delegation-of-authority policies
already encoded (`data/doa_dryrun`) as institutions, with generated histories of acts:
- limit changes, revocations, delegations, disputes and obligations;
- owners leaving;
- 6 generations.

Each generation replaces at least one mechanism, and generation 6 replaces all of them with a single overlapping
party (a guardian quorum or the witnesses).

**Arms:**

| Arm | Procedure |
|---|---|
| R: reconstruction | each generation rebuilds from the source documents with a fresh implementation; every authorization is re-collected from current owners; departed owners' acts are lost or re-decided |
| M: verified migration | the successor verifies the predecessor's history with its own checker (conformance-tested) and inherits each guarantee by class (section 25), revalidating only footprint overlaps |
| N: naive migration | the successor copies the state and trusts it (lower bound on safety) |
| F: freeze | no migration; the old implementation keeps running (an availability baseline) |

Arm M needs the counsel-gated succession mechanisms, so it can be *specified* now but run only after review. Arms R,
N and F, and M restricted to model, checker and infrastructure transitions, can run on existing code.

**Adversarial changes injected:**
- a hostile register replacement, including one out of view;
- a compromised key acting before and after detection;
- a withheld act and a delayed act;
- a split view;
- consistent backdating;
- a faulty successor checker (one rule misread);
- a faithful-looking translation that drops one obligation.

**Measures, preregistered:**

| Measure | Definition |
|---|---|
| Total cost | compute, plus human authorization actions required, plus calendar time to operative state |
| Maintenance | code and specification changes needed per generation; conformance failures |
| Wrongful refusals | legitimate actions refused |
| Unavailable legitimate interventions | attempted revocations, amendments, delegations, disputes, restorations and recoveries that couldn't be performed |
| Unauthorized changes accepted | by arm and generation |
| Stale guarantees relied on | inherited guarantees that should have been invalidated or revalidated |
| Detection latency | for each injected change |
| Lost authority | past acts that can't be carried forward (departed owners) |

**Hypotheses:**
- H1: M accepts no more unauthorized changes than R.
- H2: M's human authorization cost is a small fraction of R's, and R loses every act by a departed owner.
- H3: M's stale reliance is zero with the cross-scope dependency rule, and positive without it (replicating
  `docs/ACCUMULATE.md` on this record type).
- H4: N accepts injected changes that M and R refuse.

**Negative outcomes that count:** M is costlier than R once conditional checks are included; M relies on stale
guarantees that R would not; generation 6 fails without the overlap party (expected, and reported).

# 32. The smallest commercially useful demonstration

**Why organizations would adopt rather than reproduce.** Each mechanism can be rebuilt; a competent team could
reimplement the register, the receipts and the checkers. What a rebuild cannot reproduce:

1. **the inherited record of authorization acts**, including the CFO's signatures, revocations, consents and
   dispute positions of people who have since left;
2. **independently held evidence**: receipts in other people's hands, witnessed heads;
3. **interoperability** with every other conforming implementation.

A reproduction starts its history at zero, and the institution's past authority does not come with it.

The value therefore grows with history and with independent holders. The honest corollary: on day one, contradish is
worth only its verification and model-independence. The inheritance argument applies only after a deployment has
history.

**Demonstration A, buildable now with existing mechanisms: "Upgrade the model; re-approve nothing."**
- **Setup:** three of the encoded delegation-of-authority policies, each with a register of signed acts. Include one
  revocation and one open dispute.
- **Generation 1:** a scripted agent; decisions logged; receipts issued.
- **Generation 2:** a different scripted agent (one drift injected), a new host (files copied), and receipts
  re-checked by the JavaScript verifier instead of the Python one.
- **Shown:**
  - zero re-approvals;
  - the revocation still holds and the dispute still escalates;
  - generation-1 receipts verify offline on a machine that has never run contradish;
  - the drift watch flags generation 2's one unauthorized change of behaviour.
- **For a frontier lab:** a release gate for agent deployments. A new model ships without re-certifying any
  customer's authority configuration, and with a check that it gained no authority and dropped no revocation.
- **For an enterprise:** model upgrades no longer reopen audit.

**Demonstration B, needs counsel: "Replace the operator and rotate a key; lose nothing."**
- generation 3 changes the operator and rotates the CFO's key through an owner-authorized succession;
- a hostile replacement is refused by a verifier holding only the owners' keys and one witness head.

This is the capability that would distinguish contradish. It is specified here, not built.

**What the demonstration must not claim:**
- that migration is proven across operators or keys (that is demonstration B, unbuilt);
- that the drift watch prevents anything (it detects);
- any result on real models.

# 33. Answer to the objective

"Make the achievements of intelligence inheritable without making any implementation of intelligence indispensable."

Contradish already makes **models** dispensable: no verdict depends on one. It makes **checkers and hosts**
dispensable for receipts and envelopes. It does **not yet** make operators, credentials, the register implementation
or the enforcement point dispensable, and it has lost the capacity for legitimate constitutional change.

The path that keeps the counsel boundary has three steps:
1. specify the existing register format locally (non-entrenchment of the canonical record);
2. take recovery, succession under the overlap condition, and effective-agency guarantees to counsel;
3. demonstrate inheritance first where it is already real, across model, checker and infrastructure replacement.

## Additional references

- Lamport, Malkhi and Zhou, *Reconfiguring a State Machine*: https://www.microsoft.com/en-us/research/publication/reconfiguring-a-state-machine/ ; *Vertical Paxos*: https://www.microsoft.com/en-us/research/publication/vertical-paxos-and-primary-backup-replication/
- Castro and Liskov, *Practical Byzantine Fault Tolerance and Proactive Recovery* (TOCS 2002): https://pmg.csail.mit.edu/bft/castro02practical-abstract.html
- Herzberg, Jarecki, Krawczyk and Yung, *Proactive Secret Sharing* (CRYPTO 1995): https://research.google/pubs/proactive-secret-sharing-or-how-to-cope-with-perpetual-leakage
- Blaze, Feigenbaum and Lacy, *Decentralized Trust Management* (1996): https://www.ieee-security.org/TC/SP2020/tot-papers/blaze-1996.pdf
- Necula, *Proof-Carrying Code* (POPL 1997): https://courses.grainger.illinois.edu/cs421/fa2010/papers/necula-pcc.pdf
- Certificate Transparency signed timestamps and merge delay: https://datatracker.ietf.org/doc/html/draft-laurie-pki-sunlight-00 ; RFC 6962: https://www.rfc-editor.org/rfc/rfc6962
