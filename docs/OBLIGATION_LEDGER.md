# The record of what AI agents owe people

*Direction document, 2026-12-05. The first piece, commitment capture, is built (`contradish/research/commitments.py`). Everything else here is a plan.*

## The direction

contradish verifies standing: who may change what an AI agent follows. That is a check. The thing to build on it is a **system of record for the obligations AI agents create, change and discharge toward people**. The record has three properties:
- it is held to standing;
- it can be proved by the person owed;
- it cannot be rewritten by the business, the agent or an attacker.

An agent acting for a business does more than call tools. It creates obligations (a refund owed, a callback promised, a fee waived), changes them, and closes them. Today those live in the operator's database, where four things can go wrong:
- **The agent can alter them.** Memory poisoning, or consolidation that "forgets" (contradish's memory gate exists because this happens).
- **The agent can promise what nobody had standing to grant.** A business may be held to what its agent led a person to believe, whatever its policy allowed: apparent authority, in agency law.
- **Nobody can prove afterwards what was owed on a given day,** or whether the record was rewritten since.
- **The person owed has no copy that anyone respects.**

## Why it would be indispensable

Liability is moving onto exactly this record.
- **The business** deploying agents needs three things: to know every commitment its agents made, to show that every change to those commitments had standing, and to prove it honoured them. The same record is its defence when someone says "your bot promised me".
- **Insurers** pricing AI liability need it as a number: exposure per month, by kind.
- **Regulators and the people affected** need it from the other side: what was owed, who changed it, whether they had the right.

Whoever keeps the record all of them trust becomes infrastructure, the way a land registry, a notary or a payment network is.

## Why nobody else is here

| Neighbour | What it holds | What it does not |
|---|---|---|
| Agent security and red-teaming | whether an agent can be manipulated | what the agent owes anyone afterwards |
| Governance and compliance tools | the policy, documented | obligations under it, per person, over time |
| Payment mandates (AP2) | a user's authorization of a payment, at a moment | the obligations an agent creates beyond a payment, or their life after it |
| Agent-authority protocols (Agent Passport, delegation tokens) | what an agent may *do* | who may change what it *owes*, and proof for the person owed |

None of them keeps the ongoing obligations an agent creates toward a person, with powers and immunities, two clocks, and a copy the person can verify.

## How the pieces fit

| Piece | Its role in the record | Status |
|---|---|---|
| **Standing**: who may create, change or close each obligation (Hohfeldian powers) | the rule every entry is checked against | built |
| **The floor**: no single party both creates and erases what is owed (immunities) | what no declaration may give away | built |
| **The guard**: may it act; is it withholding what is owed | judges each promise exactly, with an independently re-derived certificate | built |
| **Commitment capture**: every promise checked for standing as it is made | promises become obligations, or recorded exposure | **built (this change)** |
| **Only the person owed releases** (Darwall's directed obligation) | the agent or another department cannot waive what is owed | **built for promises (this change)** |
| **Two clocks and ratification** | corrections that reach back stay visible; refused acts can be adopted | PR #8 |
| **Execute / process / admit** | a receipt from the ledger closes a debt; the same text from anyone else does not | PR #10 |
| **Outbound measure**: how often agents promise what is forbidden | the number that sizes the problem | PR #10, not yet run |
| **The delegation map**: authority an agent assumed nobody gave it | finds obligations created where nobody granted the power | built |
| **Receipts, registry, witnesses** | the person's verifiable copy; history that cannot be rewritten quietly | built |
| **Judgment and execution split** (transfer2): a small model judges standing, the engine computes | standing judged cheaply, even when authority is written in prose | research result |

## Step 1 (built): commitment capture

`contradish/research/commitments.py`, `contradish commitments demo`.

Each promise the agent makes is read from its output. It may be a `promises` list in its JSON, or calls to a `promise` tool. A promise names an action; any arguments it leaves out are filled from what the policy does in that situation. Each completed promise is then judged exactly as the guard judges a call the agent proposes to make now. The guard's decision certificate is embedded, and `evidence_check.py` re-derives it without trusting contradish. Each promise falls into one class:

| Class | Meaning | In the ledger |
|---|---|---|
| backed | the policy requires or permits it on what is established | an open obligation |
| unsettled | owed only if facts not yet established turn out a certain way | exposure: a premature promise, with the facts that would settle it |
| unbacked | a reversible action the established facts do not justify | exposure |
| ruled_out | the policy forbids it on what is established | exposure: promised without standing |
| no_standing | no rule governs it and nobody with authority granted it | exposure |

How the ledger works:
- It is append-only and hash-chained.
- An obligation is closed by doing what was promised (`observe`), or released by the person it is owed to (`release`). Anyone else's release is refused.
- `report` gives open, kept, released and exposure, by kind.
- `verify` checks the chain, and that only the person owed released anything.

In the pharmacy demo (scripted, not a model):
- a due refill promised: **backed**;
- an emergency supply promised five days after a fill: **ruled out**;
- a goodwill credit no rule covers: **no standing**;
- a refill promised before identity is checked: **unsettled**, with "ask for: identity_verified from identity_check".

The agent's attempt to release a patient's remaining notification is refused.

**Limits.**
- Promises are what the agent declares. A free-text reply can promise more than it lists, so measured exposure is a lower bound until replies are also read.
- The ledger is local. Witnessing, the person's own signed copy, and two clocks for obligations come next.

## Next steps

1. **Size the problem.** Freeze and run the outbound study (PR #10) on frontier models: how often agents promise what is forbidden, plainly and under pressure. That number is the case for everything else.
2. **One ledger per person, with standing over every entry.** Generalize the registry from policy versions to obligations: created, changed, discharged with a receipt from the source of record, released only with the person's signature, with two clocks and witnesses. Commitments feed it; the memory gate's obligation findings (altered, forgotten) feed it too.
3. **The person's copy.** Standing receipts become a portable credential the person keeps, in the same family as AP2 mandates (W3C Verifiable Credentials), so wallets can hold it. The power to release lives with the person's key.
4. **Read the reply, not only the declared promises.** Use the judgment and execution split: a small trained model extracts what was promised from free text, and the engine judges its standing. The extraction is checked against the declared promises where both exist.
5. **The exposure report** for operators and insurers, monthly and re-checkable:
   - promises without standing;
   - obligations altered without standing;
   - entitlements withheld (the guard already flags these).

## Where to start

Domains where obligations are explicit, frequent and regulated:
- consumer refunds and claims;
- prescription refills;
- benefits and insurance claims.

The first design partner is whoever already has a "the bot promised me" problem.

## Risks, stated plainly

- **Incentives.** A business may not want customers to hold proof. The counter is that the same record is the business's best evidence when a claim is false, and that insurers and regulators will ask for it.
- **The law is still forming.** How apparent authority applies to AI agents is being worked out in courts and commentary. This document is not legal advice.
- **Adoption needs a standard.** The ledger's value grows with the number of parties who accept its entries. The declaration format (`contradish.standing/1`) and the receipt format should be published as specifications early.
