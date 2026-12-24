# Commercial validation: precedents, landscape, willingness to pay, system of record (2026-12-22)

**Direction (Michele):** procurement is the first use case, not the market. The goal is portable authority infrastructure for autonomous intelligence across industries. Two distribution paths: direct enterprise, and embedding in agent platforms. Do not build verticals yet. No theory until a concrete commercial gap is established.

## 1. Acquisition precedents, checked against reliable sources
| Deal | Status and price | Source quality |
|---|---|---|
| ServiceNow–Veza (access graph incl. AI agents) | closed 2 Mar 2026; reported $1B (SecurityWeek); about $1.2B per a secondary site citing ServiceNow's 10-Q (not opened) | press release + trade press |
| CrowdStrike–SGNL (continuous authorization) | $740M, mostly cash | SecurityWeek, CSO |
| Cisco–Astrix (non-human identity, agents) | completed 29 Jun 2026; terms undisclosed; reports suggest about $300M | Cisco blog, SC World. **Correction:** a LinkedIn list said ~$400M |
| 1Password–Apono (intent-based access) | reported $250–300M | SecurityWeek |
| SailPoint–Entro | reported $200M | SiliconANGLE |
| Okta–Permiso | about $200M (one source) | TechCrunch |
| Snowflake–Natoma (agent permission gateway) | price not found | The Register |
| Omada–EmpowerID (runtime agent authorization) | terms undisclosed | Dealroom |
| Palo Alto–CyberArk | announced July 2025, $25B | SecurityWeek mention |
| Okta–Auth0 | $6.5B, 2021 | multiple |

Not verified: Cyera–Oasis (~$1B) and Silverfort–Fabrix, both from the LinkedIn list only.

**Reading.** Every acquired company is in **access**: identity, non-human identity, just-in-time or continuous authorization, intent-scoped access. None is a decision-rights system of record (delegation of authority). Gartner expects established vendors to keep the lead in AI governance and gateways by adding functions or integrating specialist products. The likely outcome for a specialist with traction is acquisition by such an incumbent.

## 2. Willingness to pay: indirect only
- **Strategic willingness to pay by acquirers:** roughly $200M–$1.2B for agent identity and authorization specialists in 2026.
- **Category spend** (Gartner):
  - AI governance platforms $275M in 2026, rising to $462M in 2027; AI gateways $251M rising to $429M (securing-AI forecast, Aug 2026);
  - a separate February figure of $492M for AI governance in 2026 uses another definition.
- **List prices:**
  - Okta workforce identity $6–17 per user per month;
  - Okta for AI Agents has no published price; its early-access terms licensed it by agent-to-identity connections per month;
  - Agent SSO is free in core Okta SSO. The access layer is commoditizing.
- **Not found:** any evidence of willingness to pay for decision-rights infrastructure specifically. Only interviews and letters of intent can supply it.

## 3. Landscape
- **Access and identity** (sold and consolidating): Okta, Microsoft, SailPoint, CyberArk/Palo Alto, CrowdStrike/SGNL, Cisco/Astrix, 1Password/Apono, ServiceNow/Veza, Keycard.
- **Intent-scoped access:** Apono, Databricks Omnigent, IETF Intent Token draft.
- **Delegation of authority for agents:** AptlyDone (DoA matrices for agents and humans); procurement suites adding agent permissioning (Procurify, Jaggaer, Zycus).
- **Policy engines** (OPA, Cedar and similar): replaceable APIs where policy lives in the customer's code. This is the position to avoid.

## 4. One representation across verticals?
The contradish model covers all four with the same primitives:
- grant (scope, limits, until); delegation that only narrows; revocation that holds across copies;
- stop and lift (latest act wins);
- co-owner conflict escalates;
- interpretation binds only by an act (confirmation or delegated meet);
- standing from attested channels;
- obligations with due dates and fallback (the act kernel).

