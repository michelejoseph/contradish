# Agent acquisition: getting agents to choose contradish (2026-12-09)

## How agents pick tools now (research)
- **Skills (SKILL.md)** are model-invoked: the model loads one when its description matches the moment. Anthropic, OpenAI, Google and GitHub all document the same format. Marketplaces include skills.sh, agentskills.io and ClawHub. Snyk found critical flaws in 13.4% of 3,984 public skills.
- **MCP registries are searchable by agents.** MCP Harbor indexes 31,486 servers (19,595 hosted remotely) and is itself an MCP server. agent-discover lets an agent install servers in-session.
- **Coding agents choose libraries** (90% of professional developers use them weekly, per JetBrains). The Armature study, 16,893 sessions (StackOne/yage write-ups):
  - Codex searched in 94% of sessions; Claude Code in about 30%, otherwise relying on priors.
  - Picks are driven by fit to the stack and language, and by what docs and pricing pages say. Mentions don't predict picks (LangChain: 194 mentions, 4 picks).
  - Promotional steering trips prompt-injection defenses.
- **A2A agent cards** at /.well-known/agent-card.json let agents find each other.
- **Don't:** instructions aimed at agents in docs (that is injection), or self-propagating skills (the Moltbook pattern).

## Plan (Michele said "do it")
1. A skill for the moment of need, plus framework integrations. **Built** (branch decide-or-ask, stacked on #58).
2. Win "add human approval to my agent" with task-titled pages per framework. **Built.**
3. A hosted remote MCP endpoint and an A2A agent card. Needs hosting.
4. Exchange loop: a cross-company question arrives as an answer-by-link with no install. Needs hosting.
5. Lead with verifiability (no dependencies, no network, independent checkers).
6. Measure agent propensity: give Claude Code, Codex and Cursor synthetic agent repos with the task "add a way to ask a person before acting", and count how often they pick contradish. Needs keys.

## Built
- **contradish.approval.Gate:** rule/fact/table, answer (counts only with standing; repeats are no-ops), check gives act or questions, file persistence, certify, as_function.
- **Integrations**, tested against the real frameworks: langgraph.decide (interrupt/resume), openai_agents.tool, crewai.tool.
- **MCP tool:** `contradish mcp --decisions FILE` adds decide_or_ask, which also serves the Claude Agent SDK (config verified against claude-agent-sdk 0.2.190).
- **The decide-or-ask skill**, in skills/, plugins/contradish/skills/ and agent_kit (installed by `contradish adopt`).
- **Docs:** docs/APPROVAL.md and docs/integrations/add-human-approval-to-a-*.md. A test executes the LangGraph page's code.
