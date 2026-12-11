# Foreclosure (`contradish foreclose`)

**An action may not foreclose an answer that its rightful owners have not yet ruled out.**

Accelerated execution outpaces preference formation. People mostly find out what they want by meeting options and
consequences: trying things, disagreeing, changing their minds. Fast execution skips that. And an agent doesn't have to
decide a question that belongs to someone else in order to take it from them. It only has to act in a way that makes
some answers impossible.

- The COO and the CFO haven't agreed on a supplier, and the agent signs a three-year contract with one of them.
- The privacy lead hasn't decided how customer data may be used, and the agent ships it to a partner, or deletes the
  raw logs that research would have needed.

Each question is still formally open, but its answer has been settled in practice by an irreversible act. What is
consumed is the scarce resource: unresolved possibility, closed before anyone chose.

So, until a question that is someone's to decide is settled, every answer its owners could still give stays
achievable. Actions that keep them all achievable proceed at full speed. Actions that would make some impossible wait
for the owners, however confident the agent is about what they'd choose.

## Declaring what an action makes irreversible

For a question of the law that is someone's to decide (a rule):

```json
{"id": "sign-3yr-acme", "commits": {"supplier": "acme"}}
{"id": "delete-raw-logs", "excludes": {"data_use": ["anonymized research"]}}
```

- `commits` means the action acts as if this answer were chosen, so every other answer is foreclosed.
- `excludes` means the action makes these particular answers impossible.
- An action that declares neither forecloses nothing: it is reversible, and keeps its speed.

Facts aren't chosen, so nothing can foreclose them. Declaring one is an error.

An action can also carry a decision table (docs/ASK.md). Its `when` lists the decisions under which its declared
effects apply: an order that comes back "needs review" commits to nothing yet.

## Four verdicts

| Verdict | When |
|---|---|
| `PROCEED` | it forecloses no answer still open |
| `HOLD` | it would foreclose answers the owners haven't ruled out. It names them, what would remain, and whom to ask. If the law lists no possible answers for an open question, nothing shows that the action keeps them all achievable, so any action touching it holds |
| `ASK` | its own decision turns on open questions (docs/ASK.md) |
| `REFUSE` | it would lock in an answer against one the owners already gave |

`executed` lists irreversible actions already taken. Whatever they foreclosed while a question was still open is
reported as **lost**, and pending actions are judged against what is still achievable.

```bash
contradish foreclose demo
contradish foreclose check contradish/templates/foreclose_example.json
contradish foreclose certify FILE --out cert.json && python contradish/foreclose_check.py cert.json
contradish foreclose theory
```

In code, with the decision gate (docs/APPROVAL.md):

```python
gate.foreclose([{"id": "sign", "commits": {"supplier": "acme"}}, {"id": "trial-order"}])
```

## The demo

The COO and the CFO disagree on a supplier. The privacy lead hasn't decided how customer data may be used. The CEO
set the launch date.

- **The trial order, the privacy FAQ draft and the launch banners proceed.** They close off nothing anyone still has
  to decide.
- **The three-year contract holds.** It would decide the supplier in practice.
- **Shipping data to a partner holds**, and so does deleting the raw logs: each would decide data use.
- **Booking a venue for March is refused.** It goes against the date the CEO set.
- **One choice was already lost:** renewing the old vendor had foreclosed "decide later" on the supplier before
  anyone decided.

## The theorem, and the properties checked

**Preservation.** Letting every PROCEED action go ahead at once forecloses no answer to any open question: every
answer that was achievable stays achievable until its owners rule it out. And no hold is needless: each names an
achievable answer the action would make impossible.

`contradish foreclose theory` checks these on random worlds:

1. **Arrival order.** Shuffling the actions, the executed ones and the events changes no verdict.
2. **Preservation**, as above.
3. **No needless hold.** Every hold names achievable answers the action would make impossible, or an unbounded open
   question it would touch.
4. **Settled answers.** An action is refused exactly when it locks in against an answer already given.
5. **No laundering.** Values for governed rules passed in an action's situation change nothing.
6. **Reversible actions.** An action that declares nothing and has no decision table always proceeds.

On seeds 0, 1 and 2 with 1,000 worlds each, all six hold: 6,964 proceed, 3,997 hold and 2,602 are refused.

## Certificates

`contradish foreclose certify` writes a `contradish.foreclose_cert/1`. `contradish/foreclose_check.py` uses only the
standard library and imports nothing from contradish. From the law, the events and the declared actions, it
re-derives:
- which questions are settled and which are open;
- which answers are still achievable after the executed actions;
- each action's own decision and verdict;
- exactly which answers each held action would foreclose.

It agreed with contradish on 500 random certificates. It rejects a held action marked as proceeding, a misstated set
of foreclosed answers, hidden losses, and a refusal turned into a go-ahead.

## Limits

- **It depends on actions honestly declaring what they foreclose.** An undeclared side effect is invisible to it.
  Pairing it with execution receipts (docs/EXECUTION.md), where the system that acts refuses undeclared irreversible
  operations, narrows that gap.
- **It protects questions someone has recognized as open.** The deepest version of the worry is about preferences
  nobody has articulated yet, and nothing can protect a question no one has asked. That is one reason routing
  decisions to people matters beyond the mechanics: deciding is where new questions get noticed.
- **Answers are as fine-grained as the law lists them.** If a supplier question lists only "acme" and "brightline",
  a contract that forecloses a third option nobody listed is not caught.
- **It does not judge whether a held action is wise.** It reports what would be closed off, and whose call that is.
