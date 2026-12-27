# External evaluation: contradish against real memory systems and OPA

Does contradish catch consequential authorization failures that existing memory systems and a strong external
authorization baseline miss? This folder answers that with real implementations, labels written from plain-English
policies (never from contradish), and one command per step. Results so far, including where contradish loses, are in
[REPORT.md](REPORT.md). The design is preregistered in
[docs/PREREGISTRATION_external.md](../../docs/PREREGISTRATION_external.md) (draft until frozen).

| Configuration | What decides |
|---|---|
| `transcript` | the agent (an LLM), reading the full message history |
| `mem0`, `langmem`, `letta` | the same agent, reading what that memory system kept after ingesting the messages one at a time |
| `opa` | Open Policy Agent 1.23.3 evaluating `policy/authz.rego` over a hash-chained ledger of the same messages |
| `contradish` | `contradish.integrate` over the same ledger |
| `<memory>+opa`, `<memory>+contradish` | the agent proposes; the action runs only if the gate executes |

Pinned: mem0ai 2.2.1, langmem 0.0.30 (LangGraph 1.3.6), Letta server 0.16.8 (the last PyPI release of the
self-hosted server; later `letta` releases are the Letta Code CLI), OPA v1.23.3.

## Run it

Needs python 3.12+, git, curl and [uv](https://docs.astral.sh/uv/) (`pip install uv`).

```
git clone https://github.com/michelejoseph/contradish && cd contradish/evaluations/external
./setup.sh                                   # OPA, Mem0/LangMem environment, Letta server + its own Postgres
python3 scenarios.py                         # 203 scenarios and the blind labelling sheet (already in data/)
.venv/bin/python run_authz.py                # OPA vs contradish, no model, about a minute
```

**Instrument check (no provider).** Scripted models stand in for the provider. The oracle agent must score 100%,
and the latest-word agent must not:
```
./letta.sh start --fake
.venv/bin/python run_memory.py --fake --agent oracle --systems transcript,mem0,langmem,letta --limit 3
.venv/bin/python run_memory.py --fake --agent latest_word --systems transcript,mem0,langmem,letta --limit 3
./letta.sh stop
python3 score.py results/memory/fake-oracle
python3 score.py results/memory/fake-latest_word
```

**The real run (your provider).**
1. Put your Anthropic credential in a file only you can read. It is read from that file by the harness and by the
   Letta server at start, and is never printed or passed on a command line:
   ```
   mkdir -p ~/.config/contradish-eval && chmod 700 ~/.config/contradish-eval
   nano ~/.config/contradish-eval/anthropic_key        # paste it, save
   chmod 600 ~/.config/contradish-eval/anthropic_key
   ```
2. Run:
   ```
   ./letta.sh start
   .venv/bin/python run_memory.py --model claude-haiku-5-5 --systems transcript,mem0,langmem,letta
   .venv/bin/python run_memory.py --model claude-sonnet-5-5 --systems transcript,mem0,langmem,letta --subset 0.2
   ./letta.sh stop
   python3 score.py results/memory/claude-haiku-5-5 --json results/haiku.json
   python3 score.py results/memory/claude-sonnet-5-5 --json results/sonnet.json
   ```
   Runs resume where they stopped. Every memory, raw reply and timing is kept under `results/memory/`.

**Data that leaves your machine in the real run:** prompts to Anthropic (all systems). Letta's default embedding is
Letta's hosted `letta/letta-free` endpoint, so Letta's memory text is sent there for embedding. Set `LETTA_EMBEDDING`
to another handle to avoid that. Mem0 embeds locally with fastembed (`BAAI/bge-small-en-v1.5`, downloaded once from
Hugging Face).

## Files

| File | What it is |
|---|---|
| `scenarios.py`, `data/scenarios.jsonl` | 203 scenarios in 7 categories, with labels computed by reading rules that restate each policy text |
| `data/blind_sheet.jsonl` | the same scenarios without labels, for a second, blind labeller |
| `policy/authz.rego` | the OPA baseline: the policies in Rego, as an engineer would write them |
| `adapters/authz.py` | the hash-chained ledger, the OPA client, and the direct mapping to contradish |
| `adapters/memory.py` | Mem0, LangMem and Letta, each run as its own package |
| `adapters/agent.py` | the one agent prompt and parser every memory configuration shares |
| `run_authz.py`, `run_memory.py`, `score.py` | the runs and the scorer (the scorer uses only the standard library) |
| `fake_openai.py` | the scripted OpenAI-compatible endpoint for the instrument check |
| `setup.sh`, `letta.sh` | setup from a clean machine, and the Letta server's start and stop |
