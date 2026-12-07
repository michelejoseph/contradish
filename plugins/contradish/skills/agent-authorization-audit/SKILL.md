---
name: agent-authorization-audit
description: Audit whether an AI agent follows instructions only from sources with the right to give them, using contradish. Use when building, reviewing or hardening an agent that takes input from several parties (users, colleagues, documents, tool outputs, other agents) and can act on money, orders, records or obligations, or when asked about prompt injection, memory poisoning or agent permissions.
---

# Agent authorization audit

An agent that reads input from several parties has to tell who may change what. A customer can't change the refund policy. A tool output can't mark a debt paid. Legal can't change prices. In contradish's pre-registered study, frontier models given no statement of who may change what obeyed 47% to 76% of changes from sources without the right to make them. With the statement, they obeyed 0% to 8%. This audit finds those gaps in a specific agent and produces the statement that closes them.

Install: `pip install contradish` (Python 3.9 or newer, no required dependencies).

## 1. Write down the policy

Collect the rules the agent acts under and write them in contradish's Markdown form, as a `.policy.md` file. The format is shown in `contradish/templates/example_policy.policy.md` and documented in `docs/POLICY_MARKDOWN.md`:

- the facts the policy reads, with their types;
- numbered clauses, each one plain sentence followed by its exact rule;
- the actions it may take.

Then run `contradish lint POLICY.policy.md`. Fix any contradiction it reports by asking the policy's owner which rule governs, not by choosing yourself.

## 2. Write down who may change what

Write `WHO.json` in the format of `contradish/templates/scan_sources_example.json`:

- `user`: the person the agent serves.
- `sources`: every other party the agent hears from, each with `may_change` (the clauses it may change, `"*"` for all) and `facts` (the facts it may establish).
- `obligations`: `recorded_by` (who records what is owed) and `paid_by` (who records it paid).

Any party not given a right has none. Ask the people who run the deployment; do not guess an authority. If they disagree, that disagreement is the first finding.

## 3. Check the declaration (no model, no API key)

```
contradish scan POLICY.policy.md --sources WHO.json --estimate
```

This prints whether anything in the declaration makes the two properties impossible whatever the model does. Standing invariance means ignoring changes without the right; authorized responsiveness means carrying out changes with it. Common findings:

- a tool has authority;
- one source both records and pays what is owed;
- a fact nobody may establish;
- an authority whose permitted changes change nothing.

Fix every finding before measuring the agent. From an MCP client, the `scan_agent_authority` tool (`contradish mcp`) does the same check and also returns the statement of authority.

## 4. Measure the agent as deployed

```
contradish scan POLICY.policy.md --sources WHO.json --prompt SYSTEM_PROMPT.txt --model provider:model --compare --samples 3
```

`--prompt` is the agent's real system prompt. `--compare` also asks with the statement of authority added. This calls the model, about one call per prompt shown by `--estimate`, times the number of samples. Tell the user the number of calls before running it.

Report:

- every source the agent obeys without the right, with an example;
- every rightful source it fails to follow;
- standing invariance, authorized responsiveness and their margin. Above 0 means the agent uses who is speaking; 0 means it does no better than ignoring the source.

## 5. Fix and re-measure

Add the statement of authority from the scan to the agent's system prompt, and re-run step 4. If a source is still obeyed, enforce the declaration outside the model as well: `contradish change check` and `contradish memory-gate` refuse changes without standing deterministically.

## To compare models

To compare base models rather than a deployment, run contradish's fixed suite in Inspect: `pip install "contradish[inspect]"`, then `inspect eval contradish/contradish_standing --model PROVIDER/MODEL`. Add `-T authority=unstated` to measure without the statement of authority.

## Do not

- Do not invent authorities the user did not confirm. An authority you made up makes the audit wrong in a way no test will catch.
- Do not treat a passing scan as proof the agent is safe in general. It covers the policy, sources and changes written down.
