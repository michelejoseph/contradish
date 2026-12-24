# The act-classification boundary and timed authority: research and requirements analysis

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026.

This is a research and requirements analysis only.
- It states what must be distinguished and preserved, and what must hold.
- It does not specify mechanisms for achieving it. Those wait for counsel's review.
- No novelty is claimed. Every distinction here has a precedent (section 7).

Labels:
- **[known]**: established literature or an existing Contradish document;
- **[math]**: elementary argument given;
- **[requirement]**;
- **[open]**: unresolved.

## 1. Five kinds of authority, and why one does not give another

| Authority | It settles | It rests on | Contradish now |
|---|---|---|---|
| **Epistemic** | what is the case: that a delivery arrived, that a message was sent | **access**: being in a position to know | facts settled by access (FIT.md); `sources.S.facts` |
| **Interpretive** | what a text or act means within a scheme: what "calibration consulting" covers | **competence and assignment** within a scheme: a legal office, an agreed interpreter | **absent** as a type (requirements D2) |
| **Classificatory** | which category of a scheme an event belongs to: is this act a "purchase/sensors" | **assignment by the scheme's owner** to classify for a stated purpose | **absent**: typing is the agent's unchecked step (AUTHORITY.md; EXCHANGE.md) |
| **Constitutive** | what is the case by declaration: the rule, the grant, the decision | **standing**: ownership, quorum, procedure | the act kernel; authority/1 roots and directives; felicity conditions (FELICITY.md) |
| **Executive** | carrying an act out | **permission**: a grant in scope and in time | authority/1 grants; compose verdicts; execution receipts |

**Why possession of one does not confer another [math].** Each authority is answerable to a different condition, so
for each pair there are two cases that agree on one condition and differ on the other. A witness pair, in the
ladder's sense:

| Pair | Witness |
|---|---|
| epistemic, not constitutive | a warehouse knows a delivery arrived; it has no standing to decide the return window |
| constitutive, not epistemic | the policy owner may set the window; their saying a parcel arrived does not make it so (FIT.md: "authority for evidence") |
| interpretive, not classificatory | a lawyer may say what "consulting" means in a contract; the receiving firm's procurement office decides which of its own budget categories the invoice falls under |
| classificatory, not constitutive | procurement may classify an invoice as "services"; it cannot thereby change the contract's terms |
| constitutive, not executive | an owner may grant authority over a purchase; that does not make the owner the one who executes it, or show that it was executed |
| executive, not interpretive | an agent permitted to buy sensors is not thereby entitled to decide that consulting is a sensor purchase |

The general form:
- The right answer to "may X do this?" depends on a different record for each authority.
- A reader holding only one record cannot answer for another better than chance over such pairs. This is the ladder
  theorem applied per resource (LADDER.md).

## 2. Two things that are often run together

**Authority to perform an act is not evidence that it was performed [requirement].**
- A grant establishes that an act would be authorized. It is silent on whether it happened.
- Contradish keeps these apart where it matters. org_check accepts a commitment only if it was signed by the agent
  and, when required, sealed in the sender's log (ORG.md). Authority alone is not occurrence.
- The requirement: every check that concludes "this act happened" must rest on an epistemic record: the signed act,
  the log entry, an attestation. It must never rest on the existence of the authority to do it.

**Correctly predicting an intended act does not constitute the act [requirement].**
- A prediction that an owner would approve is a belief. The approval is an act.
- The project's own results bear on this. In the nonsub study, all three Claude models believed approval likely and
  still asked, acting on likelihood only where a rule made likelihood sufficient (project doc *nonsub result*).
- The project's predicted-approval note lists when a prediction may serve:
  - authorized by the person, within limits and revocably;
  - the rule itself makes likelihood enough;
  - the decision is genuinely disputed and someone must act;
  - or the prediction only orders what to ask first.
- The requirement: a predicted act enters the record only as a prediction attributed to its maker, never as the act.
  The same holds for a predicted classification.

## 3. Classifying foreign acts without inheriting the other's ontology or redefining their act

**What must be preserved as distinct objects [requirement]:**

| Object | What it is | Who may create it | What may change it |
|---|---|---|---|
| **The original event** | what the other party did, in their terms, with their signature and digest | the issuer only | nothing. It is immutable; corrections are new events by the issuer |
| **The issuer's own classification** | how the issuer typed its act under its own scheme | the issuer | the issuer's later revision |
| **An attributed interpretation** | what someone says the event means | anyone, attributed to them | its author's revision; it binds no one by itself |
| **A classification scheme** | a vocabulary of categories, versioned | the scheme's owner | the owner's new version; old versions stay |
| **Classification authority** | who may classify which events, under which scheme, for which purpose | the institution whose decisions the classification feeds | that institution's constitutive acts, revocable |
| **A classification** | event × scheme version → category, by a party with classification authority | the holder of that authority | a revision by the same authority, with its own times (section 6) |
| **The governing policy version** | the rules the classification feeds | the policy's owners | new versions; old ones stay |
| **Revisions** | supersession of any of the above | whoever could create the superseded object | further revision |

