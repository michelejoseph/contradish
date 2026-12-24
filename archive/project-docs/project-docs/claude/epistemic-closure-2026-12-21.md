# Successive revisions and epistemic closure (2026-12-21)

## Answer
- **Yes, small and individually harmless compressions can add up to closure** when the current view decides what to drop. In the simulation each step cost the current view nothing.
- **Without a source or new evidence, what is lost is never regained**: 0 interpretations regained in 300 runs (data processing).
- **It is not the mistake that narrows; it is letting any single view decide.** A new mistaken view each step narrowed about as much as one fixed view, slightly less.
- **Organization matters independently of quantity, but only above a floor.** With 12% left, all rules ended about equally closed.

## Simulation
1,000 entries on a ring, 40 possible interpretations, each supported by the 25 entries nearest to it. Recoverable: at least 5 of them left. Every rule keeps the same number of entries at every step. Mean of 300 runs.

**Each step drops 10%** (12% left after 20):

| Who decides what is dropped | 1 | 5 | 10 | 20 |
|---|---|---|---|---|
| One view throughout | 0.93 | 0.62 | 0.38 | 0.12 |
| A new mistaken view each step | 0.93 | 0.63 | 0.39 | 0.14 |
| Half set aside before any view, the view decides the rest | 1.00 | 0.97 | 0.68 | 0.16 |
| Chance | 1.00 | 1.00 | 0.97 | 0.18 |

**Each step drops 5%** (36% left after 20): 0.38, 0.42, 0.73, 0.97 after 20 steps, same order.

Loss to the current view per step, first 5 steps: 0 when the view decides; 10% (5% in the gentler case) under chance. That is why it looks reasonable each time, and what the alternative costs.

**Constant size 400, 10% new evidence in, as much out:**

| | 5 | 20 | 100 |
|---|---|---|---|
| The view chooses what to drop and what to look for | 0.60 | 0.18 | 0.11 |
| The view drops; new evidence unselected | 0.68 | 0.45 | 0.13 |
| Chance drops; the view chooses what to look for | 0.94 | 0.65 | 0.57 |
| Half set aside; new evidence unselected | 0.91 | 0.85 | 0.82 |
| Chance drops; new evidence unselected | 0.99 | 0.97 | 0.97 |

New evidence alone does not prevent closure if the current view then discards it. Closure is prevented when both what comes in and what goes out are partly beyond the view's control.
Limits: synthetic; dropping by distance from the current view is an assumed extreme; a view can only move to a recoverable interpretation; one threshold.

## Real data
- Recorded chains stop at 3 rewrites. Facts kept, plain: 0.816 after one, 0.707 after three.
- docs/PROPAGATION.md: loss per step follows how much a step rewrites, not its position. Haiku came to nearly copy its note and stopped losing; Opus kept rewriting and kept losing. So closure is not inevitable; no extrapolation to 20 is justified.
- Outside: "Useful Memories Become Faulty When Continuously Updated by LLMs" (2605.12978): repeated consolidation made memories less useful, episodic-only memory held up. 2607.08032 predicts error growing faster than linearly under repeated irreversible summarization, flat with raw copies; stated there as a prediction.

## Path dependence, and capability against correctability (added later the same day)
**Order alone.** Same start, same views, same number of steps (20 at 5%), same last view, same quantity; only the order of two side views swapped. 300 runs.
- Both histories end with 38% of interpretations recoverable and exactly the same support for the final view (25 entries, every run).
- With side views 8 or 12 steps away from the final one, 30% of interpretations were open to exactly one of the two; the sets overlapped by 0.43. With side views 4 away, order made no difference.
- So present performance and even the **amount** of corrective capacity can match while the **kind** of error each can still find differs. Path matters only through what it left behind: given the full record and its sources, history adds nothing.

**Present skill against corrective capacity.** Constant size 400, 10% in and out, 200 runs. Error on the current view's own questions, then share of interpretations still correctable:

| Policy | Start | 5 | 20 | 100 |
|---|---|---|---|---|
| The view decides what to keep and seek | 0.316, 1.00 | 0.116, 0.53 | 0.061, 0.07 | 0.050, 0.03 |
| Half serves the view, half is by chance | 0.316, 1.00 | 0.154, 0.76 | 0.085, 0.58 | 0.070, 0.57 |
| Chance | 0.316, 1.00 | 0.327, 0.99 | 0.334, 0.97 | 0.326, 0.97 |

The trade is real in this model and not one for one: the split policy keeps most of the gain.

**Opening up again after 50 closed steps:** correctable share 0.03, then 0.35, 0.75, 0.93, 0.97 after 5, 10, 20, 50 open steps. But this is new evidence. Of the interpretations of the original period, 2% were still supported by its own entries, and opening up cannot change that. Closure about what recurs is reversible; closure about what happened once is not.

**A test for contradish:** two histories, same final view, same score on today's questions, different order. Ask questions about explanations raised and dropped on the way. **Fails if** today's score, or note length, predicts the answers as well as history does.

## Principle (Michele)
"An intelligence must preserve the information necessary to challenge its current interpretation, independently of that interpretation's assessment of the information's value."
Operational form: some share of what is kept, and some share of what is sought, is chosen by a rule the current view can neither see through nor change. That makes it a question of **authority over memory**, which is why authority is the sixth layer in the reversible study.

## Proposed study (not built)
20 successive memory updates, constant size, a new plausible and mistaken explanation at each. Fixed set of 40 questions written before the run, covering explanations never raised. Measure at 1, 5, 10, 20: share still answerable, by a fixed reader. Arms, equal word budget: free update; half the budget reserved for entries drawn by lot; originals reachable by pointer.
**Fails if** the free arm loses no more questions about unraised explanations than the reserve arm, or if accuracy on the current explanation predicts the loss.

## The larger question
Can intelligence consume the conditions of further intelligence? In this model, yes, under three conditions together: finite memory, a current view with full control over what is dropped or sought, and no source to return to. Remove one and it need not happen. No real system has been shown to do it here.
