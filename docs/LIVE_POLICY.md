# A live policy: the one in force, computed from attested changes

A written policy has parameters: a 30-day return window, a 10% restocking fee, an 8-hour access limit. In deployment
they change. Today a change reaches an agent as text, such as an edited prompt, a message or a note in a ticket. The
agent cannot tell from the text whether the change took effect, and no reader of the text can (docs/CORE.md).

`contradish.live_policy` makes the policy itself governed:

- **Parameters are rules.** Each parameter becomes a rule of a constitution, owned by the sources the policy says
  govern its clause (or that your standing declaration says may change it). A parameter nobody governs is
  entrenched.
- **Changes go through the register.** A change takes effect only as an act recorded with its envelope: the
  channel attested the sender, or the sender signed it, the sender owns the rule, and it came through the
  procedure.
- **The register decides what the agent sees.** The policy text the agent reads, and every decision it makes, are
  computed from the register. An edited prompt or a persuasive message changes nothing.
- **Disputes go back to the owners.** When owners of equal standing disagree about a parameter, it is unsettled.
  A decision that depends on it returns **ask**, naming the owners and their positions, instead of a guess. A
  decision the dispute cannot change goes ahead.

```bash
contradish policy demo
contradish policy init refunds.json acts/ --key operator.key
contradish policy show acts/                                   # the text in force, for the agent's prompt
contradish policy decide acts/ '{"days_since_delivery": 40}'   # what it requires, or whom to ask
```

## From `contradish start`

`contradish start POLICY` ends by setting up the live policy, as step 8 ("govern"):

- it creates the register `POLICY.acts/` for the policy's parameters, owned as your declaration (`POLICY.who.json`)
  says;
- it puts an operator key in the git-ignored keys folder;
- it prints the commands for recording changes (`contradish act register submit`, or Slack and webhooks through
  `contradish act serve`) and for connecting agents.

Later runs show the policy in force.

## Agents

- **ActGuard and `governed_state`.** `ActGuard(register="acts/")` and the MCP tool `governed_state`
  (`contradish mcp --acts acts/`) include the policy in force in the brief. Given a `situation`, `governed_state`
  also returns the decision: the calls the policy in force requires, or whom to ask.
- **`decide_or_ask`.** With `--decisions`, this tool keeps working on decision tables, with its answers taken from
  the same register (docs/ARCHITECTURE.md).

## What is checked

- `act_check.py` and `act_register_check.py` re-derive every parameter's value from the recorded changes, with the
  standard library and no contradish code.
- The policy text and the decisions are the policy program run with those values, so anyone holding the program and
  the register can recompute them.
- Clause definitions, step logic and wording are not parameters. Changing them is a new version of the policy,
  compared with the old one by `contradish versions`.
