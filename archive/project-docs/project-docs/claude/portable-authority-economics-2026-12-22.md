# Portable authority: what exists, and whether there is an economic mechanism (2026-12-22)

**Michele's direction:**
- Hold the paid capability experiment.
- Reproducible inputs erode, so study the economics of authentic authorization acts, which intelligence cannot substitute.
- Could contradish be the infrastructure through which humans and institutions issue portable authority to intelligence, keep control of it, and transfer or revoke it across models and platforms?
- Study existing protocols first.
- Owning infrastructure is not owning people's authority.
- Look for network effects, recurring volume, distribution and dependencies that survive acquisition.
- No experiments, no new architecture. Continue outreach.

## What existing protocols already solve
| Need | Already solved by | Status |
|---|---|---|
| Who the principal and the agent are | OIDC and identity providers; EUDI wallet PID; agent identities (Okta for AI Agents) | mature or shipping |
| Signing an act | PKI, qualified electronic signatures (eIDAS), passkeys and FIDO | mature; issuance is commoditized (Let's Encrypt became the largest CA, free and automated) |
| Delegated, consented agent access | OAuth Token Exchange (RFC 8693), actor tokens, RAR (RFC 9396), DPoP and mTLS; IETF drafts for on-behalf-of agents and delegation chains (WSO2 draft; DAAP 2026; gap analysis Nov 2026) | standardizing; authorization servers (Okta, Entra, Auth0) capture it |
| Attenuated delegation and revocation without a central party | UCAN, ZCAP, SPKI, macaroons | specified; small adoption |
| Transaction-bound intent for payments | AP2 mandates (intent, cart, payment) as W3C VCs, 60+ backers, contributed to FIDO with Mastercard Verifiable Intent; Visa Intelligent Commerce and Mastercard Agent Pay (agent tokens, user instructions enforced in the network) | shipping; networks and wallets capture it |
| Legal-person representation | EUDI and European Business Wallet "authorisation" of representatives | in legislation; national form rules unchanged |
| Capturing and recording signed agreements | DocuSign (~$3.3B ARR; 1B+ envelopes a year reported by a secondary source; basic e-signature has low switching costs; value moving to the IAM system of record) | mature |

**Plausibly not solved** (hypotheses, from our own dry run and from AP2 security work):
1. **Whether the issuer had institutional standing to issue.** Protocols assume the signer or administrator is entitled. Whether this person may grant this authority under the institution's real delegation (board, quorum, instrument, expiry) is outside them. The DoA dry run found 42 of 70 base guarantees left unspecified by published policies.
2. **Non-payment consequential acts:** renewals, contracts, vendor changes, interpretations. Payments have mandates; most other authority does not. AP2 analysis ("signing the transaction but not the decision") shows that even payment mandates bind the transaction more firmly than the decision.
3. **Reconciliation across protocols and systems.** One organisation will hold OAuth grants, AP2 mandates, ERP delegations, VCs and e-signed instruments, with nothing computing which are valid and consistent with its authority, or propagating revocation across all of them.
4. **Acts nobody standardizes:** disputes between co-owners, owners' interpretations of ambiguous grants, gap-filling decisions.

Portability across **model generations** is mostly solved already: grants bind to an agent identity or key, not to model weights. It is an identity-management problem, not a new protocol.

## Owning infrastructure, never owning authority
Principles any design must keep:
- Authority belongs to the principal and the institution. Contradish only processes it.
- Keys stay with principals or their identity provider.
- Grants are expressed in open formats (VC, OAuth RAR or token exchange, UCAN where suitable).
- Grants are exportable, and revocable and verifiable **without contradish**: status lists escrowed or published, so that if contradish disappears, nothing it recorded becomes unrevocable.
- No grant gains or loses force because contradish says so. Force comes from the acts and the institution's rules.

**Tension, stated plainly:** the more faithfully these principles are kept, the less lock-in authority data gives us. Defensibility must then come from service, integrations and the decision workflow, not from holding authority hostage. That is correct, and it shrinks the moat.

## Candidate economic mechanisms
| Mechanism | Precedent | Scales with intelligence? | Survives acquisition? | Assessment |
|---|---|---|---|---|
| Fee per grant issued | CAs, then Let's Encrypt | weakly | – | commoditizes; avoid |
| Fee per decision checked (agent action vs authority) | Okta per user; Visa per transaction | **yes**: more agent actions | yes (contracts) | recurring, but incumbents already sit in the path (identity provider, payment network, ITSM). Needs distribution we lack |
| Fee per owner act captured (grant, revocation, dispute, interpretation, gap decision) | DocuSign envelopes | uncertain: organisations may answer with broader standing rules, so fewer acts | yes | non-substitutable, but volume may not grow with agent activity; the low switching cost of e-signature is a warning |
| Institutional system of record for decision rights | DocuSign IAM; Workday; Coupa | yes, if more agents raise the cost of a stale authority graph | **yes**: per-customer dependency transfers to an acquirer | the most robust mechanism; it is lock-in, not a network effect |
| Network effect: relying parties accept grants from customers' records, so more issuers join | card schemes (rulebook, acceptance, liability, disputes) | yes | **only for a neutral acquirer**: a lab acquisition makes rivals defect | needs a rulebook and liability allocation, i.e. a scheme. Open standards (VC, OAuth, AP2) give network effects to the standard, not to a company |
| Distribution through partners (Okta, ServiceNow, Coupa, agent platforms) | Plaid; Auth0 into Okta | yes | yes, and it creates the acquirer | partner dependence is itself an acquisition path (Michele, earlier) |

**Reading:**
- Non-substitutability of acts is real, but it accrues to **whoever captures the act at the moment it is made**, and to the standard it is expressed in, not to whoever verifies it.
- Today those capture points belong to identity providers (consent screens), e-signature (signing ceremonies), payment networks and wallets (mandates), and ERP and P2P suites (approvals).
- A defensible position needs either:
  - (a) being the capture point for acts that none of them capture: cross-system grants for non-payment consequential actions, disputes, interpretations, gap decisions; **and**
  - (b) being the system of record that reconciles all of them, which creates per-customer dependency that survives acquisition.
- Network effects at company level require a scheme with rules and liability. That is a different and much larger business, and its value depends on neutrality, which an acquisition by a lab destroys and one by a neutral infrastructure company may not.

**Strongest candidate mechanism, unvalidated:** a system of record and capture point for institutional decision rights given to agents, expressed in open formats, monetised per governed workflow or per decision. Natural acquirers are neutral infrastructure companies (identity providers, e-signature, ITSM, P2P), for whom it extends an existing capture point. A frontier lab is a weaker fit, because neutrality and cross-platform acceptance fall after the acquisition.

## What must be true (interview tests)
1. Organisations want one record reconciling grants across protocols and systems, rather than each vendor's own (identity provider, P2P, payment network).
2. Owners will make acts through it, and the expected volume per month is material (count, not opinion).
3. Relying parties (counterparties, platforms, merchants, auditors) would accept grants and evidence from the customer's record. Test two-sidedness before any scheme ambition.
4. Partners would integrate rather than build, and the interfaces they would accept are named.
5. Willingness to pay per governed workflow or per decision, from a named budget.

**Kill or reframe:**
- Organisations accept vendor-by-vendor authority.
- Owner acts are rare once standing policies are written.
- Relying parties accept only identity-provider or network credentials.

## Additions to outreach (no new drafts needed; add to calls)
- **Buyers:** "Where do people today grant an agent authority to commit the organisation? How many such grants and revocations a month? Where is the record that reconciles them?"
- **Platforms and partners:** "Would you accept a grant issued from the customer's authority record as a verifiable credential or token-exchange input? Would you integrate or build?"
- **Relying parties:** "What evidence of the counterparty agent's authority would you accept for a contract or a large order?"

No experiments and no architecture until these are answered.
