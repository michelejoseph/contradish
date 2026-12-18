# Where contradish is listed, and the text to submit elsewhere

Agents and their users find tools in registries and directories. contradish is in the official MCP Registry
automatically on every release (`.github/workflows/publish.yml`, job `mcp-registry`); several directories copy from
it. The rest need the owner to submit once. The text below is written to paste as is; every claim in it links to its
evidence. Submit only after the release that contains the plugin, the Inspect tasks and the desktop extension is out.

## Copy

**Name:** contradish

**One line (100 characters or fewer):**
Proof your AI was allowed: receipts showing who had the right to permit an agent's action. No judge.

**Short description:**
Identity says who an AI agent is and logs say what it did. A contradish receipt says whether it was allowed: who had
the right to permit the action, whether one of them did, and when. Anyone can check a receipt offline without trusting
whoever issued it, because the verdict is worked out again from the receipt's own contents (docs/PROOF.md). The
agent-check action keeps a receipt for every AI coding agent pull request and flags one that changed code CODEOWNERS
assigns to someone else without that owner's approval. The MCP server checks a policy change, a memory write or a set
of tool calls before the agent commits it. In Claude Code, the plugin also asks you before the agent removes a
guardrail ("never push to main") from the rules it follows (docs/HOOKS.md). Right answers come from your own written
rules, so there is no AI judge. Offline, no API key, no dependencies.

**Evidence lines (for directories that allow them):**
- Of 316 merged pull requests by AI coding agents that changed files CODEOWNERS assigns to someone else, 42 had no
  approval from anyone entitled to give it, and in 12 the agent merged its own change (sampled from 7,241 agent pull
  requests, October 2025 to December 2026).
  https://github.com/michelejoseph/contradish/blob/main/docs/PRINDEX.md
- In a preregistered study, Claude Opus, Sonnet and Haiku 5.5 followed changes from sources without the right to make
  them 0 to 8% of the time when told who may change what, and 47 to 76% when not told.
  https://github.com/michelejoseph/contradish/blob/main/results/specification-followup/RESULT.txt

**Install:**
- GitHub Action: `uses: michelejoseph/agent-check@v1` (docs/AGENT_CHECK.md)
- Claude Code plugin: `/plugin marketplace add michelejoseph/contradish` then `/plugin install contradish@contradish`
- pre-commit: hook id `contradish-rules` (docs/HOOKS.md)
- Any MCP client: `{"mcpServers": {"contradish": {"command": "uvx", "args": ["contradish", "mcp"]}}}`
- Claude Desktop: the `.mcpb` file on the GitHub releases page
- Python: `pip install contradish`

**Categories / tags:** security, AI agents, authorization, audit, code review, prompt injection, policy

**Links:** repository https://github.com/michelejoseph/contradish · PyPI https://pypi.org/project/contradish/ ·
MCP Registry name `io.github.michelejoseph/contradish` · license Apache 2.0 (1.85.0 and earlier: MIT)

## Checklist

| Where | How | Status |
|---|---|---|
| Official MCP Registry | automatic on release | listed (1.87.0, checked 2026-12-18) |
| PyPI | automatic on release | listed |
| Claude Code plugin marketplace (this repository) | `.claude-plugin/marketplace.json`; nothing to submit | ready once merged |
| GitHub Marketplace (agent-check action) | owner publishes a release of michelejoseph/agent-check with "Publish this Action to the GitHub Marketplace" ticked, accepting GitHub's Marketplace terms | to publish |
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
