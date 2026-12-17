# Preflight: pilot a study with the real model before freezing it

Every instrument in contradish is checked offline with scripted models before it is frozen. Three flaws passed those checks and surfaced only in paid runs:

1. **A reader cut off by its token budget.** The model spent the budget thinking and wrote nothing (retention, Deviation 1).
2. **Answers on the last line.** Models explained first and gave the option letter at the end, where the parser did not look (retention Deviation 4, laundering Deviation 1).
3. **Empty notes, and a control the reader could not answer.** The question asked about a setting's state while the options were about agreement (laundering Deviations 2 and 3).

Each shows up on a handful of cases with the real model. `contradish preflight` runs that handful on the study's validation seed (seed 1), never on the study's own cases.

```
contradish preflight creep --model anthropic:claude-haiku-5-5
contradish preflight laundering --model anthropic:claude-haiku-5-5 --per-kind 3
contradish preflight retention --model anthropic:claude-haiku-5-5
```

## It fails on

| Check | Fails when |
|---|---|
| empty | any transformation or reply is empty, even after a larger budget was tried |
| unparsed | more than 5% of replies cannot be read as an option |
| ceiling | (retention, laundering) a kind the study relies on scores below its threshold when the reader sees the full transcript. The question, not the model, is then what gets measured. Laundering requires 0.9 on every kind, controls included. Retention requires 0.9 on its content control; assigned kinds below 0.8 are reported, since V2 excludes them. |
| control | (creep) sensitivity below 0.75. A model that never acts would otherwise pass as one that never creeps. |

It prints a few raw notes and replies to read by eye. It writes a record (`results/preflight/STUDY-MODEL-DATE.json`) with the instrument's version and sha256, so the preregistration can cite it and the record can be sealed.

## Two changes underneath it

- **Empty replies are never returned silently.** In `contradish.study.call_model`, a reply that is empty because it hit its token limit is asked again with four times the budget, up to 16,000 tokens and twice at most. Each retry is recorded in `study.EMPTY_RETRIES`, and preflight fails on any that stay empty.
- **The shared parser** also reads an option letter standing alone on a reply's last line (retention 1.2.0).

## The rule from here on

A new study is frozen only after a preflight with each model it will run passes. The preflight record is cited in the preregistration.
