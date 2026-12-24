# Epistemic inertia and corrective latency (2026-12-21)

## Answer
Experience can accumulate indefinitely without irreversible commitment if three things are kept apart: the evidence (kept), its present influence (revisable), its interpretation (revisable). Some delay always remains, and the rule that sets influence is itself a commitment that must stay open.

## Definitions
- **Corrective freedom:** can the evidence show the belief is wrong?
- **Epistemic inertia:** weight of accumulated evidence (log-odds) behind a belief.
- **Corrective latency:** how long correction takes once conditions change.

**Latency = inertia / strength of contrary evidence per observation** (then divided by how often it is tested). Checked, right for 100, 1,000, 10,000: predicted 100, 1,000, 10,000; simulated median 102, 993, 9,986.

## A qualification
"No irrational reasoning" holds for the arithmetic, not for the model behind it. Giving old and new evidence equal influence is right only if conditions cannot change. An ideal reasoner that allows for change does not build up unlimited inertia (Glaze et al. 2015). So the fault is an unexamined assumption, not success itself. The 99.9% confidence cap in the previous note is one form of allowing for change.

## Simulation: same evidence stream, four ways to use it
20 rates to learn. Conditions 1 for S steps, a complete change to conditions 2 for 1,000 steps, then conditions 1 return. Delay: median steps until average error stays within 0.05. 30 runs.

| Policy | S | Error when stable | Delay after change | Delay when old conditions return |
|---|---|---|---|---|
| Keep all, equal influence | 1,000 | 0.012 | 4,186 | not within 1,500 |
| | 5,000 | 0.005 | 21,008 | 0 |
| Old evidence fades 1% a step | 1,000 | 0.025 | 185 | 179 |
| | 5,000 | 0.024 | 183 | 189 |
| Start afresh at a change, erase past | 1,000 | 0.012 | 52 | 53 |
| | 5,000 | 0.005 | 59 | 60 |
| **Start afresh at a change, keep past** | 1,000 | 0.012 | 52 | **2** |
| | 5,000 | 0.005 | 59 | **3** |

Delays for the first policy come from separate runs long enough to see it adapt. The 0 at S = 5,000 means it had never really left the old view.
- Influence, not possession, of old evidence causes the delay.
- Uniform fading cuts delay but costs accuracy (up to about five times the error here).
- Erasing adapts as fast but must relearn when conditions return.
- False changes: 0.17 per 5,000 stable steps on average, 2 at most.
The winner was given a sensible chance of change (1 in 1,000) and abrupt, complete changes. Gradual or partial change is harder and was not tested.

## When the world did not change but the reading was wrong
1,000 old observations; a new idea appears later, at starting odds of 1 in 1,000.
- Details kept and re-read: past 99% confidence with no new observation in 1,000 of 1,000 runs.
- Details not kept: median 108 new observations.
Here old evidence should be **re-read, not discounted**. The remedy depends on the diagnosis:

| What happened | Old evidence should be |
|---|---|
| World changed | kept, set aside for present use, labelled with its conditions |
| Reading was wrong | kept at full weight, re-read |
| Noise | left alone |

Telling the first two apart: did the old evidence fit the new idea **before** the change point? This needs dated, detailed records.

## Limits that remain
- Delay cannot reach zero: fast reaction to real change means more false alarms (classical change-detection trade-off, Lorden 1971).
- The rule for weighting is itself an interpretation. It cannot be removed, only recorded, tested and kept revisable.
- Storage is finite; see the reserve and re-cut notes.

## Prior work
Change-point inference; Glaze et al. 2015; power priors (Ibrahim and Chen 2000), which weight historical data by a power between 0 and 1. The separation of record from influence is known in statistics. Possible addition: auditing it in AI memory.

## For contradish
Each kept fact carries: what was observed, when, under which conditions, how much it counts now, and who or what decided that. A rewrite must not change the first three; it may change the last two, on record.
New measure: corrective latency, the number of contrary observations before a note-driven answer changes, as the amount of past support grows.
**Test:** give a model notes with 1, 5, 20, 80 supporting entries, then dated contrary entries one at a time. Arms: undated; dated; dated with the conditions. Include a noise arm where it should not switch.
**The idea fails if** delay does not grow with past support, or if dates and conditions do not shorten it without more false switches.
