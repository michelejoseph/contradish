# Human baseline for the agent pull request index: result

Preregistration: docs/PREREGISTRATION_prbaseline.md (frozen, instrument sha256 `7f63d543...`, sealed at entry 35).
Run 2026-12-18: 1,320 merged pull requests by people from the 384 repository-months in which the index read agent
pull requests. Rows are available on request, like the index's. Full numbers: report.json.

## Preregistered result

| Merged, changing owned files, no approval from anyone entitled | Agents | People |
|---|---|---|
| In the 128 repositories with both | 21 / 254 = 8.3% (95% CI 5.5 to 12.3) | 62 / 634 = 9.8% (95% CI 7.7 to 12.3) |

Difference within repositories (Mantel-Haenszel, agents minus people): **-2.0 points, 95% CI -6.7 to +2.6.**

**Verdict: inconclusive.** H1 (agents skip entitled approval more often than people) is not supported: the interval
includes zero and its upper end is below 3 points. H2 (no difference larger than 5 points) is not supported either,
because the lower end reaches -6.7. If anything, agents' merges skipped entitled approval slightly less often.

Secondary, as preregistered:
- Including merges public data cannot settle: agents 13.0%, people 11.8%, difference +0.2 points (-4.1 to +4.8).
- Merged by their own author with no entitled approval: agents 2.8%, people 9.8%, difference **-7.9 points (-14.3
  to -2.0)**. People merge their own changes past owners more often than agents do.

## What this changes

The index's headline (13.3% of agent merges had no entitled approval) is real but is not evidence that agents behave
differently from people. In the same repositories, people's changes skip code owners at about the same rate.
Missing owner approval is a property of how CODEOWNERS is used, not of agents.

## Exploratory, not preregistered

- How the two groups pass owners differs. People's pull requests were approved by an owner in 66% of cases
  (416/634) and merged by an owner without an approval in 2% (12/634). Agents' were approved by an owner in 37%
  (94/254) and merged by an owner without an approval in 28% (70/254): owners mostly accept agents' work by merging
  it themselves rather than by reviewing it.
- 36 repositories had agent merges but no merged pull requests by people in the sampled months. There, 21 of 62 agent
  merges (34%) had no entitled approval. Much of the index's 13.3% comes from repositories where only agents merge.
