# Consolidation: preservation, recovery, diagnosis and localization, and a diagnostic audit of Contradish

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026.

This consolidates the fifteen confidential notes and the engineering requirements document. No new simulation was run.

Labels:
- **[known]**: established literature;
- **[measured]**: a result already in the notes or the repository;
- **[proposed]**: design, not built.

No theoretical novelty is claimed.

## 1. What the fifteen notes established, in one page

| Thread | Notes | What held up | What was withdrawn or rejected |
|---|---|---|---|
| Powers over distinctions; verification leaks; composition | early notes | seven powers; verification can act as a guessing oracle; legitimate parts can compose into illegitimate totals | a claim that standing constitutes every distinction |
| Continuity and dependence | early notes | four guarantees, each separate; legitimacy as a constraint on recovery | proportional-fallback necessity; one dependence claim later corrected |
| Compression and accessibility | early notes | information and computational accessibility differ | the thermodynamic remark |
| Endogenous restriction | 9, 11 | selection on inherited criteria restricts formation while information is intact | novelty; the residual-variance arm (rigged); the plural result (confounded); "5% reverses the sign" as a general claim |
| Absorption | 10 | factored transfer bounds the extension cost; answers do not transfer capability; verification is not legitimacy | the general bottleneck law |
| Evaluative possibilities | 11 | what must be preserved is authority to revise and a means of generating criteria, not information | criterion-provenance novelty |
| Navigation | 12, 15 | prior-mass accounting predicts navigation; the index is part of the inheritance | every novelty claim; the residual was search order and dependent samples |
| Sharing and governance | 13, 14 | sharing records of what happened costs no independence; sharing criteria converges; procedural constitutions protect pluralism | every novelty claim |
| Engineering | requirements document | 12 requirements met, 7 partial, 6 open; untimed revocation; unrecorded classification | none |

**One line:** every result is explained by established theory. The useful output is engineering: what to record, what
to keep separate, and where the remaining gaps are.

## 2. Preservation, recovery, diagnosis, localization

| Capacity | Meaning | Its failure | Where the notes show it | Contradish now |
|---|---|---|---|---|
| **Preservation** | everything needed still exists somewhere | loss | rarely the binding failure: in note 9, restriction occurred with the world fully available | met: append-only register, seals, carry |
| **Recovery** | what is needed can be rebuilt within resources | present but unreachable | notes 12 and 15: reach in principle against reach in practice; reversible abstraction pays only above a budget | met for governed state (`state` computed from events; `explain`) |
| **Diagnosis** | recognizing that the current decision is not settled by what is held | acting as if it were | note 11: concepts were represented but never recognized as criteria; ladder: a witness pair exists | met for formalized decisions: `ask` detects when a decision depends on open questions; `ladder` detects conflicting clusters; `boundary`, `watch` and `drift` detect divergence |
| **Localization** | knowing which item is missing, of what kind, and who can supply it | asking everyone, or the wrong party | note 12: the index decides navigability; ask: the unique smallest set of necessary questions | met for formalized decisions: necessary questions with owners (`ask`), rung naming (`ladder`), minimal counterexamples (`counterexample`), nearest change (`explain`) |

**The gap the notes kept finding sits between diagnosis and formalization.** Contradish diagnoses and localizes
exactly when the decision is a decision table or a typed act. When the input is a natural-language request, the step
that maps it to a typed act is not diagnosed. The requirements document names this the strongest unresolved problem.
So the system can preserve everything, recover everything, and still not know that a request was misclassified.

## 3. A diagnostic audit: seven deficiencies

For each deficiency the table gives:
- what would resolve it;
- who has standing to resolve it;
- whether additional computation alone suffices;
- how resolution can be verified independently;
- what Contradish has now.

