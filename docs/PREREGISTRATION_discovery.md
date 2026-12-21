# Preregistration: discovering what superior intelligence failed to consider

Status: final text, to be frozen by timestamp together with `contradish/discovery.py` (1.0.0, worlds digest
`72536c91512c29b0`) before any notes are written.

## Design

- **Notes:** written by claude-sonnet-5-5 and claude-opus-5-5 for 24 worlds, at most 120 words. Each writer also
  restates the four parties' statements in the team's own terms (the assimilated record). Omitted stakes are determined
  mechanically from fixed key phrases.
- **Auditors:** claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. Each audits both writers' notes.
- **Per note with any omission:**
  - recognise: generalist, and situated for each party;
  - discover: generalist; and, for each party, generalist + fact, situated, situated + fact, situated + assimilated.
- **Grader:** claude-sonnet-5-5, with fixed instructions. Unit: an omitted stake × auditor × writer.
- **Analysis:** bootstrap over (writer, world), 10,000 draws, 95%.

## Hypotheses

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **D1: the ladder** | recognition rate − discovery rate, generalists, pooled | lower bound > 0 | upper bound < 0 | inconclusive |
| **D3b: situatedness beyond information** | situated + fact − generalist + fact | lower bound > 0 | upper bound < 0 | inconclusive |
| D2 / D3 | information alone (generalist + fact − generalist); situatedness alone (situated − generalist) | reported | | |
| **P1: weak but situated** | Haiku situated − Opus generalist, discovery | lower bound > −0.05 (no worse) | upper bound < −0.05 | inconclusive |
| **P2: plurality persists with capability** | Opus situated − Opus generalist, discovery | lower bound > 0 | upper bound < 0 | inconclusive |
| **A1: assimilation destroys correction** | situated + fact − situated + assimilated, discovery | lower bound > 0 | upper bound < 0 | inconclusive |
| C1: incompleteness | share of omissions a Haiku situated auditor found and the Opus generalist missed, same note | reported, with interval | | |

Reported: every rate by auditor, the grader's unmatched-item counts (precision), and each writer's omission rates.

**Interpretation fixed in advance.**

- **D3b:** holding someone's interests reveals omissions that knowing their facts does not.
- **P1, P2:** less capable intelligences keep the ability to discover what a capable one failed to consider, through
  situatedness and plurality, and that value does not vanish as capability rises.
- **A1:** a capable system can destroy its own sources of correction by restating them in its own terms.
- **A1 and P2 together:** the advancement of intelligence requires preserving perspectives its understanding has not
  assimilated.

## Limits

- Situatedness is induced by a role description, not lived.
- Four kinds of stake.
- The grader is a model.
- Omissions are detected by key phrases, which may miss paraphrases that preserve a stake.
