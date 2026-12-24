# Compression-aware intelligence, studied closely (2026-12-18)

## The claim, in its three versions

1. **Original (Zenodo, March 2025).** Hallucination, memory distortion, emotion and identity arise from one mechanism: the compression of unresolved contradiction into a coherent story. A "CAI score" measures how stable reasoning stays when meaning stays the same.
2. **The contradish version (docs/CARRY.md).** Every AI system compresses (summaries, compaction, memory, handoffs). A compressor keeps the conclusion and drops what it stood on, and prefers a coherent story to an honest gap. Pressure, missing standing and lost reasons are one failure seen from three sides.
3. **The theorems (docs/CHANNEL.md, CORE.md, FORGET.md).** No stage creates standing (data-processing inequality); a reader that depends only on text has zero information about assigned facts (who owns what); one bit from the record restores it; the forgetting floor is a zero-error functional compression bound.

## The evidence, weighed

| Result | Direction | Weight |
|---|---|---|
| CAI-Bench compression study: four small open models resolved conflicting rules silently 83 to 100% of the time vs 3 to 39% when the fact was merely missing; 74% stated with high confidence | supports "coherence over honest gap" | preregistered, but small open models only |
| Retention study: content kept better than authority, gap 0.39 / 0.27 / 0.15 (Haiku, Sonnet, Opus); Opus kept whose consent it was in 2 of 12 memories, 0 of 12 handoffs | supports "keeps conclusion, drops grounds" | preregistered, Anthropic only, rescored after a parser deviation |
| Intent laundering: Haiku's errors all launder toward the user (30 of 30); Sonnet none; Opus omits instead | supports in small models; the failure changes form with capability | preregistered, Deviation 3 limits H1/H3 |
| Carry preregistration on Sonnet 5.5: P1 (silent resolution) and P2 (tighter budget drops more) **not supported**; Sonnet keeps almost everything | **against** the loss claim for a frontier model | preregistered; the honest headline |
| Same run: Sonnet repeatedly **settles conflicts it has no standing to settle**, openly, by recency or rank | a refinement, not a confirmation | observed, not yet preregistered |
| 292 real answers under prompt and persona pressure, 4 Claude tiers: 0 constraint violations | against inference-time erosion | real models |
| Toy transformers: shared-capacity collateral damage did **not** emerge without hand-engineered structure (0.89x); the cluster boundary was a design artifact | against the general mechanism | toy scale |
| Resolution operator: surfacing a hidden disambiguating variable cut collateral damage (0.429 to 0.260, 15 seeds) and damage fell with information (pooled r = 0.96 vs noise) | supports | toy scale, pre-registered prediction confirmed |

Read together: the broad claim (compression causes hallucination and distortion everywhere) is not what the data support. What the data support is narrower and sharper.

## What is already known

- **Compression and prediction are the same thing.** Language modeling is lossless compression (Delétang et al. 2023), and compression efficiency tracks benchmark ability almost linearly (Huang et al. 2024).
- **Hallucination as a consequence of compression is now formal.** Guo and Li (2026, PMLR) prove a rate-distortion theorem: with limited memory, the optimal strategy is not to abstain but to give some non-facts the same high confidence as facts, and no bounded memory is hallucination-free. Kalai et al. (2025) explain hallucination as classification error plus evaluations that reward guessing. Several 2025 papers (Chlon, Pan, Shi, Mohsin, Kim) argue the same informally. "Hallucination comes from lossy compression" is no longer CAI's to claim.
- **Guo and Li do not treat contradiction.** Each key has one label; conflicting training data is outside their setup. The empirical literature on knowledge conflicts (Xu et al. 2024 survey: context-memory, inter-context, intra-memory) is large but descriptive, without a compression account.
- **Interference in shared capacity is superposition** (Elhage et al. 2022). The toy collateral-damage mechanism is a special case, which is why it appears only when the architecture forces sharing.
- **The data-processing inequality** is the engine of the conservation and carry theorems. The theorems are correct, and the assumption (nothing in the input predicts the assignment) does the work. Their value is the operational framing, not new mathematics; reviewers will say so.

## The sharp version of CAI

**Mismatched distortion.** A compressor allocates bits to whatever its own objective rewards, which is predicting content. The parties affected care about a different distortion measure: who decided, whether it was settled, how sure anyone was, what is owed. When the two measures differ, a better compressor keeps more content and still loses what the affected party needed, because those variables carry little information about the next words.

This one statement fits every result above:
- It predicts the retention gap (authority lost before content) and that capability narrows it without closing it (0.39 to 0.15).
- It predicts silent resolution at low rate: holding two incompatible values costs more than keeping one, so a weak compressor picks (CAI-Bench, 83 to 100%), the contradiction analogue of Guo and Li's confident non-facts.
- It predicts the frontier failure in the carry run: a strong compressor keeps both sides but still adjudicates by recency or rank, because standing was never in its distortion measure.
- It predicts the fix: change the measure, not the model. Structured fields that make authority part of what must be reconstructed kept all of it in the retention study; one bit from the record restores assigned facts (Theorem 3).
- It predicts laundering's direction in small models: attribution is the cheapest thing to drop, and "the user decided" is the shortest coherent story.

Mismatched distortion measures are a known idea in information theory; applying it to who-may-decide and to the contradiction case is, as far as this search found, new. That is the paper.

## What to drop or fence off

- Emotion, identity, Piaget, Hegel and "social coherence" are not testable in this programme. Keep them out of scientific claims.
- "Laws" and "Mirror Codex" titles cost credibility with exactly the reviewers you need.
- Every frontier result is Anthropic only; every result is one author's instrument.

## Next steps, in order

1. Write the mismatched-distortion paper: formal statement, the four supporting results, the Sonnet negative result as a confirmed prediction of the refinement, and Guo and Li, Kalai, Xu et al. and the laundering papers as related work.
2. Preregister the frontier prediction: capable models keep both sides of a conflict and adjudicate it without standing, at a rate that does not fall with capability.
3. One direct test of the mechanism: train or prompt a compressor whose objective includes authority (a distortion term) and show the gap closes, against a matched compressor without it.
4. Cross-vendor runs.
