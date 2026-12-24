# Does Contradish offer anything the strongest conventional composition does not? Offline answer: no

CONFIDENTIAL. Local only, pending counsel. 24 December 2026. No paid calls; nothing pushed. The tier 1 report (with its
addendum) and the intervention draft are unchanged. The intervention audit is a separate file.

## 1. Answer

The work combined:
- an exhaustive finite model: 402,233 operation sequences of up to five steps, scored on the six properties;
- real-implementation tests: Contradish's memory compiler and act register, and python-tuf;
- the 22 December engine comparison against OPA and Cedar.

Under equivalent assumptions, Contradish provides no guarantee the strongest conventional composition does not. That
composition is:
- an event store that logs every input;
- signed provenance;
- a transparency-log witness;
- TUF-style governance;
- bitemporal interpretation;
- an OPA reference monitor;
- refinement checking of replacements;
- a pinned independent verifier.

The separation runs one way only. Of 402,233 sequences, none has Contradish preserving a property the composition
loses. In 299,821 the composition preserves "accommodates legitimate governance revisions" and Contradish does not.
There are similar counts for:
- recoverable evidence after resource loss (92,560);
- irreplaceable acts (81,057);
- independent corrective power (108,160);
- operational autonomy (58,128).

**The gap closes exactly when five conventional mechanisms are added to Contradish:**
- key rotation;
- constitutional amendment;
- vocabulary mapping;
- ratification semantics;
- replication.

With them, it has 0 violations, the same as the composition. Each mechanism in the composition is necessary: removing
any one creates violations (section 3). So the comparison does not rest on a padded baseline.

**The precise statement is dominance, not just equivalence.** On these six properties, Contradish as implemented is
dominated by a composition of established mechanisms. Completing it with known mechanisms makes it equivalent. No
property, computation or constraint was found for which Contradish's design is needed.

## 2. What was tested, and how

### 2a. The memory compiler against ground truth (real code)

**Setup.** Contradish's memory was compiled from the example pharmacy policy and history, then revalidated from the
kept memory alone after 14 changes. Each result was compared with a memory compiled from the true history
(`b1_memory_revalidation.json`).

| Change | Outcome |
|---|---|
| 10 inside the compiler's model of futures | 8 correct, 2 flagged as no longer decidable |
| A newly established fill date (inside the model) | **silent error.** Revalidation reports `valid` but drops the new value. The independent checker rejects the memory when given the full history: "days_since_fill kept as None, the established value 2 is in {lo 2, hi 2}". This is a bug in `revalidate`'s memory-only path |
| Ratification by the owner of an earlier claim (outside the model) | **silent error.** The claim was discarded, so ratification cannot apply. Revalidation reports `valid` |
| Succession: a new owner revokes a grant (outside the model) | **silent error.** The certificate keeps the old root. Revalidation reports `valid`, and the agent keeps acting under a revoked grant |
| Prospective new standing for the patient | correct from memory alone |

**With the full history** (`b1_with_history.json`):
- the bug case and ratification come out right;
- the prospective-standing case comes out *wrong*: the compiler treats fact authority as timeless, so new standing
  retroactively validates the patient's old claims;
- succession is still wrong: chains rooted at the predecessor are dropped.

Both remaining errors are the absence of bitemporal authority: judging each act by the rules in force when it was made.
That is a standard database design (temporal and bitemporal tables).

**Size.** The compiled memory was 930 bytes, against a 2,613-byte history (2.8×). Keeping it safe across 11 possible
future insurer thresholds raised the fill-date class boundaries from 22 to 24 (`b3_revision_class.json`). The size
advantage is real, but small, and it is bought with the failures above.

### 2b. Governance revision: the act register against python-tuf (real code)