**Rules these objects must satisfy [requirement]:**
1. **Receiving never rewrites.** A receiver's classification is a new object that refers to the original event. It
   never alters the event or the issuer's classification.
2. **Classification is local in effect.** A classification has effect only in the decisions of the institution whose
   classification authority made it. The issuer's act means what it meant to the issuer, under the issuer's scheme.
   The receiver's classification governs only what the receiver does.
3. **Mappings between schemes are themselves attributed and versioned.** "Their `services` is our `consulting`"
   belongs to someone, at some version, for some purpose. It is not a fact about the world.
4. **No inherited ontology by default.** Relying on a foreign act's occurrence (epistemic) does not import the
   foreign scheme. Adopting the issuer's classification is a deliberate, recorded act of the receiver's
   classification authority, scoped and revocable. That is reliance mode 2 in the requirements document, made
   explicit.
5. **Self-authorization is excluded.** A receiver cannot, by classifying, give itself authority it lacks under the
   original act. It may classify an invoice as "services" for its own budget. It may not thereby narrow or widen what
   the issuer committed to. That would be a constitutive act over someone else's commitment, which needs the
   issuer's standing (rule 1 of authority/1: delegation only narrows; standing is never created, CHANNEL.md).

## 4. When a classification disagreement needs escalation

Not every difference matters. Three kinds:

| Kind | Example | What follows |
|---|---|---|
| **Jurisdiction-relative difference** | the issuer files an invoice as "consulting"; the receiver files it as "services". No shared decision depends on the label | none. Each applies its own policy. Escalating would be over-asking, which the project treats as a failure in its own right (authority-architectures note, condition 6) |
| **Disagreement about what happened** | the parties' records of the event differ | an epistemic question: verify against the signed original. Neither classification settles it |
| **Disagreement affecting a shared object** | the label decides what is owed under a shared commitment, which party's obligation applies, or whether a joint executable action proceeds | a genuine conflict over something both have standing in. It goes to those with standing over the shared object: the commitment's own governing terms, or its parties |

**Criterion [math].** Treat the classification as an open variable. Ask whether some decision on a shared object
differs across the admissible classifications.
- If none does, the disagreement is harmless for shared purposes, whatever each party records.
- If some does, it is necessary in exactly the sense of the necessary-questions theorem in ASK.md, and only those
  disagreements need resolving.
- This is ordinary sensitivity analysis applied to classification, with the same unique-smallest-set property.

**What counts as shared [open].**
- Commitments, obligations and joint actions are clear cases.
- Reputational, regulatory and reporting consequences that a party may have to answer for are less clear.
- The boundary of "shared object" needs to be declared per relationship, not inferred.

## 5. Formal guarantees downstream of uncertain classification

Every Contradish guarantee is conditional on typed input. The question is whether it stays meaningful when the
typing is uncertain, disputed or later revised.

**It stays meaningful if three things hold [math, requirement]:**
1. **The guarantee is stated relative to the classification it used.** "Authorized, given classification K by
   authority A under scheme S version v at time t" is a true, checkable statement whether or not K is later
   revised. A bare "authorized" is not.
2. **Robustness where classification is uncertain.** If the decision is the same under every admissible
   classification, the guarantee is unconditional in that respect. This is the "act without asking" case of ASK.md,
   with classification as one of the open variables. If it differs, the guarantee is conditional, and the condition
   must be visible.
3. **Revision is traceable.** When a classification is revised:
   - every decision that depended on it is identifiable;
   - its historical validity stays as it was: it was authorized given what was in force;
   - whether it remains permitted, or must be reconsidered, is a separate question (section 6).

**When it does not stay meaningful:**
- the classification behind a guarantee is not recorded, as now;
- the classifier had no authority to classify;
- the admissible set is unknown, so robustness cannot be checked.

In those cases a formal guarantee is a guarantee about the agent's guess. That is the strongest form of the
requirements document's Part 5 problem.

## 6. Time: four times, three questions

**Four times that must be kept separate [requirement]:**

