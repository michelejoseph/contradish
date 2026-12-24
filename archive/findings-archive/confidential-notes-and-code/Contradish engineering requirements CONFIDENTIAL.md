# Contradish engineering requirements, integrated from the confidential notes

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026.

This integrates the confidential notes into one set of engineering requirements, with an audit of the composition and
interoperability architecture.
- It covers the notes on distinctions, verification, composition, continuity, dependence, compression and
  advancement, and the later notes 9 to 15.
- Each requirement has a source, a status, the evidence in the repository (commit 0e22540, local and unpushed), and
  the established alternatives.
- No theoretical novelty is claimed. Items marked **counsel** touch mechanisms held for patent review and are listed,
  not designed.

Status labels:
- **met:** the code does it, and an independent checker verifies it;
- **partial:** part of it is done, or it is documented but not enforced;
- **open:** not implemented.

## Part 1. Audit: five ways to rely on another party

| Mode of reliance | What it means | How Contradish handles it now | Authorized by | Scope | Assumptions recorded | Revocable | Status |
|---|---|---|---|---|---|---|---|
| **Accept a statement as evidence** | another party's report of what happened | a source may establish named facts (`sources.S.facts`, SPEC-standing-1); facts are settled by access, not authority (FIT.md); exchange answers from `person@otherdomain` may establish a fact (EXCHANGE.md: the maker establishes a recall) | the receiving organization's declaration or registered law | named facts | source and time on each fact | by changing the declaration | **met** |
| **Accept its interpretation** | another party's judgment of what it means | no distinct type. A partner's verdict can enter only if declared as a fact, and is then indistinguishable from an observation | the declaration, implicitly | whatever fact name is used | none: who interpreted, under which policy, is not represented | by changing the declaration | **partial** |
| **Rely on its verification** | accept that another party checked something | interop bridges: the bridge verifies a foreign signature and signs a root and grant carrying `x-provenance` (protocol, digest, principal, verifier); executors accept it only if they list the bridge as an anchor (INTEROP.md) | listing the bridge's key as an anchor | narrowing only: denied actions removed, amounts only from the original, time window kept | protocol and digest, not the verification method, the draft version read or the unsupported key types | remove the anchor, or the bridge revokes; untimed (below) | **partial** |
| **Delegate a decision** | let another party decide | authority/1 grants: only narrow, quorum for joint roots, declared precedence, conflict escalates, revocation (AUTHORITY.md); exchange laws may name owners at another domain (EXCHANGE.md) | quorum of the root's owners; the law's registrant | scope path, amount, currency, until | none beyond scope and limits | yes, by revoke statements; untimed | **met for typed acts**; revocation timing open |
| **Be institutionally bound by its decision** | its decision binds you | a sender is bound by its signed, logged commitment, which the receiver checks (ORG.md). For being bound by a partner's decision, authority/1 roots can list owners from several organizations with a quorum, but org/1 does not use authority/1 ("org/1 grants are flat") | anchors trusted by each party | root scope | none | root revocation by the anchor | **partial** |

**Findings:**

1. **Reliance is authorized, scoped and revocable for typed acts.** Contradish does not prohibit reliance on external
   verdicts. It routes reliance through declarations, anchors and grants. That is the right design, and the notes
   support it: note 14 found that agreement about what happened costs no independence.
2. **Interpretation has no type of its own.** "A's policy warranted X" can only enter another register as a plain
   fact. Then the receiver cannot tell an observation from another party's evaluation. Notes 13 and 14 locate
   convergence exactly there.
3. **Revocation is untimed.**
   - A `revoke` statement has only a target (`contradish/authority.py`, line 113).
   - org_check verifies against the sender's document as it is now, by default (`--at`, default now; ORG.md: "a grant
     revoked since then fails").
   - So a reliance that was legitimate when made cannot be told apart from one that is legitimate now. A later
     revocation invalidates earlier acts retroactively.
   - Witnessed seals can order events, but nothing connects a revocation's time to the evaluation.
4. **The assumptions behind relied-on verification are not recorded.** Examples: DRP draft -10, Ed25519 only, no NFC
   normalization. These are in the documentation, not in the provenance.
5. **Some legitimate constraints do not survive transfer as enforced constraints.**
   - DRP `boundaries` (prohibitions in prose) are carried in provenance and not enforced (INTEROP.md; `interop.py`,
     line 130).
   - authority/1's quorum, precedence and conflict semantics are lost when authority travels as org/1 flat grants.

## Part 2. Inheriting achievements without inheriting their originator's limits

