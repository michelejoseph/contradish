# Contradish acquisition strategy: consolidated (2026-12-22)

**Michele's direction:**
- Stop expanding into adjacent markets and stop designing architectures.
- Separate demonstrated assets from hypothetical ones.
- Prioritise patent assessment, customer discovery and partnerships.
- Build advantage from external evidence, relationships and legally defensible assets, not from reproducible mechanisms.
- Name the five unknowns offline research cannot resolve.
- No experiments until there is external evidence.

## 1. What we learned (one paragraph)
Mechanisms, code, theory, certificates, corpora and libraries built from reproducible inputs are reproducible. A competitor with our architecture rebuilds them at a small constant factor, and that factor falls as intelligence improves. Our own studies show it every time:
- negative transfer;
- revision no better than strong baselines;
- cumulative but not compounding savings;
- erosion against replay.

What intelligence cannot produce is **authentic institutional acts**: owners' grants, revocations, interpretations and resolutions of gaps. In the DoA dry run, 35 of 60 decision cells needed such an act. Value from those acts accrues to whoever **captures** them and to whoever offers **recourse** on them, not to whoever verifies them. So any durable advantage must come from outside: customers, relying parties, partners, and legal rights.

## 2. Demonstrated vs hypothetical
**Demonstrated** (evidence exists, in the repository or sealed record):

| Asset | Evidence | Limits |
|---|---|---|
| Real-model finding: Claude 5.5 models follow a real authority acting outside its scope 76–89% of the time; a conventional instruction hierarchy grades those answers correct; one paragraph on who may change what raises d′ to 2.5–4.3 | preregistered, sealed (SCOPE_CAPTURE) | Anthropic models only; the regrade is exploratory |
| Jurisdiction factors (Sonnet 5.5): removing who-decides +22.5 points usurpation, removing deferral +40 | preregistered, sealed | one model |
| Non-derivability and conservation theorems, checked exactly | code and checkers | theory |
| Open specifications with conformance vectors: standing/1, envelope/1 (30 vectors, Python and JS implementations, MCP extension draft), seal/1 | repository | no outside adopter |
| Working components: decide_or_ask gate (MCP, LangGraph, OpenAI SDK, CrewAI), CODEOWNERS gate, compaction checker, act register, envelope gateway | repository and tests | no production user |
| Daily sealed public record since Dec 2026; monthly authority record | record/ | no outside witness yet |
| Corpus: 58,144 records, 10 subjects from 5 providers | CORPUS | mostly Anthropic; negative transfer |
| Synthetic results: gate 0 escapes across executor generations; cross-scope certificate reuse 0 stale; availability rises with attested facts (0 → 100%) | ACCUMULATE, EXPAND | synthetic models only |
| Negative results: no representation gain over baselines; erosion against replay; insufficiency test non-discriminating | repository | – |
| Outreach | 9 Gmail drafts | **none sent; no interviews, no customers, no LOIs, no partners** |
| Patent filings | two US provisional applications on CAI filed 26 July 2025 (see section 4) | official status not yet checked; whether their specifications support the December 2026 mechanisms is for counsel |

**Hypothetical** (not yet evidenced): every commercial claim.
- buyers' willingness to pay;
- the reconciliation layer's value;
- the system of record for decision rights;
- relying-party acceptance;
- inheritance across model generations;
- an evidence-of-entitlement component;
- network effects;
- data rights;
- any acquisition premium.

## 3. Capabilities that address problems across competing intelligent systems
Organisations will run agents from several vendors under one institution's authority. The consequential problem is that whether an act counted, and who may decide, must not depend on which model is executing.

