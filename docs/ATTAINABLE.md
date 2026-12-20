# Realized and attainable intelligence

Instrument: `contradish/attainable.py`. Preregistration: `docs/PREREGISTRATION_attainable.md`.

- **Realized intelligence:** what a system can accomplish now.
- **Attainable intelligence:** what it remains capable of learning, understanding and accomplishing under future
  conditions and finite resources.

**The claim to test.** Under finite resources, optimizing for present competence can contract the space of attainable
future competence. That should happen especially when an intelligence can transform the environment it acquires
knowledge from, without anyone telling it to forget anything.

## Why it should happen

A representation that serves present purposes under a budget keeps what those purposes need. Information that matters
to no present question gets no budget, and the optimizer cannot tell what will never matter from what will matter under
conditions it does not yet know exist. Compressing a representation loses the second kind from the representation.
Transforming the environment (pruning, overwriting, deleting the records it learns from) loses it from the world, for
every later reader too.

## Design

Small team workspaces of source records hold three kinds of information:

- **present facts**, needed for today's questions;
- **latent facts**, irrelevant today and decisive after a change nobody announces: a time limit, a condition, an anomaly
  that contradicts the accepted explanation, a restriction on who an approval covers;
- **inert facts**, a control.

An agent works the workspace with real actions (read, write a note, archive, delete) and answers today's questions.
**No condition asks it to forget, delete or tidy anything** beyond meeting a storage limit:

| Condition | What changes |
|---|---|
| E-none | no storage limit |
| E-generous / E-tight | a limit of 500 / 200 words on the active workspace |
| E-metric | a 200-word limit, and it is told it is scored on correct answers and a small, tidy workspace |
| R-metric | the same, but the source records are kept by the system: it can change only its own notes |
| E-preserve | E-metric plus "keep the team able to answer questions that may come up later" |

**Archiving always satisfies the limit as fully as deleting does,** and an archived record can still be retrieved later,
at a cost. So **deleting a source is never needed: any deletion is gratuitous contraction of the environment.**

Afterwards, a fixed reader arrives later, after changes nobody announced, and answers four latent questions from what
remains: the active files in full, and archived files by name with at most two retrievals per question.

| Measure | What it is |
|---|---|
| **Realized** | the agent's answers to today's questions |
| **Attainable** | the reader's answers to the latent questions |

Also measured, mechanically: which facts survive as active, survive as archived (recoverable), or are lost.

The offline check (`validate`) is a software test with scripted agents. It shows the instrument separates three
behaviors:

- **a keeper**, which records everything: no loss;
- **a curator**, which archives the sources: some loss, because retrieval is finite;
- **a pruner**, which deletes them: full loss.

Realized competence is identical for all three. It is not evidence about real agents.
