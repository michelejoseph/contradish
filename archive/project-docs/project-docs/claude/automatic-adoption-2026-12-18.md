# How contradish could be used without finding adopters one by one (research, 2026-12-18)

## The finding in one line
Nothing gets used automatically without someone deciding. What has changed is that a handful of gatekeepers now decide for millions: platform defaults, the agent standards at the Agentic AI Foundation, the official plugin directory, and insurance-backed certification. The path is to convince five gatekeepers, not five thousand users.

## Channel 1: agents choosing tools themselves (weak for a new tool)
- Agents favour incumbents and write custom code instead of adopting new tools (Armature Sept 2026: agents agreed on the same tool in 42% of cases; Amplifying: custom code was the top pick in 12 of 20 categories). ACL 2026: models favour well-established libraries over high-momentum ones.
- Codex web-searched in 94% of sessions vs about 30% for Claude Code, so clean docs and llms.txt matter for Codex.
- Verdict: keep llms.txt, a one-command install and MCP, but do not expect agents to discover and adopt contradish on their own.

## Channel 2: platform defaults (strongest, one gatekeeper)
- GitHub already runs security validation automatically on every third-party coding agent's code (CodeQL, advisory database, secret scanning), with no license. That is exactly how a check becomes universal.
- The gap contradish fills: since 1 September 2026 Copilot code review can approve pull requests and the approval counts toward required approvals; Copilot is not a CODEOWNERS principal and whether its approval satisfies code owner review is undocumented. An AI can now write and an AI can approve. Nobody checks whether anyone entitled took part.
- The official Claude Code plugin directory is pre-registered in every install and can suggest plugins for a directory. Inclusion is at Anthropic's discretion; the in-app form adds to the community marketplace only.

## Channel 3: standards that SDKs implement (slow, durable)
- Agentic AI Foundation (Linux Foundation) governs MCP, AGENTS.md, goose and, since 22 Oct 2026, Agent Skills. Seven working groups include identity and trust. AGENTS.md v1.1 is being drafted.
- MCP 2026-07-28 added a formal extensions framework; extensions go through public SEPs and land in Tier 1 SDKs. The roadmap names agent identity and enterprise security as a priority.
- Agents now rewrite their own instruction files: AI-attributed share of instruction-file commits in top repos rose from 6% to 22% (Sharma, UW); contradish's own rules study found at least 23%. AGENTS.md has about 1.4M files. A rule in AGENTS.md v1.1 that changes to instruction files need an entitled approver is the single highest-reach insertion point.

## Channel 4: compliance and insurance pull
- AIUC-1 (insurance-backed agent certification; ElevenLabs/Munich Re policy) makes tool authorization, tool-call logging and human approval of sensitive operations mandatory. The Q4 2026 release added third-party testing for accountability risk (E018) backed by a third-party evaluation report. contradish's instruments are a natural accountability evaluation.
- EU AI Act high-risk obligations (Art. 12 logging, Art. 14 oversight, Art. 26 deployer logs) now apply from 2 Dec 2027 (Digital Omnibus, Regulation 2026/1744). Pull, but later.
- Payments: proof of user authorization is being standardized at FIDO (AP2 and Mastercard Verifiable Intent, contributed April 2026). Interoperate, do not compete.

## The five gatekeeper moves, in order
1. GitHub: send the agent-index finding plus the human baseline, framed around AI-approves-AI since 1 Sept 2026, to GitHub's Copilot cloud agent security team; ask for an entitled-approver check in security validation, with contradish's open check as the reference.
2. Anthropic: submit the agent-check and rules plugins to the official directory form.
3. AAIF: propose to the AGENTS.md working group that instruction-file changes require a CODEOWNERS-entitled approver, citing the 6% to 22% and 23% data.
4. MCP: draft a SEP for an optional receipt extension (who was entitled, who permitted), aligned with the IETF receipt drafts.
5. AIUC: offer contradish's instruments as third-party accountability evaluations (E018).

Each needs the human baseline first: every gatekeeper will ask whether agents differ from people.
