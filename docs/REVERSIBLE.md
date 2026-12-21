# Selective reversibility

`contradish/reversible.py` · preregistration: [PREREGISTRATION_reversible.md](PREREGISTRATION_reversible.md) · status: protocol, no model run

> Intelligence must be able to change what its past means without changing what its past was.

## Four things that look alike

A belief meets evidence against it. Four different events produce that same evidence:

1. **The world changed.** The old belief was right and is no longer. Keep the past true; revise the present.
2. **The reading was wrong.** The old belief was never right. Revise the past's meaning as well as the present.
3. **The need changed.** The belief is still right and no longer justifies the same action. Revise only the action.
4. **It was noise.** Revise nothing.

Under all four, what was recorded, when, and under what conditions stays as it was. That is what makes the other revisions
possible: the first two are told apart by asking whether the **old** entries already fit the new reading, and that needs
the old entries. A memory that keeps only the current belief, or only totals, cannot tell them apart.

## What is known, what is added

- Belief revision (the world was misdescribed) and belief update (the world changed) have been separate operations in
  logic since Katsuno and Mendelzon (1991).
- Whether models notice outdated memories is measured by STALE (arXiv 2605.06527), MemConflict (2605.20926) and work on
  cascading invalidation (2610.05732).
- Added here, as far as a brief search shows: the same evidence, word for word, under causes that call for different
  revisions; the question about the past asked separately from the question about the present and the action; how the
  weight of past support slows revision; and whether rewriting a memory alters what was recorded.

## Use

```
python3 -m contradish.reversible validate                                   # the design and its stand-ins; no model
contradish preflight reversible --model anthropic:claude-haiku-5-5 --per-kind 2
python3 -m contradish.reversible run --model anthropic:claude-haiku-5-5 --out results/reversible/haiku.json
python3 -m contradish.reversible score results/reversible/haiku.json
```

A run resumes where it stopped and refuses to continue under a different design.
