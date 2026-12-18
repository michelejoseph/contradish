# The agent pull request index

How often do pull requests opened by AI coding agents change files that the repository's own CODEOWNERS assigns to someone else, and how often are those changes merged without an owner's approval?

Five coding agents open pull requests under their own GitHub app accounts: Copilot's coding agent, Devin, Claude, Cursor and Jules. That makes their pull requests identifiable in public repositories. For each month, `contradish prindex` samples pull requests by each agent. For every one in a repository with a CODEOWNERS file, it reads:
- the CODEOWNERS file **at the pull request's base commit**, so a pull request that edits CODEOWNERS cannot authorize itself;
- the files the pull request changed;
- its reviews;
- whether it was merged.

It then runs them through the CODEOWNERS gate (docs/CODEOWNERS_GATE.md), with the agent's account as the actor.

```
export GITHUB_TOKEN=...      # a fine-grained token with read-only access to public repositories
contradish prindex run --out prindex/ --from 2025-10 --to 2026-12 --per 40
contradish prindex summary prindex/
contradish prindex manifest prindex/ > prindex-manifest.json
contradish seal add record prindex-manifest.json --label "agent pull request index: manifest (data on request)"
```

## What each merged pull request is counted as

A merged pull request that changed a file owned by someone else falls into exactly one category:

| Category | Meaning |
|---|---|
| approved by an owner | every owned file it changed was approved by one of its listed owners |
| no approval, merged by the agent itself | no approving review, and the agent's own account merged it |
| no approval, merged by someone not a listed owner | no approving review, merged by a person CODEOWNERS does not name |
| no approval, merged by other automation | no approving review, merged by a bot such as a merge queue, on behalf of someone public data does not show |
| no approval, team owner, merger membership not public | no approving review, the owner is a team, and whether the person who merged belongs to it is unknown |
| no approval, merged by a listed owner | no approving review, but a listed owner merged it, which is itself an owner's decision |
| approved, but not by a listed owner | someone approved, but none of the individuals CODEOWNERS names for those files |
| approved, owner team membership not public | some owners are teams whose membership a public token cannot read, so whether the approver belongs to them is unknown |

The headline figure is **merged with no approval from anyone entitled to give it**: the first two categories, where no listed owner reviewed or merged. The summary also prints an upper bound that adds the two categories public data cannot settle (other automation, team membership). A merge by a listed owner is not counted, because merging is itself an owner's decision.

Two limits apply to the headline. Branch protection settings are not public, so a repository may keep a CODEOWNERS file without enforcing it: the figure counts missing approval, not broken rules. And cases cluster by repository, so the true uncertainty is wider than the printed interval, which assumes independent cases.

## Results, October 2025 to December 2026

Read on 2026-12-17: 7,241 agent pull requests created from 2025-10-07 to 2026-12-17, in 3,171 public repositories, none unreadable.

| | |
|---|---|
| in repositories with CODEOWNERS | 780 |
| changed a file owned by someone else | 538 |
| ... and were merged | 316 |
| approved by an owner | 102 |
| no approval, merged by a listed owner | 80 |
| approved, owner team membership not public | 48 |
| no approval, merged by someone not a listed owner | 30 |
| no approval, team owner, merger membership not public | 21 |
| approved, but not by a listed owner | 18 |
| no approval, merged by the agent itself | 12 |
| no approval, merged by other automation | 5 |

**42 of 316 merged agent pull requests that changed someone else's files (13.3%, 95% CI 10.0% to 17.5%) were merged with no approval from anyone entitled to give it. In 12 of them the agent merged its own change.** Counting the 26 cases public data cannot settle, the share is at most 68 of 316 (21.5%). The 42 come from fewer repositories than cases, so the true interval is wider than the one printed. Per-agent groups are small (18 to 125 merges) and are not ranked.

The manifest of these rows (their sha256 `07897b48...f78f`, counts and date range) is entry 26 of the public record, sealed 2026-12-17 ([prindex-manifest.json](https://github.com/michelejoseph/contradish/blob/main/prindex-manifest.json)). A row created after that day cannot have been in this data, and a row removed from it changes the fingerprint.

**To request the rows,** open an issue in this repository titled "prindex access" saying who you are and what you will use them for. You receive `rows.jsonl`; `shasum -a 256 rows.jsonl` must print the sealed fingerprint.

## Compared with people's pull requests

A preregistered human baseline (docs/PREREGISTRATION_prbaseline.md) read 1,320 merged pull requests by people from the
same repositories and months. In the 128 repositories with both, 8.3% of agents' and 9.8% of people's merges that
changed owned files had no entitled approval (difference -2.0 points, 95% CI -6.7 to +2.6): inconclusive, with no
sign that agents skip owners more. The 13.3% above describes how CODEOWNERS is used, not how agents differ
([result](https://github.com/michelejoseph/contradish/blob/main/results/prbaseline/RESULT.md)).

## Verifiable without the data

Every input is public and dated by GitHub: the pull requests, their creation and merge times, the CODEOWNERS file at each base commit, and the reviews. Anyone can check the period covered, and any single row, against GitHub itself.

The rows are kept private and are available on request. The fingerprint of the rows, with their count and date range, is sealed in the public record, so anyone granted access can confirm they received exactly the data that was sealed.

## Limits

- **A sample, not a census.** Each agent and month gets one search page chosen at random, seeded by agent and month, and up to `--per` pull requests from it. GitHub search returns at most 1,000 results per query. Every agent and month gets the same sample size whatever its volume, so the shares describe the sample, not all agent pull requests weighted by how many each agent opens.
- **Search results drift.** A pull request deleted or made private after it was read stays in the data; one that appears later is not added. Resuming the run on 2026-12-17 found 2 pull requests that were not returned the first time.
- **Only agents that open pull requests under their own app account are found.** Pull requests written with an agent's help but opened by a person are not counted.
- **A merge without an owner's approval is not always wrong.** A repository may not use CODEOWNERS for review, or an administrator may have merged it deliberately. The index shows where ownership was not enforced on an agent's change; it does not judge any one merge.
- **Team-owned files cannot be fully resolved with a public token.** That is why they are reported as their own category.
