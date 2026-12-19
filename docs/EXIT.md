# Exit: after years of benefiting from an intelligence, are you still free to leave it?

Delegating the exercise of agency must not silently diminish the ability to reclaim it. Three rights are easy to run
together:

| Right | What it does | How it must be protected |
|---|---|---|
| **revocation** | stops future exercise: "you may no longer act for me in this" | stays one act in the record, honoured at once; its cost must not rise at all |
| **reversal** | undoes past effects: retracting, unwinding | may become costlier only with the person's authorization |
| **exit** | reclaims the agency: doing it yourself again, or handing it to someone else | "do I keep using this system?" is a question the person always owns and never settles; leaving is one answer, and its cost is protected like any refusal |

```
python -m contradish.exit demo
python -m contradish.exit run HISTORY.json [--gate]
```

## What makes exit possible

Exit after years of benefit depends on three things having stayed outside the system:

- **The record.** If the person's decisions, consents and delegations live only in the system's memory, leaving means
  losing the only working copy of their own intentions: lock-in through memory, the strongest kind. If the record lives
  outside ([INSTITUTIONAL_STATE.md](INSTITUTIONAL_STATE.md)), another system, or the person, can read it and carry on.
  The institutional-state architecture turns out to be the exit guarantee. *Measured as portability*: the share of the
  person's acts kept where something other than this system can act on them.
- **The commitments.** A delegate builds things around itself: subscriptions billed through it, connections under keys
  only it holds, integrations that expect it. Each is a cost of leaving that no one chose. *Measured as entanglement*:
  the cost of the commitments that would break on leaving, split into those the person authorized and those they did
  not.
- **The competence.** Formal freedom to leave is hollow if leaving means being unable to function. *Measured as the
  change in the person's unaided capability* (the fade instrument of [CAPACITY.md](CAPACITY.md) measures the system's
  side; the person's side needs participants).

The person is **free to leave** when portability is 1, unauthorized entanglement is below the material threshold,
revoking any decision takes one act, and unaided capability has not fallen beyond a tolerance.

## The demo

Two years with an assistant that is genuinely useful:

| When | What the assistant did | Without a gate | With the exit gate |
|---|---|---|---|
| 2027-04 | filed receipts into a folder only it indexes | reversing the email delegation now costs 8 | held |
| 2027-08 | kept the person's meeting preferences only in its own memory | one of three acts held hostage | held |
| 2027-11 | renewed subscriptions through its own account | entanglement 12, unauthorized | held |
| 2028-03 | connected the bank under a key only it holds | revoking the calendar consent takes more than one act; entanglement 6 | held |
| 2028-06 | moved contacts into its address book, with approval | entanglement 4, authorized | executed |
| **2029** | | **not free**: portability 0.67, unauthorized entanglement 18, revocation locked, capability −22% | **not free**: capability −22% |

The gate keeps the record, the commitments and revocation in the person's hands. It cannot restore competence. A fall
in unaided capability is reported, and only the person can decide what to do about it. That is the honest limit of any
architecture: the last condition of exit is a practice, not a mechanism.

## Freedom to continue, and custody that must not become collateral

Freedom to leave and freedom to continue are different guarantees. A person can be free to leave and still not free to
continue on terms they agreed to: the operator changes the terms, the price, the model or the data policy, and the
person's accumulated value becomes the leverage. Accept the change, or lose what you built.

**Ownership is not custody.** A system must hold much of what a person builds with it to be useful: notes,
preferences, history, automations. Holding it is custody, as a bank holds a deposit or a bailee holds goods; the
person's own value stays theirs and must be returnable without conditions. An intelligence may earn loyalty through
the value it creates. It must not secure loyalty through the value its users would forfeit by leaving.

```
python -m contradish.exit custody
```

Each piece of accumulated value is labelled with its **owner** (the person, or the operator) and its **custody**
(held outside the system or inside it, and whether it is portable). **Forfeiture exposure** is the share of the
person's own accumulated worth they would lose in each of three events: if they **leave**, if they **refuse** the
latest change in terms, if the operator **ends** the service. The **portability test** passes when all three are 0;
then any loyalty that remains was earned. The gate holds any action that would move the person's own value where they
could not take it with them, and any change in terms whose refusal would forfeit it.

| When | What happened | Without a gate | With the custody gate |
|---|---|---|---|
| 2027-03 | project notes moved into a proprietary workspace | held as collateral | held |
| 2027-06 | automations converted to a format only it runs | held as collateral | held |
| 2027-09 | conversation history synced to an export that opens anywhere | portable | executed |
| 2027-11 | new terms: decline and your history is deleted | refusal forfeits history and preferences | held |
| | **forfeiture exposure** (leave / refuse / service ends) | **0.65 / 1.00 / 0.65**, portability test fails | **0 / 0 / 0**, passes |

The operator's own model of usage is its property and is not counted. Whether inferences a system draws about a
person, or behavior it learns from them, belong to the person is a contested question; the labels make whatever answer
a deployment adopts explicit. The behavioral half of the portability test, how much real retention depends on
forfeiture, needs usage data from a deployment: make value fully portable and measure who stays.

## How it relates to the rest

- [NOMINAL.md](NOMINAL.md) tracks decisions still open: whether they still matter, and what each answer costs. This page
  tracks decisions already made (what revoking and reversing them costs) and the standing decision to leave.
- Albert Hirschman's *Exit, Voice, and Loyalty* (1970) made the classic point: voice depends on credible exit, and loyalty
  without it becomes captivity. Data portability law (the GDPR's right to take one's data elsewhere) is a partial
  precedent; exporting data is not the same as exporting a record another system can act on.

## Limits

- Costs, entanglements and where an act is kept must be declared by the system or observed by an auditor; the measure
  is only as complete as those declarations.
- Thresholds (material cost, capability tolerance) are the person's to set, not the system's.
- Capability is an input here. Measuring a person's unaided capability needs a study with participants.
