# Add human approval to a LangGraph agent

Pause a LangGraph graph for a person's answer only when that answer would change what the agent does, and ask only the people with the right to decide. `contradish.integrations.langgraph.decide` wraps LangGraph's `interrupt()`. How it chooses what to ask: [APPROVAL.md](../APPROVAL.md).

Requirements: `pip3 install contradish langgraph`. contradish itself has no dependencies, runs locally and calls no model. The graph needs a checkpointer, as for any interrupt.

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from contradish.approval import Gate
from contradish.integrations.langgraph import decide

gate = Gate("decisions.json")     # who may decide what, and the rules: see APPROVAL.md

class State(TypedDict, total=False):
    order_id: str
    opened: bool
    days_since_delivery: int
    refund: str

def refund(state: State):
    r = decide(gate, "refund", {"opened": state["opened"], "days_since_delivery": state["days_since_delivery"]},
               id=state["order_id"])
    return {"refund": r.decision}

builder = StateGraph(State)
builder.add_node("refund", refund)
builder.add_edge(START, "refund")
builder.add_edge("refund", END)
graph = builder.compile(checkpointer=InMemorySaver())

config = {"configurable": {"thread_id": "order-1042"}}
out = graph.invoke({"order_id": "order-1042", "opened": True, "days_since_delivery": 5}, config)
# If the decision depends on an open question, out["__interrupt__"][0].value holds the questions, whom to ask
# and what each answer would do. Otherwise out["refund"] is already decided.

out = graph.invoke(Command(resume={"answers": [
    {"question": "item_recalled", "value": False, "by": "manufacturer"},
    {"question": "restocking_fee", "value": 10, "by": "policy_owner"},
]}), config)
out["refund"]      # "refund less 10%"
```

What happens:
- When nothing open can change the decision, `decide` returns at once and the graph never pauses.
- When it can, the graph pauses with the fewest questions that decide it.
- Resume with answers. Answers from people without the right count for nothing, so the graph pauses again. Each answer is recorded once, even though LangGraph re-runs the node on resume.
- Answers are kept in `decisions.json` and apply to every later action they settle.
