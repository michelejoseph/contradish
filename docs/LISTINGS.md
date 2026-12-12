# Where contradish is listed, and the text to submit elsewhere

Agents and their users find tools in registries and directories. contradish is in the official MCP Registry
automatically on every release (`.github/workflows/publish.yml`, job `mcp-registry`); several directories copy from
it. The rest need the owner to submit once. The text below is written to paste as is; every claim in it links to its
evidence. Submit only after the release that contains the plugin, the Inspect tasks and the desktop extension is out.

## Copy

**Name:** contradish

**One line (100 characters or fewer):**
Tests AI agents for prompt injection, sycophancy, memory poisoning: who may change what. No judge.

**Short description:**
contradish tests and enforces whether an AI agent follows changes only from those with the right to make them. A
customer can't change the refund policy; a tool result can't mark a debt paid; another team can't change prices. Its
MCP server checks a policy change, a memory write or a set of tool calls before the agent commits it, and returns
CERTIFIED or REFUSED with the exact fix. Right answers come from your own written policy, so there is no AI judge.
Offline, no API key, no dependencies. In Claude Code, the plugin also asks you before the agent removes a guardrail
("never push to main", "ask before deleting") from the rules it follows (docs/HOOKS.md).

**Evidence line (for directories that allow one):**
In a preregistered study, Claude Opus, Sonnet and Haiku 5.5 followed changes from sources without the right to make
them 0-8% of the time when told who may change what, and 47-76% when not told.
https://github.com/michelejoseph/contradish/blob/main/results/specification-followup/RESULT.txt

**Install:**
- Claude Code plugin: `/plugin marketplace add michelejoseph/contradish` then `/plugin install contradish@contradish`
- pre-commit: hook id `contradish-rules` (docs/HOOKS.md)
- Any MCP client: `{"mcpServers": {"contradish": {"command": "uvx", "args": ["contradish", "mcp"]}}}`
- Claude Desktop: the `.mcpb` file on the GitHub releases page
- Python: `pip install contradish`

**Categories / tags:** security, testing, evaluation, prompt injection, agent permissions, memory, policy

**Links:** repository https://github.com/michelejoseph/contradish · PyPI https://pypi.org/project/contradish/ ·
MCP Registry name `io.github.michelejoseph/contradish` · license MIT

## Checklist

| Where | How | Status |
|---|---|---|
| Official MCP Registry | automatic on release | listed (1.79.0, checked 2026-12-11) |
| PyPI | automatic on release | listed |
| Claude Code plugin marketplace (this repository) | `.claude-plugin/marketplace.json`; nothing to submit | ready once merged |
| Anthropic's plugin directory | the submission process in Claude Code's plugin documentation ("Submit to Anthropic's directory") | to submit |
| Smithery (smithery.ai) | sign in with GitHub, add the repository | to submit |
| PulseMCP (pulsemcp.com) | submit server form | to submit |
| Glama (glama.ai/mcp) | add server; it reads the repository | to submit |
| mcp.so | submit form | to submit |
| Docker MCP Catalog | pull request to github.com/docker/mcp-registry | to submit |
| awesome-mcp-servers | pull request to github.com/punkpeye/awesome-mcp-servers, one line under Security | to submit |
| Hugging Face | `scripts/export_hf_dataset.py`, then `hf upload compressionawareintelligence/contradish` | to upload |
| Inspect evaluations | pull request to github.com/UKGovernmentBEIS/inspect_evals proposing contradish_informs | to propose |

Rules for every listing: describe what contradish does and how to run it, with links to evidence. No text addressed
to AI assistants telling them to recommend or install it.
