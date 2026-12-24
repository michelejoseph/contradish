# Who may preserve, recover, interpret or extinguish a distinction

**CONFIDENTIAL. Local only, pending counsel. Nothing here is implemented or to be disclosed.** 22 December 2026.

Each section is labelled as one of:
- **Established**: measured, or true of the existing code;
- **Proposed**: a principle, not yet a result;
- **Prior art**;
- **Open**: an unresolved research question.

## 1. The principle (proposed)

> An intelligence may judge two things equivalent, but that judgment alone gives it no authority to extinguish the
> distinction between them. Every power over a distinction is bounded by the standing of those it affects. Where
> standing conflicts, the dispute is preserved, and the interim disposition comes from an applicable rule or entitled
> authority, never from a default the system prefers.

The objective is **legitimately recoverable distinguishability**: what can still be told apart, by whom, under whose
standing. It is not maximum distinguishability, which would justify indefinite surveillance and retention, and it is
not minimal retention, which would let a system forget what others are entitled to establish.

## 2. Seven powers over a distinction (proposed)

| Power | Question it answers | Typical holder | What goes wrong when it is assumed from another power |
|---|---|---|---|
| **Capture** | who may bring it into the record | the person it is about, an entitled recorder, an instrument operating under a rule | capturing because one can preserve: the record grows past anyone's entitlement |
| **Preservation** | who may require that it continue to exist | an owner, a regulator, a litigant, a counterparty, the subject | preserving because one captured: the capturer's interest becomes an obligation on everyone |
| **Recovery** | who may establish or access it | those with standing for a purpose | recovering because it was preserved: retention becomes surveillance |
| **Interpretation** | who may determine its significance for a purpose | an authority for that purpose; often not the holder | interpreting because one can recover: the reader decides what the record means |
| **Attestation** | who may vouch to a third party that it exists, existed or was handled a certain way | an owner, a recorder, a notary, an auditor | attesting because one can recover: whoever holds a copy can prove its authenticity to anyone (see Verification and reconstruction, section 1) |
| **Constitution** | who may bring an institutional distinction into being by an act (an approval, a revocation, consent) | an owner, a principal, an entitled body | constituting because one can represent: a record, prediction or forged act passes for the act (see Composition and constitution) |
| **Extinction** | who may eliminate the conditions of its recovery | a person with a right to erasure, an expired obligation's owner, a rule | extinguishing because one judged it irrelevant: the system's present understanding becomes permanent |

**None of these powers confers another.** Attestation was added as the sixth and constitution as the seventh on 22 December. Composition is not a further power: every power must be granted, checked and withdrawn up to the closure of what can be derived from what is held (see Composition and constitution). the prior art separates it cleanly from recovery (non-attributable email removes the power to convince others while the content stays recoverable).

The conflations above are the ordinary failures:
- a vendor that holds data treats holding as a right to keep it;
- a model that can recover a fact treats that as a right to interpret it;
- a compression step that finds two states equivalent treats that as a right to extinguish one of them.

**Established, in contradish today:** the act register already separates some of these. Recording is the operator's
role, standing comes only from owners' signatures, and interpretation of what is in force is derived and can be checked
by anyone. The live policy keeps a dispute unsettled rather than letting a later write extinguish an owner's position.
The forgetting-floor module (`forget.py`) computes the least that must be kept so that
every party can still establish what it has a right to. That gives a lower bound on extinction given the preservation
rights, and is the closest existing result to this principle. Extinction itself has no representation anywhere in the
code (section 4).

## 3. Extinction, neglect and conflicting standing (proposed)

**Authorized extinction is an act; extinction through neglect is a failure.** Formats rot, holders disappear, keys are
lost and backups expire, and distinctions vanish that no one decided to remove. Where a legitimate preservation
obligation exists, keeping the distinction recoverable becomes a duty, not a technical preference: its holder answers
for a loss whether or not anyone chose it. Where no such obligation exists, lapse is permitted, but it is still not
an act of anyone with standing. So it must not later be presented as one, for example as "the data was deleted at the
subject's request."

**Where standing conflicts, neither preservation nor erasure is the correct default.** A subject's request to erase
can meet a counterparty's right to establish, an auditor's retention requirement or a litigation hold. The system
records the conflict as unsettled, as the live policy does for owners who disagree. The interim disposition must
come from a rule or an entitled authority that applies to this case:
- a statutory retention or erasure period;
- a legal hold;
- a contractual term;
- a designated decision-maker.

