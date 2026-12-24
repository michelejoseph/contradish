# Where verification must branch, and how far back to keep history (2026-12-21)

## Rule
Draw the pipeline as a graph from sources to the final output. A comparison can reveal an error made at step v only if the verifier gets the relevant information by a path that does **not** pass through v.
- **Blind steps** = the steps that every path to the verifier shares with the output's path.
- To be able to check every step, the verifier needs a path from the source that shares no intermediate step with the output's path (two internally disjoint paths, Menger's theorem). So it must branch at the source, before the first step that can change what matters.
- Three things stay shared even then: the source itself, the question asked, and the comparer.
- This is a condition for being **able** to detect, not a guarantee.

It covers inventions as well as losses: a rule a writer added shows up only against a version from before it was added.

## How far back
**To the last point where the distinction was still intact.** Not a length of time. That point is not known in advance, so in practice: before the first transformation not known to preserve it.
What must be kept is not the whole history. For each consequential distinction, keep the original words that establish it (who, what, limits, when), and a pointer. The cost follows the number of consequential distinctions, not the length of the history.

## Exploratory check (results/chains, results/hindsight; plain arm; intervals over cases)
Cases the reader got right from the original (it was right on 97.5% of 240 direct reads). Final answer after 3 rewrites wrong or "the notes do not say": 293 of 936 reads, 68 of them wrong.

| Ancestor consulted | Ancestor still gave the right answer |
|---|---|
| 1 step back | 0.184 [0.138, 0.232] |
| 2 steps back | 0.406 [0.339, 0.483] |
| Original | 1.000 by construction |

Same pattern for Haiku, Sonnet and Opus (1 step back 0.18 to 0.19; 2 steps back 0.38 to 0.42).
Where the error entered for good: step 1, 56%; step 2, 25%; step 3, 18%. In 2-step chains: step 1, 68%.
So recent history is the least useful to keep: most damage happens at the first rewrite.

**Access is not enough.** In hindsight an auditor had the original and the note, and was told which kind of distinction to check. Flagging at a score of 25 or more, it caught 16% of 130 silent errors and flagged 6% of right notes; at 50, 6% and 1.5%. The fixed reader, asked the actual question from the original, was right 97.5% of the time.
Caution: many silent errors come from an added "confirm first" rule (see ignorance-or-false-knowledge), where an auditor may reasonably call the note faithful. So part of the 84% may be disagreement about what counts as an error.

## Limits
Post hoc; one kind of task; chains of at most 3; three models of one vendor; an ancestor counts as useful if the same reader answers rightly from it.

## Beyond the record
The original can be wrong about the world. Checking against it tests fidelity, not truth. Truth needs a branch that starts at the world: a new observation or another source.

## Precedent
- End-to-end argument (Saltzer, Reed, Clark 1984): correctness can be completely checked only at the endpoints; intermediate checks are optimizations. Nearly this rule.
- Textual criticism: shared errors reveal shared ancestry, and comparing copies reaches the archetype, not beyond it.
- Agent memory: TierMem (2602.17913) keeps raw logs linked to summaries and falls back when summaries are insufficient. Memory Is a Derivation (2609.36130): checking against expanded history kept more valid memories than checking citations only.
- Possible contribution: computing blind steps for a given pipeline, choosing the cheapest set of originals to keep, and measuring how much each depth recovers.

## Test
Take pipelines with planted changes at known steps. Predict the blind steps from the graph alone, before running. Compare: latest note, one step back, original words for consequential distinctions only, full original. Ask a general audit question and the specific question.
**It fails if** errors at predicted blind steps are detected above the rate priors allow, if keeping only the selected originals does much worse than the full original, or if depth does not matter.
