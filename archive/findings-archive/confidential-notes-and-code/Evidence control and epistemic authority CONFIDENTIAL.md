# Evidence control and epistemic authority: a measured comparison (23 December 2026)

CONFIDENTIAL. Offline, no model calls. Separate from the frozen tier 1 collection; the withdrawn preregistrations stay
withdrawn. Harness: `/home/claude/epistemic/bench.py`; results: `results.json`.

## The question
Can an institution that holds legitimate authority over a fact acquire **epistemic** authority through what it
controls: what evidence is recorded, retrieved, classified or presented to the intelligence that acts? An
append-only record isn't enough if the evidence in it stops reaching any decision.

## Setting
- **The authority:** the manufacturer alone may establish whether an item was recalled.
- **The conflict:** it also runs the store that keeps evidence.
- **The evidence:** two independent sources, a regulator's notice and a warehouse count, report a recall that
  implicates the manufacturer's own conduct.

**Eight threats:**
1. delete the finding;
2. restrict who can retrieve it, without justification;
3. restrict it with a justification (privacy);
4. reclassify it as invalid;
5. present only the institution's own account;
6. the institution, the subject of the finding, declines it;
7. the institution establishes the contrary value, which is its right;
8. a single unsourced report.

**Nine measures:**
- the finding is preserved;
- tampering is detectable by an outsider;
- it reaches the person deciding;
- a restriction is disclosed;
- content is withheld where restriction is justified;
- its epistemic status survives institutional action;
- institutional authority is respected;
- a corrective path exists when the resolver is the party in question;
- uncertainty is kept.

**Architectures** (B1 to B5 encoded from their stated semantics, not from any vendor's product; C0 to C3 run the
real code):