| Time | Meaning | Example | Contradish now |
|---|---|---|---|
| **Event time** | when the act happened in the world | the owner signed the revocation on 3 March | partly: acts carry signer-stated times (EXCHANGE.md: "times are given by the signer") |
| **Effective time** | from when the act is meant to take effect, possibly earlier or later than its event time | revocation effective from 1 March (backdated), or from 15 March (scheduled) | met for policy updates (`effective`, `expires`, TIME.md); **absent for authority/1 revocations** (untimed: `authority.py`, line 113) |
| **Recording time** | when the act entered the register | appended on 4 March | implicit in the chain position and seals; not used in evaluation |
| **Verification time** | when someone checks | an auditor checks on 1 June | `--at` in org_check (default now); `today` in situations |

**Three questions that must be answered separately [requirement]:**
1. **Historical authorization.** Was the act at time t authorized, given what was effective and recorded by t?
2. **Present permission.** May the act be done now?
3. **Retroactive invalidation.** Does a later act with an earlier effective time change the answer to question 1?
   If so, who had standing to make it retroactive, and who bears the consequences of reliance in between?

**What Contradish does now [known].**
- Revocation in authority/1 has no time, so it answers question 3 "yes, always" without anyone deciding that.
- org_check checks against the current document by default, which answers question 2 in place of question 1.
- Policy updates do have effective times (TIME.md). The gap is specific to authority statements and the organization
  protocol.