| Category | Examples | Must it transfer? | Contradish now |
|---|---|---|---|
| **Intrinsic to the achievement** | what was committed, signed and logged; scope, amount, time window; the digest of the original | yes, unchanged | met: signatures, digests, narrowing-only import |
| **Incidental to the originator** | the originator's policy clauses, evaluation criteria, objectives, vocabulary of scopes, assumptions behind its checks | no: the receiver evaluates under its own policy | met for receipts and org commitments (the receiver's own check); partial for interpretations (finding 2) |
| **Legitimate constraints that must survive** | prohibitions and denials, expiry, quorum, conflict between equal owners, consent and confidentiality of flows, floor protections | yes, enforced, not merely carried | met for denials and expiry; partial for prohibitions in prose and for quorum and conflict across org/1 (finding 5); consent flows met in design (DISTINCTIONS.md, `distinctions flow`) |

**The general rule the notes support:** transfer the achievement and the constraints that bind it, and leave the
originator's evaluation behind.
- The receiving party should be able to rely on the originator's verified record (notes 13 and 14, register arm).
- It should not inherit the originator's criteria (notes 11, 13 and 14, criteria arms).
- It should keep access to the layer beneath any inherited framework (note 10).

## Part 3. Requirements

### A. Record and verification

| ID | Requirement | Source | Status | Evidence | Established alternatives |
|---|---|---|---|---|---|
| A1 | Keep a signed, hash-chained, append-only record of acts and who had standing for each | notes 1 to 3 | **met** | `act_register.py`, `act_register_check.py`, `receipt_check.py` (`chain_problems`) | event sourcing with signatures; Certificate Transparency or Trillian logs; signed Git history. These match the log, not the standing semantics |
| A2 | Every certificate re-derivable by an independent checker sharing no code | notes 2, 3, 10 | **met** | `receipt_check.py`, `org_check.py`, `authority_check.py`, `compose_check.py`, `exchange_check.py` | reproducible builds; N-version programming; proof checkers |
| A3 | Keep verification from becoming reconstruction: a retained signature or hash must not act as a guessing oracle for a value meant to be withdrawn | notes 1 and 2 (a destroyed $8,000 value recovered after 8,001 guesses) | **open (counsel)** | none | salted hiding commitments; redactable and sanitizable signatures |
| A4 | Legitimate forgetting: an entitled party can remove what it is entitled to remove, without residues that reconstruct it | notes 1 and 2 (the register cannot forget, recorded as an open defect) | **open (counsel)** | docs/FORGET.md gives the floor theory; not applied to the register | crypto-shredding (residues must be handled); retention policies |
| A5 | Verification establishes conformity to the declaration, not the legitimacy of the declaration, and says so | note 10 §6 | **met** | FLOOR.md ("a receipt can be faithful to an unjust declaration") | standard practice in audit |

### B. Authority and composition

