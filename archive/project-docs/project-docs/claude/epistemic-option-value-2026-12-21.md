# Epistemic option value: can flexibility be measured before the questions are known? (2026-12-21)

## Answer
Yes, against the original and at the time of the transformation. No single number ranks representations for every future.
- **Blind flexibility** is exact and uses no question. It says how many distinctions survive.
- **A flexibility profile** (random probe questions of several kinds) says which kinds of question stay open. It predicted unseen questions of the same kinds well.
- Realized knowledge does not show either: performance today was identical while future performance ranged widely.

## Definitions
O: the original. R: what is kept, computed from O. Skill: share of avoidable error removed (0 = guessing, 1 = always right).
- **Realized knowledge:** skill of the present reader on today's questions.
- **Available flexibility:** the best skill anyone could have from R on questions not yet asked.
- **Usable flexibility:** the skill a given reader can reach from R. Never above available. Not tested here.
- **Option value** = flexibility x how likely each question is x what it is worth. Only flexibility is measured here; the other two are judgments.

## Blind flexibility (exact)
Group the originals that become indistinguishable in R; group sizes n1, n2, ... If every yes/no question is equally likely, expected error is the sum over groups of E[min(B, n - B)], B binomial(n, 1/2). It depends only on group sizes. Checked: largest gap from measured skill 0.006 over 420 representations.
Consequences:
- Processing R without returning to O can never raise it (data-processing inequality). Only new evidence can.
- It cannot be computed from R alone. It needs O, or a sample of O, before O is discarded.

## Simulation
1,024 possible originals (10 yes/no fields). 420 representations of five types, 1 to 7 bits plus today's answer. **All were built to answer today's question perfectly.** 150 unseen questions in each of five families; probes were separate draws.

Range of future skill: arbitrary 0.02 to 0.37; three fields 0.02 to 0.62; overall tendency 0.06 to 0.63; four-way relation 0 to 0.40; rare event 0 to 0.26.

Rank correlation with future skill:

| Future question | Bits kept | Blind flexibility | Probes, same family | Probes, other families only |
|---|---|---|---|---|
| Arbitrary | 0.99 | 1.00 | 0.99 | 0.80 |
| Depends on three fields | 0.70 | 0.71 | 0.97 | 0.90 |
| Overall tendency | 0.59 | 0.58 | 0.97 | 0.72 |
| Four-way relation | 0.83 | 0.86 | 0.98 | 0.64 |
| Rare event | 0.61 | 0.63 | 0.86 | 0.74 |

**Among representations of about the same size** (5-bit codes, 48 of them), the same four columns:

| Future question | Bits | Blind | Same family | Other families |
|---|---|---|---|---|
| Arbitrary | 0.54 | 0.93 | 0.83 | -0.45 |
| Three fields | -0.68 | -0.52 | 0.93 | 0.95 |
| Overall tendency | -0.57 | -0.64 | 0.98 | 0.62 |
| Four-way relation | 0.14 | 0.81 | 0.94 | -0.40 |
| Rare event | -0.55 | -0.29 | 0.85 | 0.81 |

So with size held fixed, a score from the wrong kinds of question can point the wrong way.

- In 26% of random pairs, each representation won on some family (by more than 0.02).
- In 1% of pairs could one answer everything the other could.
- 20 probes per family gave 0.92 to 0.99 for four families, 0.73 for rare events; 50 gave 0.81 for rare events.

## Why there is no single number
Blackwell (1951, 1953): one source is better for every decision problem only if the other can be made from it by degrading it. Most pairs are not ordered this way. Averaged over all possible questions, only the number and size of groups matter; any advantage on one kind is paid for on another at equal group sizes. To rank further one must say which kinds of question matter.

## Prior work
Blackwell order; usable information; RankMe (label-free effective rank predicts downstream performance of vision representations); a graph-embedding study finding no universally dominant label-free metric. The idea of label-free representation scores is not new. Possible addition, literature only briefly checked: scoring what a rewrite removes against its own source, by kind of question, separately from present performance.

## Freedom to find out we are wrong
This is a specific kind of question and should be its own probe family: for each current belief, can R still tell the originals where it holds from those where it fails? Proposed, not tested.

## Limits
Synthetic; small complete world; five question kinds chosen by me; perfect reader assumed. Probes forecast only kinds that resemble them. Nothing outside O is covered.

## Test on real notes
Before compressing, draw probes of five kinds from the source (single detail, link, order, rare case, evidence against the main conclusion). Score the note. Then have someone else write new questions, and compare predictions from: note length, performance on today's task, average probe score, probe profile. **Fails if** the profile predicts no better than length or today's performance.