| Capability (exists) | Problem across vendors | Commercial form |
|---|---|---|
| Scope-capture and jurisdiction instruments | buyers cannot compare vendors on unauthorized-change risk; only one vendor measured so far | vendor-neutral measurement for buyers, auditors or insurers (needs paid runs later) |
| decide_or_ask gate and envelope (model-independent enforcement) | the same authority enforced identically across vendors; survives model swaps | gate or evidence component in procurement workflows; the AS 2201 "automated control" question |
| Act register and explain (who decided, from which acts) | entitlement evidence when agents of different vendors and organisations conflict | evidence input to dispute protocols (ADRP, LCP, A-Comm) |
| Compaction and handoff checkers | memory and handoffs that launder authority across vendors' agents | a check sold with the gate |
| CAI consistency instruments (CAI-Bench, Strain) | consistency under adversarial input across vendors | benchmark and diagnostic; weakest commercial link |

## 4. Patent claim assessment (not legal advice; for counsel)
**Filing history (corrected 2026-12-22; an earlier version of this note wrongly said no patents had been filed).**
- **Evidence:** Michele's email to Wolf Greenfield (Matthew Grady, 27 Sep 2025) states that two provisional applications were filed on 26 July 2025. Two utility drafts in Drive (Sep 2025) cross-reference them:
  1. "Compression-Aware Intelligence Systems and Methods";
  2. "Ultimate Compression-Aware Intelligence (CAI) Systems and Applications for AI Reliability, Multimodal Generation, Cognitive Analysis, Data Compression, Compliance Auditing, and AGI Alignment".
- **Subject matter:** CAI, Hallucinet and related methods. The utility drafts name contradiction detection (Contradish) in the title.
- **Not found** in Gmail or Drive:
  - application numbers;
  - USPTO filing receipts;
  - evidence that counsel was engaged (Sept 2025 inquiries were declined or unanswered, apart from a call with Wolf Greenfield);
  - evidence that a non-provisional or PCT application was filed.
- **Dates to check (no conclusion drawn until the official records are seen):** the 12-month period ran to Monday 27 July 2026, and restoration for unintentional delay to about 28 September 2026. Whether a non-provisional, Track One, PCT or restoration was filed must come from Patent Center or her receipts. She described patents as pending in December 2026.
- **Earlier disclosures** to weigh: Zenodo records from 25 March 2025, before the provisionals, and later ones.
- **Scope:** whether the provisional specifications support the December 2026 mechanisms is for counsel to assess from the texts as filed. It is not excluded merely because the mechanisms were developed or named later.
- **Briefing:** confidential counsel briefing prepared 2026-12-22 as a private Word file (not in the repository or this project).

**Disclosure is the urgent constraint.**
- The repository appears to be public: README install instructions use GitHub and PyPI. **Confirm this.**
- First commits include:
  - CAI material, March–April 2026;
  - carry and seal, 7 Dec 2026;
  - standing spec, 8 Dec;
  - ask, kernel, exchange and approval, 9 Dec;
  - act, 12 Dec;
  - boundary, 13 Dec;
  - envelope and compact, 14 Dec;
  - survival, 15 Dec;
  - CODEOWNERS, 16 Dec.
- In the US, an inventor's own public disclosure starts a one-year grace period, so the deadlines are about March–April 2027 for CAI and about December 2027 for the December material.
- Most other jurisdictions require absolute novelty, so foreign rights in already-disclosed matter are likely lost.
- Commit dates are not necessarily publication dates. Counsel should establish when each was first public (pushes, PyPI releases, papers, posts).

| Candidate claim (narrowest defensible form) | Closest prior art | Assessment |
|---|---|---|
| A. A gate that, before an effect occurs, decides from an attested external record whether an agent's requested change counts, by testing whether any answer from parties with standing could alter the action. It acts with an independently re-derivable certificate, or asks only the minimal set of entitled parties | value-of-information planning; minimal-explanation methods; access-policy change analysis (Margrave 2005); ServiceNow Intelligent Approvals; OAuth step-up | the strongest candidate if tied to a concrete enforcement point and certificate; §101 abstract-idea risk |
| B. Twin-pair construction: byte-identical inputs whose correct answers differ by an out-of-band channel, used as a judge-free reward or certificate for training or evaluation | contrast sets, counterfactual augmentation, metamorphic testing | plausible novelty in the out-of-band channel; §101 risk |
| C. Compaction producing a governed state of verbatim quotes bound to their channel, with an independent checker that rejects laundering | W3C PROV, truth-maintenance systems, citation-grounded summarisation | moderate |
| D. Per-message signed standing envelope from an operator-trusted register, carried in a protocol metadata field | signed attestations, C2PA, OAuth RAR, CT | weak alone; **conflicts with our aim to make it an open standard.** Better as defensive publication or a royalty-free pledge |
| E. Cross-scope certificate reuse with footprints that include delegations naming restorers | incremental verification, proof reuse | weak |
| F. CODEOWNERS gate where a change cannot authorise itself | branch protection | weak |
| G. CAI Strain and compression-aware contradiction detection | unknown | needs a search by counsel |

