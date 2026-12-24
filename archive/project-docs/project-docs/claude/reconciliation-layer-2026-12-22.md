# Authority reconciliation layer, cases, competitors, interviews, paid pilot (2026-12-22)

**Michele's challenge:** authority writes need not originate in contradish at first. Start as the cross-system reconciliation layer over existing sources (identity, HR roles, purchasing authority, contracts, temporary delegations). Become authoritative gradually for what no system owns: cross-system delegations, exceptions, disputes, interpretation. Interviews prioritise observed problems, volumes, restrictions and willingness to pay. Seek paid pilots. No theory.

## What existing platforms do (public documentation, Dec 2026)
| Platform type | What it resolves | What it does not (as far as documented) |
|---|---|---|
| Policy orchestration (PlainID) | central policy, distributed enforcement across apps, APIs, data, MCP and agents; policy orchestration points for platforms with their own access model; 4M+ decisions a month | policies authored by administrators; no documented reconciliation of conflicting source facts (delegations, leave, limits) or of informal grants |
| Identity governance (Saviynt, SailPoint) | cross-application segregation-of-duties detection (vendor creation in one system plus payment approval in another); preventive controls at access request | access combinations, not decision rights: delegations, limits, exceptions and commitments |
| Procure-to-pay and ERP (Coupa, NetSuite, Sage Intacct) | delegation inside each system, out-of-office routing; NetSuite keeps approval limits when delegating | delegation is set **per system** and per person, while approvals depend on context; nothing keeps coverage consistent across systems |
| Workflow (ServiceNow Intelligent Approvals) | AI approves or rejects clear cases from policy documents, routes the uncertain to humans, records which decided | inside ServiceNow's workflows; its own documentation notes possible conflict with existing approval workflows |

## Consequential decisions where systems are individually valid but collectively insufficient or in conflict (to verify with customers)
1. **Leave cover inconsistent across systems.** The approver set a delegate in Coupa but not in the ERP or contract system, or a different one there. HR shows leave. An agent asked to approve a renewal sees different authorities.
2. **Mover lag.** HR shows a role change effective a given date. The DoA document, the ERP approval limit and identity groups update at different times. During the gap, which limit holds?
3. **Cumulative commitment.** Each purchase is within the approver's PO limit; together, against a contract's committed spend or an annual authority, they exceed it (split purchases). Each approval is valid; the total is not.
4. **Informal grants and exceptions.** "You can go up to 50k this quarter" from the CFO in chat or email. No system records it; an agent reading the thread treats it as authority, or ignores it. This is the standing and interpretation problem.
5. **Revocation lag.** A delegate leaves the company: identity access is removed, but the delegation remains configured in P2P. Or a delegation is revoked in one system and not another. Agents may cache authority.
6. **Disputes.** The budget owner approves in one system and the category owner objects in another. Neither system knows of the other.
7. **Agent and human as one party.** An agent drafts under a person's delegation and the same person approves. Segregation-of-duties tools check users' access, not acts done on someone's behalf.

**Likely already covered:** cross-app SoD on access (Saviynt); runtime policy enforcement where administrators write the policy (PlainID); delegation within one system (P2P, ERP).
**Plausibly uncovered:** cases 1, 3, 4, 5 (delegations), 6 and 7. **Unknown until tested:** how far PlainID, ServiceNow and IGA products handle 1, 2 and 5 in practice.

## The strategy
Contradish begins read-only.
- **Connectors:** HR system, identity provider, P2P/ERP approval configuration and delegations, contract system (commitments), and chat for grants on approved channels.
- **Output:** one reconciled authority view per decision, with conflicts flagged and attributed to their sources.
- **Then:** it becomes the record only for what no source system holds: cross-system delegations and exceptions, disputes and their resolution, and confirmed interpretations of informal instructions.
- Source systems remain the systems of record for their own facts. Contradish owns the joins and the residue.

**Phases**
- **Phase 0: paid diagnostic, no agents needed.** An authority conflict report over the customer's real data:
  - terminated or absent delegates still configured;
  - limits that disagree across systems;
  - stale movers;
  - cumulative-commitment breaches.
  It is valuable to internal audit now, and it creates the first reconciled authority graph.
- **Phase 1: shadow decisions for one agent workflow in P2P.** Log what contradish would decide (act, ask whom, refuse) against what humans decided. Measure the share of approvals that were within delegated authority, with zero escapes.
- **Phase 2: write path for the residue.** Chat approvals with read-back for exceptions and cross-system delegations, a dispute queue, and evidence export.

**Why it can become the system of record without replacing anything:** the joins and the residue accumulate only in contradish, and agents depend on them at runtime.

## Interview guide (observed facts over opinions)
Ask for artefacts: the DoA document, an approval-log export, the last audit finding.
1. **Last incident:** the last time an approval went to the wrong person, was missing or was over limit. What happened, and how was it found?
2. **Volumes:**
   - approvals per month by type;
   - share that are routine;
   - median cycle time;
   - who spends how many hours on them.
3. **Agents:**
   - what agents do today;
   - what security, compliance or audit refused to let them do;
   - the exact condition for allowing it.
4. **Sources:** where the DoA lives, how and how often it is updated, and who owns it.
5. **Each case 1 to 7:** "How would your current systems resolve this today? Show me." Record whether they demonstrate a solution or describe a workaround.
6. **Spending:**
   - current tools (IGA, P2P, GRC);
   - audit cost of approval controls;
   - SOX deficiencies on approvals in the last two years.
7. **Budget:** who would pay, from which line, and whether they would pay for the Phase 0 diagnostic at a stated fee.

**Do not** pitch the conceptual framing before question 5.

## Paid pilot
- **Scope:** 8–10 weeks. Phase 0 diagnostic over 3 systems, then Phase 1 shadow mode on one workflow.
- **Fee:** a fixed fee, stated up front; the amount is a hypothesis to test in interviews, not a market benchmark.
- **Success criteria agreed in advance:**
  - number of material conflicts found and confirmed by the customer;
  - share of approvals within delegated authority that could proceed automatically, with zero escapes in shadow mode;
  - time saved.
- **Conversion:** an annual subscription, priced per governed workflow or by decision volume (to be tested).
- **Partners:** budget-backed design partnerships with platforms, in the form of a paid integration or revenue share, not letters of intent alone.

## Targets
- **12 finance and audit interviews:** mid-market companies with Coupa, NetSuite or SAP plus Workday plus Okta or Entra, using or piloting agents in P2P.
- **6 platform interviews:** P2P, contract management, IT service management and customer-service-agent vendors.
- **Pass:** 2 paid Phase 0 pilots, and at least half of interviewees unable to resolve cases 1, 3, 4 or 5 with current systems, shown rather than said.
- **Kill:** the cases are solved in practice by existing tools, or no one pays for the diagnostic.
