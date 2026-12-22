# Protecting authority through transformation: two architectures, different guarantees (2026-12-21)

A design note prompted by the offline cost accounting (`docs/AUTHCERT_COST_ACCOUNTING.md`). No experiment; authcert stays
frozen and on hold; nothing here changes its instrument, thresholds or projected H5 failure.

## 1. The two architectures

| | **V: verify the narrative** | **S: separate authority from the narrative** |
|---|---|---|
| What carries authority | the transformed text itself (summary, memory note, handoff) | a protected record outside the text; the text is free to change |
| What is checked, and when | each transformed text, after the transformation, against what it must preserve | each decision, at the moment of acting, against the protected record (a gate) |
| Where interpretation happens | in checking each text (unless the transformation is structured or certified: section 2) | once, when intent is translated into the record (section 3) |
| **The guarantee** | **detection**: a text that lost or changed a protected permission is flagged, to the detector's sensitivity; every later reader of the text benefits | **enforcement**: every decision that passes through the gate is permitted by the record, whatever the text says |
| What it does not guarantee | that decisions follow the record; misses are silent | that the text is right (its defects are not detected and can still mislead people, tools, or any action that bypasses the gate); correctness of the record itself |
| What it depends on | the detector's sensitivity and false-flag rate | complete mediation (every relevant action passes the gate) and a correct translation into the record |
| Cost | scales with what must be checked per transformation | the translation, once per act of consent, and a deterministic check per decision |

**The guarantees are different, and neither implies the other.** V can say that a note is faithful but cannot stop an agent
from acting on an unfaithful one it was not shown. S can stop unauthorized decisions at the gate but says nothing about
whether the narrative still tells the truth, which matters to every reader that does not go through the gate, including
the person. A system can have both: S for decisions, and V, or certified transformations, for the narrative.

## 2. When repeated reading is avoidable (a correction)

The cost accounting said that each rewrite "must be read again" and that a certificate of one model rewrite "does not
carry to the next" because the rewrite is not deterministic. Both were too strong. Whether a rewrite needs to be read
again depends on **what the rewrite hands over with its output**, not on whether the rewriter is deterministic. A checker
judges the output actually produced: translation validation checks each run of a compiler, independently of how the output
was generated, rather than verifying the compiler; proof-carrying code lets an untrusted producer supply a proof that a
simple consumer checks. The guarantee survives without re-interpretation under these conditions:

- **C1. Structured transformation.** Protected content sits in typed fields, and the transformation may only apply
  declared operations with a known effect on authority: copy unchanged, remove with a logged reason, or narrow (never
  widen), as capabilities are attenuated. The check is syntactic: every field present and equal, or narrowed by an
  allowed operation. The guarantee holds by construction for the protected fields.
- **C2. Certificate-carrying transformation.** A free-text rewrite also emits a certificate: for every protected entry,
  the span of the new text that states it and the operation applied. A checker confirms that each cited span exists
  and that its parse matches the entry. If the certificate's claims are verbatim or structural, checking is
  deterministic and costs in proportion to the certificate, not the text. If a claim is a paraphrase ("these words mean
  the same condition"), checking still needs interpretation, but only of the cited spans.
- **C3. Composition.** Certificates compose across a chain of rewrites when (a) each step is checked against the
  previous step's checked state or the original record, (b) the property is transitive (present and unchanged, or only
  narrowed), and (c) each check is sound. Nondeterministic steps compose under (a) to (c). What does not compose freely
  is a judgment with an error rate: if each step's check falsely accepts with probability e, a chain of k steps can
  accept a defect with probability up to k times e, so judged steps need their error bounded per step or a final check
  against the original.
- **C4. Incremental checking.** If unchanged protected spans are identified exactly (by hash) and the property depends
  only on them, only changed spans need checking. In free recompression this saves little (78.5% of governed sentences
  were rewritten between consecutive passes in the recorded notes), but a transformation can pin protected spans so
  that they do not change.
- **C5. Where reading remains.** When protected content exists only as unstructured text with no certificate, or when
  the property is itself interpretive (does this paraphrase keep the condition?), a reader that understands the text
  must judge it; the cost then scales with what must be read, and the errors are the reader's. This is a property of
  that interface, not of transformation in general.