| Deficiency | What resolves it | Who has standing | Computation alone? | Independent verification | Contradish now | Status |
|---|---|---|---|---|---|---|
| **Missing evidence** (a fact not yet established) | an observation or record from a source with access | the source the declaration lets establish that fact (`sources.S.facts`); the person served for facts they decide (`person_decides`) | no for constituted facts; yes for discovered facts that can be measured or derived (the ladder's "measure", "context", "causal" rungs) | signature and standing of the source (receipts); for discovered facts, a re-run measurement | `ask` asks the fact's establishers; FIT keeps facts settled by access; `ladder` names the rung | **met** for declared facts |
| **Insufficient abstraction** (the needed composition is not reachable within resources) | search, refinement, unfolding, better indexing | the system itself: no one's standing is involved | **yes** in principle; the question is cost (notes 12, 15) | check the found solution directly (proof, test, replay) | not Contradish's job; out of scope (requirements, part F) | n/a |
| **Unresolved interpretation** (which typed act a request is; what a foreign verdict means) | an attributed classification by a party entitled to classify, or escalation | depends on whose scheme applies: the receiving party for its own policy; the issuer for its own act | **no**: two readings are each consistent with the text (a witness pair on the "open" or "record" rung) | not possible today: classification is not recorded as an act | documented as a boundary (AUTHORITY.md; EXCHANGE.md); not recorded or checked | **open** (requirements D2, part 5) |
| **Missing authorization** | an act by the owners: grant, directive, decision | the owners of the rule or root, by quorum; precedence only if declared | **no**: the "open" rung, constituted | authority/1 chain check; receipt standing | `ask` (necessary questions to owners); authority/1; exchange rulings | **met** for typed acts |
| **Insufficient verification** (a claim not yet checked to the standard required) | running the check, or reliance on an entitled verifier | the relying party decides whom to rely on (anchors); the verifier performs the check | **yes** where the check is computable (signatures, chain, re-derivation); **no** where it needs access (an audit, an inspection) | the independent checkers; bridge provenance digests | checkers for every certificate; interop bridges | **partial**: assumptions behind relied-on checks are not recorded (requirements B4) |
| **Unrecognized distinction** (two cases treated alike that deserve different answers) | the missing resource: a feature, the context, an experiment, the record, or a decision | discovered rungs: whoever can measure; constituted rungs: the record's owners | **yes** for discovered rungs; **no** for assigned or constituted ones (one bit from the record decides it) | twin pairs: both twins right certifies the channel was used (TWIN.md); `ladder check` | `distinctions`, `ladder`, `boundary`, `twin` | **met** for declared distinctions; undeclared ones surface only through data (`ladder run`) |
| **Legitimate prohibition** (the action is refused, correctly) | nothing, unless the prohibition's owner lifts it; floor protections are never lifted | the prohibition's owner; for the floor, no one | **no**, and it must not be: computation that "resolves" a prohibition is circumvention | the prohibition is still in the record and in force; a refusal is certified (`REFUSE` in compose; `protected:` clauses cannot be edited) | `protected:` clauses (`receipt_check._has_authority`); floor; compose `REFUSE`; DRP denials removed on import | **partial**: imported prohibitions in prose are not enforced (requirements B6) |

**The architecture these rows imply** is a classification of every blocked or uncertain decision into one of the
seven. Each class has its own resolver:

| Class | Resolver |
|---|---|
| missing evidence | the fact source |
| insufficient abstraction | the system (more computation) |
| unresolved interpretation | the classifier with standing |
| missing authorization | the owners |
| insufficient verification | the verifier |
| unrecognized distinction | the channel |
| legitimate prohibition | none |

**Where it stands:**
- Contradish has most of the pieces, for formalized decisions.
- It has no single classifier that, for one blocked action, labels each open item with its class and routes it.
  `ask` covers missing evidence and missing authorization together, keeping them apart through FIT. `ladder` covers
  the rungs from data. `compose` and the floor cover prohibitions. Interpretation is not covered.

## 4. Comparison with established methods

| Method | What it does well | What it lacks for this architecture |
|---|---|---|
| **Counterexample-guided abstraction refinement** ([Clarke 2000](https://doi.org/10.1007/10722167_15) (not read in full)) | resolves insufficient abstraction automatically: a spurious counterexample localizes what to refine | assumes computation can resolve every deficiency; no standing; constituted facts are not refinable |
| **Active learning** ([Settles 2009](https://openalex.org/W2903158431) (not read in full)) | chooses the most informative query | treats every query as information-gathering from an oracle; ignores who has the right to answer; asks one at a time by expected value, not the necessary set |
| **Model-based diagnosis** ([Reiter 1987](https://doi.org/10.1016/0004-3702(87)90062-2); [de Kleer and Williams 1987](https://doi.org/10.1016/0004-3702(87)90063-4); both not read in full) | minimal diagnoses (hitting sets of conflicts); choosing measurements to discriminate them | diagnoses faults in a physical system; has no constituted facts and no owners; discrimination is by measurement only |
| **Metacognition** ([Flavell 1979](https://doi.org/10.1037/0003-066x.34.10.906); [Cox 2005](https://doi.org/10.1016/j.artint.2005.10.009); both not read in full) | monitoring one's own knowledge and confidence | self-assessment cannot detect a missing assigned distinction: the witness-pair barrier says no reader of the input can |
| **Unknown-unknowns detection** ([Lakkaraju 2017](https://doi.org/10.1609/aaai.v31i1.10821); [Attenberg 2015](https://doi.org/10.1145/2700832); both not read in full) | finds confident errors by guided exploration or human challenge | statistical; no certificate; no routing to standing |
| **Contingent planning** ([Hoffmann and Brafman 2005](https://openalex.org/W164068750) (not read in full)) | plans with sensing actions over unknowns | sensing reveals discovered facts; it cannot produce constituted ones; no owners |
| **Delta debugging** ([Zeller and Hildebrandt 2002](https://doi.org/10.1109/32.988498) (not read in full)) | minimal failure-inducing input: localization | used by Contradish already (`counterexample`) |
| **Authorization infrastructure**: XACML (Permit, Deny, NotApplicable, Indeterminate), Zanzibar ([Pang 2019](https://openalex.org/W2948144963)), Cedar ([Cutler 2024](https://doi.org/10.1145/3649835)), Open Policy Agent; all not read in full | fast, analyzable decisions; XACML distinguishes "not applicable" from "indeterminate"; I understand OPA, and Cedar experimentally, to offer partial evaluation that returns residual conditions over unknown inputs, but have not checked this here | a residual condition is not the unique smallest set of questions with who may answer each; no conflict between equal owners; no attributed classification; no independent certificate of the decision's dependence |

**Reading:**
- Each method covers one or two of the seven classes well.
- CEGAR and planning cover insufficient abstraction.
- Model-based diagnosis and delta debugging cover localization.
- Authorization infrastructure covers missing authorization as allow or deny.
- None separates constituted from discovered deficiencies and routes each to the party with standing. That
  separation is the ladder's distinction between discovered and constituted facts. It is the part of Contradish's
  design that the comparison supports as distinctive. It is a design property, not a theoretical result.

## 5. The smallest consequential capability to demonstrate

**Candidate.** For a blocked agent action, produce one independently checkable certificate stating:
1. that the decision is not settled by what is held: a witness pair of possible answers that would decide it
   differently;
2. the unique smallest set of open items it turns on;
3. for each item, its class (missing evidence or missing authorization) and the parties with standing to resolve it;
4. that computation alone cannot resolve those items, because each is constituted;
5. what each possible answer would do.

**Most of this exists today in `ask`, for decision tables, with an independent checker.**
- The theorem: the necessary questions are the unique smallest sufficient set, machine-checked on 73,594 decision
  functions.
- The measured result in the repository: on 600 generated requests, 6 questions were needed, against 281 risk-tier
  approvals that still let 110 decisions be taken from their owners (AGENTS.md). I have not re-run this.

**Why it is consequential.** The usual alternatives fail in measured ways:
- Risk-tier approval floods reviewers and still misroutes decisions (the figures above).
- The usual what-if probe misses 90% of decision functions where answers matter only in combination (ASK.md).
- Models left to decide take equal owners' decisions themselves (docs/JURISDICTION.md: 12.5% even when told who
  decides and offered a way to defer).

**What would make the demonstration fair (not done; offline; no paid calls):**
- Encode the same 600 requests in a strong existing engine with partial evaluation (Open Policy Agent, or Cedar if
  its partial evaluation suits).
- Compare four things:
  - the number of questions;
  - whether each residual names who may answer;
  - whether combination-only dependencies are caught;
  - whether a third party can check the result without trusting the engine.
- If partial evaluation plus a hand-written ownership map matches Contradish on all four, the capability is not
  better than the alternative, only packaged differently. That outcome should be reported.
- Cost: local engineering time only; no model calls.

**What it should not claim:**
- It does not cover unresolved interpretation (the typing step). It should say so.
- It does not cover prohibitions in prose.
- Its measured result uses generated requests, not deployments.

## 6. Does the consolidation expose a specific unresolved mechanism?

**One, already named:** attributing the classification of a request or foreign act as an act with standing, so that
"unresolved interpretation" becomes diagnosable and localizable like the other six classes. It is unresolved in
Contradish and partially addressed elsewhere: ontology alignment, Verifiable Credentials schemas, legal
characterization. It changes how authority is evaluated, so it is counsel-gated. I have not started a theoretical
thread on it.

**Second, engineering only:** timed revocation (requirements B5). Established solutions exist.

## Next steps

1. Counsel: the classification-as-act design and timed revocation, before any work.
2. Without counsel, offline: the fair comparison in section 5 against partial evaluation in an existing engine.
   Nothing is disclosed; it is local engineering.
3. Without counsel: the documentation and test items from the requirements document (retroactive revocation stated
   plainly; known-limitation tests).

Sources (not web results):
- Repository, local commit 0e22540: docs/LADDER.md (lines 1 to 80), docs/ASK.md (lines 1 to 60), AGENTS.md, and
  the files listed in the engineering requirements document.
- The fifteen confidential notes and the requirements document, all local.

Coverage:
- All papers are marked "not read in full".
- The statements about Open Policy Agent's and Cedar's partial evaluation come from my general knowledge, not from
  sources checked in this session. They must be confirmed before the comparison is designed.
- DOIs were matched through OpenAlex. Settles 2009, Zanzibar and Hoffmann and Brafman have no DOI and link to
  OpenAlex.
