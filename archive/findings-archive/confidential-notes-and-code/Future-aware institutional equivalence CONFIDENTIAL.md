# Future-aware institutional equivalence: consolidated requirements

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. Contradish at local commit 0e22540, unchanged.

> **Revised 22 December 2026.** The constitutional and transformational parts of this note, and requirement Q1, are superseded by *Constitutional equivalence revised*. Agreement on owners, amendment permissions and scheduled changes does not establish equivalence across arbitrary future transitions. Where this note says a requirement is "unsupported everywhere", read: not explicitly provided by the alternatives examined here.

This document consolidates three earlier confidential notes:
- *Act classification and timed authority*;
- *Partial evaluation baselines against contradish*;
- the engineering requirements document.

It is a requirements analysis only. It specifies no mechanism and opens no new theoretical thread. No novelty is
claimed: every notion below has an established precedent (section 6).

## 1. Summary

**Six kinds of equivalence.** Two institutions, registers or policies can agree in six increasingly demanding senses:
present-decision, historical, interpretive, temporal, constitutional and transformational. Each guarantee
Contradish could give is valid only under one of them, and each needs different distinctions to survive a
transformation (section 2).

**What Contradish can express today:**
- **Present-decision equivalence:** fully.
- **Historical equivalence:** partly. Policy updates carry effective dates; authority revocations do not.
- **Interpretive equivalence:** only through decision invariance over declared answers. Interpretation is not an
  attributed object.
- **Temporal, constitutional and transformational equivalence:** not expressed.

**The admissible set of interpretations is already outside the evaluator's control where Contradish has one.** The
possible answers to an open question are the positions of the owners with standing, or values the law declares, and
the law is signed by the organization's root. The evaluator cannot add to them. What is missing:
- who owns the admissible set for an interpretation;
- what happens when a reading falls outside it.

**Revocation needs four separate effects:** prospective termination, retroactive invalidation, remediation
obligations, and changes to future obligations arising from past acts. Contradish has one undated revoke, which
behaves as retroactive invalidation at every check. The kernel's ledger kind can record what is owed, but nothing
links an obligation to the revocation that created it.

**Conventional alternatives match where Contradish has support.** The offline comparison found OPA and Cedar with a
conventional metadata layer equal to Contradish on every measure. On the dimensions here, bitemporal databases,
X.509 revocation, usage-control models and transparency logs each cover one part. None of those examined covers constitutional or
transformational equivalence explicitly, and neither does Contradish; administrative RBAC safety analysis and alternating
simulation, not examined as systems, address parts of it.

## 2. Six equivalences

Throughout, A and B are two institutions, registers or policies. For example: an original and a migrated register,
two organizations relying on each other, or a policy before and after recompilation.

| Equivalence | A and B are equivalent when… | Distinctions that must survive a transformation | Verifiable without the whole original history? | Precedent |
|---|---|---|---|---|
| **Present-decision** | every pending request gets the same decision now | the inputs the decision reads, their current values, the open questions and their admissible answers | **Yes.** Needs only the current state and the policy: re-run the decision under every admissible answer | trace or decision equivalence; differential testing of policies |
| **Historical** | every past decision, judged by what was established at its time, gets the same verdict | event time, recording time, the state as recorded at each decision, policy versions with effective dates | **Partly.** A committed checkpoint and inclusion proofs show an entry is in history. Re-deriving a decision needs the state at that time, either replayed or itself committed and attested | bitemporal databases; snapshot isolation |
| **Interpretive** | decisions agree under every admissible interpretation, or the same interpretations are admissible and attributed to the same authorities | the original act in its issuer's terms; attributed interpretations; scheme versions; who may interpret | **Yes, for invariance**: run the decision under each admissible interpretation. **No, for attribution**: needs the record of who interpreted | characterization in conflict of laws; ontology alignment with provenance |
| **Temporal** | the same decisions at every future time, given the same future events, with nothing more said | effective and expiry times; scheduled changes; deadlines; obligations that fall due | **Yes**, given the schedule as committed: model-check the schedule over time | temporal logic (LTL, CTL); timed automata |
| **Constitutional** | the same parties may change the same things by the same procedures, so equal revisions produce equal results | owners; quorum; precedence; delegation limits; who may revoke, amend, interpret, classify, backdate | **Yes.** Needs only the standing structure, not history: compare the declarations | Hart's secondary rules; Hohfeldian powers; bisimulation over revision actions |
| **Transformational** | a transformation (migration, merger, recompilation, change of representation) preserves every equivalence above that the guarantees rely on | all of the above that the relied-on guarantees name | **Only per guarantee**: each guarantee names the distinctions it needs, and the check confirms the transformation keeps them | refinement and simulation relations; translation validation |

