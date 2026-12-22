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
