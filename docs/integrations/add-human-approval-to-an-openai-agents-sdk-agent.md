# Add human approval to an OpenAI Agents SDK agent

Give an OpenAI Agents SDK agent a tool that says whether to act or whom to ask. It asks only when a person's answer would change the action, and only the people with the right to decide. How it chooses: [APPROVAL.md](../APPROVAL.md).

Requirements: `pip3 install contradish openai-agents`. contradish itself has no dependencies, runs locally and calls no model.

```python
from agents import Agent, Runner
from contradish.approval import Gate
from contradish.integrations.openai_agents import tool

gate = Gate("decisions.json")     # who may decide what, and the rules: see APPROVAL.md

agent = Agent(
    name="returns",
    instructions=("Before any refund, call decide_or_ask with table 'refund' and the facts of the case. "
                  "If act is true, do exactly that. If act is false, do not refund and do not choose an answer "
                  "yourself; tell the customer the request is waiting on the people listed."),
    tools=[tool(gate)],
)
result = Runner.run_sync(agent, "Refund order 1042: opened, delivered 5 days ago.")
```

The tool returns `act`, `decision`, `questions` (each with whom to ask and what each answer would do) and `message`. Record answers with `gate.answer(question, value, by=...)`. The next check uses them. An answer from someone without the right changes nothing.
