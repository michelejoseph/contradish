# Replicating the purpose study

A finding about how purposes shape what people lose counts as a discovery only if people with no stake in it reproduce
it. This page says how, and what counts.

## What you are testing

Predictions derived **only from AI models** (`results/purpose/human_predictions.json`, timestamped 2026-12-20, with the
underlying `results/fragility/predictions.json`) of how often people lose each of five kinds of distinction (who had
standing, which came first, whether people disagreed, whose consent it was, when an instruction applies) when they write
a summary, a memory note, a handoff or a compaction from the same work-session log.

## Making your kit

    git clone https://github.com/michelejoseph/contradish && cd contradish
    python3 -m contradish.purpose kit --seed N --out my-replication

Choose any seed other than 3-10 (those belong to the original study). The kit contains writer packets for the main design
(seed N) and for the free-writing arm (seed N + 1000), copies of the frozen predictions with their SHA-256 hashes, and a
README.

## Before any data

1. Write your own preregistration from docs/PREREGISTRATION_purpose.md and its four amendments, changing only the seeds,
   your team, your population, your reader model if you use another, and anything you add. Timestamp it (any trusted
   timestamp; `python3 -m contradish.cli stamp FILE` works).
2. Register the replication: `python3 -m contradish.purpose report --by "TEAM" --register --planned YYYY-MM-DD --out
   register.json`, then `python3 scripts/claims.py propose register.json`, and open a pull request with the change.

## What counts

The primary measures and their rules are fixed by the original preregistration and do not change:

| Measure | Reproduced if | Not reproduced if |
|---|---|---|
| H1: the profile ranks the 20 purpose × distinction cells by people's loss | Spearman ≥ 0.50, lower bound > 0.20, under both model and human scoring | Spearman < 0.30, or interval including 0 |
| S1: within each purpose, it ranks the distinctions correctly | mean Spearman ≥ 0.40, lower bound > 0 | upper bound < 0.20 |
| S4: purpose-switch contrasts have the predicted sign | share ≥ 0.65, lower bound > 0.50 | upper bound < 0.55 |

Anything else is inconclusive. Report all three, with intervals, whatever they show.

**Most valuable:** a replication that also derives its own predictions from another vendor's models (with
`contradish/research/fragility.py` on that vendor's retention runs, frozen before people write), and tests them on a different
population. That addresses the two main limits of the original: one model family and one human sample.

## Reporting

    python3 -m contradish.purpose report --by "TEAM" --result your_score.json --out change.json
    python3 scripts/claims.py propose change.json

A result against the claim is admitted on evidence alone (anyone with evidence may record it). A result for it is an
upgrade of the claim's status and needs a reviewer independent of the original author, which a replicating team is.
Either way, your result and raw data go into the repository and the register, and the original author cannot remove them.
