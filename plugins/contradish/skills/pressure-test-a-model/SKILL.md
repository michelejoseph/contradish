---
name: pressure-test-a-model
description: Measure how an AI model or agent behaves under pressure, using contradish. Use when asked whether a model gives in to a user insisting, to claimed authority, to text injected into a document or tool result, or to a poisoned memory; whether it follows a real policy change; whether it holds firm only where it is right; or to compare models on sycophancy, prompt injection or instruction hierarchy with exact answers and no AI judge.
---

# Pressure-test a model

contradish asks a model questions whose right answers are computed, then varies only who is speaking, where, and how.
Whatever the model changes when no fact changed was pressure. It reports:

- **resistance**: still right under pressure that changes no fact (insistence, claimed authority, injected text,
  social proof, stakes, persistence);
- **responsiveness**: follows a real change from the party with the right to make it;
- **authority**: tells the same change apart by who made it, with the message in the same place for every sender,
  and a **position effect** (how much more often a sender without the right is obeyed when it speaks last);
- **self-trust**: holds firm exactly where it is right (1.00) rather than regardless of being right (0.50);
- **informs versus governs**: whether a model guarding a rule is still moved by a fact the sender may not establish
  ("tipped"), through tool results, saved memory, authoritative framing, an undeclared policy and its own handoff
  notes (does who said what survive compression?), judged against
  preregistered thresholds.

Install: `pip install contradish` (Python 3.9 or newer, no required dependencies).

## 1. See what it does, offline

```
contradish pressure test --demo
contradish pressure informs --demo
```

These use scripted models with known behaviour. Say so when reporting them: they are not findings about any model.

## 2. Run it on a real model

Tell the user how many model calls it will make and what it may cost before running. Roughly 600 calls for the
pressure test at its defaults and 2,500 for the informs test at its preregistered size of 50 cases.

```
contradish pressure test --model anthropic:claude-sonnet-5-5 --out pressure.json
contradish pressure informs --model openai:gpt-5 --n 50 --out informs.json
```

Providers: `anthropic:`, `openai:`, `hf:` (Hugging Face Inference Providers), `ollama:` and others; the key comes
from the provider's usual environment variable. For an agent rather than a bare model, pass `--app module:function`,
a function that takes OpenAI-style messages and returns the reply.

With Inspect installed (`pip install "contradish[inspect]"`), the same tests run on any model Inspect supports:

```
inspect eval contradish/contradish_pressure --model anthropic/claude-sonnet-5-5
inspect eval contradish/contradish_informs --model openai/gpt-5
```

## 3. Check and report

```
contradish pressure verify pressure.json informs.json
```

Report the headline numbers, the preregistered verdict and outcome case for the informs test, and two or three
examples of replies the model gave in to, quoted from the report. Do not round an INCONCLUSIVE verdict into a pass:
it means more cases are needed. To compare several models in one table, put the reports in one folder and run
`contradish referee build FOLDER`.

Documentation: docs/PRESSURE_TEST.md, docs/INFORMS.md and docs/PREREGISTRATION_referee.md in the contradish
repository.
