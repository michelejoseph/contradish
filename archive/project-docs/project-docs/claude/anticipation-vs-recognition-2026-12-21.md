# Is the loss of meaning easier to predict than to recognize? (2026-12-21)

Terms. Lost: the reader's answer from the note is wrong or "the notes do not say". Noticed: "the notes do not say". **Silent: wrong, read as fact.** Reader is always Sonnet 5.5. Writers: Haiku, Sonnet, Opus 5.5.

**Correction, later the same day.** "Silent loss" below mostly was not loss. In all 142 silent errors about an expired freeze, the time limit was still in the note, and in 141 the writer had added "confirm first". The counts and the forecast comparison stand as statements about silent **errors**; the explanation under "What carries the forecast" does not. See claude/ignorance-or-false-knowledge-2026-12-21.md.

## Status of each claim

| Claim | Status |
|---|---|
| Silent loss is easier to predict beforehand than for an auditor to detect afterwards | **Supported**, preregistered (F1, F2): AUC 0.841 against 0.661, difference +0.180 [0.114, 0.248], unseen cases. With marked notes not established: +0.092 [-0.067, 0.225]. Not every kind of ignorance; one vendor |
| The forecast carries to a system it was not built from | Exploratory, encouraging, within one vendor |
| It carries to new vendors and environments | Not established |
| Stronger models lose less but do not reduce silent loss | Exploratory |
| A universal law | Not established |

## New exploratory analysis (results/chains, results/hindsight; plain arm; 4,680 reads; intervals over cases)

**Forecast from the other two systems only,** AUC for silent loss: Haiku 0.810, Sonnet 0.866, Opus 0.860. From the system's own profile: 0.830, 0.877, 0.852. On unseen cases the other-systems forecast beats the auditor by 0.174 [0.099, 0.247].

**What carries the forecast.** 242 of 245 silent losses were time limits (143) or consent (99). Who set something, order and disagreement: 3 silent among 538 losses. When a missing fact leaves a gap, readers notice. When its absence reads as an answer ("still in force", "they agreed"), they do not. The forecast beats "is it a time limit?" by 0.151 [0.047, 0.303].

**Writer strength.**

| Writer | Lost | Silent | Noticed, of those lost |
|---|---|---|---|
| Haiku | 42.8% | 5.4% | 87% |
| Sonnet | 20.1% | 6.0% | 70% |
| Opus | 18.1% | 4.3% | 76% |

Opus minus Haiku: lost -24.6 points [-30.4, -18.8]; silent -1.1 [-3.2, 0.9]; noticed share -11.1 [-19.6, -3.7].
Sonnet minus Haiku: lost -22.7 [-29.2, -16.0]; silent +0.6 [-1.9, 3.3]; noticed share -17.4 [-27.4, -8.3].

## Limits
- The auditor saw the original as well as the note, so this is not the system recognizing its own loss.
- The forecast says which kinds of loss are risky, not which individual note failed.
- Three models of one generation are not an intelligence advancing. Writer varies, reader is fixed.
- Post hoc, one kind of environment, about 40 cases.

## Measure proposed
**Corrective survival** = share of consequential losses that are still noticed or recoverable, reported beside the loss rate and the silent loss rate. A falling loss rate with a flat silent rate means performance is improving faster than ignorance is becoming visible.

## What would establish the general claim
1. Finish and score the preregistered GPT-5.5 chains (1,434 of 1,968 reads done). First other vendor.
2. Freeze a forecast from one question only: what does absence mean here? Test it in a new environment (code, contracts, clinical notes) with new kinds of fact.
3. Compare against the system's own recognition as well as an auditor's.
4. **It fails if** the forecast does no better than chance on kinds of fact it never saw, or if auditors told which kinds are risky match it.
