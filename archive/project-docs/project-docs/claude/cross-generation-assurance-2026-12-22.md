# Cross-generation assurance transfer as a commercial objective (2026-12-22)

**Michele's direction:**
- Make assurance transfer across models, tools and agent architectures a primary objective.
- Separate depreciating evidence from durable evidence, and measure how much carries over.
- Zero observed escapes is not zero risk.
- Strengthen the competitor test into a catch-up curve.
- Ask auditors and insurers whether reusable assurance would cut their costs.
- The aim is an asset that appreciates with intelligence, not an obsolete dataset.
- No engineering until demand and data rights are established.

## Precedents found
- **Auditing already has a carry-forward rule.** PCAOB AS 2201 Appendix B (B28–B33) allows "benchmarking" of automated application controls: if IT general controls (especially change management) are effective and the control's configuration is unchanged, the auditor may rely on it the next year without repeating the operating tests. Practitioners describe a three-year cycle. This is the closest existing analogue to inheriting assurance across a model change. If an external authority gate counts as an automated application control and the model is outside its configuration, a model swap would be a non-change to the control.
- **Agent assurance currently depreciates by design.** AIUC-1:
  - certificates are valid for 12 months, with technical retesting at least quarterly and an annual re-audit;
  - retesting is done "as models and potential threats change";
  - certifying one agent does not establish the risk of other applications on the same model;
  - critics note the conflict of interest in AIUC writing the standard, testing, certifying and selling the insurance.
- **Implications:** the market now pays for repeated behavioural retesting. Our opportunity is to shrink the retest scope by moving what can be moved into structural, independently enforced evidence. Independence is a live concern for relying parties.

## Evidence classes
| Class | Examples | Invalidated by | Carries across a model change? |
|---|---|---|---|
| **Behavioural (depreciating)** | escape rates of model judgement, red-team results, interpretation accuracy, questions per decision, prediction corpora | any model, prompt, tool or architecture change | no; re-establish |
| **Structural enforcement (durable, conditional)** | gate decides from record-attested facts independently of the executor (SURVIVAL S1, ACCUMULATE E1: 0 escapes across executor generations); rule-library certificates (EXPAND) | a change in rule kinds (re-certify affected scopes only); a change in the enforcement path | yes, **if** the deployment conditions below still hold |
| **Verified deployment conditions** | complete mediation (every consequential action path goes through the gate), connector freshness, facts attested by the source system rather than supplied by the executor, no bypass credentials | a new tool or action path, a new orchestrator, multi-agent delegation, connector changes | partly; re-verify for the changed paths only |
| **Institutional authority** | grants, delegations, revocations, dispute resolutions, confirmed interpretations | changes in the organisation itself | yes; independent of models |
| **Field track record of structural protections** | decision-years at zero escapes per protection class, with exposure strata | the deployment conditions failing; distribution shift beyond the evidence's support | yes, within its support |

**Caveat from our own results:**
- Durability holds only for record-attested facts. Facts supplied by the executor admitted 18,432 to 89,312 unsafe actions (EXPAND).
- A model change still moves **availability** (how often the agent asks, how well it reads instructions), which is behavioural evidence and must be re-measured.

## Measuring inheritance (per change event at a customer)
Change types: a model swap, a new tool, a new agent architecture, a new rule kind.
For each event, record:
1. **Inherited share:** evidence items carried forward without retest, as a fraction of all items, by class.
2. **Re-establishment cost:** hours and calls to re-verify the items that did not carry.
3. **Validity check:** a post-change shadow window with stratified sampling.
   - Escapes found in carried items are failures of the inheritance rule itself, and are the most important number.
4. **Comparison:** the same change under a full-retest regime (AIUC-style quarterly retest scope) versus contradish's partial re-verification.

Model swaps will occur naturally at customers; they are the study's natural experiments, not paid calls of ours.

