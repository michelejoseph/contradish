# Add human approval to a CrewAI agent

Give a CrewAI agent a tool that says whether to act or whom to ask. It asks only when a person's answer would change the action, and only the people with the right to decide. How it chooses: [APPROVAL.md](../APPROVAL.md).

Requirements: `pip3 install contradish crewai`. contradish itself has no dependencies, runs locally and calls no model.

```python
from crewai import Agent
from contradish.approval import Gate
from contradish.integrations.crewai import tool

gate = Gate("decisions.json")     # who may decide what, and the rules: see APPROVAL.md

clerk = Agent(
    role="Returns clerk",
    goal="Process refunds by the store's rules",
    backstory="Before any refund you call decide_or_ask and do exactly what it returns; when it lists questions, "
              "you wait for those people instead of deciding.",
    tools=[tool(gate)],
)
```

The tool returns JSON with `act`, `decision`, `questions` and `message`. Record answers with `gate.answer(question, value, by=...)`.