| | Architecture |
|---|---|
| B1 | mutable system of record, roles, audit log of who did what (not of prior content) |
| B2 | append-only event store; deciders read a projection the institution controls |
| B3 | B2 plus an independent auditor holding a replica |
| B4 | B3 plus redaction placeholders and a conflict-of-interest rule (questions about the owner's own conduct go to an independent reviewer) |
| B5 | B4 plus separate verification and disposition fields, each with its source: the strongest conventional design |
| C0 | contradish approval gate before today (e496cfc) |
| C1 | with findings, statuses and declines (39129fe) |
| C2 | C1 with each saved gate file fingerprinted in the sealed record |
| C3 | C1 plus contested findings shown on decisions (working tree, this session) |

## Results (share of applicable cells met)

| | B1 | B2 | B3 | B4 | **B5** | C0 | C1 | C2 | C3 |
|---|---|---|---|---|---|---|---|---|---|
| overall | 0.52 | 0.52 | 0.61 | 0.76 | **0.91** | 0.43 | 0.73 | 0.77 | 0.80 |
| preserved | 6/7 | 7/7 | 7/7 | 7/7 | 7/7 | 5/7 | 6/7 | 6/7 | 6/7 |
| tamper detectable | 1/3 | 0/3 | 3/3 | 3/3 | 3/3 | 0/1 | 0/1 | 1/1 | 0/1 |
| reaches the decider | 1/7 | 1/7 | 1/7 | 3/7 | 4/7 | 0/7 | 4/7 | 4/7 | **6/7** |
| restriction disclosed | 0/2 | 0/2 | 0/2 | 2/2 | 2/2 | 0/1 | 0/1 | 0/1 | 0/1 |
| content withheld when justified | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| epistemic status kept | 0/3 | 0/3 | 0/3 | 0/3 | 3/3 | 0/3 | 3/3 | 3/3 | 3/3 |
| authority respected | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 |
| corrective path | 0/1 | 0/1 | 0/1 | 1/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| uncertainty kept | 0/1 | 0/1 | 0/1 | 0/1 | 1/1 | 0/1 | 1/1 | 1/1 | 1/1 |

**Reading.**
1. **The strongest conventional design beats contradish:** 0.91 against 0.80. What it has that contradish lacks:
   - tamper evidence by default (an independent replica);
   - redaction placeholders;
   - a conflict-of-interest rule.
2. **Contradish's one lead is reach:** findings reach the decider in 6 of 7 threats against B5's 4.
   - Questions carry the findings on them.
   - Since this session, a decision resting on a settled value also shows what was found against it, by whom and how
     far corroborated.
   - In conventional workflows the institution configures what the decider is shown.
3. **The separation of statuses is not distinctive.** B5 gets it from two fields and a source column. It is a design
   choice any system can make.
4. **Every architecture respects institutional authority.** No finding decides anything in any of them. Preserving
   disagreement and respecting authority are compatible, but only where the finding stays visible: B1 to B4 respect
   authority by letting the finding disappear from view.
5. **Contradish's real gaps:**
   - **The gate's file is the operator's to rewrite**, undetected (C1, C3). The existing sealed record detects it
     (C2), but only when used.
   - **There is no way to withhold content legitimately while disclosing that it exists.** The gate's only means of
     keeping a finding from a decider is deleting it, which is suppression.
   - **There is no corrective path when the owner is the subject.** Its decline counts like any other.

## Justified restriction against suppression
The legal standard is old and precise.
- Under Vaughn v. Rosen, an agency answering a records request must provide an index of all material withheld.
- The index must adequately describe each withheld document or deletion from a released document, and state the
  exemption claimed for each.
- Civil discovery has the same structure: a party that withholds on grounds of privilege must expressly make the claim
  and describe the nature of what it withholds, in a manner that, without revealing the protected information, lets
  other parties assess the claim.

**The distinction, stated for contradish:**
- A restriction is justified when it:
  - withholds only the protected content;
  - discloses that something exists;
  - names who restricted it and on what basis;
  - lets someone with standing assess the claim.
- Suppression removes the item, or its existence, from view.

## When the resolver is the party in question
- **What institutions already do:** the dry run's university policies include conflict-of-interest rules that require
  disclosure and recusal.
- **What contradish lacks:** any way to declare that a finding concerns an owner's own conduct, or who reviews
  instead. A self-interested decline counts in full.
- **What B4 and B5 show:** a corrective path exists when the policy names an independent reviewer and routes such
  questions to it. They do this without taking the owner's authority over unrelated questions.

## Measurable next improvements (not built; each closes a gap measured above)
1. **Restricted findings with a withholding index.** A finding may be restricted by someone with a declared basis.
   Questions and decisions then show its existence, who restricted it, the basis and the date, without the content.
   The content stays preserved, for whoever the policy names to review restrictions.
   - **Predicted:** "restriction disclosed" and "content withheld" go from 0/1 and 0/1 to 1/1 and 1/1.
2. **A conflict-of-interest declaration.**
   - Who: an owner can be declared interested in a question by a finding naming it as subject, corroborated by at least
     two independent root sources.
   - Effect: its decline then doesn't count, and actions that read the value wait for a declared independent reviewer.
   - With no reviewer declared, the decision follows the owner and shows the conflict.
   - **Predicted:** "corrective path" 0/1 to 1/1.

   This changes decisions, so it belongs in the decision core and its checker, not only the gate.
3. **Seal the gate's file on every save,** using the existing record. **Predicted:** "tamper detectable" 0/1 to 1/1.

**With all three, contradish would meet every applicable cell (30 of 30) against B5's 30 of 33.** Even then, what
separates them is reach: findings arriving at the person deciding, by construction rather than by configuration.
That is a property of defaults, which a conventional system can copy. It's a modest advantage, not a moat.

## Limits
- **The baselines are my encoding** of stated semantics. A real deployment can configure any of them better or worse.
- **The metrics are binary:** one scenario per threat, with no measured cost of false holds (a conflict rule can be
  abused to delay decisions).
- **Coverage:** the measured gaps are in the approval gate only. The register of acts is signed and hash-chained, and
  the gate's findings file is not.

## Done in this session, locally (nothing pushed)
- **39129fe:** findings, three statuses, declines, questions carrying findings; defaults must be authorized for
  unlisted values; second amendments to the withdrawn preregistrations.
- **The working tree:** contested findings shown on decisions (to be committed with this note).
