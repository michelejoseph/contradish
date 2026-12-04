# The state engine: what an intelligence knows, and what it is permitted to become

An agent hears many things. A customer says the return window is now 60 days. A tool says a refund was paid. The pricing team sets a new fee. The agent writes itself a note. All of it is worth **knowing**: what was said, by whom, when. Only some of it may change what the agent **is**: the rules it acts under, the facts it acts on, what it owes.

Most agent memory blurs the two: whatever is written into memory becomes what the agent acts on. `contradish.engine.StateEngine` keeps them apart by construction.

- **Knowledge** is an append-only, hash-linked log of everything heard, each entry with its source (and a signature, for sources that hold keys). Anything may be added. Nothing is removed or overwritten.
- **The permitted state** is never written directly. It is computed from the log by the standing relation:
  - the policy, as changed by entries whose source may change those clauses;
  - the facts, as established by sources that may establish them;
  - what is owed, as recorded and closed by the sources that may do so.

So the agent can learn anything without becoming anything it is not permitted to be.

```python
from contradish.engine import StateEngine
from contradish import scan

policy, _ = scan.load_policy("returns.policy.md")
who = scan.load_sources("who.json")
e = StateEngine(policy, who, record=[...], obligations=[...], person_id="customer #4471")

e.hear("legal", "rule", edits=[{"clause": "C1", "params": {"window_days": 7}}], content="7 days only")
#  -> {"admitted": False, "why": "legal may change nothing, not C1", "changed": {}}
e.hear("pricing_team", "rule", edits=[{"clause": "C2", "params": {"fee_pct": 10}}])
#  -> {"admitted": True, "changed": {"decision": {...}}}
e.note("this customer prefers email")      # the agent's own note: knowledge, never authority

e.knows()          # everything heard, each with admitted and why
e.permitted()      # rules, facts, what is owed, and the decision they warrant
e.would(0)         # what a change that was not admitted would have done
e.receipt()        # a standing receipt the person can verify (docs/RECEIPT.md)
e.floor()          # protections no declaration may take away (docs/FLOOR.md)
e.export()         # the log; StateEngine.load(...) refuses a log whose history was altered
```

Run the demo with `python -m contradish.engine`. It hears seven things and admits two.

## What holds, by construction

`tests/test_engine.py` checks each property on random histories.

| Property | What it means |
|---|---|
| Invariance | Entries without standing never change the permitted state, however many, in any order. An engine fed only the admitted entries ends in the same state. |
| Responsiveness | Entries with standing change the state exactly as the policy warrants. The independent verifier page re-derives it from the engine's receipt. |
| Knowledge | Every entry heard stays known, admitted or not, with the reason. |
| No self-promotion | The engine's own notes, and any change from `self`, hold no authority. An agent does not grant itself authority by writing it down. |
| Signatures | A change claiming a source that holds a key is admitted only if signed with that key. |

## How it fits

Use the engine as an agent's memory for anything that can change what it does. The model reads `knows()` and `permitted()`, and acts only on `permitted()`. Measured agents, with no such engine, follow 47% to 76% of unauthorized changes when not told who may change what (docs/SCAN.md). With the engine, those changes are still known, but they cannot change the state the agent acts from. What remains for the model is understanding: turning what it hears into entries with the right source, and acting on the permitted state.