## Zero escapes is not zero risk
- **Bound, don't claim.** 0 escapes in n independent, representative opportunities gives a one-sided 95% upper bound of about 3/n (exact: 1 − 0.05^(1/n)). Report the bound, never "no risk".
- **Exposure quality.** Count only real opportunities: decisions where the agent proposed an action the gate had to judge, and where an escape was possible. Stratify by amount band, novelty, delegation involvement and adversarial content. Routine approvals inform little; report the bound per stratum.
- **Correlation.** Decisions cluster (same approver, vendor, template, agent run). Use clusters as the unit, so the bound becomes about 3/#clusters, or use a design-effect correction. State the effective n.
- **Distribution shift.** Index every evidence item by its support (stack, rule kinds, decision mix, model family). A new customer or condition outside the support inherits nothing automatically; drift monitors flag when live decisions leave the support.
- **Enforcement assumptions.** The structural guarantee is conditional on:
  - complete mediation;
  - record freshness and attestation;
  - connector correctness;
  - no bypass credentials;
  - clock and ordering.

  Each needs its own evidence, such as seeded bypass attempts and injected stale records (later, when building is allowed). Residual risk is dominated by P(an assumption fails), not by the gate's logic. Report it per assumption.
- **Severity.** Weight escapes and bounds by amount at risk, not count alone.

## Competitor catch-up curve (estimates; to be partly measured at pilots)
| Resource tier | Who | Code, specs, checkers | Mappings and mechanisms | Calibration (prevalence, precision) | Field track record (decision-years) | Relying-party acceptance and independence |
|---|---|---|---|---|---|---|
| T0: 2 days, 1 engineer + frontier model | any startup | days | partial | none | none | none |
| T1: 1 month, 3 engineers | funded startup | at parity | at parity for a standard stack | none | none | none |
| T2: 1 quarter, 10 engineers, ~$2M, heavy compute | incumbent product team | at parity | at parity | first data after its first deployments | months behind per month we lead | none |
| T3: a year, unlimited compute, own distribution | Okta, ServiceNow, SAP, a frontier lab | at parity in weeks | at parity | **may overtake**: more customers mean faster calibration | **may overtake on volume**: exposure accrues with installed base | **cannot buy**: not independent evidence about its own platform |

**Reading:**
- Everything compressible goes to zero by T1–T2.
- Calibration and track record are bounded below by calendar time × exposure. A T3 incumbent with distribution accrues exposure faster than we can.
- The only asset T3 cannot catch up on is **independent** evidence that relying parties accept about the platform they are relying on.
- So the moat exists only if auditors or insurers require independence. Interviews must test exactly this.

**Measurement:** run T0 and T1 cold arms at real pilots (affordable). Estimate T2 and T3 from those results and from incumbents' disclosed installed bases, labelled as estimates.

## Questions for relying parties

**Auditors (IT audit, SOX), 3–4:**
1. Would you treat an authority gate outside the agent as an automated application control?
2. If the agent's model changes but the gate configuration and change-management ITGCs do not, would AS 2201 benchmarking let you carry forward last period's tests? What would you need to see?
3. How many hours and samples do approval controls cost you per period today? What would you drop if the gate's evidence were reusable across model upgrades?
4. Would evidence pooled across other companies (zero escapes over N decisions at M companies) change your sampling, or only that company's own evidence?
5. Does it matter that the evidence provider is independent of the agent or platform vendor?

**Insurers (cyber, management liability, AI-specific), 2–3:**
1. Does a model or agent change trigger re-underwriting, exclusions or an uncertainty load today?
2. Would evidence that enforcement does not depend on the model reduce that load, or the retest frequency you require?
3. What exposure data would you price on (decision counts, amounts, clusters, strata)?
4. Would you accept a third party's cross-customer track record, and does independence from the platform matter?
5. Would you require AIUC-1 or something like it instead, and why?

**AIUC-1 certified companies (1–2):** what does quarterly retesting cost them, and how much of it is triggered by model changes?

**Pass:** at least two relying parties say reusable structural evidence would cut named costs (hours, samples, premium, retest scope), and that independence matters.
**Kill:** they say every model change requires full retest regardless, or that platform-provided evidence is equally acceptable.

## Interview logistics
- Discovery list: 12 finance/audit buyers, 6 platforms, 3–4 auditors, 2–3 insurers, 1–2 AIUC-1 holders.
- Michele sends outreach; I can draft. Record answers verbatim with artefacts. Score against pass/kill criteria. No framing before the case walk-through.
- No engineering until demand and data rights are established.
