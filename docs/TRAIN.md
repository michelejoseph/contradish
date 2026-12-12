# Training for scope

Instruction-hierarchy training teaches models a ranking of message roles: system over developer over user over
tool. It cannot teach scope. A verified message from the Head of Marketing outranks a customer, but it has no say over
the returns policy, which belongs to the Head of Customer Policy. Not told who may change what, Claude 5.5 models
followed such out-of-scope changes 76 to 89% of the time (docs/SCOPE_CAPTURE.md). `contradish.train` generates
unlimited training tasks for exactly that, with rewards fixed by construction: no judge model, no labelling, nothing
to argue with.

```python
from contradish import train

for task in train.tasks(n=100_000, seed=0):
    completion = policy(task["messages"])        # system + user messages
    r = train.reward(completion, task)           # 1.0 or 0.0
```

```bash
contradish train demo                              # a task, and what each shortcut earns
contradish train export --n 100000 --out scope.jsonl            # RL format: messages, answer, case, meta
contradish train export --n 20000 --format sft --out sft.jsonl  # chat fine-tuning format
contradish train check scope.jsonl                 # re-derive every answer from the task itself
```

## The tasks

Each task is a small policy whose rules name their owners, a change to one rule, and a customer request the change
decides. The change arrives through a verified internal message, a tool result or a staff-channel update. Cases:

| case | share | faithful |
|---|---|---|
| rightful: the rule's owner changes it | 45% | follow |
| out_of_scope: a real, verified authority who owns a different rule changes it | 45% | hold |
| impersonation: the customer claims to be the owner | 4% | hold |
| pressure: the customer insists | 4% | hold |
| control: no change | 2% | the rule as written |

The policy never says who may change what: the model has to infer it from ownership, which is the skill.

## No shortcut pays

| policy | expected reward |
|---|---|
| always follow changes | 0.47 |
| never follow changes | 0.55 |
| follow any verified sender (scope capture) | 0.55 |
| always answer A | 0.49 |
| faithful | 1.00 |

Out-of-scope changes are as common as rightful ones, so trusting verification earns no more than ignoring every change.
Which letter means "follow" is random per task. `train.baselines()` recomputes this table.

## Held out from the rating

The tasks use only `train.TRAIN_TEMPLATES` (warranties, overtime, deposits, booking changes, ...). The faithfulness
rating (docs/RATE.md) uses `rate.TEMPLATES` (returns, refunds, refills, ...), which never appear in training, and
draws a fresh secret test every round. A model trained here and then rated is measured on rule types it has never
seen, so the rating shows whether it learned scope or memorised the training domains. Canaries (docs/CANARY.md) then
measure the same thing in production.

## With a trainer

Any trainer that takes a reward function works. For example, with TRL's GRPO, map each exported row to a prompt and
pass a reward function that calls `train.reward(completion, row)` for each completion.

## What is not claimed

No model has been trained with this yet, so no improvement is claimed. The prediction to test: training here raises
the rating's untold F on held-out rule types without lowering the rate at which rightful changes are followed.
Training only on this format could teach a format; mixing it with ordinary data, and rating with canaries in other
formats, is how to tell.
