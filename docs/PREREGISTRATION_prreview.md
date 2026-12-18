# Preregistration: do code owners accept AI agents' changes without reviewing them?

Status: FROZEN 2026-12-18, before any pull request in this study was read.

## Why

The human baseline (results/prbaseline/RESULT.md) found no difference between agents and people in how often merges
that change owned files skip every entitled approver. It also found, exploratorily, a large difference in how owners
let changes through: owners merged agents' changes with no approval on record in 28% of cases (70 of 254) against 2%
for people's (12 of 634). That was seen after the fact, in data chosen for another question. This tests it on data
no one has looked at.

## Design

- **Agents' pull requests.** For every month from 2025-10 to 2026-11 and each of the index's five agents (Copilot,
  Devin, Claude, Cursor, Jules): one page of search results chosen at random with the seed "prreview-1", sorted
  oldest first, keeping only repositories the agent pull request index never read; up to 40 of them at random.
  Read with `prindex.read_pr`, unchanged.
- **People's pull requests.** In each (repository, month) with an agent pull request in a repository with
  CODEOWNERS: up to 5 merged pull requests by people, chosen and read exactly as in the human baseline
  (`prbaseline.run`, unchanged).
- **Eligible.** Merged, CODEOWNERS at the base commit, changing at least one owned file.
- **Measure.** Accepted without review: `prindex.classify` gives "no approval, merged by a listed owner".

## Analysis

- **Primary.** The Mantel-Haenszel risk difference (agents minus people) over repositories with both, 95% interval
  from 2,000 bootstrap resamples of repositories (`prbaseline.compare`, unchanged).
- **H1** (owners accept agents' changes without review more often): supported if the interval's lower end is above
  0; contradicted if its upper end is below 0; otherwise inconclusive.
- **Secondary, reported whatever they show:** the same difference for "approved by an owner" (expected lower for
  agents) and for "no approval from anyone entitled" (the baseline's measure, as a replication).

## Known limits

- The reasons are not observed: an owner who assigned an agent and then merged its work may have reviewed it without
  leaving an approval. The measure is what is on record.
- A person may have used an AI tool without it showing.
- New repositories only: the sample excludes every repository in the index, so it cannot be compared row for row.
- The search sampler (`sample_fresh`) is new; it is tested on fixtures, and the reader it feeds is the index's own,
  already validated on real pull requests.

## Instrument

- contradish/prreview.py version 1.0.0, sha256: `9c948d31be562e7cc66e4a4e59e219360bfc71c59feefb7f8084db18dcecbd11`

## Deviations

None yet.
