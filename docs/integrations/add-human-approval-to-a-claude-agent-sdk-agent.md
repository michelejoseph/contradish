# Add human approval to a Claude Agent SDK agent

Give an agent built on Claude's Agent SDK, or any MCP client (Claude Code, Cursor and others), a `decide_or_ask` tool. It asks only when a person's answer would change the action, and only the people with the right to decide. How it chooses: [APPROVAL.md](../APPROVAL.md).

Requirements: `pip3 install contradish claude-agent-sdk`. contradish itself has no dependencies, runs locally and calls no model. The rules come from a file the operator sets, not from the agent.

```python
from claude_agent_sdk import ClaudeAgentOptions, query

options = ClaudeAgentOptions(
    mcp_servers={"contradish": {"type": "stdio", "command": "contradish",
                                "args": ["mcp", "--decisions", "decisions.json"]}},
    allowed_tools=["mcp__contradish__decide_or_ask"],
    system_prompt=("Before any refund, call decide_or_ask with table 'refund' and the facts. If act is true, do "
                   "exactly that; if not, do not refund and do not choose an answer yourself."),
)

async for message in query(prompt="Refund order 1042: opened, delivered 5 days ago.", options=options):
    print(message)
```

In Claude Code or another MCP client, add the same server to `.mcp.json`:

```json
{"mcpServers": {"contradish": {"command": "contradish", "args": ["mcp", "--decisions", "decisions.json"]}}}
```

Write `decisions.json` with `contradish.approval.Gate` (see APPROVAL.md) or start from `contradish/templates/decisions_example.json`. Record answers with `Gate("decisions.json").answer(...)`. The tool reads the file on every call.
