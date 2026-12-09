"""
Human approval in a LangGraph graph, only where it matters (docs/APPROVAL.md).

    from contradish.approval import Gate
    from contradish.integrations.langgraph import decide

    gate = Gate("decisions.json")                    # who may decide what, and the decision rules

    def refund_node(state):
        r = decide(gate, "refund", {"opened": state["opened"], "amount": state["amount"]}, id=state["order_id"])
        return {"refund": r.decision}

When no answer anyone with the right could give changes the decision, decide() returns at once. Otherwise it calls
LangGraph's interrupt() with the questions, whom to ask, and what each answer would do; the graph pauses (it needs a
checkpointer). Resume it with the answers:

    graph.invoke(Command(resume={"answers": [{"question": "restocking_fee", "value": 10, "by": "policy_owner"}]}),
                 config)

An answer from someone without the right is recorded and changes nothing, so the graph asks again.
"""
from __future__ import annotations


def decide(gate, table: str, situation: dict, id: str = None):
    from langgraph.types import interrupt
    r = gate.check(table, situation, id)
    while not r.act:
        reply = interrupt(r.to_dict()) or {}
        for a in reply.get("answers", []):
            gate.answer(a["question"], a["value"], by=a["by"], at=a.get("at"))
        r = gate.check(table, situation, id)
    return r
