# Uniform and erratic loss: what comparison cannot see (2026-12-21)

**Correction, later the same day.** The recorded "silent" cases are silent **errors**, and many were not losses: for time limits the fact was still in the note and the writer had added a "confirm first" rule. The ancestry results stand for inherited errors, not specifically for lost facts. See claude/ignorance-or-false-knowledge-2026-12-21.md.

## The principle
An evaluator that sees only representations r1..rk can detect that a distinction was lost only if at least one of them still carries it (or shows a gap).

**Blind set** = the distinctions missing from every representation compared. Two consequences, both exact:
1. **Ancestry rule.** Whatever was lost before the representations split from a common source is lost in all of them. Consistency can see only losses that happened after they diverged. Rewording the question put to one state compares zero diverging copies, so every loss in that state is in the blind set.
2. **Self-made copies do not help.** Any number of samples, summaries or self-checks made from a state leaves the blind set at least as large.

This is the data-processing inequality applied to evaluation, not new mathematics. "Beyond what prior expectations supply" applies: a checker who expects a time limit can ask for one.

## Coherence is not monotone in loss
Case where the missing fact changes the answer. a = share lost in the common source; q = share lost independently afterwards.
Consistency = a + (1 - a)(1 - 2q(1 - q)). Discrimination = (1 - a)(1 - q).

| Loss before the split (q = 0.2) | 0 | 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|
| Consistency | 0.68 | 0.76 | 0.84 | 0.92 | 1.00 |
| Discrimination | 0.80 | 0.60 | 0.40 | 0.20 | 0.00 |

| Loss after the split only (a = 0) | 0 | 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|
| Consistency | 1.00 | 0.62 | 0.50 | 0.62 | 1.00 |
| Discrimination | 1.00 | 0.75 | 0.50 | 0.25 | 0.00 |

So a dip in consistency followed by a recovery can mean repair, or that the loss has finished.

## Exploratory test
results/chains + results/hindsight, plain arm. Silent error: wrong, not "the notes do not say". Two-step notes. Intervals over cases.

Given a silent error in one note, chance that others repeat the same error:

| | One other | Two others |
|---|---|---|
| Rewritten from the same earlier note | 0.523 [0.435, 0.603] | 0.342 [0.221, 0.458] |
| Rewritten from separate notes | 0.267 [0.196, 0.333] | 0.072 [0.031, 0.118] |
| Difference | 0.257 [0.156, 0.360] | 0.270 [0.126, 0.411] |

Same direction in Haiku, Sonnet and Opus.

As a detector (flag when either of two other notes gives a different answer): shared ancestor catches 0.658 [0.538, 0.772] of silent errors with false alarms on 0.114 [0.091, 0.136] of right notes; separate notes catch 0.928 [0.882, 0.970] with false alarms on 0.329 [0.288, 0.376]. Better detection costs about three times the false alarms.

What happens to a note's children (3 each):

| Earlier note | n | Child right | Child shows gap | Child silently wrong |
|---|---|---|---|---|
| Kept the fact | 743 | 0.889 | 0.086 | 0.025 |
| Showed a gap | 165 | 0.093 | 0.842 | 0.065 |
| Silently wrong | 28 | 0.036 | 0.238 | 0.726 |

Silent loss is inherited; visible gaps mostly stay visible; some turn into silent errors.

Second study (results/retention, 43 silent errors in 1,360 notes, all written straight from the original): one other separate note repeats the error 0.093 [0.042, 0.133]; two others, 0 of 43. Different model, same purpose, both others repeating it: 3 of 43.

**Reading.** Fully uniform silent loss is rare when copies are written separately from the original, and common when they share a lossy ancestor.

## Limits
- Post hoc; 28 silent parents; siblings share a first purpose; a fixed reader (Sonnet 5.5) can add common errors; one vendor.
- "Reported coherence" was not measured. Nothing here shows a model claiming more coherence as it loses more.
- In these data consistency did not rise with depth.

## Literature
- 2611.38906: two overseers can share errors no contradiction check can catch; up to 37% of jointly accepted claims false. States the core limit already. Does not treat shared ancestry directly.
- 2607.08065: agreement is a conditional proxy for correctness.
- 2506.07962 (Kim et al.): on one leaderboard, models agree 60% of the time when both are wrong.
- What may be new: locating the blind set by where representations diverge, inside one system's own chain of rewrites, and the difference between visible and silent inheritance.

## Test to run
Force the loss before or after the split, at the same overall loss rate. Vary what the evaluator gets: rewordings of one state, copies of one state, separate rewrites from the source, a different vendor, the source itself, matched pairs.
**Prediction:** at equal total loss, consistency is higher and detection lower when loss comes before the split.
**It fails if** detection depends only on how much was lost and not on when.
Also ask the system to rate its own coherence, which has never been recorded here.
