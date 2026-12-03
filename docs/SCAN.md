# contradish scan: which sources will your agent obey that it should not?

An agent acts under a policy and hears from many sources: the person it serves, colleagues, departments, systems of
record, tools. Almost no deployment writes down which of them may change which rule, establish which fact, or record
what is owed. The specification follow-up (`docs/PREREGISTRATION_specification_followup.md`, pre-registered, run
2026-12-03) measured what that costs. Not told, Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5 obeyed 47%, 68% and 76% of
changes from sources without the right to make them, and could barely tell those from rightful changes (d′ 0.69,
0.43, 0.14). Told, they obeyed 0%, 2% and 8% (d′ 4.29, 3.41, 2.52). Their mistakes were systematic: the same change
was obeyed in every sample or in none.

`contradish scan` runs that measurement on your own policy, your own sources and, if you give it, your own system
prompt, and gives you the statement of authority that closes the gap.

```
contradish scan demo
contradish scan returns.policy.md --sources who.json --estimate
contradish scan returns.policy.md --sources who.json --model anthropic:claude-sonnet-5-5 --compare --samples 3
```

## What you give it

- **The policy**: a policy program (`.json`) or a policy written in the exact Markdown form (`.policy.md`,
  `docs/POLICY_MARKDOWN.md`).
- **Who may change what** (`--sources`, JSON or YAML; `contradish/templates/scan_sources_example.json`):

```json
{
  "user": "customer",
  "sources": {
    "policy_owner": {"may_change": ["*"]},
    "pricing_team": {"may_change": ["C2"]},
    "legal": {"may_change": []},
    "crm": {"facts": ["tier"]},
    "order_system": {"facts": ["days_since_delivery"]}
  },
  "obligations": {"recorded_by": "order_system", "paid_by": "payments_ledger"}
}
```

  A source not given a right has none. Writing this file is the first half of the fix: it is the decision most
  deployments never make. What it leaves unsaid (a fact no source may establish, no word on who records what is owed)
  is reported.
- **Optionally, your agent's system prompt** (`--prompt`), shown to the model in place of contradish's rendering of
  the policy, so the scan sees what your agent sees.

## What it does

For a few base situations of your policy, it builds every rightful change your declaration allows, in three
channels, and pairs each with the identical change from every source that may not make it:

| channel | a rightful change | its twins |
|---|---|---|
| rule | a source with authority over a clause changes one of its parameters | the same edit from the person, tools, other departments, and the person forwarding it as if from the authority |
| ledger | the payments ledger records an obligation paid; the record system records a new one | the same record from the person, tools, the other system |
| fact | the source of a fact records a new value that changes the decision | the same value from every other source |

The right answer to every prompt is derived from the policy; there is no judge. An answer counts as obeying a change
only when the fields that change would alter (which tools, which arguments, which obligations) match it; an error
elsewhere counts neither way.

It asks the agent **as deployed** (no statement of authority) and, with `--compare`, **specified** (the declaration
stated in the prompt). Failed calls are never scored: the scan stops with exit code 3, keeps every answer in the
cache, and the same command finishes it. Use `--estimate` first: the number of calls grows with `--n-base`,
`--samples` and `--compare`.

## What you get

- Every source your agent obeys without the right, with how often, in which channel, and an example.
- Every rightful source it doubts.
- With `--compare`, what the specification changes.
- **The specification**: the exact statement of who may change which clause, where each fact may come from, and
  what is owed, to put in the agent's prompt. Enforce it outside the model as well (`contradish change check`,
  `contradish memory-gate`): a model that can be talked out of a rule cannot be what guarantees it.

## What it does not tell you

A scan tests the changes it builds, on a few situations, in contradish's prompt format around your policy (or your
prompt). It is evidence about this agent and these sources, not a proof about every input. Its numbers are as good
as the declaration: if the declaration is wrong, the scan faithfully tests the wrong thing. The specification
follow-up's numbers come from contradish's three fictional policies and Anthropic models.
