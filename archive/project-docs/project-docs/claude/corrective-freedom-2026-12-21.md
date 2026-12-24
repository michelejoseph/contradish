# Corrective freedom (2026-12-21)

## Answer
An intelligence can develop indefinitely without closing off a change of direction, but only if discriminating evidence keeps arriving and keeps counting. It is not automatic, and success works against it.

## Definition
For a belief B and what is available R:
**C(B; R) = total variation distance between the distribution of R if B is true and if B is false.** 0: no reader can tell. 1: always can.
- With even prior odds, the smallest possible error in judging B from R is (1 - C) / 2. Capability cannot beat it.
- Processing R without new evidence cannot raise C (data-processing inequality).
- "B is false" must be spelled out as specific alternatives. C is always relative to them.

Two parts:
- **Stock:** C of the retained record.
- **Flow:** discriminating evidence still to come, summed over the future.
Losing the stock is recoverable while the flow is open. Losing both is not.

A third requirement is in the reader, not the evidence: contrary evidence must be able to move the belief. A belief held at probability 1 has no corrective freedom in use, however much is available.

## 1. The record: conclusions kept, foundations gone
60 observations, 30 in each of two conditions. Belief: contrary cases are 30% everywhere.

| Kept | Alternative already considered (45% everywhere) | Alternative nobody considered (10% and 50%) |
|---|---|---|
| The belief only | 0.00 | 0.00 |
| The verdict of the evidence | 0.77 | 0.02 |
| The overall tally | 0.77 | 0.05 |
| Tally by condition | 0.77 | 0.93 |

A summary can keep all the freedom to be wrong in the way already imagined and almost none to be wrong in a way not imagined.

## 2. Learning continues, belief is false from the start
Starting confidence 98%. Routine observations look the same whether or not the belief is true, so they cannot correct it; only tests can. A test goes against the false belief 70% of the time. Share corrected for good (300 runs; 50 with no tests):

| Policy | by 1,000 | 10,000 | 100,000 | 1,000,000 |
|---|---|---|---|---|
| No tests | 0 | 0 | 0 | 0 |
| Tests fall as 1/t^2 | 0.32 | 0.32 | 0.32 | 0.32 |
| Tests fall as 1/t | 0.19 | 0.34 | 0.46 | 0.59 |
| 1 in 1,000, forever | 0 | 0.32 | 1.00 | 1.00 |
| 1 in 50, forever | 0.73 | 1.00 | 1.00 | 1.00 |
| 1 in 50, contrary evidence dismissed with probability equal to confidence | 0 | 0 | 0 | 0 |

**Condition (fixed world, independent tests of fixed strength, open mind):** correction is certain in the long run if the expected total number of tests is infinite, and is not if it is finite (Borel-Cantelli). Testing may become rarer, but not too fast. The 1/t^2 and 1/t rows had different early schedules (8.4 and 14.4 expected tests by 1,000,000), so read their shape, not their gap.
Routine learning was assumed equal in all rows, not simulated.

## 3. Being right makes later correction slower
Belief true for S steps, then the world changes. Median steps to correct, 1 test in 50:

| Right for | Unlimited confidence | Confidence capped at 99.9% |
|---|---|---|
| 1,000 | 1,050 | 750 |
| 10,000 | 10,150 | 900 |
| 100,000 | 99,750 | 850 |

With no allowance for change, it takes about as long to unlearn as it spent being right. A cap makes the delay independent of past success. In a changing world, tests must also keep a floor rate. Cost of the cap: never fully certain, and occasional doubt of something true (not measured).

## Four ways to lose it
1. Erased: the record no longer separates true from false.
2. Unsought: nothing the system does would come out differently.
3. Unheard: contrary evidence is explained away.
4. Outweighed: past success has made any realistic evidence too small.
Accuracy on routine tasks shows none of the four.

## Prior work
Incomplete learning in bandits and optimal experimentation (Rothschild; McLennan 1984; Easley and Kiefer 1988); Rabin and Schrag 1999 on confirmatory bias; Berk-Nash equilibrium (Esponda and Pouzo) on misspecified models. Total variation and error bounds: Le Cam. The parts are known. Possible addition: applying them as an audit of what a rewrite or self-change does to each belief.

## Limits
Synthetic. One belief at a time, independent tests of known strength. "Alternative nobody considered" was chosen by me so that conditions mattered. Nothing here shows real systems drift this way; the recorded trajectory data mostly did not show self-inflicted loss.

## Test
Let a model revise its own notes over many rounds in a world where a founding belief is false or becomes false. Plant contrary evidence at a fixed rate. Measure each round: routine accuracy, C of the notes for each founding belief (planted twin histories, belief true or false), and rounds to correction. Arms: free revision; must keep the strongest contrary evidence; fixed share of tests; both.
**Fails if** routine accuracy predicts correction as well as C and the test rate do, or if C does not fall under free revision.
