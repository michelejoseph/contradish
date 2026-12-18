# Preregistration: do AI agents' merges skip code owners more often than people's?

Status: FROZEN 2026-12-18, before any pull request by a person was read for the study. Validation (5 strata) read
13 pull requests by people with 0 errors, 9 of them eligible; no comparison was computed on them.

## Why

The agent pull request index (docs/PRINDEX.md) found that 42 of 316 merged agent pull requests that changed files
CODEOWNERS assigns to someone else (13.3%) had no approval from anyone entitled to give it. Owners often take no part
in ordinary pull requests: Lulla, Kula and Treude (arXiv:2512.05551) found an owner reviewed, approved or merged only
19% of 844,492 pull requests in repositories with CODEOWNERS. Without people's pull requests from the same
repositories and months, the agent number cannot say whether agents are different.

## Design

- **Strata.** Every (repository, month) in which the index read at least one agent pull request in a repository with
  CODEOWNERS: 384 strata in 309 repositories.
- **People's pull requests.** In each stratum, a search for merged pull requests created that month in that
  repository; of the first 100 results, those whose author GitHub reports as a User, is not a known coding agent and
  does not end in [bot]; 5 of them at random (seeded by repository and month), or all if fewer.
- **Reading.** Each is read with `prindex.read_pr`, the function that read the agents' pull requests: CODEOWNERS at
  the base commit, the files, the reviews, who merged. Classification is `prindex.classify`, unchanged.
- **Eligible.** Merged, in a repository with CODEOWNERS at the base commit, changing at least one owned file.
- **Measure.** No approval from anyone entitled to give it: the index's strict classes (no approval and merged by its
  own author, or by someone not a listed owner).

## Analysis

- **Primary.** The Mantel-Haenszel risk difference (agents minus people) over repositories that have both eligible
  agent and eligible people's pull requests, with a 95% interval from 2,000 bootstrap resamples of repositories
  (seed "prbaseline-1").
- **H1** (agents skip entitled approval more often than people in the same repositories): supported if the interval's
  lower end is above 0; contradicted if its upper end is below 0.
- **H2** (no meaningful difference): supported if the whole interval lies within -0.05 to 0.05.
- Otherwise inconclusive.
- **Secondary, reported whatever they show:** the same difference including merges public data cannot settle
  (other automation, owning teams with private membership); the same difference for merges by their own author with
  no entitled approval; pooled shares with Wilson intervals.

## Validation

`--limit 5` reads people's pull requests for the first 5 strata into prbaseline-validation/, to check that searches
and reads work and errors are rare. The comparison is not computed on validation data. The study run reads every
stratum, including those 5, into prbaseline/.

## Known limits

- A person may have used an AI tool without it showing; this makes the groups more alike, so it biases toward H2.
- The first 100 search results of a busy month are its most recent pull requests.
- Branch protection is not public: this measures missing approval from an entitled person, not broken rules.
- Repositories enter through the agent sample, so they are repositories that use coding agents.

## Instrument

- contradish/prbaseline.py version 1.0.0, sha256: `7f63d543cfb3a063a365430241bc5d4525c5c5ab155667b67b83deed259cd5ac`

## Deviations

None yet.