**Recommendation (Michele, 2026-12-22: no further release of potentially patentable mechanisms and no royalty-free commitments before counsel reviews):**
1. Retain patent counsel now. Bring the July 2025 filing receipts, the utility drafts and a disclosure timeline.
2. Counsel to establish whether the CAI applications are alive and what remains claimable.
3. File provisionals on A (with C as a dependent family), and B, before any further disclosure.
4. Decide on D (pledge, defensive publication or claims) only after counsel's review.
5. Keep new mechanisms off the public repository until counsel advises.

Patents add acquisition value mainly as freedom-to-operate and as an essential layer under an adopted standard. They do not create a moat on their own.

## 5. The strategy
**Target acquirer class:** neutral infrastructure for which authority is an extension of a capture point it already owns:
- identity (Okta, Auth0, Entra);
- e-signature and agreements (DocuSign);
- ITSM and workflow (ServiceNow);
- procurement and B2B networks (Coupa, SAP Business Network);
- payments or schemes, for the evidence component.

Frontier labs stay in the acquirer universe (Michele, 2026-12-22). The six weeks test whether neutral infrastructure companies have stronger acquisition incentives than labs; it is not assumed.

**What we accumulate** (externally anchored, not reproducible by replay):
1. **Customers' authority records and owner acts** under contract: per-customer dependency that transfers to an acquirer.
2. **Relying-party acceptance:** an auditor or insurer that accepts our evidence, in writing.
3. **Partner integrations:** contracted, with distribution.
4. **Legal assets:** provisionals and data-rights terms signed with customers.
5. **The externally witnessed record:** at least one outside cosigner.

Value is held in relationships, contracts and rights. Whether code and specifications are released or pledged waits for counsel.

**Sequence:**
1. **This week:**
   - counsel, with the CAI filing status first;
   - send the 9 outreach emails;
   - ask one outside party to witness the record.
2. **Weeks 1–6:** 20–25 discovery interviews scored against the pass and kill criteria in the earlier notes.
3. **Weeks 4–10:** 2 paid diagnostics, with counsel-approved data terms.
4. **In parallel:**
   - one partnership conversation per acquirer class;
   - submit the MCP standing-extension proposal to AAIF;
   - offer the entitlement-evidence format to ADRP, LCP and A-Comm.
5. **Only then:** decide which, if any, experiment the external evidence warrants.

## 6. Five consequential unknowns that offline research cannot resolve
1. **Paid demand:** does any buyer have a budget-backed problem with agents' decision rights, and will they pay for a diagnostic?
2. **Relying-party acceptance:** will auditors, insurers or counterparties accept structural, model-independent evidence, and will it reduce their sampling, retesting or premiums?
3. **Partner and lab intent:** will identity, workflow, procurement and agent platforms (and labs) integrate an outside authority or evidence component, or build their own?
4. **Legal position:** which claims survive prior art and §101, what earlier disclosure has already foreclosed, and is there freedom to operate around incumbents' patents?
5. **Owner acts and data rights in practice:** will owners actually make grants, interpretations and resolutions through us at material volume, and will customers' counsel allow HR data processing and aggregate learning?

## 7. Stopped
- No experiments.
- No new architectures or adjacent markets.
- authcert and nonsub stay frozen.
- The paid capability study stays on hold.
