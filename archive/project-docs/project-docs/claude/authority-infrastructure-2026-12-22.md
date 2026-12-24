# Contradish as institutional authority infrastructure: who pays, and the smallest deployment (2026-12-22)

## Michele's correction
The acquisition criterion is **buy vs. build within the buyer's required timeframe**, not "impossible to accelerate". Consider enterprise platforms, identity providers and agent-infrastructure companies as buyers, as well as labs, insurers and auditors. Frame contradish as authority infrastructure, not auditing. No more theoretical studies until the commercial questions have concrete answers.

## Market evidence (web, Dec 2026)
- **Buyers are buying, not building, agent authorization:**
  - Snowflake–Natoma (gateway for agent permissions);
  - 1Password–Apono (reported $250–300M; intent-based access: permissions tied to the human delegator and the declared task intent);
  - SailPoint–Entro (reported $200M);
  - Okta–Permiso (about $200M);
  - Omada–EmpowerID (runtime authorization).
  - Earlier precedent: Okta–Auth0, $6.5B in 2021; Auth0 was built on open standards.
- **Open protocol beside acquirable companies works:** MCP was donated to the Agentic AI Foundation (Linux Foundation) in Dec 2025, with competitors as members.
- **Identity platforms cover access:** Okta for AI Agents (GA Apr 2026) offers scoped tokens, time-bound approvals, audit of every authorization decision, delegation chains and revocation.
- **Intent-based access is spreading:** Apono, Databricks Omnigent, an IETF Intent Token draft. Sophos names translation from underspecified natural language into policy as the weak link.
- **Delegation of authority (DoA) is recognized as the gap:**
  - CIO.com: the core problem is a breakdown of corporate delegation and signing authority.
  - Rework: the limit has to exist in the system the agent calls.
  - AptlyDone builds DoA matrices for agents (a competitor).
  - Procurement suites (Procurify, Jaggaer, Zycus) add agent permissioning inside their own workflows.
- **Blockers:** security and compliance teams are named as the biggest internal blockers (Caylent / Censuswide, 200 leaders). Finance draws the line at approvals: Procurify found 43% of mid-market finance respondents say AI adds the least value in final approvals or accountability for spend decisions.

## Answers
**1. Can independent governance coexist with an acquirable company?** Yes, with precedent: Auth0 and OpenID Connect; MCP and the AAIF. Design:
- donate standing/1, envelope/1 and the conformance vectors to a neutral foundation;
- keep the checkers open;
- run the witnessed log under multi-party governance;
- the company sells the authority system of record and the operated decision service.

An acquirer buys the customers, the system of record and the team. The protocol and log stay neutral.

**2. What is the infrastructure?** The system of record for **decision rights**: who may decide or commit what, up to what, delegated how, revoked when, and disputed by whom. Every agent consults it at runtime, whatever its vendor, through the identity gateway or MCP. Identity providers answer who an agent is and what it may access. HR systems answer roles. DoA today lives in PDFs and inside each suite's approval configuration.

**3. Who pays, from what existing spend, against which limitation.**
- **Payer:** the CFO or controller (finance operations). Co-sponsors: internal audit and the CISO, who are the blockers.
- **Existing spend it displaces or extends:**
  - human approval labour and cycle time;
  - approval workflows in procurement and ERP suites;
  - identity governance licences being extended to agents;
  - SOX and internal-audit control testing of approvals.
- **Limitation:** agents cannot be allowed to commit money or the company beyond narrow scopes. Approvals are per action, routed to whoever the workflow names, and enforced only inside the suite that owns the workflow. Security and compliance block production.
- **Why existing infrastructure is insufficient** (from public descriptions; to be verified with buyers):
  - identity and IGA decide access and task scope, not decision rights tied to the DoA;
  - suites enforce DoA only inside their own workflow, while agents act across email, chat, vendor portals and contracts;
  - nobody keeps the authority graph live as people delegate, go on leave, revoke or dispute;
  - translation of what someone said into a bounded authority is the acknowledged weak link.
- **contradish's specific pieces:**
  - acting only on the meet of the readings;
  - asking only the necessary question of the entitled person;
  - co-owner disputes escalated rather than raced;
  - revocation that holds across copies;
  - certificates any party can re-check.

**4. Smallest commercially valuable deployment.** One mid-market finance organisation running agents in procure-to-pay (purchase requests, renewals, vendor onboarding).
- **Import:** its DoA matrix plus live delegations (cover during leave, temporary limit raises).
- **Expose one decision:** "may this agent, acting for X, commit Y to Z now? If not, who must decide?" Offer it as an MCP tool and gateway policy point (ask/decide_or_ask and the intake gate exist).
- **Route the question** to the entitled approver in Slack or Teams, with read-back, and record it.
- **Value:** actions within delegated authority proceed without review; only necessary questions go to the right person; internal audit gets evidence.

**5. Why the accumulating asset gains value as intelligence improves.**
- **What accumulates:** the customer-owned, continuously maintained authority graph; its decision history; and confirmed interpretations of instructions.
- **Why capability raises its value:**
  - more capable agents take on more of the workflow, so more decisions need an authority check;
  - models are interchangeable, and the authority graph is not;
  - assigned facts cannot be derived from text by any model (non-derivability).
- **Switching cost:** rebuilding the graph, its integrations and its history.
- **Natural acquirers:**
  - procurement and spend platforms (Coupa, SAP Ariba, Zip, Procurify);
  - identity governance and identity (SailPoint, Omada, Okta);
  - workflow platforms (ServiceNow);
  - agent-infrastructure companies.

## Risks, plainly
- Incumbents can add decision rights quickly: AptlyDone already sells DoA for agents, procurement suites are adding agent permissioning, and intent-based access is converging toward the same need.
- Our differentiators are narrow: interpretation-by-act, co-owner disputes, standing over changes, independently checkable certificates.
- There are no customers, no interviews and no willingness-to-pay evidence.

## Next (no theory)
1. 10–15 discovery interviews: controllers, CFOs and internal audit at mid-market companies piloting procurement agents. Questions:
   - What approvals block agents today?
   - Where does the DoA live, and how is it kept current?
   - What does an approval cost in time?
   - What would audit accept as evidence?
   - Who would pay, and from which budget?
2. Two design-partner letters of intent, or stop.
3. Build only the thin integration: DoA spreadsheet → register; MCP decision tool; Slack approval with read-back; evidence export.
4. **Kill criteria:** interviewees say their procurement suite or identity provider already solves it; or no one will name a budget line.