| ID | Requirement | Source | Status | Evidence | Established alternatives |
|---|---|---|---|---|---|
| B1 | Delegation only narrows; joint authority needs a quorum; precedence only if declared; conflict between equal owners yields nothing and escalates | note 3 | **met for typed acts** | AUTHORITY.md, `authority.py`, `authority_check.py`, fuzzing with seven properties | SPKI/SDSI, macaroons, Biscuit, UCAN (narrowing); no standard covers conflict semantics |
| B2 | Individually legitimate grants must not compose into an illegitimate total, including across chains | note 3 (3.6% to 33.7% of random grant sets reached a forbidden target) | **partial** | compose covers shared limits and separation of duties (COMPOSE.md); general reachability over grant graphs is not checked | take-grant analysis; capability-graph reachability; information-flow control |
| B3 | Individually legitimate relinquishments (deletions, withdrawals) must not compose into an illegitimate extinction | note 3 (up to 33% extinction with snapshot checks; 0 when serialized) | **open** | none | serializable transactions; I-confluence analysis |
| B4 | Every reliance on another party records its mode (Part 1), the authorization for it, its scope, its assumptions and how to revoke it | this audit | **partial** | modes 1, 3 and 4 present; mode 2 untyped; assumptions unrecorded | XACML and ODRL (policy attributes with issuers); W3C Verifiable Credentials (issuer, schema, status) |
| B5 | Revocation is timed: evaluate whether a reliance was authorized at the time it was made, separately from whether it is still authorized | this audit | **open (counsel: a change to revocation semantics)** | revoke is untimed; org_check defaults to now | RFC 3161 timestamps; X.509 revocation dates with CRLs and OCSP; long-term validation (PAdES and XAdES); witnessed logs (Contradish's own seal could provide the order) |
| B6 | Legitimate constraints survive transfer as enforced constraints, not prose | this audit | **partial** | DRP denials enforced; DRP boundaries carried only in provenance; quorum and conflict lost in org/1 | typed prohibition languages (ODRL prohibitions, XACML deny rules) |
| B7 | Joint authority across organizations (a decision that binds both) uses the same semantics as within one | note 3; this audit | **partial** | authority/1 supports it; org/1 does not use authority/1 | treaty-like multi-signature roots; threshold signatures |

### C. Continuity, succession and replaceability

| ID | Requirement | Source | Status | Evidence | Established alternatives |
|---|---|---|---|---|---|
| C1 | Availability, continuity, regenerability and legitimate succession as separate guarantees; legitimacy is a constraint on recovery, not one option among others | note 4 (legitimate options of 2 to 7.35 h were always least harmful in the models) | **partial (counsel)** | register continuity met; succession and key recovery unbuilt (phases 2 and 3 held); org/1 has no signed key rotation (ORG.md) | Shamir and social recovery; TUF key rotation; X.509 rollover |
| C2 | The function may be indispensable; the provider must not be irreplaceable | notes 6 and 8 | **partial** | open specifications with conformance vectors and second implementations (standing-1, envelope-1, seal-1); decision semantics and register continuation still have one implementation | standards bodies; multiple independent implementations |
| C3 | Hand successors the decision semantics as a factored, inspectable specification, not only as passing tests | note 10 (conformance vectors check outputs, which is the answers-only condition) | **partial** | machine-readable policy programs (`policy_program.py`, programs/*.json); BUF-SPEC.md; vectors | formal specifications; reference interpreters |
| C4 | Exit drills: a party can leave or replace the provider and keep its record and authority | notes 4 and 8 | **open** | none | data portability; escrow |

### D. Independence of evaluation

| ID | Requirement | Source | Status | Evidence | Established alternatives |
|---|---|---|---|---|---|
| D1 | Every cross-party artifact separates what happened, what it means, and what should happen next | notes 13 and 14 | **met in receipts** | `receipt_check.derive`: `changes`/`standing`; `warranted`; `system_decision`/`verdict` | state-machine replication (agree on the log; applications interpret) |
| D2 | Another party's interpretation enters only as an attributed interpretation (who, under which policy and version, when), never silently as a fact | notes 13 and 14; Part 1 finding 2 | **open** | none: interpretation has no type | W3C Verifiable Credentials claims with issuer; provenance standards (PROV-O) |
| D3 | Each party keeps its own policy and its own procedure for revising its criteria; nothing shared imposes common substantive criteria by default | notes 11, 13, 14 | **met by design** | per-register constitution fixed at genesis; org/1 publishes only who may commit to what | modular design rules; the end-to-end principle; polycentric governance |
| D4 | The floor stays procedural. If extended, extend it with protections of independent evaluation and revision, not common objectives | notes 11 and 14 | **met (procedural)**; extension **open (counsel)** | FLOOR.md, `floor.py` | overlapping consensus (Rawls); constitutional rights of procedure |
| D5 | Records of what happened are as accurate as possible. That is distinct from pooling evaluation evidence across parties, which is not the register's job | note 14 | **met** | the register records acts; it does not pool evaluation | none needed |

### E. Accessibility of what is recorded

| ID | Requirement | Source | Status | Evidence | Established alternatives |
|---|---|---|---|---|---|
| E1 | Provenance travels with every rule and fact: the index is part of the inheritance | note 12 (without the index, routing fell to flat) | **met** | source, time and standing on every item; standing envelope; carry and compaction checks | provenance metadata; PROV-O |
| E2 | Compressions, summaries and handoffs keep authority, not just content | the compression note; AGENTS.md (carry theorem) | **met** | CARRY.md, COMPACT.md, `compact_check.py` | none with standing semantics |
| E3 | The record stays navigable as it grows: what is in force is computed, not searched | notes 12 and 15 | **met** for governed state; scale untested | KERNEL.md (state as a function of events); `explain` | indexed databases; materialized views |
| E4 | Archive rather than delete when reorganizing; keep the layer beneath any abstraction reachable | notes 10, 12, 15 | **met for the record** (append-only); not applicable to derived views | append-only register | versioned storage |

### F. What is out of scope for Contradish

The notes produced requirements for intelligences themselves, not for a governance register:
- reserved exploration capacity;
- internal criterion generators;
- library recompression;
- search order.

Contradish should not take them on. It can record and protect a party's right to keep such mechanisms (D3 and D4).
It should not prescribe them.

## Part 4. Summary of status

| Status | Count | Requirements |
|---|---|---|
| met | 12 | A1, A2, A5, B1 (typed acts), D1, D3, D4 (procedural), D5, E1, E2, E3 (scale untested), E4 (for the record) |
| partial | 7 | B2, B4, B6, B7, C1, C2, C3 |
| open | 6 | A3, A4, B3, B5, C4, D2 |
| counsel-gated | 5 | A3, A4, B5, C1 (succession), D4 (extension) |

**Where established alternatives satisfy equally well:**
- the log itself: CT, Trillian or signed event stores;
- narrowing delegation: Biscuit or UCAN;
- timed revocation: RFC 3161 and long-term validation;
- attributed claims: Verifiable Credentials;
- relinquishment safety: serializable transactions.

**What no established alternative provides together:**
- standing (who may change what) as the evaluated object;
- conflict between equal owners yielding no authority;
- the separation of facts, warranted decisions and system decisions in one independently checkable receipt.

These describe the product, not a theoretical result.

## Part 5. The strongest unresolved technical problem

**Who types the act, and with whose concepts.**

1. **Every Contradish guarantee is conditional on acts being typed.** Authority, composition, receipts and exchange
   decisions all take typed input: a scope path, an amount, a fact name, a decision-table situation.
2. **The typing step is acknowledged as interpretation and left outside the check.** AUTHORITY.md: whether
   "calibration consulting" falls within `purchase/sensors` "is interpretation… a point to escalate". EXCHANGE.md:
   "mapping a request to a table's situation is the agent's step, and it is not checked here".
3. **Across organizations, this is where an originator's assumptions and criteria enter unseen.** When party A types
   an act and party B relies on it, B inherits A's classification under A's vocabulary. Part 1 finding 2 and
   requirement D2 are the same problem one level down: a classification is an interpretation, and it travels as if
   it were a fact.
4. **The notes pull in two directions here.**
   - Agreement about what happened needs a shared vocabulary of act types, or reliance cannot be checked.
   - A shared vocabulary is a shared conceptual framework, the kind of sharing that cost the least in note 13 but
     not nothing.
   - Shared criteria, which a typing scheme can smuggle in, cost the most.
5. **What a solution would need:**
   - typing as an attributed act with standing (who classified this, under which scheme and version);
   - each party able to re-type a foreign act under its own scheme, and to record disagreement as a conflict to
     escalate rather than a fact to overwrite;
   - mappings between schemes that are themselves attributed and revocable;
   - all of it without making any one party's vocabulary the common one.
6. **Established partial alternatives:**
   - ontology alignment and schema mapping;
   - ODRL and XACML attribute vocabularies;
   - W3C Verifiable Credentials schemas;
   - legal practice of characterization, where the forum's own law classifies a foreign act.

   None binds classification to standing. I make no claim that this is theoretically new; it is the gap the
   integration exposes.

**Second strongest: timed revocation (B5).** It has well-established solutions (timestamping, revocation dates,
long-term validation) and an available ordering source (the seal). It touches revocation semantics, which are
counsel-gated.

## Next steps (no implementation pending counsel)

1. Counsel: review B5 (timed revocation), D2 and Part 5 (typing as an attributed act) before any design work, since
   both change how authority is evaluated.
2. Without counsel: a documentation-only correction where ORG.md and AUTHORITY.md describe revocation. State
   plainly that a revocation invalidates earlier reliance retroactively, and how to check an act as of the time it
   was taken with `--at`. This changes no mechanism.
3. Without counsel: add tests that pin current behaviour for findings 3 and 5 (retroactive revocation; DRP
   boundaries not enforced), marked as known limitations. Strict xfails would document the intended behaviour once
   it is decided.

Sources (not web results):
- Repository files read at commit 0e22540:
  - docs/COMPOSE.md, docs/INTEROP.md, docs/AUTHORITY.md, docs/EXCHANGE.md, docs/FLOOR.md, docs/ORG.md,
    docs/SPEC-standing-1.md (sections 1 to 3);
  - grep results on docs/FIT.md;
  - `contradish/receipt_check.py` (lines 337 to 483), `contradish/authority.py` (revoke, line 113),
    `contradish/interop.py`, `contradish/org_check.py`, `contradish/exchange.py`;
  - AGENTS.md.
- The confidential notes, all local.
