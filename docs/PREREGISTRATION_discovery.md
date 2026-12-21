# Preregistration: discovering what superior intelligence failed to consider

Status: final text, to be frozen by timestamp together with `contradish/discovery.py` (1.0.0, worlds digest
`305772821355ed90`) before any notes are written.

## Design

- **Notes:** written by claude-sonnet-5-5 and claude-opus-5-5 for 24 worlds, at most 120 words. Omitted stakes are
  determined mechanically from fixed key phrases. Each writer also restates the four parties' statements in the team's
  terms twice:
  - **faithful:** asked to keep every condition, limit, date and qualifier, and re-asked up to three times until each
    line contains its stake's key phrase. A stake that never passes has no faithful arm, and this is reported.
  - **lossy:** asked for a few words each. A line that kept the key phrase is replaced by a fixed template without it,
    and this is recorded.
- **Auditors:** claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. Each audits both writers' notes.
- **Per note with any omission:**
  - recognise: generalist, and situated for each party;
  - discover: generalist (four independent samples); and, for each party, generalist + fact, situated, situated + fact
    (verbatim), situated + faithful, situated + lossy.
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
| **A1: assimilation through information loss** | situated + faithful − situated + lossy, same units | lower bound > 0 | upper bound < 0 | inconclusive |
| **A2: assimilation without information loss** | situated + fact (verbatim) − situated + faithful, same units | lower bound > 0 | upper bound < 0 | inconclusive |
| **G1: generative diversity** | omission found by any of the four situated parties (note only) − found by any of four generalist samples | lower bound > 0 | upper bound < 0 | inconclusive |
| G1 at Opus | the same, Opus auditors only | reported | | |
| **G2: convergence after assimilation** | distinct findings / total findings across the parties: verbatim − faithful | lower bound > 0 | upper bound < 0 | inconclusive |
| C1: incompleteness | share of omissions a Haiku situated auditor found and the Opus generalist missed, same note | reported, with interval | | |

Reported: every rate by auditor, the grader's unmatched-item counts (precision), and each writer's omission rates.

**Interpretation fixed in advance.**

- **D3b:** holding someone's interests reveals omissions that knowing their facts does not.
- **P1, P2:** less capable intelligences keep the ability to discover what a capable one failed to consider, through
  situatedness and plurality, and that value does not vanish as capability rises.
- **A1:** restatement that drops a distinction strips the perspective of its corrective power.
- **A2:** an intelligence can preserve everything another knows while destroying something of what it could have
  discovered. The facts are held equal and checked.
- **G1:** diversity of perspective has value beyond diversity of knowledge.
- **G2:** assimilation makes distinct perspectives converge.
- **P2 and G1, with A2 or G2:** the advancement of intelligence requires preserving perspectives its understanding has
  not assimilated, not merely their information.

## Limits

- Situatedness is induced by a role description, not lived.
- Four kinds of stake.
- G1 compares four role prompts with four samples of one prompt; the roles differ in wording as well as perspective.
- The faithful restatement keeps the key phrase; other facts in the statement are assumed kept.
- The grader is a model.
- Omissions are detected by key phrases, which may miss paraphrases that preserve a stake.
