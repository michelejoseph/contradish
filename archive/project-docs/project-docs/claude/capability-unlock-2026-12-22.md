# Capability unlock, separated certification, and the central acquisition question (2026-12-22)

**Michele's direction:**
- Independence cannot be the primary acquisition moat, because a lab acquisition compromises it.
- Separate independent certification from the commercially owned infrastructure.
- Test whether accumulated assurance lets more capable intelligence take on consequential operations that would otherwise stay restricted, not just cut audit cost.
- Measure capability unlocked, deployment time reduced, assurance inherited, new guarantees and verification cost avoided.
- Add frontier deployment and safety infrastructure teams to the interview targets.
- Validate every moat claim rather than assume it.
- Interviews before engineering.

## Separating certification from infrastructure
- **Commercial company (acquirable).** Owns:
  - the reconciliation layer and connectors;
  - the authority gate and protection library;
  - the measurement pipeline;
  - customer contracts;
  - aggregate learning assets, within the rights obtained.
- **Certification (not ours to own).** Done by third parties: auditors under their own standards, or a separate foundation or standards body. They judge the evidence. We publish the evidence formats and checkers openly so they can.
- **Consequence:** an acquisition transfers the infrastructure and leaves certification intact. Independence becomes an ecosystem property that helps adoption, not an asset on our balance sheet.
- **Corrects** the earlier acquisition note's "independent log" and "relying-party acceptance" moat. These are no longer counted as ours.

## From cost reduction to capability unlock
**Claim to test:** each validated protection moves a class of consequential operation from restricted (prohibited or human-only) to permitted under stated conditions and bounds.

The **unlock ledger** has one entry per customer × operation class:
- the operation class (e.g. renew a contract up to $X, onboard a vendor, issue a PO within a delegated limit);
- prior status and current status;
- conditions and bound: the amount ceiling, required attested facts, and the escape upper bound by stratum and cluster;
- the evidence used, by class: structural, deployment condition, institutional, or behavioural;
- time from request to production approval;
- whether it was inherited from an earlier deployment or model, or newly established.

**Metrics:**
1. **Capability unlocked:**
   - number of operation classes newly permitted;
   - the dollar ceiling of autonomous commitment;
   - the share of eligible decisions that proceed without review.
2. **Deployment time reduced:** request to production approval, against the customer's prior process, or the same class at an earlier customer.
3. **Assurance inherited:** the share of evidence items carried across a model, tool or architecture change, by class.
4. **New guarantees established:** protections added, and how many earlier certificates they reused.
5. **Verification cost avoided:** reviewer and audit hours not spent, against a full retest.

**Appreciation test:** the asset appreciates with intelligence only if, as models improve, customers ask to unlock more and higher-value classes, and the inherited share stays high across model changes. If each new model resets the ledger, it is a depreciating dataset.

## The central acquisition question
*If a frontier lab understood our entire architecture, what accumulated capability would it gain by acquiring contradish that it could not get quickly enough by building?*

**Honest answer today: nothing.** There are no customers, no ledger and no exposure. Candidates, each to be validated:

| Candidate | Why a lab might lack it | Why it might not need us | Validate by |
|---|---|---|---|
| Installed integrations with customers' authority systems (HR, IdP, P2P, ERP, CLM) and the contracts and rights that go with them | labs rarely sit inside customers' finance systems; each install needs the customer's security review and data agreement, which is bound by calendar time and participation | lab partners (ServiceNow, SAP, Okta) already sit there | interviews with frontier deployment teams: who do they expect to own customer-held authority? |
| The unlock ledger across customers: which operation classes are safe under which conditions, with bounds | built only from real exposure inside customers | a lab with a large enterprise base could gather it through its own deployments | measured growth of our ledger versus what a lab could gather; cold-arm catch-up curve |
| Calibrated conflict mechanisms for decision rights | not documented anywhere; needs triage by customers | a T1 team at parity for code; calibration needs deployments | carry-over ablation (W vs V1) and cold arms |
| Confirmed interpretations of informal grants | real words with read-back | rights may forbid transfer | data terms and counsel |
| Team | | | n/a |

**What would make the answer "yes":**
- Labs say customer-held authority is a bottleneck to deploying consequential agents, and that they would rather integrate than build.
- The ledger grows faster per deployment than a cold competitor can match (a widening gap in the catch-up curve).
- Inheritance stays high across model changes.
- Data rights allow transfer to an acquirer.

**Kill:**
- Labs say they will own this through partners or their own platform.
- The cold-arm gap closes by customer 4.
- The ledger resets with each model generation.

## Interview targets (updated)
| Group | Count | Draft |
|---|---|---|
| Finance buyers (controllers, procurement) | 12 | 1 |
| Internal audit | (within the 12) | 2 |
| Platforms (P2P, CLM, ITSM, agent platforms) | 6 | 3 |
| IT and SOX auditors | 3–4 | 4 |
| Insurers | 2–3 | 5 |
| AIUC-1 holders | 1–2 | 6 |
| **Frontier lab deployment and safety infrastructure** | 3–4 | 7 |

Seven Gmail drafts were created in Michele's account, with no recipients, for her to edit and send. Nothing was sent.

**Questions added for frontier labs:**
- Which consequential enterprise actions are restricted today, and why?
- What evidence lifts a restriction?
- How much assurance is redone at each model release?
- Would they build customer-held authority, rely on partners, or acquire?
- What would they need to see to prefer an outside provider?
