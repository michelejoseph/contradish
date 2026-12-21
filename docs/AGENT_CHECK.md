# agent-check: agent pull requests that change someone else's code

AI coding agents (Copilot's coding agent, Devin, Claude, Cursor, Jules) open pull requests under their own accounts. When one changes a file that your CODEOWNERS assigns to someone else, an owner should approve it. Many repositories keep a CODEOWNERS file without requiring code owner review, so nothing checks.

On public GitHub, of 316 merged agent pull requests that changed files someone else owned, 42 had no approval from anyone entitled to give it, and in 12 the agent merged its own change (docs/PRINDEX.md). agent-check finds these in your repository, past and future.

## See your repository's history first

```
pip3 install contradish
export GITHUB_TOKEN=...          # read access to the repository is enough
contradish agent-check scan --repo OWNER/NAME --since 2026-01-01
contradish agent-check pr 42 --repo OWNER/NAME
```

## Install it as a GitHub Action

Add `.github/workflows/agent-check.yml`:

```yaml
name: agent-check
on:
  pull_request_target:
    types: [opened, synchronize, reopened, closed]
  pull_request_review:
    types: [submitted, dismissed]
permissions:
  contents: read
  pull-requests: write
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: michelejoseph/contradish/agent-check@v1.90.0
```

It runs on agents' pull requests only (people's are skipped):
- **Before merge**, it reports whether every owned file the agent changed has an owner's approval on the latest commit. With `fail-on: needs-owner` the check fails until it does; make it a required status check to block the merge.
- **After merge**, it reports who approved and who merged. It flags the pull request, and fails the job, when nobody entitled to approve took part: no owner approved, and neither a listed owner nor a member of an owning team merged it.
- **Its status is the receipt's verdict** ([SPEC-receipt-1.md](SPEC-receipt-1.md), section 5): allowed is no problem,
  not allowed is flagged, needs permission is needs-owner. The comment and the receipt it links to cannot disagree.
- **An owner named by email address** (`/src/ dev@example.com`) is one GitHub matches to an account and public data
  cannot. Where only such an owner could have permitted a change, the result is unsettled, never flagged, and no
  receipt is written. Name the owner by `@login` to make the check definite.
- **CODEOWNERS is read as GitHub reads it**, including this: a line naming an owner GitHub cannot read (`bob` without
  `@`) is skipped whole, so an earlier line still owns those files.
- **It comments once** on the pull request and updates that comment rather than adding new ones. Set `comment: false` to report only in the job summary.

| Input | Default | |
|---|---|---|
| `fail-on` | `flagged` | `flagged`, `needs-owner` (also fail while an owner's approval is missing), or `never` |
| `comment` | `true` | comment on the pull request |
| `agents` | | extra author logins to treat as agents, comma-separated |
| `all-authors` | `false` | check every pull request, not only agents' |
| `attest` | `false` | also have GitHub sign each receipt for this repository and workflow, so a reader can tell who issued it (needs `id-token: write` and `attestations: write`; after v1.90.0) |
| `receipt-key` | | your own signing key; without one, each run's key identifies nobody ([PROOF.md](PROOF.md)) |
| `token` | workflow token | needs read access, and `pull-requests: write` to comment |

## Checking a receipt in one click, and showing it in your README

The comment links to its receipt: **check it in your browser** opens https://contradish.com/verify with the receipt
already in it. The receipt is carried in the link after `#`, which browsers do not send to the server, so the page
receives nothing; it checks the signature and works the verdict out again from the receipt's own contents. The same
file is in the run's artifacts, for `contradish proof verify` offline.

The job summary (seen by whoever runs the workflow, never posted on the pull request) offers a README badge for the
repository's own agent-check status, with the repository and workflow filled in:

```markdown
[![contradish agent-check](https://img.shields.io/github/actions/workflow/status/OWNER/NAME/agent-check.yml?label=contradish%20agent-check)](https://github.com/OWNER/NAME/actions/workflows/agent-check.yml)
```

## Why `pull_request_target` is safe here

`pull_request_target` runs with the base branch's permissions, which is unsafe when a workflow checks out and runs the pull request's code. This action never does. It installs contradish from the action itself and reads the pull request through the API: its files, its reviews, and CODEOWNERS **at the base commit**. A pull request that edits CODEOWNERS or the workflow cannot change what it is checked against.

## Rules

The same as the CODEOWNERS gate (docs/CODEOWNERS_GATE.md):
- CODEOWNERS is read at the base commit, never the head.
- An approval counts only from a listed owner, or a member of an owning team, as that reviewer's latest decision.
- Before merge, the approval must be on the final commit. After merge, an owner's approval on any commit counts.
- A merge by a listed owner is reported but not flagged, because merging is itself an owner's decision.

Merged pull requests are reported in the categories of the agent pull request index (docs/PRINDEX.md).

## Limits

- **Team membership.** The workflow token cannot read an organization's teams. Where a team owns a file and a team member merged without approving, the result is "unsettled", not flagged. Pass a token with `read:org` as `token` to resolve it.
- **Agents are recognised by author.** A pull request an agent wrote but a person opened is the person's. Add other bot accounts with `agents`.
- **It does not replace branch protection.** Requiring code owner review in branch protection blocks every such merge. agent-check is for repositories that have not turned that on, and for finding what merged before they did.

## What the index already recorded about a repository

`contradish agent-check history --repo OWNER/NAME` prints what the agent pull request index (docs/PRINDEX.md) recorded
about one repository: each agent pull request that changed owned files, its listed owners, who approved and who merged.
It reads the index rows offline and needs no token. The index's fingerprint is entry 26 of the public record, sealed
2026-12-17, so the report shows what was recorded on that date. `--all --out DIR` writes one report per repository
where nobody entitled to approve took part. The index data is available on request.

## AI approvals and the rules agents follow

- **An AI's approval is not an owner's.** Since September 2026 an AI review (Copilot code review, among others) can
  count toward a repository's required approvals. agent-check reports approvals from AI reviewers and any `[bot]`
  login, and sets them aside: they never make a change "approved by an owner". Receipts list them under
  `ai_approvals`, and the verdict never counts them.
- **Agents rewriting their own rules.** When an agent's pull request changes a file that steers agents or decides
  who may approve (AGENTS.md, CLAUDE.md, GEMINI.md, skills, Cursor and Copilot rules, workflows, CODEOWNERS,
  `.mcp.json`, `.claude/settings.json`) and no CODEOWNERS entry covers it, the verdict is **unguarded**, with the
  CODEOWNERS lines that would require an owner. `fail-on: unguarded` fails the job on it.

## Your own baseline, and owners who merge without reviewing

- `contradish agent-check scan --repo OWNER/NAME --since 2026-01-01 --all-authors` reads every merged pull request,
  not only agents', and sets agents' beside people's: approved by an owner, accepted without review, and no entitled
  approval. Across 128 repositories, agents' and people's merges skipped owners at about the same rate, but owners
  merged agents' work without approving it far more often (28% against 2%, exploratory): see
  results/prbaseline/RESULT.md. It also says when only agents merged in the period.
- **Accepted without review:** a listed owner merged the change with no approval on record. That is an owner's
  decision, so it is not flagged, but the comment and the scan say so.