| Vertical | Fits | What differs (an adapter, not new infrastructure) |
|---|---|---|
| Financial commitments | limits, DoA, delegation, revocation, co-owner approval | amounts and currencies; ERP context |
| Contractual obligations | signing authority, obligations owed with due dates | counterparty acts across organizations (envelope, org grants) |
| Administrative actions | roles, delegation, leave cover, revocation | HR-driven lifecycle |
| Healthcare decisions | standing (who may order), patient consent acts, revocation of consent | standing attested from **external registries** (licensure); **break-glass** emergency override with after-the-fact review; retention rules; obligations matter more, and a gate cannot compel them |

Conclusion: the same representation suffices. Verticals need attestation connectors, domain vocabularies and two mechanisms (break-glass; obligation fulfilment), not different infrastructure. Unverified with any domain buyer.

## 5. System of record, not a replaceable policy API
contradish is a system of record only if all of the following hold:
1. **Writes originate here.** Grants, delegations, revocations and disputes are made in contradish: chat approval with read-back, admin interface, HR events. They are not mirrored from a policy file.
2. **It owns the authority lifecycle.** Joiner, mover and leaver for decision rights; leave cover; expiry; revocation propagated to every copy.
3. **Recurring decisions.** Every consequential agent action queries it at runtime, so it sits in the hot path, like authentication.
4. **Integration depth.** Identity provider (principals), HR system (roles), ERP, CLM or EHR (context and limits), chat (questions to the entitled person), agent platforms (MCP and gateways).
5. **Portable authority state through the open standard.** This lowers adoption risk. Lock-in comes from integrations, history and workflow, not from the format (the identity-provider pattern).
6. **Verifiable evidence.** Signed receipts that an auditor re-checks offline, and a witnessed history.
7. **Disputes and interpretation as workflow.** The escalation queue is used by people.

If only items 3 and 6 hold, contradish is a replaceable API.

## 6. Two distribution paths
| | Direct enterprise | Embedded in agent platforms |
|---|---|---|
| Who | controller, CFO, internal audit (co-sponsor: CISO) | product leaders at procurement, CLM, IT service-management, customer-service-agent and healthcare-agent platforms whose customers cannot delegate consequential decisions |
| Gives | system-of-record position; customer-owned authority graph; evidence | volume; recurring decisions; faster path to many organizations |
| Risk | slow sales; incumbents bundle | replaceable component inside one platform; the platform owns the customer |
| What makes it work | lifecycle plus integrations | **portability**: the same customer's authority state serves several platforms, so the platform cannot own it |

The hypothesis to test: embedding drives volume, and portability across platforms makes contradish the customer's system of record rather than each platform's feature.

## 7. Commercial gap: hypothesis, not established
Enterprises are buying access control for agents. They lack a live, machine-enforced record of **decision rights** (who may commit what, delegated how, revoked when) that every agent and system consults. So consequential approvals stay manual, and security and compliance block production.

**Partial evidence:**
- practitioners name delegation and signing authority as the breakdown;
- finance resists AI in final approvals (Procurify survey);
- no acquired company addresses decision rights.

**Against:** AptlyDone and procurement suites partly serve it; incumbents may add it.

## 8. Validation, with no theory and no building
1. **Direct interviews (12):** controllers, CFOs and internal audit at mid-market companies with agents in procure-to-pay. Ask:
   - where the DoA lives and how it is kept current;
   - which agent actions are blocked or manually approved, and how many per month;
   - the cost per approval in time;
   - what audit accepts as evidence;
   - which budget line would pay, and how much (price anchors).
2. **Platform interviews (6):** product leaders at agent platforms in procurement, CLM, IT service management and customer service. Ask:
   - which consequential actions their customers will not let agents take;
   - how they handle approval authority today;
   - whether they would embed an external authority record their customers own and carry between platforms;
   - their revenue model for it.
3. **Pass:** two design partners with signed letters of intent naming a budget (one direct, one platform), and at least half of interviewees describing decision rights as unsolved by their identity provider or suite.
4. **Kill:** the suite or identity provider "already does it", or no named budget.
5. **Then build only:** DoA import → register; MCP decision tool; chat approval with read-back; HR-driven lifecycle; evidence export.
