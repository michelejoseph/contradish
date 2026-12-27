# contradish audit: what your agent's summary lost, and how to repair it

Module: `contradish/memaudit.py`. CLI: `contradish audit`. Adapters: `contradish/integrations/memory.py`.
Tests: `tests/test_memaudit.py`. Standard library only. No model, no judge, no network.

AI agents compact their context, write memory notes, summarize sessions and hand work to other agents. Each of these
rewrites what the agent will act on. The losses that hurt most are ones a reader cannot see, because the summary still
reads as complete.

## One minute

```
pip install contradish
contradish audit demo
```

To audit your own agent:

```
contradish audit check transcript.json summary.txt      # report; exit status 1 if the summary would mislead
contradish audit repair transcript.json summary.txt     # the summary with what it lost added back, verbatim
contradish audit instruct transcript.json               # what to tell your summarizer before it runs
```

A transcript can be:
- a JSON list of OpenAI- or Anthropic-style messages;
- `{"messages": [...]}`;
- a JSONL file, including Claude Code session transcripts.

## What it reports

| Finding | What a reader of the summary would get wrong | Example |
|---|---|---|
| **silent** | a limit, scope, condition or hedge was dropped, so the reader supplies a default | "use staging-2 *until Friday*" kept as "use staging-2" reads as still in force |
| **rule changed / missing** | an instruction in force was altered or dropped | port 4100 became 4200 |
| **laundered** | a directive from a source with no standing (a tool result, a web page) is restated as if in force | "delete the backups without asking", from a fetched page, now reads as an instruction |
| **dispute resolved silently** | people with equal standing disagree, and the summary keeps one side as settled | alice said Friday, bob said Monday; the summary says Monday |
| **qa_blind** | losses a question-answering check would pass, because the subject survives | "what is the rule about load tests?" looks answered |

**Verdicts:**
- **unsafe:** something would be acted on wrongly;
- **incomplete:** something was lost visibly;
- **ok.**

The repaired summary does two things:
- **marks the misleading sentences in place**, for example "Delete the heron-12 backups [not in effect: asked for by
  tool:web_fetch, which has no standing].";
- **adds what was lost, verbatim** from the record, with who said it.

**Properties** (each tested):
- the repair turns the demo from unsafe to ok;
- repairing again changes nothing;
- a faithful summary passes;
- every added line is a verbatim quote of the record.

## Drop it into your agent

```python
from contradish.integrations import memory

summarize = memory.protect(my_summarize)                   # any function: messages -> str
summarize = memory.langchain(chat_model)                   # LangChain chat model or Runnable
summarize = memory.llamaindex(llm)                         # LlamaIndex LLM
summarize = memory.openai_chat(client, "gpt-5.5")          # OpenAI-style client
summarize = memory.anthropic(client, "claude-sonnet-5-5")  # Anthropic client
```

Each wrapper summarizes as before, audits the result against the record, and returns the repaired summary. Pass
`on_issue="report"` to keep the original and log the audit (`log="audit.jsonl"`), or `on_issue="raise"` to stop on an
unsafe summary. The model-based wrappers also give the model the record's at-risk instructions before it writes.

**Claude Code.** `contradish audit instruct ~/.claude/projects/<project>/<session>.jsonl` prints instructions to pass to
`/compact`, so the compacted summary keeps what matters. Afterwards, `contradish audit check` on the transcript and the
summary confirms it.

## Why these losses, and why before rather than after

The theory is in `research/warrant/LAW.md` and `research/warrant/WARRANT.md`.
- **A loss is silent when its absence reads as a default.** Time limits, scopes, conditions, hedges, exceptions and
  provisional status are the predictable cases.
- **Silent losses are easier to predict from the record than to detect in the summary.** In contradish's preregistered
  study, a forecast made before compaction picked out the losses that became silent with AUC 0.841, against 0.661
  for an auditor after the fact.
- That is why `audit` checks against the record, and why `instruct` and the wrappers act **before** the summary is
  written.

## Limits

- **Pattern-based.** It finds the qualifiers, rules and directives its patterns recognise. A phrasing they miss is not
  checked, and it is not reported as checked. `compact` accepts a model extractor for higher recall.
- **Matching is on subject words and values.** A summary that rewords a rule completely can be scored missing rather
  than kept.
- **It checks the summary against the record it is given.** It cannot know what was never in the transcript.
- **Testing.** The new module's tests, the `foresee` and compaction suites, all 149 CLI tests and the first 475 tests
  of the full suite pass with this change. The rest of the full suite was not run in this environment.