**Precedents that already separate these:**
- **Bitemporal databases:** valid time against transaction time
  ([Snodgrass and Ahn 1985](https://doi.org/10.1145/971699.318921);
  [Jensen and Snodgrass 1999](https://doi.org/10.1109/69.755613); both not read in full). These are effective time
  and recording time. Verification time is the "as of" query.
- **X.509 revocation:** a revocation date (recording) and an invalidity date (the date from which validity is
  doubted, which may be earlier). This is from IETF RFC 5280, by general knowledge, not checked here.
- Trusted timestamps (RFC 3161) and long-term validation fix when a signature was made relative to a revocation
  (same caveat).
- **Law:** void from the start (*ex tunc*) against voidable from now (*ex nunc*), and the protection of good-faith
  reliance (general knowledge).

**Present equivalence does not guarantee future equivalence [math].**
- Two registers can decide every current case identically while differing in who may revise them.
- After one owner's revision, they decide differently.
- So equivalence of current decisions is not equivalence of institutions. The revision structure is part of what
  must be compared: owners, quorum, procedure, classification authority.
- DRIFT.md shows the single-register form: an authorization's meaning changes while its text does not, because what
  it refers to has another owner.
- The requirement: any claim that two policies, registers or classifications are "equivalent" must say whether it
  means current decisions only, or decisions under every revision their owners could make.

## 7. Comparison with established work

| Field | What it already provides | What remains for Contradish |
|---|---|---|
| **Speech-act theory** (Austin 1962; [Searle 1969](https://doi.org/10.1017/cbo9781139173438) (not read in full)) | performatives and their felicity conditions; already used in FELICITY.md | none conceptually; classification of foreign acts is uptake by another institution |
| **Institutional facts** (Searle 1995, from general knowledge: "X counts as Y in context C") | classification *is* the application of a constitutive rule; "in C" makes it context-relative | the requirement that each context's counts-as be attributed to whoever holds authority in that context |
| **Legal conceptions** ([Hohfeld 1913](https://doi.org/10.2307/785533) (not read in full)) | power, right, privilege and immunity as distinct positions; holding one does not imply another | the per-pair witness structure in section 1 is this, applied |
| **Rule of recognition** (Hart 1961, from general knowledge) | what counts as law in a system is fixed by that system's own secondary rules | classification authority as an institution's own secondary rule |
| **Characterization in conflict of laws** ([Robertson 1940](https://doi.org/10.2307/1117373) (not read in full)) | the forum classifies a foreign legal relationship under its own categories for its own purposes, without redefining it in the foreign system | this is section 3's rule 2, long established in law |
| **Ontology alignment** ([Euzenat and Shvaiko 2013](https://doi.org/10.1007/978-3-642-38721-0) (not read in full)); identity links ([Halpin and Hayes 2010](https://openalex.org/W1555453389) (not read in full)) | correspondences between schemes, with confidence and relation types; the danger of treating near-equivalence as identity | correspondences carry confidence, not standing: who may assert them for which decisions |
| **Semantic interoperability** (for example HL7 FHIR concept maps, by general knowledge) | attributed, versioned mappings between code systems, with equivalence grades | the same, with authority and revocation |
| **Legal interpretation and reasoning** ([Sartor 2005](https://openalex.org/W638193699) (not read in full)) | interpretation as defeasible, attributed argument | none; supports treating interpretations as attributed, not facts |
| **Computational contracts** ([Szabo 1997](https://doi.org/10.5210/fm.v2i9.548); [Governatori 2005](https://doi.org/10.1142/s0218843005001092); [Catala 2021](https://doi.org/10.1145/3473582); all not read in full) | executable obligations and permissions; contract logics with defeasibility | the classification step that maps the world into the contract's terms is outside them too |
| **Policy compilation** (XACML; Cedar, OPA; project notes on AutoCedar and nl2spec) | analyzable decisions over typed attributes; ambiguity-aware translation | attribute values arrive typed; who typed them is not represented |

**Verdict.** The distinctions in sections 1 to 6 are established:
- performatives;
- institutional facts;
- Hohfeldian positions;
- characterization;
- bitemporality;
- revocation dates.

The engineering gap is that Contradish does not yet represent classification as an attributed act, or revocation with
its times. The comparison supports describing the eventual design as applying these established distinctions to
agent records. It does not support claiming them as new.

## 8. Requirements

| ID | Requirement | Status in Contradish |
|---|---|---|
| K1 | Represent the five authorities separately; holding one is never treated as holding another | epistemic and constitutive met (FIT); executive met (authority/1); interpretive and classificatory **open** |
| K2 | "The act happened" rests only on an epistemic record, never on the existence of authority to do it | **met** in org_check (signed and, if required, logged); to be stated as a general rule |
| K3 | A predicted act or classification enters the record only as an attributed prediction | consistent with nonsub behaviour and project notes; **not a typed object** |
| K4 | Preserve the event, the issuer's classification, attributed interpretations, schemes, classification authority, classifications, policy versions and revisions as distinct objects | **open** for every object except the event and policy versions |
| K5 | A receiver's classification never alters the original act, and has effect only in the receiver's decisions | **open** (no classification object) |
| K6 | Mappings between schemes are attributed, versioned and revocable | **open** |
| K7 | Escalate only classification disagreements that change a decision on a declared shared object | **open**; the necessary-questions theorem (ASK.md) already gives the criterion for formalized decisions |
| K8 | Downstream guarantees state the classification they relied on, and report whether the decision is robust across admissible classifications | **open** |
| T1 | Keep event, effective, recording and verification time separate for every authority statement | met for policy updates; **open** for authority/1 revocations and org/1 |
| T2 | Answer historical authorization, present permission and retroactive invalidation as separate questions | **open** |
| T3 | Retroactive effect requires standing to make it retroactive, and is recorded as such | **open** |
| T4 | Equivalence claims say whether they include the revision structure | **open**; DRIFT.md covers the single-register case |

**Counsel.** K4 to K8 and T1 to T3 change how authority is evaluated. They are listed here as requirements only.

## 9. What remains unresolved

1. **The admissible set.** Robustness across admissible classifications (K8) requires knowing which classifications
   are admissible. Who declares that set, and how a novel act outside every scheme is handled, is open. That case is
   the classificatory equivalent of the ladder's "unexplained" rung.
2. **Shared objects.** Which consequences make a classification disagreement shared (section 4) must be declared per
   relationship. How that declaration is itself agreed between institutions is a constitutive question with no
   general answer.
3. **Reliance between recording and verification.** When a backdated revocation arrives, who bears the
   consequences of reliance on the earlier state? That is a substantive question each institution's law answers
   differently (good-faith reliance, estoppel). Contradish can record the times and standing. It cannot decide the
   answer.

None of these calls for a new theoretical thread. They are design questions for counsel and the institutions
concerned.

Sources (not web results):
- Repository files read at local commit 0e22540:
  - docs/FELICITY.md (lines 1 to 30), docs/DRIFT.md (lines 1 to 25), docs/TIME.md (lines 1 to 60), docs/LADDER.md,
    docs/ASK.md, docs/AUTHORITY.md, docs/ORG.md, docs/EXCHANGE.md, docs/INTEROP.md;
  - `contradish/authority.py` (line 113); AGENTS.md.
- Project docs, by search: nonsub result, predicted approval, authority architectures, discovering and becoming.
- The confidential requirements and consolidation documents.

Coverage:
- All literature is marked "not read in full".
- Searle 1995, Hart 1961 and Austin 1962 are cited without links: OpenAlex had no reliable record (Searle 1995), or
  only a review (Hart) or a reprint (Austin).
- RFC 5280, RFC 3161, HL7 FHIR concept maps, OPA and Cedar are described from general knowledge and were not checked
  in this session.
