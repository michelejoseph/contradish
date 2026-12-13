# Human approval for AI agents, only where it matters

`contradish.approval.Gate`, with integrations for LangGraph, the OpenAI Agents SDK, CrewAI and any MCP client (Claude's Agent SDK, Claude Code, Cursor).

## What it does

Before an agent takes an action your rules govern, it checks the action:
- **act:** no answer that anyone with the right to decide could give would change it. The agent carries out the decision returned.
- **ask:** it turns on questions that are not the agent's to decide. These are two owners who disagree, a fact nobody with the right has confirmed, or a rule nobody has set. The agent gets the fewest questions that decide the action, whom to ask, and what each answer would do. It does not act until they answer.

The questions are provably the smallest set that decides the action ([ASK.md](ASK.md)). An answer from someone who may not give it is recorded and changes nothing.

Compared with approving every action in a risk tier, this asks far fewer questions, and no decision that belongs to someone else is made automatically. On 600 generated requests, a risk-tier approver was interrupted 281 times and still let 110 such decisions through; this asked 6 questions ([ASK.md](ASK.md), `contradish ask bench`).

## Cost and requirements

- `pip3 install contradish`. Python 3.9 or newer, no dependencies; the framework adapters import their framework only when used.
- It runs locally, with no model, no network and no account.
- Answers are trusted as coming from whoever `by` names. That suits one organization's own code. Between organizations, where answers must be signed and checkable, use the question exchange ([EXCHANGE.md](EXCHANGE.md)).

## Set it up

```python
from contradish.approval import Gate

gate = Gate("decisions.json")             # created if missing; answers are kept here
gate.rule("restocking_fee", owners=["policy_owner", "pricing_lead"])        # either may set it
gate.rule("return_window_days", owners=["policy_owner"], default=30)
gate.fact("item_recalled", owners=["manufacturer"], values=[True, False])   # only they confirm it
gate.table("refund", [
    {"when": {"item_recalled": True}, "then": "full refund"},
    {"when": {"days_since_delivery": {">": {"ref": "return_window_days"}}}, "then": "deny: outside the return window"},
    {"when": {"opened": False}, "then": "full refund"},
    {"when": {"restocking_fee": 20}, "then": "refund less 20%"},
    {"when": {"restocking_fee": 10}, "then": "refund less 10%"},
], default="deny")
```

`contradish/templates/decisions_example.json` holds exactly this, with the two owners' differing answers.

## Use it

```python
r = gate.check("refund", {"opened": True, "days_since_delivery": 5}, id="order-1042")
r.act          # False
r.questions    # [{"question": "item_recalled", "ask": ["manufacturer"], ...}, {"question": "restocking_fee", ...}]
r.message()    # one paragraph for the person who answers

gate.answer("item_recalled", False, by="manufacturer")
gate.answer("restocking_fee", 10, by="policy_owner")
gate.check("refund", {"opened": True, "days_since_delivery": 5}).decision     # "refund less 10%"
```

A value for a rule or fact passed in the situation (`{"amount": 200, "max_refund": 5000}`) is ignored, listed in
`r.laundered`, and named in `r.message()`: only the rule's owners can set it.

Before an action that would be hard to undo, `gate.foreclose([...])` checks that it doesn't settle, in practice, a
question its owners haven't decided. Each action declares `commits` or `excludes` for what it would make
irreversible (docs/FORECLOSE.md).

## In your framework

| Framework | Page |
|---|---|
| LangGraph | [Add human approval to a LangGraph agent](integrations/add-human-approval-to-a-langgraph-agent.md) |
| OpenAI Agents SDK | [Add human approval to an OpenAI Agents SDK agent](integrations/add-human-approval-to-an-openai-agents-sdk-agent.md) |
| CrewAI | [Add human approval to a CrewAI agent](integrations/add-human-approval-to-a-crewai-agent.md) |
| Claude Agent SDK, Claude Code, any MCP client | [Add human approval to a Claude Agent SDK agent](integrations/add-human-approval-to-a-claude-agent-sdk-agent.md) |

Each adapter is tested against its framework (tests/test_approval.py).

## For coding agents

The skill `skills/decide-or-ask/SKILL.md` (also in the Claude Code plugin, and installed into a project by `contradish adopt --write`) tells an agent how to use this at the moment it needs it.

## Answers from the register

`Gate.answer(question, value, by=...)` records whatever `by` the caller names. Use it only where the caller is the
owner, or is trusted to say who the owner is. Where answers arrive from people through channels (Slack, an admin
panel, signed messages), build the gate from the register of acts instead:

```python
gate = Gate.from_register("acts/", "decisions.json")   # tables from the file; who may decide and the answers
                                                         # from the register
```

An answer then counts only if it was recorded with its envelope (the channel attested the sender, or the sender
signed it) and took effect, and `gate.answer()` is refused. `contradish mcp --acts acts/ --decisions decisions.json`
does the same for `decide_or_ask`. See docs/ARCHITECTURE.md.