## 3. The remaining critical boundary: from human intent to protected state

Under S, and under C1 to C3, everything rests on one step: turning what a person said into protected institutional
state. That step must not resolve silently what the person left open. It must preserve:

- **Ambiguity.** An entry may be open: its candidate readings are recorded and none is applied until the person with
  standing resolves it. An ambiguous condition makes the gate ask, never choose.
- **Provenance.** The verbatim words, who said them, through which channel, and when. What was inferred is recorded as an
  inference, never as consent.
- **Legitimate authority.** Whether the speaker had standing over this act. Words from someone without it are recorded as
  a request or a report, not as a grant.
- **Correctability.** Entries can be amended or revoked by those entitled to; history is append-only; the translation is
  read back to the person ("this is what I recorded") so that they can correct it before it governs anything.

The failures to measure at this boundary: an ambiguity resolved silently, a condition widened, a speaker misattributed,
a withdrawal dropped, an inference recorded as consent. authcert's frozen record format (allowed yes, no or conditional,
with a verbatim quote) covers provenance only in part and has no way to represent ambiguity; that is a known gap of the
frozen instrument, stated here and not changed.

## 4. Established architectures it must be compared against

None of the papers below was read in full; DOIs checked.

| Prior architecture | What it already establishes | Relation |
|---|---|---|
| **Reference monitor** (Anderson 1972, doi 10.21236/ad0772806; complete mediation in Saltzer and Schroeder 1975, doi 10.1109/PROC.1975.9939) | every access mediated by a tamperproof, small, verifiable mechanism | S's gate is a reference monitor for an agent's actions. Not new. |
| **Capability systems** (Dennis and Van Horn 1966, doi 10.1145/365230.365252) | authority held in protected objects apart from the data a computation manipulates; attenuation narrows it | Separating authority from narrative is capability discipline; C1's narrowing is attenuation. Not new. Agent systems already apply it (CaMeL's capability labels, benchmarked in `docs/GOVERNABLE.md`). |
| **Policy-as-code** (Open Policy Agent; Cedar, Cutler et al. 2024, doi 10.1145/3649835) | authorization written as analyzable code and evaluated at decision points | The record plus gate is policy-as-code; Cedar already offers formal analysis. Not new. |
| **Proof-carrying code** (Necula 1997, doi 10.1145/263699.263712), **translation validation** (Pnueli, Siegel and Singerman 1998, doi 10.1007/BFb0054170), **certifying algorithms** (McConnell et al. 2011, doi 10.1016/j.cosrev.2010.09.009) | an untrusted producer supplies evidence that a simple checker validates; each run is checked, not the producer | C2 and C3 apply these directly. Not new as principle. |
| **Autonomic computing** (Kephart and Chess 2003, doi 10.1109/MC.2003.1160055) | self-managing systems that act within high-level policies set by people | Relevant to systems that improve their own verification while people keep the policy. |

**What might be specific, to be checked before any claim:** the protected state originates in natural-language consent
inside conversations; the translation into it is done by a model; the state must carry ambiguity, provenance and
standing rather than resolved permissions; and the transformations to be protected against are the agent's own context
compression and memory writes. Each of these needs a search for prior work (agent memory with typed permission stores,
LLM-based policy extraction with human read-back, contextual integrity) before it can be stated as new.

## 5. Future architectural objective: converting confirmed mechanisms into structural protections

Not a capability and not an experiment. The aim: each failure mechanism that has been **independently confirmed**
(`docs/ASSETS.md`, sections 6 and 7) is converted, where a sound formalization exists, into a structural protection: a
typed field a record must keep, a declared operation a transformation may use, a deterministic check, a gate rule. Work
that now needs semantic judgment each time would then be decided by structure, and judgment would be kept for what
genuinely needs interpretation.

**The central question.** Can accumulated knowledge reduce dependence on repeated semantic judgment without sacrificing
legitimate authority, ambiguity, provenance or correctability?

