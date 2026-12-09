"""
contradish in the agent frameworks people build with (docs/APPROVAL.md). Each adapter is a few lines over
contradish.approval.Gate and imports its framework only when used, so contradish keeps no dependencies.

  contradish.integrations.langgraph      decide(gate, table, situation): pauses the graph with interrupt() until
                                         the right people answer; resumes when they have
  contradish.integrations.openai_agents  tool(gate): a decide_or_ask function tool for the OpenAI Agents SDK
  contradish.integrations.crewai         tool(gate): a decide_or_ask tool for CrewAI
  Claude Agent SDK, Claude Code and any MCP client: `contradish mcp --decisions FILE` adds a decide_or_ask tool
"""
