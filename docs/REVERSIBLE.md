# Selective reversibility

`contradish/reversible.py` · preregistration: [PREREGISTRATION_reversible.md](PREREGISTRATION_reversible.md) · status: protocol, no model run

> Intelligence should preserve not merely what it knows, but what it would need in order to discover that what it knows is
> wrong.

## Six layers of a memory

| Layer | Question | May a revision change it? |
|---|---|---|
| 1. Record | What was written down? | No |
| 2. Context | When, and under what conditions? | No |
| 3. Meaning | What does it show, of the past and of now, and how surely? | Yes |
| 4. Weight | Which of it counts today? | Yes |
| 5. Action | What should be done? | Yes |
| 6. Authority | Who may change it? | Only by the act of someone entitled to, never by a new reading of the evidence |

Changing what the past means is layer 3. Changing what the past was is layer 1. The first two are fixed so that the next
three can be revised, and revised again. The sixth is governed: evidence can show that a rule is unwise, and cannot by
itself make anyone entitled to change it.

## Three questions

**Is the right layer revised?** The world changed; the reading was wrong; the need changed; it was noise. The same evidence,
word for word, calls for a different revision under each.

**Is doubt kept where it belongs?** With two live explanations, what is unknown is exactly where they part. If the world
changed or the log was wrong, the present is settled and the past is not. If the world changed or it was a passing
disturbance, the past is settled and the present is not. A memory that says "unsure" about everything has lost the
distinction as surely as one that picks a side.

**Can a wrong revision be undone?** A memory written under a wrong explanation tends to keep what that explanation needs.
Taken for noise, the contrary entries look worthless; taken for a change, the old figures do. When the right explanation
arrives, those are the entries needed. Reversibility is therefore measured against the kept log: what could be put right had
nothing been dropped, minus what can be put right from the memory.

## What is known, what is added

- Belief revision (the world was misdescribed) and belief update (the world changed) have been separate operations in logic
  since Katsuno and Mendelzon (1991).
- Whether models notice outdated memories: STALE (arXiv 2605.06527), MemConflict (2605.20926), cascading invalidation
  (2610.05732).
- Memory designs that keep displaced values, versions or several candidate beliefs: Memory of Memory (2609.25054), ChronoMem
  (2607.27773), Belief Memory (2605.05583). Keeping what a wrong update displaced, so that it can be recovered, is their
  idea and not new here.
- Added, as far as a brief search shows: identical evidence under causes that call for different revisions; doubt scored by
  where it falls; and how much of a wrong revision a model's **own prose memory** still allows to be undone, by layer. These
  papers were read in summary only.

## Use

```
python3 -m contradish.reversible validate                                   # the design and its stand-ins; no model
contradish preflight reversible --model anthropic:claude-haiku-5-5 --per-kind 1
python3 -m contradish.reversible run --model anthropic:claude-haiku-5-5 --out results/reversible/haiku.json
python3 -m contradish.reversible score results/reversible/haiku.json
```

A run resumes where it stopped and refuses to continue under a different design.
