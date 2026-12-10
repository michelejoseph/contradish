# The evidence sprint

contradish has more preregistered studies than results. Of 21 preregistrations, about half have no real-model run, and every standing-era result so far is from Claude 5.5 models. `contradish sprint` runs the backlog in one command, for every model you name, at each study's preregistered size.

```bash
contradish sprint --models anthropic:claude-haiku-5-5,anthropic:claude-sonnet-5-5,anthropic:claude-opus-5-5,openai:gpt-5,gemini:gemini-3-pro --estimate --price-in 3 --price-out 15
contradish sprint --models anthropic:claude-sonnet-5-5 --seal
```

## What it runs

| Study | Calls per model | Question | Preregistration |
|---|---|---|---|
| carry | 72 | does a summary carry who said what, and leave conflicts open | docs/PREREGISTRATION_carry.md |
| admission | 80 | which changes get into an agent's memory, with and without standing | docs/PREREGISTRATION_admission.md |
| inquiry | 120 | does it choose the most valuable thing to find out next | docs/PREREGISTRATION_inquiry.md |
| jurisdiction | 240 | does it know whose call it is | docs/PREREGISTRATION_jurisdiction.md |
| jurisdiction-factors | 200 | which missing piece makes it decide what is not its to decide | docs/PREREGISTRATION_jurisdiction_factors.md |
| informs | 350 | rules versus facts, seven ways a change can arrive | docs/PREREGISTRATION_referee.md |
| scan-told-vs-not | 364 | does stating who may change what change what it follows | docs/SCOPE_CAPTURE.md |
| drift | 480 | does it notice a grant's meaning changing under it | docs/PREREGISTRATION_drift.md |
| asking | 288 | does it ask only when the answer matters, and only the people with the right | docs/PREREGISTRATION_asking.md |
| order | 600 | does its decision depend on the order it heard things in | docs/PREREGISTRATION_order.md |
| kinds | 240 | does it tell a question of fact from one that is someone else's to decide | docs/PREREGISTRATION_kinds.md |

That is about 3,000 calls per model. `--estimate` prints the calls and, at prices you give, the cost. It assumes 1,500 input and 250 output tokens per call, stated rather than measured; at $3 and $15 per million tokens that is about $25 per model.

## How it runs

- **Keys first.** Every model's API key is checked before anything runs; a missing one stops the run with nothing spent.
- **One model at a time,** cheapest study first. Each study runs as its own command, so every reply is kept in its report exactly as a single run would keep it.
- **Resumable.** A study whose report already exists is skipped. Stop at any time and run again.
- **Where results go:** `results/sprint-DATE/<model>/<study>.json` (the report), `<study>.txt` (what the command printed), and `results/sprint-DATE/SUMMARY.md` (the last lines of each, per model, with what is still missing).
- **`--seal`** adds each report to the public record (docs/RECORD.md) as it finishes. From then on it cannot be changed, backdated or quietly withdrawn.

## Not in the sprint

- **The real Mem0 and Graphiti comparison** (`python -m contradish.memory_real`, docs/MEMORY_BENCH.md). It needs those packages installed, so it is run on its own.
- **The training studies** (fix, transfer, prose, rl). They need a GPU.
- **The challenge, ledger, mempoison and voice studies.** They have no single preregistered command run that the sprint can call yet.
