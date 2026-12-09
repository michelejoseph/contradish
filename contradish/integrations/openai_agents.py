"""
Human approval for an OpenAI Agents SDK agent, only where it matters (docs/APPROVAL.md).

    from agents import Agent
    from contradish.approval import Gate
    from contradish.integrations.openai_agents import tool

    gate = Gate("decisions.json")
    agent = Agent(name="returns", instructions="Before any refund, call decide_or_ask; do exactly what it returns.",
                  tools=[tool(gate)])

The tool returns act=true with the decision, or act=false with the questions and whom to ask. The agent should then
not act and not decide those questions itself. Record answers with gate.answer(); check again with the tool.
"""
from __future__ import annotations


def tool(gate, name: str = "decide_or_ask"):
    from agents import function_tool
    return function_tool(gate.as_function(), name_override=name, strict_mode=False)
