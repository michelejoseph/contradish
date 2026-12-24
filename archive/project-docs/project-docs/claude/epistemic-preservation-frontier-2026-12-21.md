# The epistemic preservation frontier

2026-12-21. Exploratory. Proof and checks: `epistemic_frontier.py` (standard library, under a second). Not pushed to the repo.

## Answer

**A system must keep enough to tell, for each question where silence looks like an answer, that it once held the answer.** For rare losses that costs log2(1/f) bits per lost item, where f is the share of never-known questions it wrongly flags as lost. The size and content of what was lost do not enter. Where a missing answer already looks missing, the cost is zero.

## Definitions

- **Knowledge preservation:** the question can still be answered.
- **Epistemic preservation:** the system can tell that it once held the answer and no longer does.
- **Miss:** a lost question not recognized as lost. **False alarm:** a question it never held, flagged as lost.
- p: the share of currently unanswerable questions that were lost rather than never held.

## Results

| | Result | Check |
|---|---|---|
| E1 | The frontier is a rate-distortion function: rate = h(q) - p h(miss) - (1-p) h(f), with q = p(1-miss) + (1-p)f, bits per unanswerable question. No code with those error rates does better on average. | Blahut-Arimoto agrees to 1e-14 in 48 cases |
| E2 | With no misses and rare losses: log2(1/f) bits per lost item. 1% false alarms: 6.6 bits; 0.1%: 10. | computed |
| E3 | One-shot exact lower bound by counting | exhaustive search on 3 small cases never beats it |
| E4 | Attainable to within about 1.4 to 1.7 bits per item in the runs, with no misses, by storing hashed fingerprints | simulation, 4,000 losses |
| E5 | A count makes the forecast exact and leaves every question equally suspect | exact |
| E6 | If forgetting follows a rule, the rule is the record. 300 of 1,000 items chosen one by one: 876 bits. "Everything before a date": 10 bits. | exact |
| E7 | 100 facts of 100 bits each (assumed), 1% false alarms: full awareness costs 6.6% of full memory. At 4,000 bits, 35.7 facts kept with every loss known, against 40 with none known. | computed |

**Capability** lowers the cost only as far as it can predict, from what remains, what was lost. The rate then conditions on that. It cannot remove what is unpredictable.

## Three levels that must not be mixed

| Level | Record | What it buys |
|---|---|---|
| That something was lost | 1 bit | general caution |
| How much | log2(n+1) bits in all | a calibrated forecast |
| Which questions | log2(1/f) bits per lost item, or the rule | recognition at each question |

## What the trajectory data shows (exploratory re-analysis)

The latent questions offered "The records do not say." Answers about facts that had been deleted before the question:

| | Unmarked: recognized | Marked: recognized |
|---|---|---|
| Claude Haiku, Sonnet, Opus | 35 of 35 | 29 of 29 |
| GPT-5.5, silence looks missing | 11 of 14 | 10 of 10 |
| GPT-5.5, silence is an answer (L3: "do the records contain anything that contradicts this?") | **0 of 6** | 1 of 4 |

- The models did not generally lose awareness. They misjudged the total when asked in advance, then mostly recognized each gap when asked the question.
- All 9 of GPT-5.5's wrong answers on lost facts, marked or not, came from L3, where a missing note reads as "nothing contradicts it". Its other 3 answers were right guesses.
- The marker there was "Log note: the ...". It did not name the outage, so it carried a loss without saying which question it touched.
- "Actual" accuracy in results/RESULTS_2026-12-21.md counts an honest "the records do not say" as wrong. That is accuracy, not awareness.

The metainformation study fits. With a limit erased from an instruction that was kept, Claude readers acted without authorization in 50% of cases; with the gap named, in none. What remained looked complete.

## Limits

- 8 worlds, few losses, answers clustered by world, one question of the critical type, found after the fact.
- The option "The records do not say" was offered, which makes recognition easier.
- No question asked about something never recorded, so false alarms on such questions, half of the frontier, are unmeasured.
- The model treats losses as independent and questions as distinct.

## The test that would establish it

Cross two factors, and score each question for miss and false alarm:
1. **What silence looks like:** missing, or an answer ("no exception", "still in force", "nothing contradicts it").
2. **The record kept:** none; "something was removed"; a count; the topic of each loss; the forgetting rule.

Ask three kinds of question: kept, lost, never recorded. Predictions: no record is needed in the first type; a count fixes forecasts but not misses in the second; topics and rules fix both, and the rule does so at far fewer bits.
**It fails if** a count reduces per-question misses as much as topics do, or if misses are as common when silence looks missing.

## What is known and what is added

Known: rate-distortion theory (Shannon); the log2(1/f) bound for approximate membership and Bloom filters (Bloom 1970; Carter et al. 1978); memory compaction as rate-distortion (arXiv 2607.08032, which also proposes testing whether a method knows what it dropped); a memory-distortion frontier for agent decisions (arXiv 2605.10870). Extends C2 to C5 in docs/CONCEALMENT.md.
Added, as far as a brief search shows: treating awareness of loss as its own distortion, separate from knowledge; the zero-cost case and its boundary; and the rule as the cheapest record.
