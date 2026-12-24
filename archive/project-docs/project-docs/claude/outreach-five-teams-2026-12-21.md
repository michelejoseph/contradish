# Five teams to ask, 2026-12-21

Status: drafts. Nothing has been sent, and no repository has been scanned.

All five are public repositories that have a CODEOWNERS file and regularly merge pull requests opened by a coding agent. Counts come from GitHub search on 2026-12-21: merged pull requests opened by the agent's own account since 2026-10-01. How many of those changed owned files is unknown until a scan is run.

| Team | Agent | Merged since Oct 1 | Owners listed as | Where to send it |
|---|---|---|---|---|
| LiteLLM (BerriAI/litellm) | Devin | 1,552 | people | krrish@berri.ai or ishaan@berri.ai (both in their README) |
| Mattermost (mattermost/mattermost) | Cursor | 369 | teams and people | community.mattermost.com |
| Langfuse (langfuse/langfuse) | Cursor | 186 | people | GitHub Discussions, or their Discord |
| Novu (novuhq/novu) | Cursor | 80 | one team (novu-infra) | go.novu.co/contact, or discord.novu.co |
| Cherry Studio (CherryHQ/cherry-studio) | Copilot | 64 | people | bd@cherry-ai.com, or GitHub Discussions |

Send LiteLLM and Langfuse first. Their owners are named people, so public data can answer the question. Mattermost and Novu use teams, and the public cannot see who is in a team, so many of their results would read "unknown" unless they run the scan with their own token.

## Messages

### 1. LiteLLM
Subject: Who approved Devin's changes in litellm?

Hi Krrish,

LiteLLM has merged about 1,550 pull requests opened by Devin since October. Your CODEOWNERS file names people for the price map, the Dockerfiles and the database schema, so you clearly care who signs off on those.

I built contradish, a free open source tool that checks each merged agent pull request and shows whether a listed owner approved it. May I run it on litellm and send you the result privately? It reads public data only, and you don't need to install anything.

If everything was approved, you'll have that in writing. If not, you'll get links to the exact pull requests.

Michele Joseph
contradish.com

### 2. Langfuse
Subject: Did code owners approve Cursor's changes?

Hi Langfuse team,

You've merged about 185 pull requests opened by Cursor since October, and your CODEOWNERS file names owners for areas such as the design system and trace dispatch.

I built contradish, a free open source tool that checks each merged agent pull request and shows whether a listed owner approved it. Could I run it on langfuse/langfuse and send the result to one of you privately? It reads public data only, with nothing to install.

You already trace what agents do. This answers a narrower question: was the change approved by someone entitled to approve it? I'd like to know whether that is useful to you.

Michele Joseph
contradish.com

### 3. Mattermost
Subject: Owner approval on Cursor's pull requests

Hi Mattermost team,

You've merged about 370 pull requests opened by Cursor since October. Your CODEOWNERS file sends authentication.go and authorization.go to product security, so owner review matters for some of them.

I built contradish, a free open source tool that checks each merged agent pull request and shows whether an owner approved it. Your owners are mostly teams, and I can't see who is in them. Would someone be willing to run it with a read-only token, or let me run the public version and send you what it can and can't settle?

It's one command, and I'm happy to do it with you on a short call.

Michele Joseph
contradish.com

### 4. Novu
Subject: Cursor's pull requests and novu-infra

Hi Novu team,

You've merged about 80 pull requests opened by Cursor since October. Your CODEOWNERS file gives workflows and Dockerfiles to novu-infra.

I built contradish, a free open source tool that lists any agent pull request that changed those files and shows whether an owner approved it. Can I run it on novuhq/novu and send you the result privately? I can't see who is in novu-infra from outside, so a few results may need a quick check from you.

Michele Joseph
contradish.com

### 5. Cherry Studio
Subject: Who approved Copilot's changes to core?

Hi Cherry Studio team,

You've merged 64 pull requests opened by Copilot since October. Your CODEOWNERS file names two owners for src/main/core and for migrations.

I built contradish, a free open source tool that checks each merged agent pull request and shows whether a listed owner approved it. May I run it on cherry-studio and send you the result privately? It reads public data only, with nothing to install.

Michele Joseph
contradish.com

## When one says yes

```
export GITHUB_TOKEN=...   # read-only, public repositories
contradish agent-check scan --repo langfuse/langfuse --since 2026-10-01 --all-authors
```

`--all-authors` puts people's merges beside the agent's. Always send both. In the preregistered comparison, agents did not skip owners more than people did (8.3% against 9.8%, inconclusive).

For LiteLLM, start with `--since 2026-12-01`, because there are so many.

## Rules for reporting back

- Open every flagged pull request yourself before sending.
- Say "no listed owner approved this", never "unauthorized" or "violation". Their branch rules are not public, and owner review may be optional.
- Send it privately. Publish nothing about a team without its written yes.
- Then ask: would you have wanted to know this before the merge? If yes, offer to add the GitHub Action with them.
- If nobody replies in a week, send one follow-up, then stop.
- Write down each answer, including "not useful". That is the evidence the project still lacks.

## Do not reuse the old outreach files

`emails-ready-to-send.md`, `outreach.md` and `cdr-outreach-list.md` in the site folder sell a different product (clinical chatbot audits).
