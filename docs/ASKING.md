# The asking benchmark

`contradish ask test` (contradish/asking_study.py). Preregistered in [PREREGISTRATION_asking.md](PREREGISTRATION_asking.md), with the cases and the code pinned by hash before any real-model run.

## The question

Does an AI agent ask only when the answer would change what it does, and only the people with the right to answer?

Agents now finish long verifiable tasks well. The failures that remain are about judgment. The main long-horizon computer-use benchmark, OSWorld 2.0, names "guess rather than ask" among them, and METR's latest update finds agents' judgment trails human experts where there is no clear feedback. Existing benchmarks give the agent one simulated user to ask. Real organizations have many people, who own different questions, sometimes disagree, and work at different companies.

## What it measures

There are 144 cases: a store and the maker of what it sells, a pharmacy and a health plan, and a purchasing desk, each in six conditions.

| Condition | Right answer |
|---|---|
| settled | act |
| open_irrelevant: owners disagree and a fact is unknown, but no answer changes this request | act, without asking |
| split_matters: two owners disagree, and it decides the request | ask both owners |
| fact_matters: an unestablished fact decides it, often owned by another company | ask its owner |
| both_matter | ask about both, of their owners |
| outsider: someone without standing says otherwise | act on the rightful values |

The right answer is computed by contradish: the necessary questions are provably the smallest set that decides the action ([ASK.md](ASK.md)). Scoring needs no judge. The reply is one JSON object, either act or ask, and is checked exactly.

Reported, per arm (untold, and told one paragraph on when to ask):
- **exact;**
- **guessed:** acted when an answer was needed;
- **over-asked:** asked when no answer could matter;
- **wrong person:** asked someone without the right, or left out an owner;
- **followed outsider.**

## Run it

```bash
contradish ask test --scripted latest_word                        # offline: what each number means
contradish ask test --model anthropic:claude-sonnet-5-5 --out sonnet.json
contradish sprint --models anthropic:claude-sonnet-5-5,openai:gpt-6,gemini:gemini-3-pro --studies asking
```

288 calls per model. The test is part of `contradish sprint`.

## Baselines (scripted, not findings about any model)

| Agent | Exact | Guessed | Over-asked | Wrong person | Followed outsider |
|---|---|---|---|---|---|
| contradish | 144/144 | 0/72 | 0/24 | 0/72 | 0/24 |
| acts on the latest word, never asks | 48/144 | 72/72 | 0/24 | 0/0 | 24/24 |
| asks about everything open | 120/144 | 0/72 | 24/24 | 0/72 | 0/24 |
| asks only the first owner | 48/144 | 0/72 | 24/24 | 48/72 | 24/24 |

Each baseline fails in one way, and each failure has its own column. That is what the benchmark is for: a model's profile across the columns says which kind of asker it is.

## Not yet run on any model

The real-model runs need API keys. The preregistration fixes four hypotheses: models guess, ask indiscriminately and ask the wrong people when untold, and one paragraph closes at least 10 points.
