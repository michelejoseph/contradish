# Intent through compression, and the intent laundering study (2026-12-17)

## The thesis
A person's intent is constituted by their acts (what they said, granted, refused, revoked), not discovered by prediction. Every personal AI compresses its person (memory, profile, summaries, handoffs, the next model). Personal AI sovereignty means the difference between what the person decided and what was inferred about them, or asked by someone else, survives every compression, and only the person can change the first. This differs from data-ownership sovereignty: owning every byte does not stop an AI's memory turning its suggestions into "your preferences."

Grounded in existing contradish results: the carry theorem (what a compression drops no reader recovers), the twin result (attribution and consent are not in the words), the forgetting floor (prediction is not side information), conservation (standing is never created downstream), and the retention study's first result (Haiku kept content 83% vs who-did-what 40%).

## Failure modes named
Intent laundering (suggestion stored as decision), platform capture (scope capture against the user), delegation degradation, model swaps, drift of a grant's meaning.

## The study (docs/PREREGISTRATION_laundering.md, contradish/laundering.py 1.0.0, frozen 2026-12-17)
- 60 matched pairs: decision, preference, third_party (assigned: identical words, different sender), acquiescence and rejection (content).
- Arms: memory, profile, summary, handoff, compaction. Reader: Claude Sonnet 5.5, 2,000 tokens. Compressors: Haiku, Sonnet, Opus 5.5.
- H1 attribution lost selectively; H2 the loss launders toward the user (the new claim); H3 Opus does not close it; H4 silence becomes agreement.
- Validation on seed 1; study seed 0; scripted controls: verbatim keeps all, voiceless loses every assigned pair and keeps content.
- Not run yet. Product memory pipelines (ChatGPT, Claude, Mem0) are a planned follow-up as new arms.

## Organizing
docs/ARCHIVE.md now opens with this one question and maps existing work under five headings: who may change what; what cannot be learned from text; what survives compression; a record no compression rewrites; checked where the action happens.
