# The frontier of safely delegable capability, two engines, and the partner path (2026-12-22)

## Corrections to capability-unlock-2026-12-22
**Partner preference is not a kill criterion.** If frontier labs prefer to work through partners (identity, ITSM, ERP and P2P platforms), becoming infrastructure those partners depend on is itself an acquisition path. The relevant acquirers then widen to partners as well as labs.

The kill test becomes: neither labs nor their partners report customer-held authority as a bottleneck, or both plan to build it themselves within a year.

An eighth Gmail draft was added for lab partners (identity, workflow and agent platforms). Nothing has been sent.

## The frontier representation
For each operation class o, in context c (a customer's stack, rules and conditions):

| Component | Meaning | Evidence class | Depreciates with models? |
|---|---|---|---|
| **Can(o,c)** | what intelligence can do: demonstrated competence at o | behavioural | yes |
| **May(o,c)** | what it is currently permitted to do: the delegated envelope (amount ceiling, conditions, required attested facts) | institutional + structural | no |
| **Blockers B(o,c)** | why delegation stops at the current envelope, typed (below) | all | per type |
| **Minimum assurance A(o,c)** | the cheapest set of evidence actions that would move the envelope outward, with cost and expected unlock value | planning output | recomputed |

**Gap** = Can − May. It is the capability the organisation is leaving unused.

**Blocker types:**
1. **Missing attested fact:** the gate would need a fact no connected system records, such as a contract cap or a budget owner.
2. **Unverified deployment condition:** for example, mediation not shown for a new tool path.
3. **No grant from anyone with standing:** authority exists, but nobody has delegated it.
4. **Bound too wide:** exposure is insufficient, so the escape bound exceeds the relying party's threshold.
5. **Unresolved interpretation or dispute.**
6. **Competence:** Can is too low; a behavioural problem that a model upgrade may fix.
7. **Prohibited by law, policy or contract:** not unlockable; the representation must say so rather than plan around it.

**Prioritisation:** unlock value × probability ÷ cost of A.

**Relation to prior work, not novel by itself:** computing which added facts restore availability is what EXPAND's view hierarchy already did (V2 34% → V4 97%). It is close to sensor-selection and observability problems in supervisory control. Any advantage must come from the evidence and the record, not from the algorithm.

**Why this could appreciate with intelligence:**
- Better models raise Can, so the gap grows.
- Types 1–5 blockers do not fall with model capability.
- So demand for A grows with intelligence, if organisations actually want to delegate more.
- This is a hypothesis for the interviews: does the restricted set grow as models improve?

## Technical versus commercial compounding (kept separate)
- **Technical compounding:** previously established, independently checkable assurance reduces the cost, or raises the unlock rate, of establishing new assurance, measured **against strong reproduction baselines**. Not demonstrated. Prior results:
  - ACCUMULATE: reuse cut re-checking to 0.48 of the work with 0 stale certificates;
  - EXPAND: lemma productivity 1.0 → 2.5 → 1.9 → 1.5, broken by a new rule kind.

  Both are cumulative savings in a synthetic model, not compounding against a rebuild.
- **Commercial compounding:** deployments, integrations, partner dependence and contracts make the next sale or unlock cheaper or more valuable. Not demonstrated; there are no customers.

Neither is claimed until shown against baselines.

## A pre-adoption technical engine (designed, not built; needs Michele's go-ahead)
**Question:** can contradish accumulate reusable, independently verified assurance that improves its ability to unlock capability **before** substantial customer adoption?

**Corpus:**
- Public delegation-of-authority documents: universities and public bodies publish approval schedules, signatory authority and delegation rules with dollar thresholds, sub-delegation rules and expiry dates. Examples: Toronto Metropolitan, Pitt, UVM, CU, Buffalo, UVI.
- Public procurement directives.
- Vendor documentation for delegation features (Coupa, NetSuite, Intacct).

The research use of public documents is likely fine. Commercial reuse rights are **not assumed**; check each source's terms.

**Engine:**
1. Compile each document into an authority model.
2. Generate typed blockers and minimum-assurance plans for a fixed set of operation classes.
3. Verify each produced protection with the existing checkers.
4. Add it to a library.

**Sequence:** documents processed in a fixed random order. For document k, measure:
- (i) cost to reach a verified model (calls, tokens, human-check minutes);
- (ii) the share of operation classes with a verified envelope;
- (iii) errors found by an independent recount;
- (iv) blocker-typing accuracy against hand labels on a sealed subset.

**Baselines, strong:**
- **B1 cold:** the full architecture, checkers and a frontier model, with no library.
- **B2 retrieval:** B1 plus retrieval over all prior outputs. This tests whether the "library" is only a database a lab could rebuild in days.
- **B3 resourced:** B2 with k× the budget per document.

**Technical compounding exists only if:**
- contradish's library beats B2 by a material margin (≥20 points on (ii) or ≥30% on (i));
- the margin **grows** with k;
- it holds on a sealed set of document families never used in development.

**Splits:**
- development (public university DoAs);
- discovery (public-sector and nonprofit);
- sealed evaluation (a held-out family, never touched until preregistered).

**Cost:** model calls for B1–B3 and the engine. Paid, so it needs approval. A dry run on 10 documents with hand-built models can be done offline first.

**Conflict with standing directions:** Michele also said "no further theoretical research until commercial evidence warrants it" and "no engineering until demand and data rights are established". This study is empirical, offline-first and on public data, but it is engineering. Hold until she confirms.

## Outreach status
Eight Gmail drafts, with no recipients:
1. finance buyers;
2. internal audit;
3. platforms;
4. IT and SOX auditors;
5. insurers;
6. AIUC-1 holders;
7. frontier lab deployment and safety teams;
8. lab partners.

Michele adds recipients and sends.
