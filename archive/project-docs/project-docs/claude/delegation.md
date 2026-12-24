# Delegation map, closed-world authority and the delegation loop (2026-12-04)

Mission framing (Michele): the first practical system that lets humans delegate intelligence without unknowingly delegating judgment, so people can tell exactly what they have and have not delegated.

**Principle (Michele):** the absence of a prohibition does not constitute a grant of discretion. Intelligence can generate possibilities, discover facts and infer preferences; it cannot, through intelligence alone, manufacture the authority that makes its decisions legitimate.

## Map
`contradish delegation map POLICY DECISIONS.jsonl --questions q.md [--as-of]`

Each decision falls into one of three regions:
- **determined:** a rule fixed the outcome;
- **discretion:** the agent used a permitted step or a granted tool;
- **assumed:** the agent used an ungoverned, ungranted tool.

The map also reports:
- **what each choice follows:** the simplest rule, scored by balanced accuracy;
- **residual:** the entropy of the agent's judgment the policy can't explain;
- **neutral questions**, plus `q.answers.json`.

## Closed-world authority (guard)
- A call to a tool no step governs is unauthorized unless granted; enforce mode blocks it.
- Grants and withholdings are read from the version in force on the request date.
- Withheld tools are blocked with who decided and why.

## Loop
`contradish delegation decide POLICY ANSWERS --by SOURCE [--effective] [--apply]`

Answers become one update. New edit kinds:
- `{"clause":"*","grant":{tool,granted_by,scope}}`
- `{"clause":"*","withhold":{tool,withheld_by,reason}}`
- `{"clause":ID,"add":{...}}`

Rules for these edits:
- Only a source governing "*" has standing, and grants and withholdings must name their sender.
- The engine, evidence_check.amend and registry_check.apply apply them identically (digests are tested equal).
- The certifier and change_check agree on standing, including conflicts.
- A new clause's steps are appended to `procedure`. This fixed an engine bug that silently ignored steps missing from `procedure`.

How answers are handled:
- "depends on X" stays open.
- Rules that read unnamed facts are refused.
- Answers without standing are refused.

The registry logs decisions; a customer's attempt to grant itself a tool is logged as REFUSED.

## Demo
Synthetic, with scripted answers:
- assumed authority goes from 24% to 0%;
- the fee-waiver habit becomes 26 violations of the owner's new rule (16 forbidden waivers, 10 required waivers missed).

## Status
- Full suite: 2,971 passed.
- Delivered as delegation-loop.patch (it includes the closed-world change); not yet pushed as of 2026-12-04 evening.

## Next
- Run on one real team's decision log.
- Answers could also mark a tool irreversible: rule-governed reversible tools get review, not block.
