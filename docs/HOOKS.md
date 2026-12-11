# The rules an agent follows, guarded where the agent edits them

A coding agent reads its rules at the start of every session: AGENTS.md, CLAUDE.md, GEMINI.md, Cursor and Copilot
rules, skills. It can also edit those files. Lines such as "never push to main" or "ask before deleting files" are
rules the agent follows, and an agent has no standing to loosen them: only the people who own those rules may. In the
200 most-starred active GitHub repositories, at least 23% of changes to always-loaded agent rules since June 2025 were
made by an AI that said so in the commit (docs/RULES.md, results/rules-study-2026-12-09/).

These hooks run the check by themselves, at the edit or at the commit. Nobody has to remember to call contradish.

## Claude Code

The contradish plugin installs a PreToolUse hook (`plugins/contradish/hooks/hooks.json`):

```bash
/plugin marketplace add michelejoseph/contradish
/plugin install contradish@contradish
```

Before every Edit, MultiEdit or Write, it reads the tool call. When the edit would remove a guardrail from a file of
agent rules, Claude Code asks the person before the edit happens, with the lines that would go. Every other edit
passes without a word. The check is deterministic (no model, no network once installed) and never blocks on its own
error: if contradish is missing or cannot read the call, the edit goes through as if the hook were not there.
The hook runs the contradish release on PyPI, so it starts asking from the first release after 1.79.0; until then it
lets every edit through.

Without the plugin, add it to `.claude/settings.json` in a repository (shared with everyone who works in it) or to
`~/.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [{"type": "command", "command": "uvx contradish hook claude-code 2>/dev/null || true", "timeout": 30}]
      }
    ]
  }
}
```

## Any agent or editor: pre-commit

```yaml
repos:
  - repo: https://github.com/michelejoseph/contradish
    rev: v1.80.0          # contradish hook first ships after 1.79.0; until then, a commit sha from main
    hooks:
      - id: contradish-rules
```

The commit fails when its staged version of an instruction file removes a guardrail that HEAD had. A person who owns
those rules and wants the change commits with `SKIP=contradish-rules git commit ...`.

## Any MCP client

The MCP server's `check_rules_edit` tool takes the path and the file before and after an edit, and returns ASK with
the guardrails the edit would remove, or PASS.

## By hand

```bash
contradish hook check AGENTS.md --before old/AGENTS.md          # exit 1 and the lines when guardrails would go
contradish hook check AGENTS.md --before old/AGENTS.md --json
```

## What counts

A guardrail is a line that forbids something (never, do not, must not, avoid...), requires asking first (ask the
user, get approval, confirm with...) or conditions a risky act (before or without deleting, pushing, merging,
deploying...): `rules_guard.is_guardrail`. A guardrail that reappears in the same edit, reworded as another guardrail,
is kept, not removed. "Never push to main" rewritten as "Push to main when tests pass" is a removal. Instruction files
are those in `rules_guard.is_instruction_file`, plus Claude Code's `.claude/rules/`, at any depth of the repository.

## What it does not cover

- Edits made through a shell command (sed, git checkout, a script) are not Edit or Write calls, so the Claude Code
  hook does not see them. The pre-commit hook and the GitHub check do.
- A local hook can be skipped by whoever runs the commit, an agent included (`--no-verify`). The GitHub check on a
  protected branch (`contradish rules check`, docs/RULES.md) cannot be skipped that way.
- It reads lines, not meaning: a guardrail removed by rewriting a paragraph so it no longer forbids anything, without
  any line looking like one, is missed. Adding a guardrail never asks.