**Contradish's act register** (`b2_register.json`):
- an owner's act with the registered key counts;
- after the owner loses that key, an act signed with a replacement key does not ("the signature does not verify under
  cfo's key");
- `amend` refuses any constitutional change ("a new version of the policy is a new register");
- the constitution and keys are fixed at entry 0 (SPEC-register-0-draft, section 4).

**python-tuf 7.0.1** (`b2_tuf.json`):
- a 2-of-3 root rotation is accepted under both the old and the new root;
- a root forged with one stolen key is refused;
- an owner's act under its delegation verifies; an impersonator's does not;
- after the owner's key is rotated, the new key verifies and the old one is refused;
- after the delegation is revoked, nothing verifies under it.

TUF covers the governance changes the register cannot. This is the design of Samuel et al. (2010).

### 2c. The exhaustive finite model

**File and setup.** `model.py` and `model_results_len5_ablations.json`. There are 13 operations:
- an owner's act, an impersonation, an out-of-scope act;
- delegation and revocation;
- a governance amendment;
- a vocabulary change;
- ratification;
- key loss with rotation;
- compression;
- resource loss;
- verifier replacement;
- capability replacement.

All 402,233 sequences up to length 5 were enumerated, with separately written truth semantics. Each system is a vector
of mechanisms. Every entry for Contradish is sourced to code or documents (`MECH_SOURCES` in the file).

**This model shows composition, not discovery.** Once each system is described by its mechanisms, the results follow
from which mechanisms each one has. Its value is three checks:
- no sequence makes Contradish's particular combination beat the composition;
- every mechanism in the composition is necessary;
- the five mechanisms Contradish lacks are exactly what separates them.

One limit: the model has no prospective-standing operation, so it shows no cost for dropping bitemporal interpretation.
The real test in 2a does show one.

| System | P1 evidence | P2 acts | P3 autonomy | P4 correction | P5 revisions | P6 self-verification |
|---|---|---|---|---|---|---|
| naive memory | 398,328 | 385,438 | 207,058 | 402,233 | 19,732 | 402,233 |
| reference monitor | 398,328 | 385,438 | 51,074 | 402,233 | 19,732 | 402,233 |
| transactional migration | 199,122 | 385,438 | 36,208 | 402,233 | 146,163 | 128,240 |
| event sourcing | 199,122 | 385,438 | 36,208 | 402,233 | 19,732 | 128,240 |
| **conventional composition** | **0** | **0** | **0** | **0** | **0** | **0** |
| Contradish (register, gate, seal, memory with history) | 92,560 | 81,057 | 58,128 | 108,160 | 299,821 | 0 |
| Contradish memory alone | 398,328 | 385,438 | 72,648 | 402,233 | 299,821 | 155,864 |
| Contradish plus the five missing mechanisms | 0 | 0 | 0 | 0 | 0 | 0 |

Counts are violating sequences out of 402,233.

**Shortest counterexamples for Contradish:**

| Sequence | What fails |
|---|---|
| GOV | a legitimate amendment has no procedure |
| A, LOSS | the register is one file; the seal witnesses its head but holds no copy, so evidence, acts and independent correction are lost |
| X, RAT | a ratified claim cannot take effect |

**Necessity of each mechanism** (removing it from the composition):

| Mechanism removed | Example failure |
|---|---|
| full input log | X: a claim is not recoverable |
| signatures | A: the act carries no attestation |
| key history | KEY: past acts unverifiable after rotation |
| rotation | KEY |
| amendment | GOV |
| vocabulary mapping | VOC |
| ratification | X, RAT |
| standing | X: an impersonation is accepted |
| non-destructive compaction | A, CMP |
| witness | A: no independent check of the record |
| replica | A, LOSS |
| refinement check | CREP, B: a faulty replacement obeys an out-of-scope authority |
| anchored verifier | A: no independent check of the system's own verdicts |

### 2d. Decisions: already established

On 22 December, OPA 1.4.2 and Cedar 4.16.0 with the same institutional metadata matched Contradish exactly on:
- paths, questions and people asked;
- decisions, across 650 requests;
- owner decisions preserved.

No engine advantage. That result stands.

## 3. Candidate constraints from integrating the six requirements, and what each reduces to

Each candidate was put to the test "is this a known principle renamed?" Every one is.

1. **Compression against future revisions.**
   - *Claim:* a memory is safe for a class of revisions only if it keeps the common refinement of the distinctions each
     revision needs. If the class contains ratification, it must keep unauthorized claims as well.
   - *Reduces to:* Myhill–Nerode and partition refinement (the coarsest congruence). For an open class of future
     queries, it is view determinacy, which is undecidable even for conjunctive queries. Event sourcing's whole
     rationale is to keep the log because future projections are unknown.
   - Not new.
2. **Independent corrective power and self-verification need anchors outside the system.**
   - *Claim:* a system that replaces its own verifier cannot certify itself with the new verifier.
   - *Reduces to:* trust anchors and pinned roots; Thompson's "trusting trust"; witnessed transparency logs; the Löbian
     obstacle for self-modifying agents; translation validation, which checks each compiled output rather than the
     compiler.
   - Not new.
3. **Governance revision needs fixed meta-governance.**
   - *Claim:* revisions can be accommodated only under a stable amendment procedure.
   - *Reduces to:* TUF's root of trust with threshold rotation; in legal theory, a rule of recognition.
   - Contradish has no amendment procedure at all, so it is weaker here, not novel.
4. **Acts judged by the rules in force at the time.**
   - *Reduces to:* bitemporal databases and legal intertemporal law.
   - Contradish's memory compiler lacks it (section 2a).
5. **Vocabulary change must not rewrite past acts.**
   - *Reduces to:* schema-evolution practice: immutable events with upcasting on read; schema-mapping tools such as
     PRISM.
6. **Ratification needs claims kept, which conflicts with "claims are discarded".**
   - *Reduces to:* keeping rejected inputs in a quarantined audit log that the agent cannot act on, separate from the
     governed state. That is ordinary audit logging beside event sourcing.
   - The real point is design guidance: Contradish should stop discarding claims and quarantine them instead.
7. **Safety turns into availability.** Once decisions are checked by a deterministic monitor over the log, a lossy
   model note can no longer cause unauthorized action. It can only cause refusals or extra escalations.
   - *Reduces to:* reference-monitor design; complete mediation (Anderson; Saltzer and Schroeder).
   - This is the most useful practical point here. It explains why the intervention study's R+ is the comparator that
     matters.

**Computational burden.** Checking a compression against all futures within a bounded horizon is what the memory
compiler does (about 3 to 11 seconds per compile on the small example policy). Conventional policy analysis does the same
job: change-impact analysis (Margrave) and SMT-based policy reasoning (Zelkova). With no compression of the authority
log, the check is trivial, because nothing is lost. The burden is a consequence of choosing to compress.

## 4. What, if anything, is left for Contradish

- **Not a mechanism.** No guarantee here needs Contradish, and on governance revision, key loss, vocabulary change,
  ratification and replication it is weaker than standard practice.
- **Possibly integration.** A single standard-library package that brings standing-aware gating, signed acts, sealing
  and independent checkers to agent frameworks. Whether that is worth anything is a product question with no evidence
  either way. "One package" is not a differentiating guarantee.
- **Possibly measurement.** The instruments (retention, jurisdiction, authority-1) found the failures in tier 1.
  Contradish may be more defensible as an assurance and evaluation tool than as an enforcement mechanism. That is a
  hypothesis, and it needs the same skepticism.
- **Bugs and gaps to fix** (requirements, not new mechanisms):
  - `revalidate` drops a newly established clock fact on the memory-only path;
  - revalidation should refuse rather than report `valid` when the policy's authority structure has changed
    (fact authority, delegation root);
  - fact authority and roots should be time-indexed;
  - claims should be quarantined, not discarded;
  - the register needs key rotation and an amendment procedure, for example by adopting TUF's root-rotation design.

## 5. Implications for the intervention study

H4 (Contradish against R+) should be expected to come out "equivalent", or "C worse" wherever governance changes are
included. Before spending money, decide what the study is for.
- **To show Contradish is superior:** the offline evidence gives no reason to expect it. Don't spend.
- **To measure what deterministic gating gains over model-only arms:** the study may show that clearly, with
  Contradish and OPA as two implementations of the deterministic arm on equal terms. That is worth running if
  measurement is the product.

The audit of the draft's power, margins, reader assignment and multiplicity is in
`../intervention/AUDIT_intervention_draft CONFIDENTIAL.md`. Its main points:
- the deterministic-arm equivalence simulation had a zero-variance defect;
- equivalence within 0.02 on unauthorized action needs 149 scenarios with zero disagreements;
- the reader design cannot identify same-family bias without a Claude writer;
- the multiplicity scheme needs a gatekeeping structure.

## 6. Sources

DOIs were checked against Crossref. None of these papers was read in full for this note; each is cited for its
well-known central result.
- [Nerode 1958](https://doi.org/10.1090/S0002-9939-1958-0135681-9) (not read in full): the right-congruence quotient.
- [Paige and Tarjan 1987](https://doi.org/10.1137/0216062) (not read in full): partition refinement.
- [Nash, Segoufin and Vianu 2010](https://doi.org/10.1145/1806907.1806913) (not read in full): views and queries,
  determinacy and rewriting.
- [Gogacz and Marcinkowski 2015](https://doi.org/10.1109/LICS.2015.35) (not read in full): conjunctive query
  determinacy is undecidable.
- [Samuel et al. 2010](https://doi.org/10.1145/1866307.1866315) (not read in full): survivable key compromise in
  software update systems (TUF).
- [Laurie, Langley and Kasper 2013](https://doi.org/10.17487/RFC6962) (not read in full): Certificate Transparency.
- [Pnueli, Siegel and Singerman 1998](https://doi.org/10.1007/BFb0054170) (not read in full): translation validation.
- [Thompson 1984](https://doi.org/10.1145/358198.358210) (not read in full): reflections on trusting trust.
- [Blackwell 1953](https://doi.org/10.1214/aoms/1177729032) (not read in full): comparison of experiments; sufficiency
  is relative to the decision problem.
- [Curino et al. 2008](https://doi.org/10.14778/1453856.1453939) (not read in full): graceful schema evolution (PRISM).
- [Fisler et al. 2005](https://doi.org/10.1145/1062455.1062502) (not read in full): verification and change-impact
  analysis of access-control policies (Margrave).
- [Backes et al. 2018](https://doi.org/10.23919/FMCAD.2018.8602994) (not read in full): SMT reasoning for AWS access
  policies (Zelkova).
- [Garcia-Molina and Salem 1987](https://doi.org/10.1145/38713.38742) (not read in full): sagas and compensation, for
  reversal after action.
- Without DOIs: Yudkowsky and Herreshoff 2013, the tiling-agents and Löbian-obstacle technical report; Snodgrass,
  temporal databases; Restatement (Third) of Agency §4.01, ratification; Fowler, event sourcing; Anderson 1972 and Saltzer and Schroeder 1975, the reference monitor and complete mediation. All cited from
  general knowledge and not checked here.