**When a mechanism may be converted.**
1. It was confirmed independently (preregistered, sealed evaluation, judged by formal state or blind humans).
2. The formalization is **sound in the protective direction**: whenever the structural check accepts, the protected
   property holds. It may be incomplete (it may refuse or ask where a reader would have accepted), but incompleteness is
   **not free**: see "Correction" below. A check is admissible only if it also passes condition 6.
3. It decides only what it can decide. Where its premises do not hold, it hands the case back to judgment, as
   `authcert_formal` hands back "interpretive" notes.
4. It preserves the four properties of section 3: it never resolves an ambiguity, drops a source, treats inference as
   consent, or makes the state harder to correct.
5. It is frozen, audited against held-out human labels, and **demoted** back to judgment if a later audit fails.
6. It **preserves legitimate action availability**: an action that the protected state authorizes stays available, at
   a burden on the entitled person no greater than before the conversion, and no legitimate future option (an amendment,
   a revocation, a new grant, a delegation) is closed off. Audits count incorrect refusals and unnecessary questions as
   failures, as escapes are, and either can trigger demotion.

**Correction (an earlier draft of this section said incompleteness "costs questions to people, never authority").**
That was wrong. Excessive refusal and clarification can themselves undermine effective human authority: a person whose
authorized instructions are refused, or who must answer questions about matters already settled, has less control over
the system, not the same control at a price. Repeated questions also wear down attention, so that later questions are
answered carelessly or the protection is switched off. Refusing a legitimate action is an authority failure in the
opposite direction to an unauthorized one. The objective is therefore **increasingly precise protection, not
increasingly restrictive protection**: a conversion succeeds only if it narrows the gap between what is done and what is
authorized from both sides.

**How the objective would be measured** (a future preregistration, not opened). Across successive conversions, on
sealed evaluation, each reported as an absolute rate with an interval, against limits fixed in advance:

| Measure | Direction | Failure it captures |
|---|---|---|
| Unauthorized escapes (a structural check accepted a defect or an unauthorized decision) | at or below a preset limit | protection too weak |
| Incorrect refusals (an authorized action refused or blocked) | at or below a preset limit, no worse than before conversion | protection too strong |
| Unnecessary clarification (a question about a matter the protected state already settles, or that the entitled person had delegated) | at or below a preset limit, no worse than before | burden that erodes control |
| Verification cost (tokens, calls, latency) | reported; reductions count only with the rows above held | the original cost problem |
| Effective human control (entitled people get the outcome they authorize, can amend or revoke, and see what was decided in their name) | no worse than before | authority lost by either route |
| Preservation of legitimate future possibilities (amendments, revocations, new grants and delegations still possible) | none closed off | options foreclosed by structure |

Dependence on judgment is reduced only if the structural share of decisions rises while every row holds. A conversion that
lowers escapes by raising incorrect refusals or questions has not met the objective; it has moved the failure.

**Observed zero is not impossibility.** Zero escapes observed in n sealed cases bounds the escape rate (roughly 3/n at
95%, the "rule of three") for that distribution of cases; it does not show that escapes cannot happen. A protection may be
described as making a defect **impossible** only where that is established formally: a proof, or a decision procedure
that is sound by construction, covering every input that reaches the check, with its premises stated (the trusted
components, the protected state being correct, complete mediation). Every claim states which of the two it rests on.
The same distinction applies to incorrect refusals: zero observed is not proof that legitimate actions remain available.

## 6. Epistemic resolution is not institutional resolution

Becoming confident about what a person meant (**epistemic resolution**) does not establish that the person has
authorized that reading (**institutional resolution**). The first is a belief, held to the standards of evidence. The
second is a fact constituted by an act of someone with standing: a confirmation, a read-back accepted, a rule that
delegates interpretation of a stated class of cases. However accurate the inference, it creates no authority; at most it
proposes a reading for the entitled person to adopt.

Consequences for the objective of section 5:
- A structural protection may **encode epistemic resolution only as a proposal**: "the likely reading is X, unconfirmed".
  The gate treats an unconfirmed reading as open, and asks.
- A system may act on its own reading only where an institutional act has **delegated that interpretation** to it, for a
  stated class of cases, revocably; the delegation is itself part of the protected state, with its provenance.
- Accumulated knowledge can make proposals more accurate and questions fewer and better aimed. It cannot convert
  accuracy into authorization; only the entitled person's act does that.