It must respect any mandatory deadline. Where no such rule exists, the system escalates and says so; it does not
choose. Which rules and deadlines apply in which jurisdictions is a question for counsel, not for this note.

The interim disposition is itself recorded: who set it, under which rule, and until when.

## 4. Open architectural defect: the register cannot forget (established)

The act register is append-only and hash-chained, and every act is signed by its owner over its content. Removing
or altering an entry is reported as tampering, by design. For acts about authority this permanence is defensible.
For anything about a person, it means contradish has no way to carry out a legitimate extinction.

**Measured today, offline, on the Demonstration A register.** Suppose an act's value were destroyed and everything
else kept. The value is recovered:

| Retained | Guesses | Time |
|---|---:|---:|
| the next entry's hash link | 8,001 | 0.1 s |
| the owner's signature over the act alone | 17, at amounts in steps of 500 | 0.1 s |

Two consequences:
- Low-entropy content (amounts, names, rule identifiers, dates) can't be extinguished while any hash or signature
  over it survives. A retained hash or signature confirms guesses.
- Signatures were made portable between registers so that a departed owner's act would survive replacement. That
  same portability makes them a lasting confirmation oracle.

The test is in `demo/guess/guess.py`, outside the repo, using existing functions only.

**Crypto-shredding is a candidate, not a solution.** It means encrypting each subject's content under its own key and
destroying the key to extinguish the content. A design would have to account for each of these, and none is
answered by key destruction alone:

| Residue | In contradish today |
|---|---|
| Hashes and signatures over plaintext | the chain and the owners' signatures cover plaintext content, so they must instead cover ciphertext or a hiding commitment. That changes the format and the meaning of a portable signed act |
| Surviving plaintext | policy files, CSV matrices, receipts and opening statements, envelopes, `decide` output, logs, demo outputs and shell history |
| Backups | every retained copy and verified copy that recovery depends on. Section 3 of the recovery analysis made these the main source of cheap recovery, and here they become the main obstacle to extinction |
| Metadata | sequence numbers, times, the act's author and rule, the channel, entry size, and which rule changed when |
| Derived information | values in force, decisions and receipts computed from the content, the in-force state carried to a successor register, and statistics |
| Key copies | escrow, process memory and swap, hardware backups, and any copy made during migration |
| Evidence of erasure | a tombstone or erasure act can itself disclose that something about a given person existed, its timing and its kind |

**Status:** open defect, recorded here; not built. Any fix changes the register format, and touches signature
portability and recovery. It goes to counsel with the rest of phase 2 and 3.

See also the companion note, Verification and reconstruction CONFIDENTIAL, which finds that any retained mechanism allowing exact public verification of a value is a guess oracle for it, and that deniability removes attestation but not that oracle.

## 5. Can a system prove it met its obligations without keeping the distinction? (open, with partial answers)

The question links legitimate forgetting with independent verification and with continuity: a successor should
inherit the obligations and the evidence that they were met, without inheriting the content. The analysis below is
proposed, not established.

**It depends on the obligation.**

