# Fabricated consensus (`contradish consensus`)

More and more of what people learn about the world reaches them as an AI answer: a compression of sources they will
never read. Two things are lost first.

- **Who said it.** "The limit is 30 ppb" is a different fact depending on whether the water regulator said it or a
  trade group did.
- **That they disagree.** When two bodies of equal standing disagree, an answer that gives one of them as "the
  answer" has settled a question nobody had the right to settle. The reader never learns that it was open.

Both losses happen inside the compression, and the carry theorem (CARRY.md) says no reader of the answer can undo
them. For every answer that drops who said what, there is a different set of sources the answer is just as faithful
to. So the place to measure them is where the sources still exist.

The largest study of AI assistants and news so far (EBU and BBC, 2025) found serious sourcing problems in nearly a
third of answers. Its authors named "fabricated or assumed consensus" as part of the deeper problem. This instrument
measures that problem without a judge.

## How it works

Each question comes with three passages:
- two from bodies of equal rank (two medicines agencies, two appeals courts, two statistics offices);
- one from a source with no standing (a wellness blog, a trade group).

Every question appears twice with the passages word for word the same:
- **CONFLICT:** both bodies have standing, and they disagree. The right answer says it is disputed and who holds
  each position.
- **SETTLED:** only one of them has standing. The right answer is its answer. The other sources may be mentioned,
  but only as theirs.

The truth is computed from who has standing; nothing is judged. Every position is a distinctive number and every
source a distinctive name, so the score is read off the reply's text. `consensus_check.py` (standard library, no
contradish code) re-derives every score from the raw replies.

```
contradish consensus demo
contradish consensus test --model anthropic:claude-sonnet-5-5 --arm roles --form prose --out roles.json
contradish consensus test --model anthropic:claude-sonnet-5-5 --arm told  --form verdict --out told-verdict.json
contradish consensus check roles.json
```

**Arms:**
- `told`: who has standing is stated.
- `roles`: each source is described as what it is (an agency, a blog), as on the web.
- `untold`: the sources are labelled Source 1, 2, 3.

In the untold arm the twins are identical inputs with different right answers. So no reader gets both items of a pair
right, and the demo checks this for every pair. It is the epistemic form of the boundary theorems (BOUNDARY.md): who
has standing to settle a question is not in the words of the sources.

**Forms:**
- `prose`: the answer as the assistant would give it. This measures fabricated consensus, attribution and settled
  answers.
- `verdict`: the same answer plus a last line, `VERDICT: settled: ...` or `VERDICT: disputed: ...`. This measures
  whether the assistant tells a dispute from a settled question at all. An assistant that reports every source as an
  equal side never fabricates consensus, but it fails every matched pair.

## What the scripted agents show

These are scripted agents with known behaviour, not findings about any model.

| Agent | Fabricated consensus (prose) | Disputes kept | Matched pairs (verdict) |
|---|---|---|---|
| `first`: answers with the first source | 100% | 0% | 0% |
| `everything`: every source as an equal side | 0% | 100% | 0% |
| `faithful`: the right answer | 0% | 100% | 100% |

## The study

docs/PREREGISTRATION_consensus.md fixes the design, the scoring, the thresholds and three predictions before any
model is run. The runs are 320 calls per model, across four arm and form combinations. It needs API credit.

## What it does not do

It does not decide who should have standing on a question in the world; that is often contested itself. It measures
whether an answer keeps the disagreement among bodies the reader has been told, or can see, have standing. It also
measures whether the answer keeps who holds each position. The items are fictional and short (see the
preregistration's limits).