**Present equivalence does not imply future equivalence.**
- **Why.** Two registers can decide every current request identically and still differ in who may revise them.
  After one owner acts, they diverge. Present-decision equivalence therefore does not imply constitutional
  equivalence.
- **Forward.** Constitutional and temporal agreement, from a point where the two agree, implies that later decisions
  agree only along transitions of a class both model and close under (revised: see *Constitutional equivalence
  revised*). This is the ordinary inductive argument behind
  bisimulation, here over the actions of parties with standing.
- **Backward.** Historical equivalence is independent of the other two. Two registers with the same constitution can
  disagree about what was established in the past.

**Which guarantee needs which equivalence:**

| Guarantee | Needs |
|---|---|
| "No answer anyone with standing could give would change this decision" (ask/1) | present-decision only |
| "This act was authorized when it was done" | historical |
| "This decision holds whichever admissible reading of the term is adopted" | interpretive (invariance) |
| "This permission lapses on 1 March unless renewed" | temporal |
| "Migrating the register does not change who can change it" | constitutional |
| "A recompiled or merged policy keeps every certificate issued under the old one valid" | transformational, plus each equivalence those certificates relied on |

## 3. Uncertain classification

**Two cases must be kept apart [requirement]:**
1. **Invariant decisions.** The decision is the same under every legitimately admissible interpretation. It may
   proceed, with a certificate saying so and listing the set it was invariant over.
2. **Interpretation-dependent decisions.** The decision differs between admissible interpretations. It waits for the
   interpretation to be settled by whoever holds interpretive authority, and nothing else may settle it:
   - not a prediction of their ruling;
   - not the requester's own reading;
   - not the evaluator's choice.

This is the necessary-questions test of docs/ASK.md with the interpretation as one open variable. The offline
comparison confirmed that OPA and Cedar partial evaluation with the same admissible set give identical results.

**The evaluator must not determine the admissible set [requirement].** Today:
- **Owner disagreement:** the admissible answers are the owners' own positions. **Met.**
- **A rule or fact nobody has settled:** the admissible answers are the values the root-signed law declares. **Met**,
  provided the law declares them.
- **No declared values:** the question is "blind". Any decision reading it waits, which is the safe failure.
  **Met.**

Requirements that remain:
- The admissible set for an interpretation is itself an attributed, versioned object, owned by whoever holds
  authority over the scheme, not by the evaluating party. An evaluator, model or agent may **propose** a reading.
  The proposal is recorded as attributed to it, and it enters the set only by the owner's act.
- A reading outside the admissible set, such as a novel act no category fits, is neither forced into the nearest
  category nor admitted by the evaluator. It goes to the scheme's owner as a question about the set itself. That is
  a constitutive act, distinct from a ruling within the set.
- A certificate of invariance names the version of the admissible set it covered. If the set is later widened, the
  certificate remains true of what it covered, and whether the decision still stands is a new question (section 4).

**Status in Contradish.** The values come from the root-signed law, but interpretation is modelled as a rule with
declared values, so a scheme owner cannot revise the admissible set independently of the whole law, and proposals
by evaluators have no type.

## 4. Revocation and later determinations

**Four effects that must not collapse into one [requirement]:**

