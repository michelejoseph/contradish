# Infrastructure between independently governed agents: gap, network effect, value source (2026-12-22)

**Michele's direction:**
- Distinguish authority management from infrastructure that enables economic activity between independently governed intelligences.
- Do not assume a gap.
- Find a reason one institution joins because another has (a network effect, not switching cost).
- Locate where value comes from: issuing, verifying, managing, or enabling transactions that otherwise could not occur.
- Ask whether it survives acquisition, and whether labs would own or join it.
- No building, no paid experiments; continue outreach.

## What already exists (December 2026)
- **Payments between agents and machines:**
  - x402 (Linux Foundation; Google, Microsoft, Visa, Mastercard, Stripe, Shopify and others; 40 members by July);
  - MPP (Stripe, Paradigm);
  - ACP (Stripe and OpenAI; ChatGPT Instant Checkout);
  - UCP (Google, Shopify, Walmart and others);
  - AP2 mandates;
  - Visa Intelligent Commerce and Trusted Agent Protocol;
  - Mastercard Agent Pay.
- **Contract formation by agents is already law in the US.** UETA, adopted in every state except New York (which has its own statute), and E-SIGN recognise contracts formed by electronic agents, even if no person reviewed the terms. They do not settle when an agent's action is attributable, or the scope of authority.
- **Disputes and legal terms (an emerging, crowded field):**
  - AAA as neutral convener of a Legal Context Protocol (terms hashed with the payment);
  - the ADRP IETF draft (principal-only standing; splits cryptographic-class from semantic-class disputes);
  - the A-Comm Evidence Protocol consortium;
  - Kleros' agentic court;
  - the AAIF "failure path" essay (payment answers whether value moved, not whether the recipient was entitled).
- **Card schemes already handle payment disputes.** $34B was charged back in 2025, under private rulebooks that members accept on joining.

## Does a gap exist?
**Plausibly, but narrowly, and contested:**
- **Covered:** paying, formation, identity, payment disputes, and repeated B2B trade under master agreements (the MSA already says who may bind).
- **Possibly uncovered:** non-payment commitments between parties without a prior agreement, at agent speed, where the dispute is about **entitlement**:
  - Did this agent's principal give it standing to commit?
  - Within what limits?
  - Was the authority revoked?
  - What did an ambiguous instruction mean?
- **Weak evidence:** the loudest claims of a gap come from people building for it (AAA, founders with disclosed interests). No loss data was found. Interviews must count first-time counterparties, disputes over entitlement and losses.

## Network-effect test: does B join because A joined?
| Value source | Does B need to join A's system? | Network effect? |
|---|---|---|
| **Issuing authority** | no; issuance is commoditised (Let's Encrypt) and open standards make credentials portable | no |
| **Verifying authority** | no; VC, OAuth and UCAN verification is permissionless, and B verifies A's credential without joining anything | no (the standard gets the effect, not a company) |
| **Managing authority** (system of record) | no; it is internal to A | no; switching cost only |
| **Enabling otherwise impossible transactions:** shared rules on what counts as a valid commitment, who bears the loss when an agent exceeds its authority, recourse and binding dispute outcomes | **yes**: recourse against A exists only if both are bound by the same rules | **yes**, the card-scheme pattern: merchants accept because cardholders carry the card, under a rulebook members accept by joining |

**Conclusion:**
- Of the four value sources, only enabling transactions through shared rules, liability allocation and recourse produces a genuine cross-side network effect.
- Issuing and verifying authority are commodities under open standards. Managing authority is lock-in.
- The network value is a **scheme**: rules, risk allocation, dispute resolution, possibly guarantees. It is not infrastructure for authority.

**Implications for contradish:**
- A scheme needs capital to bear or allocate risk, regulatory work, and a neutral governance story. The natural conveners are already moving: AAA, card networks, the foundations behind x402 and AAIF.
- Contradish alone is unlikely to become that scheme.
- Its realistic role is the **evidence-of-entitlement component** any such scheme needs: was this commitment within authority the principal actually granted? ADRP's principal-only standing and its split between cryptographic and semantic disputes match our standing model closely.
- That is a component business. Its network effects belong to the scheme it plugs into, unless it becomes the default evidence standard across several schemes. Even then the standard, not the company, would hold the effect.

## Acquisition
- **Networks can survive a change of owner:**
  - SAP bought Ariba for about $4.3B, and the transaction network was the prize. Suppliers had joined because their buyers were there (750k suppliers, $350B+ of commerce in 2012).
  - Visa went from bank association to public company.

  Survival depends on the acquirer not driving one side away.
- **Frontier labs' revealed strategy is to own their checkout surface, partnered with a payments company** (OpenAI with ACP and Stripe; Google with UCP and AP2), **and join neutral foundations** (all major labs joined x402 under the Linux Foundation).
  - A lab acquiring a would-be neutral inter-agent network would invite rival labs to back a competing one.
  - Labs are more likely to **participate** than to own.
- **More plausible acquirers of a scheme or evidence component:** card networks, payments companies (Stripe), identity and signature infrastructure (Okta, DocuSign), B2B networks (SAP Business Network, Coupa).

## Where economic value sits (ranked)
1. Enabling transactions through recourse and allocated liability: the scheme. Largest, network-effected, capital- and governance-heavy; others are positioned.
2. Managing authority as a system of record: robust per customer; no network effect.
3. Evidence of entitlement as a scheme component: moderate; depends on adoption by schemes.
4. Verifying: thin.
5. Issuing: commoditised.

## What interviews must establish
- **Counterparties:** how often they transact with a new party's agent without an MSA today. Whether they would with evidence of entitlement plus recourse. Losses or disputes over entitlement, actual counts.
- **Dispute bodies** (AAA, ADRP authors, the A-Comm consortium): share of agent disputes about entitlement versus performance; what evidence they accept; whether they want an evidence component from outside.
- **Labs:** would they rely on a neutral entitlement-evidence standard, or keep it within their checkout partnerships?

A ninth Gmail draft (dispute institutions) has been added. Nothing has been sent.

**Kill or reframe:**
- Entitlement disputes are rare.
- MSAs cover nearly all consequential agent commitments.
- Schemes build their own evidence layer.
