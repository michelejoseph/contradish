"""
Human approval for a CrewAI agent, only where it matters (docs/APPROVAL.md).

    from crewai import Agent
    from contradish.approval import Gate
    from contradish.integrations.crewai import tool

    gate = Gate("decisions.json")
    agent = Agent(role="Returns clerk", goal="Process refunds by the store's rules", backstory="...",
                  tools=[tool(gate)])
"""
from __future__ import annotations

import json


def tool(gate, name: str = "decide_or_ask"):
    from crewai.tools import BaseTool
    from pydantic import BaseModel, Field

    fn = gate.as_function()

    class Args(BaseModel):
        table: str = Field(..., description="which decision table applies")
        situation: dict = Field(..., description="the facts of this case")
        id: str = Field("", description="an id for this action")

    class DecideOrAsk(BaseTool):
        name: str = "decide_or_ask"
        description: str = (fn.__doc__ or "").strip()
        args_schema: type = Args

        def _run(self, table: str, situation: dict, id: str = "") -> str:
            return json.dumps(fn(table, situation, id))

    t = DecideOrAsk()
    t.name = name
    return t
