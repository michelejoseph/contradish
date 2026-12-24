# Who writes the rules coding agents follow? (2026-12-09)

## Why this
- Agents read AGENTS.md and CLAUDE.md at the start of every session. GitHub has about 1.4M AGENTS.md files and 1.1M CLAUDE.md files (Sharma, UW, via The New Stack, Dec 1 2026).
- Agents increasingly edit those files themselves. That is contradish's standing question at the widest point of contact.
- Approval fatigue: users approve 93 to 97% of permission prompts, and auto mode is now the default in Claude Code.
- Incidents (PocketOS, Replit) are about agents acting without asking.

## Built (branch rules-guard)
- **contradish/rules_guard.py:** census, check, codeowners and study.
  - AI authorship counts only when disclosed: an AI author or committer, a Co-authored-by trailer, or "Generated with".
  - Guardrail lines are classified by keyword (a tightened ask pattern). Rewordings, judged by similarity, and moved lines are not counted as removals.
- **CLI** `contradish rules`, and the GitHub Action `michelejoseph/contradish/rules@main`. The action installs contradish from its own ref; writes the job summary and annotations; has strict and owners options. Simulated locally.

## Study: 200 most-starred repos pushed since Oct 2026
- 124 have instruction files at HEAD (112 AGENTS.md, 58 CLAUDE.md, 29 Copilot, 11 GEMINI.md, 2 .cursorrules).
- 115 were analyzed (9 skipped: timeouts or an encoding error).
- **Always-loaded files only:** 8,164 commits since 2025-06-01, at least 23% (1,850) by disclosed AI. 78 repos have AI commits. In 18 of the 91 repos with five or more commits, AI wrote most of them.
- **By quarter:** 178 commits in 2025Q3, 2,560 in 2026Q4 (to Dec 9).
- 85% of disclosed AI commits name Claude, because Claude Code signs by default. This is NOT a vendor comparison.
- **Guardrail removals:**
  - 150 AI-only-core commits were flagged.
  - A hand-checked sample: 16 of 30 genuine (53%), so about 80 genuine (95% range about 55 to 105).
  - Verified examples: opencode "Never bypass Git hooks / no --no-verify", transformers "Do not open a PR for someone else's issue without explicit approval", vllm "Never use system python3".
- First pass, including skills: mostly skill-folder churn. Line-level counts are noise without the rewording filter. Never headline the keyword totals.
- **Data:** results/rules-study-2026-12-09/ (summary, repos, flagged removals, labeled sample, population).

## Next
- Get the action used in public repos. Each use shows contradish in workflows and PR summaries.
- The finding is the shareable piece: "23% of the rules your agents follow were written by agents".
- An optional follow-up study: measure undisclosed AI with other signals, such as the commit-time patterns tools leave.
