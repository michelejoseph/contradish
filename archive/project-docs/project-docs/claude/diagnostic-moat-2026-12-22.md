# Paid diagnostics as a test of the acquisition moat (2026-12-22)

**Michele's direction:**
- Each paid diagnostic must test, and possibly strengthen, an acquisition moat.
- No customer-specific integrations and no consulting.
- Measure whether experience carries over to the next customer.
- Separate customer records from usable aggregate learning, with rights and legal review before any collection.
- Test whether a competitor with our architecture, but no deployments, could catch up quickly.
- Interviews come before engineering.

## The challenge from incumbents
Access governance already has the moat described here, and it is commoditized:
- **SAP GRC** ships a standard SoD rule library and extends it by industry.
- **Pathlock** ships rulesets (SAP ECC: over 207 SoD risks) and pre-built connectors for 150+ applications, and reports over 1,300 customers.
- **Saviynt** ships out-of-the-box rulesets for major ERPs.
- Auditors often write the rulesets themselves.

Reusable mappings and conflict rules are therefore sellable, but rarely defensible: they become known, published and copied. Our version is only worth building if it covers decision rights (delegation, limits, commitments, exceptions), where no such library seems to exist yet. Interviews must check this.

## What each deployment can leave behind
| Asset | Owner | Reusable across customers? | Reproducible by a competitor with our architecture? | Rank |
|---|---|---|---|---|
| Customer's authority graph, decisions, interpretations | customer | no | n/a (switching cost only) | not a moat |
| Connector and field mappings (Coupa delegates, NetSuite limits, Workday events) | contradish (contains no customer data) | yes | yes; documentation plus AI makes it weeks | necessary, not a moat |
| Conflict mechanism definitions (e.g. delegation outlives delegate) | contradish | yes | mostly; once named, a pattern is easy to copy | weak |
| Mechanism calibration: prevalence, precision, materiality rate from customer-confirmed triage, by stack | aggregate, rights needed | yes | only with comparable deployments; sequential and participation-bound | moderate |
| Validated protections: auto-proceed classes with zero escapes in shadow and live use, per customer-decision-year, across model generations | aggregate, rights needed | yes | needs the same exposure and elapsed time | strongest, if auditors or insurers accept it |
| Confirmed interpretations of informal grants | customer | only as de-identified templates | needs real deployments | moderate; privacy-heavy |

Priority goes to the last three. Connectors are a cost to minimise, not an asset to celebrate.

## Data rights (to confirm with counsel before the first pilot)
Three tiers, each written into the order form:
1. **Customer Data:** HR, identity, approvals and contracts.
   - Processed only to provide the service; deleted or returned at the end.
   - HR data is employee personal data, so a DPA is needed, and a DPIA where GDPR applies.
2. **Service Know-how:** mappings, mechanism definitions and detection logic that contain no customer data. Owned by contradish.
3. **Aggregated Statistics:**
   - counts and rates, such as mechanism prevalence, precision and escape counts;
   - released only when pooled across at least k customers, with no customer or person identifiable;
   - the de-identification method written into the contract;
   - no training of models on customer content unless separately and explicitly agreed;
   - a customer opt-out.

Customer counsel increasingly scrutinises broad "improve the service" and "aggregated data" clauses, so the definitions must be narrow and explicit. Rights are not assumed until signed. Legal review comes before collection.

## Measurement across deployments (prospective, per customer n)
1. **Integration time:** hours from signature to the first reconciled graph, per connector, split between reused and new connectors.
2. **Conflict discovery:**
   - confirmed-material conflicts per 1,000 authority records;
   - precision (confirmed ÷ flagged);
   - recall against a blind manual sample by the customer's internal audit.
3. **Safely delegated autonomy (shadow mode):** share of decisions the protection library would auto-proceed, escapes, and an exact upper bound on the escape rate.
4. **Verification cost:** reviewer hours to approve each protection at the customer.
5. **Carry-over ablation at each customer:**
   - **arm W:** the library from customers 1…n−1;
   - **arm V1:** the library as it stood at customer 1.
   - The W−V1 difference is the experience effect.
6. **Cold-start competitor arm at each customer:** a separate person or agent with the full architecture, public vendor documentation and a frontier model, but no deployment data, builds mappings and mechanisms within a fixed budget (2 working days).
   - Compare W with the cold arm on integration hours, confirmed conflicts found, precision, and auto-proceed share at zero escapes.
   - The gap, and whether it widens with n, is the moat.

**Statistics, plainly:**
- With 3–6 customers there is no power for between-customer claims; report per-customer descriptives only.
- Item-level comparisons within a customer (records, decisions) can have power; size them per customer against a 20-point effect at 80–90% power.

**Moat kill criteria, precommitted, by customer 4:**
- W beats the cold arm by less than 30% on integration hours **and** less than 20 points on confirmed-conflict recall; or
- more than half of customers refuse aggregation rights; or
- auditors or insurers say a cross-customer track record would not change their work.

## Guardrails against becoming consulting
- One narrow stack: Coupa or NetSuite, plus Workday, plus Okta or Entra, plus one contract system.
- No customer-specific code; customer differences go in configuration.
- A mechanism enters the library only if it generalises, or appears at two or more customers.
- A fixed-fee diagnostic with capped services hours, and every hour logged.
- Anything bespoke is declined or priced as non-recurring and kept out of the library.

## Interview additions (before any engineering)
- **The exact stack and versions.** Reuse is only measurable within a common stack.
- **Data rights:** would legal allow employee HR data to be processed? Would they allow aggregated, de-identified statistics, under what conditions, and would they want to opt out?
- **The relying-party test (auditors, internal audit, insurers):** "If a check showed zero escapes over N decisions at M other companies, would that change your sampling, your sign-off or your premium?"
- **The incumbent test:** does their IGA or GRC vendor already ship decision-rights rules (DoA, delegations, commitments), as opposed to SoD?
- Add 3–4 auditor interviews (Big 4 or mid-tier IT audit) and 2 cyber or management-liability underwriters to the earlier list.

## Next
Interviews only. Instrumentation (hour logs, provenance tags on mechanisms, the cold-arm protocol) is specified here and built only after interviews show demand and counsel has approved the data terms.