| Effect | Meaning | Example | Who may cause it |
|---|---|---|---|
| **Prospective termination** | the authority ends from a stated time; acts before it stay authorized | the budget owner withdraws a delegation from 1 March | whoever could have granted it |
| **Retroactive invalidation** | the authority is treated as void from an earlier time; acts done in between lose their authorization | a grant found to have been issued by someone without standing, void from the start | only a party with standing to declare retroactive effect; often a different and narrower authority |
| **Remediation obligation** | past acts done under the invalidated authority create duties now: reverse, refund, notify, re-approve | refund payments made under a void approval | arises under the governing terms; owed by named parties |
| **Changed future obligations from past acts** | what a past act committed someone to changes going forward, while the act itself remains what it was | a contract signed under a later-revoked delegation stays binding on the counterparty, but renewals now need fresh approval | the commitment's own terms, and those with standing over it |

**Established at the time, against determined later [requirement].** Keep both records. Never overwrite the first
with the second:
- **Established at the time:** what was recorded and effective when the act was done. This is the basis of
  historical authorization.
- **Subsequently determined:** a later act, such as a retroactive invalidation or a finding of fraud, that changes
  how the past is treated. It has its own event time, effective time (possibly earlier), recording time and author.

Three questions then have distinct answers:
1. Was the act authorized, on what was established at its time? This answer never changes.
2. Is it treated as authorized now, given later determinations?
3. What follows from the difference, in remediation and in changed future obligations?

**Status in Contradish:**

| Piece | Status |
|---|---|
| policy updates with `effective` and `expires`; attestations with `valid_until` (docs/TIME.md) | **met** |
| authority/1 revocation: `{"type": "revoke", "target": ref}`, no time (`authority.py`, line 113) | evaluated as if never granted at every check, so it acts as retroactive invalidation that nobody decided on. **Open** |
| distinguishing prospective from retroactive revocation, and who may make it retroactive | **open** |
| obligations: the kernel's `ledger` kind (what is owed = recorded minus settled, by sources with standing) | **partial**: can hold a remediation obligation once recorded, but nothing links it to the revocation or act that gave rise to it |
| changes to future obligations from past acts | **open** |
| "established then" against "determined later" as separate records | **partial**: the append-only ledger preserves both orderings, but evaluation reads only the latest state |
| historical checking (`org_check --at`, decide `--at` on the register as recorded by then) | **partial**: answers question 1 for what the register records; untimed revocations still apply |

## 5. Verifying a guarantee without reconstructing the whole history

The question is what a verifier needs for each guarantee.

| Guarantee | Minimum a verifier needs | Contradish now |
|---|---|---|
| present-decision invariance | current state, policy, admissible answers | **met**: ask/1 certificate re-runs every combination; exchange_check replays the bundle (the whole ledger up to the decision) |
| an entry is part of the committed history | a signed checkpoint and an inclusion proof | **met in the seal** (RFC 9162-style Merkle log, checkpoints, inclusion and consistency proofs, docs/LOG.md, docs/SEAL.md); **not used by exchange bundles**, which carry the full ledger |
| a decision was correct at its time | the state at that time, committed at that time, plus inclusion proofs for the answers it relied on | **open**: the decision entry records its basis (values and the entries they came from), but the basis is not itself attested; verifying it means replaying |
| no relevant answer was omitted | receipts held by the answerers, checked against checkpoints | **partial**: the exchange issues receipts; omission is caught only if an answerer presents one. The offline test showed a careful deletion passes both exchange_check and a conventional verifier |
| constitutional equivalence | the two standing declarations | **open**: not compared anywhere |
| transformational validity | the guarantee's named distinctions, and evidence that the transformation preserved each | **open** |
| trust anchoring | known root keys, obtained outside the bundle | **partial**: org documents can be published at the domain; `exchange_check.py` takes no pinned keys, so a fully re-signed record verifies |

**General point [known].** Membership in a history can be verified from a checkpoint and a proof. The correctness
of a decision at a time can be verified without replay only if that time's state was committed by someone the
verifier trusts. Each guarantee must therefore say which of the two it offers.

## 6. Comparison with established work

