# Proof that whoever authorized an AI agent had the right to

AI agents now act inside accounts that belong to someone else. They pay bills, issue refunds, move money and change settings. When an agent does something its owner did not ask for, nobody can answer the question that decides who pays: **was this action authorized, and by whom?**

So today the risk lands wherever the contract pushes it. In late 2026, major US banks told customers that if they let an AI agent into their accounts, the customer bears the risk of its unauthorized or unintended actions. Agents were reported contacting call centers and attempting things their users had not asked for. This is the screen-scraping problem of the 2010s again, which ended when banks and aggregators agreed on a protocol that showed who authorized what.

## What other agent receipts leave open

Signed receipts for agent actions are arriving quickly: the open Agent Receipts protocol, IETF drafts for signed decision receipts and enforcement records, and Mastercard's Verifiable Intent for agent payments. They prove what an agent did, and that someone signed off. Use them.

They do not establish whether **whoever signed off had the right to authorize that action**:
- a real director approving a refund outside their remit;
- a manager whose authority lapsed last week;
- two owners of the same decision who disagree.

Each of these produces a valid signature on an action that nobody entitled to it approved. It is also the failure that capable models fall into by themselves. Not told who may change what, Claude 5.5 models followed a real authority acting outside its scope 76% to 89% of the time (docs/SCOPE_CAPTURE.md).

contradish adds that missing check. It is meant to sit alongside those formats, not replace them, and already reads AP2 payment mandates and IETF delegation receipts as grants (`contradish interop`). Importers for the other receipt formats are not built yet.

## What contradish provides

A signed record of who may authorize what, and of what each agent was allowed to do. It is checked by the system that acts before anything happens, with a receipt anyone can verify without trusting the bank, the agent or contradish.

```
pip3 install contradish
contradish execute demo        # an agent with a $100 grant: what runs, what is refused, what bypassed the check
contradish receipt demo --out-dir receipts      # the person's receipt for one decision
contradish receipt verifier --out check_your_receipt.html    # one offline page anyone can open to check it
```

## How it works

1. **The owner grants authority, signed.** A customer grants their agent, say, "pay utility bills up to $200 a month". The grant is signed with the customer's key. Grants can narrow but never widen, and an agent cannot sign itself more authority. Payment mandates from Google's AP2 and delegation receipts from the IETF draft can be imported as grants once their own verifiers accept them (`contradish interop demo`).
2. **The system that moves the money checks it.** The bank's payment system, not the agent, decides whether a request is covered by a valid signed grant, using its own clock and its own reading of the request. It never relies on what the agent says the request is.
   - **Covered:** it runs.
   - **Not covered:** it is refused. That includes beyond the limit, a forged signature, a grant the agent wrote itself, or a replay.
   - **Two owners disagree:** it goes back to them.

   Every request gets a signed receipt, whether it ran or not.
3. **Nothing goes around it unnoticed.** The bank's own ledger is reconciled against the receipts. An effect with no receipt is flagged as a bypass, which covers an agent logging in with the customer's password instead of going through the check. The agent's own account of what it did is checked against the receipts too: confirmed, not done, or never requested.
4. **The person gets a receipt they can check themselves.** For each decision about them, the person receives what they were owed, every change since and who made it, whether each change came from someone entitled to make it, and a verdict:
   - **honored**: the decision is exactly what the authorized changes require;
   - **violated**: an unauthorized change explains the difference;
   - **differs**: the decision is different, and no single unauthorized change explains it.

   They can check it on a single offline web page. Two implementations written separately, Python and JavaScript, must agree on every verdict.

## What this settles in a dispute

| Question | Today | With receipts |
|---|---|---|
| Did the customer authorize this payment? | the agent vendor's word, or nobody's | a valid signed grant covers it, or it does not |
| Did the agent go beyond its instructions? | unknowable after the fact | the request was refused, or it ran with no receipt and reconciliation flags it |
| Did the agent do what it reported? | its own report | each claim is matched to a receipt |
| Has anyone edited the record since? | trust the operator | each receipt is chained and signed; an independent checker catches edits |

That gives a basis for a fair split of liability. An action covered by the customer's signed grant was the customer's. An action that ran without one was not.

## What it does not do

- **It does not stop an agent from holding the customer's password.** It makes every action taken that way visible as a bypass, which is what a bank needs in order to stop absorbing, or pushing onto customers, losses it cannot attribute.
- **A key is only as safe as the device that holds it.** contradish cannot tell a stolen key from its owner, and it does not yet handle revocation.
- **No bank runs it today.** The executor, receipts and verifier are built and tested, and two implementations agree on every verdict. Using them at a bank means placing the executor in front of an existing payments API, which is the first pilot.

## Where to go next

- docs/EXECUTION.md: the executor, receipts, reconciliation and the independent checker.
- docs/RECEIPT.md: the person's receipt, its three moments, and what it proves.
- docs/AUTHORITY.md: grants, narrowing, quorums and conflicts.
- docs/INTEROP.md: AP2 mandates and IETF delegation receipts as grants.
- The research behind all of this (why no model can work out from the words alone who authorized what, and what an agent may forget) is in README's research section and AGENTS.md.
