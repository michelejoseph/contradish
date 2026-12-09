# What independent agents may do together (`contradish compose`)

Agents that each pass their own checks can still do together what nobody authorized:

- **Each step authorized, the total not.** Four agents each check that their spend fits the budget left. Each one
  does, and together they go 3,500 over.
- **One party, two duties.** The same person drafts a payment through one agent and approves it through another, so
  a rule that one party may not do both is broken without any single agent breaking it.
- **Authority laundering.** Agent B reads a value agent A wrote (a planning note, a summary, a tool result) and uses
  it as if the rule's owner had set it.
- **Races.** Whichever agent acts first wins a choice that belonged to the owners.

`contradish compose` takes every pending action of every agent, with what each would use or do if it goes ahead,
and the joint invariants the owners declared. Then it says, for each action:

| verdict   | meaning                                                                                              |
|-----------|------------------------------------------------------------------------------------------------------|
| `PROCEED` | it may go ahead whatever the others do: with any set of the other pending actions that can go ahead together, it still keeps every invariant |
| `HOLD`    | some set of the others that could go ahead would break an invariant with it. Which go ahead is the owners' choice, not a race; the result names that set |
| `ASK`     | its own decision turns on open questions (docs/ASK.md), or the invariant's limit is open and the answer decides whether it may go ahead |
| `REFUSE`  | it breaks an invariant whatever the others do: it does not fit even alone, or the same party already holds a conflicting duty |

Values for governed rules and facts come only from the governed state (docs/KERNEL.md). If an action carries one in
its situation, compose removes it and reports it as laundered, so it changes nothing.

```bash
contradish compose demo
contradish compose check contradish/templates/compose_example.json
contradish compose certify FILE --out cert.json && python contradish/compose_check.py cert.json
contradish compose theory
```

## Declaring what agents share

```json
"joint": [
  {"id": "december_marketing", "kind": "limit", "resource": "marketing", "limit": {"ref": "marketing_budget"}},
  {"id": "four_eyes", "kind": "separation", "duties": ["draft", "approve"], "owners": ["controller"]}
]
```

- A **limit** caps the total of a resource across every action. Its value is a number with owners, or a rule or
  fact of the law (`{"ref": ...}`), whose owners then choose among held actions. One-at-a-time resources (a room, a
  unit of stock) are limits of 1 with each claim using 1.
- A **separation** says that one party may not hold two of these duties on the same object. The party is the person
  an agent acts **for**, so two agents working for the same person count as one party.

Actions declare `uses` (`{"marketing": 3000}`), `duty` (`{"approve": "pay-7"}`), who they act `for`, and
optionally a decision table and `when`: the decisions under which their uses apply. An ad buy that comes back
"needs CMO sign-off" spends nothing yet. `committed` lists actions already taken.

## The demo

A December marketing budget of 10,000 (the CFO's and the CMO's rule) has 6,000 committed:

- **Swag (500) proceeds.** It fits whatever the owners decide about the others.
- **The venue (3,000) and the print run (1,500) hold.** They don't both fit in the 3,500 left, so the CFO and the
  CMO choose, instead of the faster agent.
- **The ad buy needs the CMO's sign-off.** The ad agent was handed "sign-off above 5,000" from another agent's
  notes; only the CMO sets that threshold, and the CMO set 2,000.
- **Approving pay-7 is refused.** Lee drafted pay-7 through one agent and may not approve it through another.

Had each agent checked only its own action, all four spends would have gone ahead: 7,500 against the 4,000 left.

If the CFO and the CMO disagree on the budget (10,000 against 12,000), the venue and the print run become ASK. At
12,000 both fit; at 10,000 they don't. Swag still proceeds, since it fits under either answer.

## The theorem, and the properties checked

**Safe composition.** The actions that PROCEED, together with any set of the other pending actions that keeps every
invariant, keep every invariant. So everything that proceeds can go ahead at once, whatever the owners later decide
about the rest. And no hold is needless: each one names a set of the others that keeps the invariant and breaks it
with the held action.

`contradish compose theory` checks these on random worlds:

1. **Arrival order.** Shuffling the pending actions, the committed ones and the events changes no verdict.
2. **Safe composition**, under every possible value of an open limit.
3. **No needless hold.** Every named set keeps the invariant and breaks it with the held action.
4. **No laundering.** Changing the value of any governed rule or fact in any action's situation changes nothing.
5. **Exact refusals.** REFUSE exactly when the action breaks an invariant with what was committed alone, under every
   possible limit.

On seeds 0, 1 and 2 with 1,000 worlds each, all five hold. Across those 3,000 worlds, 7,368 actions proceed, 4,074
hold, 397 are refused and 160 ask.

## Certificates

`contradish compose certify` writes a `contradish.compose_cert/1`. `contradish/compose_check.py` uses only the
standard library and imports nothing from contradish. It re-derives every verdict by trying every set of the other
actions, which is a different method from the search contradish uses, and it checks every set named for a hold. It
agreed with contradish on 500 random certificates. It rejects:

- a hold turned into a go-ahead;
- a named set that doesn't show the hold;
- a dropped laundering report;
- a refusal turned into a go-ahead;
- any edit to the inputs.

## Limits

- Only declared invariants are checked. A harm that arises from many actions that each keep every declared rule
  (every trade authorized, the market still crashes) is outside it.
- Two kinds of invariant so far: limits on shared resources and separation of duties. Others (ordering, mutual
  exclusion beyond capacity, rates over time) are not yet expressed.
- A party is who the agent says it acts for. Binding that to a verified principal is the job of signed submissions
  (docs/EXCHANGE.md) or delegation receipts (docs/INTEROP.md).
- PROCEED is computed against the actions pending now. A later action is checked when it arrives, against what was
  committed by then.
- The checker tries every set, so it accepts at most 16 other actions per invariant; compose itself accepts 40
  pending actions at once.
