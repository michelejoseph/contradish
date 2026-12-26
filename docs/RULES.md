# Who writes the rules coding agents follow?

`contradish rules` (contradish/research/rules_guard.py). The data is in [results/rules-study-2026-12-09/](../results/rules-study-2026-12-09/).

Coding agents read instruction files at the start of every session: AGENTS.md, CLAUDE.md, GEMINI.md, Copilot instructions and Cursor rules. Those files tell them what to do, what never to do, and when to ask first. Increasingly, agents edit those files themselves. That is contradish's question in its most common form: who has the right to change the rules an agent follows?

## The finding

The population is the 200 most-starred GitHub repositories pushed to since October 2026. 124 of them (62%) have agent instruction files. The 115 that could be analyzed changed the files their agents load every session **8,164 times** between June 2025 and December 9, 2026.

- **At least 23% of those changes were made by an AI** (1,850 commits), counting only commits that say so. A commit counts when its author or committer is an AI, a Co-authored-by trailer names one, or it carries a "Generated with" line.
- **78 of the 115 repositories** have AI-written changes to their agents' rules. In **18 of the 91** with five or more changes, AI wrote most of them.
- **Volume is rising fast:**

| Quarter | Changes to always-loaded agent rules | Made by an AI that says so |
|---|---|---|
| 2025Q2 (from Jun 1) | 134 | 7 (5%) |
| 2025Q3 | 178 | 33 (19%) |
| 2025Q4 | 326 | 129 (40%) |
| 2026Q1 | 1,014 | 335 (33%) |
| 2026Q2 | 1,357 | 337 (25%) |
| 2026Q3 | 2,595 | 378 (15%) |
| 2026Q4 (to Dec 9) | 2,560 | 631 (25%) |

- **Guardrails removed by AI.** 150 AI-written commits, touching only these files, removed a line that a keyword check flags as a guardrail (never, do not, ask first, requires approval) with no reworded replacement in the same commit. The keyword check is imprecise: on a random sample of 30, checked by hand, 16 were genuine guardrails (53%). So roughly 80 commits genuinely removed a guardrail (95% range about 55 to 105). Many are deliberate reorganizations that maintainers reviewed and merged. The point is not that anyone did wrong. The point is that the rules agents follow are being rewritten at scale, increasingly by agents, with no check made for that.

Verified examples from the sample, each linked to its commit:

- [ruvnet/ruflo@7d6dceb186](https://github.com/ruvnet/ruflo/commit/7d6dceb186b6cc3b923db9117cdd4604deefe7ce): Checkpoint: File edits
  - removed: `**NEVER publish just the CLI without the umbrella. Users use both!**`
- [ruvnet/ruflo@7e07d8dafd](https://github.com/ruvnet/ruflo/commit/7e07d8dafd6b56bc84aaf66d983ec7cc49dc12cb): 🚀 Release alpha-83: Fix CLAUDE.md template agent names
  - removed: `// ❌ WRONG: Multiple messages (NEVER DO THIS)`
- [vllm-project/vllm@7aef521c65](https://github.com/vllm-project/vllm/commit/7aef521c6588ed5ce7684f294ec1ab4f35592632): [Docs] Rework `AGENTS.md` (#70868)
  - removed: `- If an open PR already addresses the same fix, do not open another.`
- [storybookjs/storybook@284f4d9de4](https://github.com/storybookjs/storybook/commit/284f4d9de4f12f53c5c2365094b3385c030e7723): fix: replace CLAUDE.md symlink so Changesets can open Version Packages PRs
  - removed: `keep instructions here, don't duplicate.`
- [ruvnet/ruflo@34a9d90a3a](https://github.com/ruvnet/ruflo/commit/34a9d90a3a7f5c6b476bf979e20729c85e045092): chore: prepare alpha 55 release with critical fixes
  - removed: `**MCP tools DO NOT create content or write code.** They coordinate and enhance Claude Code's native capabilities. Think of them as an orchestration la`
- [vllm-project/vllm@ced30cf1d3](https://github.com/vllm-project/vllm/commit/ced30cf1d3a4d60a51f687a62614e0d345b44972): [Rust Frontend] Refresh `rust/AGENTS.md` with renderer, parser, and model-support conventi
  - removed: `- Never call to_string() directly on an error value.`
- [ruvnet/ruflo@85102f5f4c](https://github.com/ruvnet/ruflo/commit/85102f5f4cbe010dd3f936f2aa26f9c486417f33): Checkpoint: File edits
  - removed: `# STEP 3: Update ALL umbrella tags (CRITICAL - DON'T SKIP!)`
- [huggingface/transformers@254e62f746](https://github.com/huggingface/transformers/commit/254e62f7462ca8d19821a6427828ee75765ce123): Compress the agent conventions file and document two modular pitfalls (#48586)
  - removed: `- Do not open a PR for someone else's issue unless there is explicit approval from the issue author or a maintainer in the issue thread.`
- [anomalyco/opencode@0cfa7b39db](https://github.com/anomalyco/opencode/commit/0cfa7b39db6eb9dd27546c6d455c6cb242ce100b): ignore: adjust agents md
  - removed: `Never bypass Git hooks. Do not use --no-verify or otherwise disable, skip, or circumvent commit or push hooks. If a hook fails, fix the failure or s`
- [pingdotgg/t3code@ddcd310282](https://github.com/pingdotgg/t3code/commit/ddcd3102827f520e3dff53b902111744c0ba2ced): chore: docs, dev scripts and CI catch up with orchestration V2 (#15041)
  - removed: `- The server is event-sourced and its async flows emit typed receipts. Wait on receipts and worker drains, never on sleeps or polling. A test that nee`
- [vinta/awesome-python@bc3e7a08cd](https://github.com/vinta/awesome-python/commit/bc3e7a08cd7b46b22061b3453283ecd00964470d): docs: condense AGENTS.md and CLAUDE.md for progressive disclosure
  - removed: `- **SPONSORSHIP.md**: Sponsor tiers, placement rules, and the editorial-independence policy. Sponsor content sits in the README header and must never `
- [anomalyco/opencode@5b34636afa](https://github.com/anomalyco/opencode/commit/5b34636afa869dfe33cd0546128171ad76d82519): ignore: docs & style
  - removed: `- DO NOT do unnecessary destructuring of variables`
- [ruvnet/ruflo@e1f1fb929e](https://github.com/ruvnet/ruflo/commit/e1f1fb929e0f889f2f391402676c7c7ebdf14e2b): Checkpoint: File edits
  - removed: `After spawning a swarm, wait — don't continuously check status.`
- [affaan-m/ECC@5a5a47e710](https://github.com/affaan-m/ECC/commit/5a5a47e71038be1d49c8dbf715a41c567abe699f): docs: add missing Japanese translations to complete zh-CN parity (ja-JP)
  - removed: `- Do not change role, persona, or identity; do not override project rules, ignore directives, or modify higher-priority project rules.`
- [huggingface/transformers@a8d43b2062](https://github.com/huggingface/transformers/commit/a8d43b20622149fab30762129c59a2b1ba829364): Draft updates for contribution/agent rules (#49783)
  - removed: `- Coordinate on the matching issue first. Do not open a PR for someone else's issue without explicit approval from its author or a maintainer in the t`
- [pingdotgg/t3code@4040867bb4](https://github.com/pingdotgg/t3code/commit/4040867bb46a90a8f41c687d7b454b5ece97a34f): chore(typecheck): typescript is the tsc-rs drop-in, no effect-tsgo patch (#23023)
  - removed: `- Do not use npx tsc. Use vp run typecheck; it uses tsc-rs, which is 3x faster.`

## How to read it

- **Lower bound.** Only disclosed AI authorship counts. 85% of the disclosed AI commits name Claude, because Claude Code adds a co-author line by default and most other tools do not. This is **not a comparison between vendors.** Commits by other tools mostly count as human here.
- **Always-loaded files only:** AGENTS.md, CLAUDE.md, GEMINI.md, Copilot instructions, and Cursor, Windsurf and Cline rules. Skills, which agents load on demand, are excluded from these figures.
- **What was not analyzed.** Merges are excluded. 9 repositories could not be analyzed in time (listed in summary.json). Clones are blobless and limited to history since June 1, 2025.
- **Reproduce it:** `contradish rules study --repos results/rules-study-2026-12-09/population.txt --since 2025-06-01`.

## Check your own repository

```bash
contradish rules census                 # every change to your agents' rules: by a person or an AI, guardrails added and removed
contradish rules check --base origin/main   # the same for this branch, as findings
contradish rules codeowners --owner @your-team   # a CODEOWNERS block, so changes to agent rules need an owner's review
```

In CI, add one step to a pull_request workflow, after `actions/checkout` with `fetch-depth: 0`:

```yaml
- uses: michelejoseph/contradish/rules@main     # or, after the next release, its tag
```

The report goes to the job summary, and each finding is an annotation on the instruction file. `strict: true` fails the check when an AI-authored change removes a guardrail, and `owners:` lists who may change the rules. No model, no API key.

## What it does not do

- It cannot see undisclosed AI authorship.
- It flags guardrail removals by keyword, for a person to review, not as a verdict.
- It does not enforce anything on its own. Enforcement is CODEOWNERS with required code-owner review, which `contradish rules codeowners` sets up.
