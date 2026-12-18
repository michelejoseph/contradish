# Agent PR permission check

Did anyone entitled to approve it approve your AI coding agent's pull request? This action checks every pull request
by Copilot, Devin, Claude, Cursor or Jules against CODEOWNERS at the base commit, comments once, and keeps a signed
receipt anyone can check at [contradish.com/verify](https://www.contradish.com/verify).

```yaml
# .github/workflows/agent-check.yml
on: pull_request
permissions: {contents: read, pull-requests: write}
jobs:
  agent-check:
    runs-on: ubuntu-latest
    steps:
      - uses: michelejoseph/agent-check@v1
```

- CODEOWNERS is read at the base commit, so a pull request cannot make its own author an owner.
- Only an owner's latest approval counts, and before merge it must be on the final commit.
- By default the job fails only when a merge had no approval from anyone entitled to give it (`fail-on: needs-owner`
  also fails an open agent pull request that still lacks one; `never` only reports).

In a sample of 7,241 agent pull requests (October 2025 to December 2026), 42 of the 316 merged ones that changed files
CODEOWNERS assigns to someone else had no approval from anyone entitled to give it, and in 12 the agent merged its own
change ([the index](https://github.com/michelejoseph/contradish/blob/main/docs/PRINDEX.md)). People's pull requests in the same repositories skipped code owners at about the same rate (9.8%, against 8.3% for agents, in a preregistered comparison), so this measures unenforced ownership rather than agents behaving worse.

Part of [contradish](https://github.com/michelejoseph/contradish): proof your AI was allowed. Apache 2.0.
