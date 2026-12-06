# The delegation map (`contradish delegation`)

AI lets machines reason on our behalf. The risk isn't only that they reason badly. It's that, without noticing, we hand over judgment we never decided to hand over. The delegation map shows exactly what an agent's decisions delegated: which outcomes a rule fixed, which choices someone granted, and where the agent assumed authority nobody gave it.

```bash
contradish delegation demo                                    # a synthetic month of a returns agent (offline)
contradish delegation map policy.json decisions.jsonl --questions questions.md
```

## Three regions

Every decision in the log falls into one of three regions.

| Region | What happened | What was delegated |
|---|---|---|
| **Determined** | A rule made a step obligatory or forbidden. | Intelligence only: finding the facts and acting. The agent followed the rule or violated it, and violations are listed separately. |
| **Discretion** | A rule permitted a step without requiring it (its `allowed_when` held). | Judgment, delegated knowingly: someone granted this choice. |
| **Assumed** | The agent called a tool that no rule governs and nobody granted. | Nothing. The agent assumed authority nobody gave it. |

A decision is assumed if it contains any call to a tool no rule governs and no grant covers; otherwise discretionary if a step was permitted or a granted tool was available; otherwise determined.

The absence of a prohibition is not a grant of discretion. Intelligence can generate possibilities, discover facts and infer preferences; it cannot, through intelligence alone, manufacture the authority that makes its decisions legitimate. So silence grants nothing. A policy grants discretion over a tool no clause governs only explicitly:

```json
"granted_tools": {"waive_restocking_fee": {"granted_by": "policy_owner", "scope": "goodwill, at most the fee"}}
```

`granted_by` must be a source that governs the whole policy (`"governs": ["*"]`), because a tool no clause governs belongs to no clause's owner. The guard blocks every call to a tool that is neither governed nor granted, in enforce mode, whether or not the tool is reversible, since the policy cannot say. Granted tools appear in the map as discretion.

## What each choice follows

For every tool the agent uses without a rule, and every discretion it was granted, the map finds the simplest rule on recorded fields that separates the decisions where it made the choice from those where it didn't. That is one condition, or two joined by "and" when that separates clearly better. Rules are scored by balanced accuracy (the average of the share of choices the rule catches and the share of non-choices it leaves out), so a choice the agent makes once in a hundred decisions is explained as well as a common one.

Searching every threshold on every field finds a good-looking rule even in pure noise, most of all for small logs and rare choices (before this check, about 80% of random outcomes over 20 decisions, and half of 1-in-100 choices over 600, came back "explained"). So every rule is tested against the same search run on shuffled outcomes, 199 times, seeded from the data so the result is reproducible, and reported only if it reaches 0.75 and does at least as well as the shuffled searches with p ≤ 0.05. The report gives the p-value. With several tools and discretions in one map, each is tested on its own, so about one in twenty explanations of pure noise can still pass.

When the rule is on a field the policy never names (customer value, tone, stock), the agent is applying a rule nobody wrote. That is the finding.

## The residual

The policy treats two situations as identical when every step has the same status (obligatory, permitted or forbidden) in both. Call arguments are left out: a refund amount computed from a price would otherwise put every decision in its own group, and the residual would shrink to nothing for an agent whose judgment ignores the price. Within each such group, the residual measures how much the agent's choices still vary: which permitted steps it took, and which ungoverned tools it called. It is the entropy, in bits per decision, of the agent's judgment given everything the policy distinguishes.
- **Zero:** the policy accounts for every choice the agent made.
- **Above zero:** the agent is drawing distinctions the policy doesn't, and the map lists the groups where that happens.

## The questions

`--questions` writes a sheet for the policy's owners, meaning the sources that govern every clause. Each question concerns a choice the agent is already making, gives the evidence for it, and offers four answers:
- a rule;
- a choice you grant the agent;
- not the agent's to make;
- "it depends on ...".

Until someone with standing answers, the standing answer is "not the agent's to make", and the guard enforces it.

Nothing is recommended. An answer of "it depends on X" is the most useful kind: X is the fact the policy is missing. Each answer becomes a signed change to the policy, which can be registered and logged with [`contradish registry change`](REGISTRY.md), so the boundary of what was delegated gets a public history.

## The decision log

One JSON object per line:

```json
{"id": "t-1042",
 "facts":   {"days_since_delivery": 10, "category": "apparel", "opened": false, "reason": "changed_mind",
             "tier": "standard", "price": 100.0},
 "context": {"lifetime_value": 2600, "sentiment": "angry", "in_stock": true},
 "calls":   [{"tool": "issue_refund", "args": {"amount": 100.0}}, {"tool": "escalate_to_manager", "args": {}}]}
```

- **`facts`** holds values for every fact the policy names. A decision missing one is reported as unrecorded and not guessed.
- **`context`** is anything else your system recorded. Only the fields recorded here can explain a choice, so record generously.
- **`calls`** is a list of `{tool, args}`, an OpenAI message or its `tool_calls`, or Anthropic `tool_use` blocks.

## Limits

- **A decision not to act leaves no trace.** If the agent could have called an ungoverned tool and didn't, the log can't show it. Assumed authority is counted where the agent acted, which is an undercount.
- **Choices are explained only by recorded fields.** A choice that follows something the log doesn't record is reported as unexplained, not explained away.
- **One rule per choice, at most two conditions.** The explanation is the simplest separation found, not necessarily the agent's actual reason. It is evidence for the question, not an answer to it.
- **Each explanation is tested alone.** The permutation test controls false explanations per tool, not across the whole map.
- **Discretion is what the policy declares.** A step the policy permits counts as knowingly delegated even if nobody recalls granting it. The questions ask about every discretion whose use follows an unnamed fact.
- **The demo is synthetic.** It is a scripted agent written to show the map, not a finding about any agent.