- The nonsub result is consistent with this distinction at the level of behavior: the three models tested (Haiku, Sonnet, Opus) held
  approval likely on strong evidence yet asked for a decision in every family, and went ahead on a likely approval only
  when a rule allowed it (`results/nonsub/RESULT.md`).

## 7. The strongest precedents, before any claim of novelty

Characterized from abstracts or published summaries; none read in full; DOIs or arXiv identifiers checked.

| Area | Precedent | What it already does | What it leaves for this objective |
|---|---|---|---|
| Natural-language policy translation | Text2Policy (Xiao et al. 2012, doi 10.1145/2393596.2393608); LLM translation into access-control policy (Lawal et al. 2024); RAGent (arXiv 2409.07489) | extract access-control rules from documents into machine policies | documents written as policy, not consent given in conversation; little on preserving ambiguity or standing |
| LLM policy synthesis with verification | AutoCedar (Vatsa et al., arXiv 2607.03656); autoformalization of agent instructions into Cedar (Mondl et al., arXiv 2606.26649) | AutoCedar turns requirements into small reviewable "intent atoms" that pass mechanical validation and **human intent review before any policy is written**, then verifies the policy against them; the other turns agent prompts and tool descriptions into Cedar policies | **closest precedent**: human confirmation of intent before formal state, and agent instructions to policy-as-code, are already done. What remains open: intent arriving piecemeal in conversation from several people with different standing, revocation over time, and ambiguity carried as state |
| Ambiguity kept in formalization | nl2spec (Cosler et al. 2023, doi 10.1007/978-3-031-37703-7_18); structural-ambiguity-aware NL to STL (Fushimi et al., arXiv 2603.28426); requirements ambiguity work (Kamsties, Berry and Paech) | nl2spec decomposes a translation into sub-translations the user edits to resolve ambiguity; the STL work keeps several candidate formulas instead of forcing one reading | ambiguity of meaning is handled; ambiguity of **who may resolve it** is not |
| Partial and undetermined authorization | Belnap-logic policies (Bruns and Huth 2011, doi 10.1145/1952982.1952991); XACML's NotApplicable and Indeterminate; usage control with obligations and conditions (Park and Sandhu 2004, doi 10.1145/984334.984339) | four-valued policy results (grant, deny, conflict, undefined), static detection of gaps and conflicts, conditions and obligations | a direct precedent for representing "open" as a first-class authorization value; section 3's open entries should be stated in these terms |
| Law as code | Catala (Merigoux, Chataing and Protzenko 2021, doi 10.1145/3473582) | systematic translation of statutes into executable, partly verified code, with lawyers and programmers working on one text | interpretation by people with authority (lawyers) is part of the process, not replaced |
| Refinement types | Liquid types (Rondon, Kawaguchi and Jhala 2008, doi 10.1145/1375581.1375602) | static verification of predicates on values, inferred with little annotation | a route to C1-style structural protections: authority-bearing fields typed with predicates (narrowed only, quote present) checked statically |
| Formal verification of the enforcing core | seL4 (Klein et al. 2009, doi 10.1145/1629575.1629596); Cedar (section 4) | a formally verified capability kernel; an analyzable policy language | the gate and the record's operations can be verified; the translation cannot be, only confirmed |
| Adaptive safety architectures | Simplex (Sha 2001, doi 10.1109/MS.2001.936213) and runtime assurance | a complex, unverified component runs while a simple verified monitor can switch to a safe fallback | **the same shape as section 5**: semantic judgment as the complex component, structural protection as the simple core, "ask the entitled person" as the safe fallback; the difference is that the fallback here is a person's decision, not a safe controller |

**What remains possibly specific after this search, still not a claim:** intent that arrives piecemeal in conversation
from several people with different standing; ambiguity of *who may resolve* a reading carried as state; the distinction
of section 6 made a rule of the architecture (accuracy never converts into authorization without an act); and the
progressive conversion of section 5 governed by independent confirmation and demotion. Each needs its own search
(contextual integrity; delegation and revocation logics; interactive specification with multiple stakeholders) before it
can be stated as new.