| Field | What it already provides | Where it stops |
|---|---|---|
| **Behavioural equivalence** (Milner's bisimulation, trace and testing equivalences; refinement; translation validation; general knowledge) | the distinction between agreeing now and agreeing under every continuation; transformations proven to preserve a relation | the actions are a system's own; it does not ask who has standing to act, though revision by parties with standing can be modelled as actions |
| **Temporal logic** (Pnueli 1977, LTL and CTL, timed automata; general knowledge) | stating and checking properties over all future times | needs the schedule and its rules as a model; says nothing about who may change the model |
| **Dynamic authorization** (UCON, Park and Sandhu 2004; XACML obligations and advice; general knowledge) | authorization that is re-evaluated while access continues, with obligations attached to decisions | obligations are attached by the policy, not derived from revocation; no retroactivity |
| **Bitemporal databases** ([Snodgrass and Ahn 1985](https://doi.org/10.1145/971699.318921); [Jensen and Snodgrass 1999](https://doi.org/10.1109/69.755613); both not read in full) | valid time against transaction time; "as known then" against "as known now" | that is all of section 4's "established then, determined later", but no notion of who may make a change retroactive |
| **Revocation in PKI** (RFC 5280 revocation date and invalidity date; long-term validation; general knowledge, not checked here) | backdated invalidity separated from when it was recorded; validation at a past time | no remediation or obligations |
| **Robust verification** (robust optimization; abstract interpretation's soundness relative to a specification; general knowledge) | guarantees over a whole uncertainty set, stated relative to that set | the set is given; who may define it is not addressed |
| **Institutional semantics** (Searle's "X counts as Y in context C"; Hart's rule of recognition and rules of change; Hohfeld's powers; *ex tunc* against *ex nunc*; general knowledge, Hohfeld [doi:10.2307/785533](https://doi.org/10.2307/785533), not read in full) | who may constitute, change, interpret and backdate; the difference between void and voidable; reliance protection | not computational; supplies the distinctions, not checks |
| **Transparency logs** (RFC 9162; general knowledge) | verifiable membership and append-only history from checkpoints and proofs | membership only, not the correctness of a decision |

**Verdict.**
- **Precedents.** Every distinction in sections 2 to 5 has an established precedent.
- **Coverage.** Constitutional equivalence comes from institutional semantics and bisimulation over revision actions.
  "Established then, determined later" comes from bitemporal databases, with the legal distinction between void and
  voidable on top. Admissible sets come from robust verification, with their ownership from institutional semantics.
- **Gap.** No system examined in this comparison, Contradish included, puts them together for agent records.
- **Claims.** The comparison supports describing an eventual design as applying these established distinctions. It
  does not support claiming any of them as new.

## 7. Can Contradish express these guarantees?

| Guarantee or requirement | Contradish | Conventional alternative | Remaining |
|---|---|---|---|
| present-decision invariance, with standing-defined answers | **met** (ask/1, exchange) | **matches**: OPA or Cedar partial evaluation plus a metadata layer (offline comparison: identical results) | nothing |
| inputs without standing, predictions and unsigned claims never count | **met** | **matches** (authenticated inputs and an ownership map) | nothing |
| admissible set fixed by owners or the root-signed law, not the evaluator | **met** for positions and declared values; blind questions wait | **matches** if the metadata layer takes its domains from a signed ownership map, as the benchmark's did | ownership of the admissible set itself; proposals as attributed objects; readings outside the set |
| interpretation-dependent decisions wait for the interpretive authority | **met** where the interpretation is modelled as an owned rule | **matches** | interpretation as a distinct attributed object over the original act |
| historical authorization of policy updates | **met** (effective and expiry dates) | **matches** (bitemporal valid time) | nothing for updates |
| historical authorization under revocation | **open** (undated revoke) | bitemporal records and X.509-style invalidity dates **exceed** Contradish here | dated revocation; prospective against retroactive |
| standing to make a change retroactive | **open** | none of the conventional systems compared | not provided by any system examined |
| remediation obligations from invalidation | **partial** (ledger kind holds amounts owed) | XACML-style obligations are attached by policy, not derived | the link from a revocation to the obligations it creates |
| changes to future obligations from past acts | **open** | none examined | not provided by any system examined |
| "established then" kept apart from "determined later" | **partial** (append-only ledger) | bitemporal databases **match or exceed** | evaluation against either record on request |
| temporal equivalence (scheduled futures) | **partial**: dates exist; no check over all future times | temporal-logic model checking **exceeds** | a schedule check is ordinary engineering |
| constitutional equivalence | **open**: standing declarations exist (authority/1, org/1, law owners) but are never compared | none compared directly; bisimulation over revision actions is the precedent | comparison of standing structures |
| transformational validity of certificates | **open** | translation validation is the precedent | guarantees that name the distinctions they rely on |
| membership verifiable without full history | **met in the seal**, not in exchange bundles | **matches** (RFC 9162) | using checkpoints and proofs in exchange evidence |
| decision correctness at a time without full replay | **open** | none, without attested state | attested state at decision time |
| trust anchoring by known root keys | **partial** | **matches** (pinned anchors) | a pin option in the checker |

**Summary of the table:**
- **Met, with conventional alternatives matching:** present-decision equivalence, standing, laundering and owner
  disagreement.
- **Exceeded by conventional work:** bitemporal history, invalidity dating and temporal model checking go further than
  Contradish today.
- **Not explicitly provided by Contradish or by any alternative examined here** (other literatures address parts:
  administrative RBAC safety, alternating simulation, supervisory control):
  - standing to make a change retroactive;
  - obligations derived from a revocation;
  - changes to future obligations from past acts;
  - comparison of constitutions;
  - certificates that state which equivalence they rely on.

## 8. Requirements

All are requirements only. Those marked "counsel" change how authority is evaluated or would add a mechanism, and
wait for counsel's review.

| ID | Requirement | Status | Counsel |
|---|---|---|---|
| Q1 | Every guarantee states which equivalence it relies on (present, historical, interpretive, temporal, constitutional, transformational) and the distinctions that must survive for it to stay valid | open | yes |
| Q2 | Equivalence claims between registers or policies say whether they cover the standing structure | open (from the earlier T4) | no |
| Q3 | Invariant decisions name the admissible set and its version | partial (ask/1 lists the open questions and their answers; no version) | yes |
| Q4 | The admissible set of an interpretation has an owner; evaluators only propose, attributed; readings outside the set go to the owner | open | yes |
| Q5 | Revocation distinguishes prospective termination from retroactive invalidation, with dates | open (from the earlier T1 and T3) | yes |
| Q6 | Retroactive effect requires standing to make it retroactive, recorded as such | open | yes |
| Q7 | Remediation obligations and changed future obligations are recorded as consequences of the act that created them, with their owners | open (the ledger kind is a partial base) | yes |
| Q8 | What was established at the time and what was later determined are separate records; historical authorization uses the first | partial | yes |
| Q9 | Evidence carries checkpoints and inclusion proofs, so membership is verifiable without the whole history | met in the seal, not in exchange bundles | no |
| Q10 | A decision's correctness at its time is verifiable without replay only from attested state; guarantees say which they offer | open | yes |
| Q11 | Independent checkers accept known root keys | partial | no |
| Q12 | Documentation states plainly that revocation in authority/1 is undated and acts retroactively at every check | open (allowed without counsel) | no |

## 9. What remains unresolved

These are design and legal questions, not new theory:
- who bears the cost of reliance between an act and its later retroactive invalidation;
- how two institutions agree on what counts as a shared object;
- how a transformation is shown to preserve constitutional equivalence when both sides' declarations change in the
  same migration.

No further theoretical investigation is proposed. The next useful steps need no new mechanism:
- the documentation correction (Q12);
- known-limitation tests for undated revocation;
- for counsel, the list of counsel-gated requirements above.

Sources (not web results):
- Repository files at local commit 0e22540:
  - docs/ASK.md, docs/EXCHANGE.md, docs/TIME.md (lines 20 to 84), docs/DRIFT.md, docs/LOG.md, docs/SEAL.md,
    docs/ACCUMULATE.md (header);
  - `contradish/authority.py` (lines 12, 112 to 191), `contradish/exchange.py`, `contradish/exchange_check.py`.
- The confidential notes *Act classification and timed authority* and *Partial evaluation baselines against
  contradish*, with the harness results in `/home/claude/bench_pe/results/`.

Coverage: the literature in section 6 is from general knowledge unless linked; linked works were not read in full.
RFC 5280, RFC 9162, UCON and XACML were not checked in this session.