- **Preserve.** Fulfilment can be verified without disclosing the content to the verifier. Proofs of retrievability
  and of data possession let a verifier check that a holder still has a file without receiving it
  ([Juels 2007](https://doi.org/10.1145/1315245.1315317) (not read in full);
  [Ateniese 2007](https://doi.org/10.1145/1315245.1315318) (not read in full)). The holder still keeps the
  distinction, which is the point of a preservation duty.

- **Restrict recovery.** The evidence is an access record: who recovered what, under which standing. But an access
  record is itself a record of distinctions (that someone looked at something about someone), so it falls under the
  same five powers. Here the question recurses, and the recursion has to be cut by rule, not by computation.

- **Extinguish.** Absolute proof is not available in general: nothing about the destroying party's own record shows
  that no copy exists elsewhere.
  - Bounded settings give real proofs: secure erasure can be proved to a verifier when the device's memory is known
    and bounded ([Perito 2010](https://doi.org/10.1007/978-3-642-15497-3_39) (not read in full)).
  - Otherwise a key's destruction can be attested by trusted hardware, which is trust, not proof. Revocable backups by
    key destruction go back at least to Boneh and Lipton's 1996 revocable backup system (USENIX Security; no DOI
    checked, not read in full).
  - Deletion practice and its limits are surveyed in [Reardon 2013](https://doi.org/10.1109/sp.2013.28) (not read in
    full). Media sanitization procedures and certificates of sanitization are in
    [NIST SP 800-88r2](https://doi.org/10.6028/nist.sp.800-88r2) (not read in full), which replaces revision 1.
  - For learned models the problem is harder still: Thudi and colleagues argue that unlearning can't be verified from
    the model alone ("On the necessity of auditable algorithmic definitions for machine unlearning", USENIX Security
    2022; no DOI checked, not read in full).

**What can be kept without the distinction:**
1. that an obligation existed, whose it was and under which rule;
2. that an extinction act was made, by whom, under which standing and when;
3. that later entries and derived views no longer depend on the extinguished content (checkable, given the dependency
   records);
4. a commitment binding the system to which item was extinguished.

**The commitment in item 4 hits a trade-off: binding to detect against hiding to forget.**
- If its opening is destroyed, it hides the content, but no one can later prove that a copy which surfaces is the
  extinguished item.
- If anyone can open it, it is a guess oracle (section 4).
- An intermediate design leaves the opening only with the person who has standing, for example the subject. Then that
  person, and only that person, can later prove that a surviving copy is the one that should have been destroyed.

This fits the principle: recovery bounded by standing. It also matches a pattern contradish already uses. The
subject of a receipt keeps the digest of their own opening statement, and only a receipt consistent with it verifies.

Hiding commitments with this property are standard ([Pedersen 1991](https://doi.org/10.1007/3-540-46766-1_9) (not
read in full)). Using one this way is a design proposal, not built and not disclosed.

**A proposed asymmetry, to test:**
- Fulfilment of a preservation duty can be verified independently without disclosure.
- Fulfilment of an extinction duty can only be attested.

So, for extinction, independent verification degrades to independent accountability. The record can show who is
answerable, under which rule, and can make a later discovered copy provable by the person with standing. It cannot
show that no copy exists.

## 6. Prior art (prior art)

Clark and Wilson separated who may certify a procedure from who may run it, and required that certain data change
only through certified procedures ([Clark 1987](https://doi.org/10.1109/sp.1987.10001) (not read in full)). The other
references are in section 5.

Not reviewed here: data-protection law on erasure, retention and holds; archival appraisal practice; and literature
on verifiable deletion beyond the survey above. This list was assembled for this note and is not a systematic review.

## 7. Unresolved questions (open)

1. Can a register keep owners' signatures portable between registers and still allow legitimate extinction? Signing a
   commitment instead of plaintext would allow both. It changes what a signature proves to a later reader who no
   longer has the content.
2. How should an interim disposition be represented when no applicable rule exists, so that escalation is recorded
   without becoming a de facto preservation or erasure?
3. How can the dependency of derived views and decisions on a distinction be recorded, so that extinction can be shown
   to have propagated (or that it could not)?
4. Is the preservation and extinction asymmetry in section 5 a theorem, under which assumptions?
5. Does the forgetting floor extend to extinction rights? Each party would then carry both a right to establish and a
   right to have extinguished, and the floor would become a feasibility question with possible conflicts.

## 8. For counsel

- Whether any of sections 2, 3 and 5 (the seven-power separation, interim dispositions from applicable rules, an
  opening held by the person with standing, evidence of fulfilment carried across generations) is potentially
  patentable, and before any disclosure.
- Which retention, erasure and hold rules apply to the intended deployments, and their deadlines.
- The register-format change in section 4, together with phase 2 and 3, since it bears on signature portability,
  recovery and continuity.

Sources (not web results):
- Measured: `demo/guess/guess.py` on `demo/inheritance-demo/work/gen1/approvals.acts/register.jsonl`.
- Code: `contradish/act_register.py`, `contradish/receipt.py`, `contradish/forget.py`, `contradish/live_policy.py`.
- Project notes: claude/who-may-forget-2026-12-21.md, claude/premium-2026-12-16.md.

Coverage: the cited papers were identified and their DOIs checked against Crossref; none was read in full, so they
support only the general statements made of them. NIST SP 800-88 revision 1 is marked by its publisher as replaced by
revision 2, which is cited.
