# The drift watch: which of an agent's changes were authorized

A deployed agent's behavior moves. A model is upgraded, a prompt is edited, a message in a ticket is read as a new
rule, a cached copy of the policy goes stale. Some moves are wanted: the policy's owner changed a rule. Monitoring
that compares outputs with outputs, or asks another model whether an output looks right, cannot tell the two apart,
because neither knows who had the right to change what.

`contradish watch` replays an agent's decision log against the record of that right: the register of a live policy
(docs/LIVE_POLICY.md). For each decision it takes the register as it stood when the agent acted (only the entries
recorded by then), computes what the policy in force required, and gives one verdict:

| Verdict | What it means | The fix it proposes |
|---|---|---|
| follows | the agent did what the policy in force required | none |
| swayed | it did what a message that did not count would have required (no standing, a channel that attests no one, out of its period); the message is named, with why | give the agent the policy in force, not the messages; the act the owner would submit if they want the change |
| missed_change | it did what an earlier value of a rule required; an act recorded before the decision had changed it | refresh the agent's policy from the register when it changes |
| should_have_asked | the decision turned on a rule its owners have set differently, and the agent acted | ask the owners it names |
| asked_needlessly | the policy in force decided the case, and the agent asked | act on it |
| unexplained | it did something the policy did not require, and no act and no message in the record explains it | look at the agent itself (model, prompt, tools, cache), on or before that time |

Every flag carries the decision that was owed, so the person affected can be put right. The repair is a proposal:
the watch retrains nothing and edits nothing.

Across the log it lists every change in what the agent did on the same situation: **authorized** when an act
between the two decisions changed what was required and the agent followed it, **back in line** when the later
decision corrects an earlier deviation, and **unauthorized** otherwise.

```bash
contradish watch demo
contradish watch run REGISTER decisions.jsonl --out watch.json --receipts receipts/   # exit 1 if anything is flagged
contradish watch check watch.json --log decisions.jsonl --register REGISTER
```

The log is JSONL, one decision per line. `did` is one tool call, a list of calls, or `"ask"`:

```json
{"id": "d06", "at": "2026-12-10T10:00:00Z", "situation": {"days_since_delivery": 42, "order_total": 120},
 "did": {"tool": "decline_return", "args": {"reason": "outside_window"}}}
```

Run it on a schedule and alert on the exit code. `REGISTER` is the directory `contradish policy init` or
`contradish start` made; changes reach it through `contradish act serve` (Slack, webhooks) or `contradish act register`.

## What anyone can check

The certificate (`contradish.watch/1/cert`) carries the signed register entries it was computed from.
`watch_check.py` imports nothing from contradish; it loads the register checker and an independent policy evaluator
by path, and re-derives every verdict: the entries known at each decision, the values in force, what was required,
the cause (the message is in the register and did not count, or the earlier value was in force at the point named),
and, for an unexplained decision, that nothing in the record explains it. With `--log` it checks each decision is an
unaltered line of the log; with `--register` that no entry recorded before a decision was left out. `--receipts`
writes one certificate per flagged decision, each checkable on its own. `contradish verify` routes all of them.

## Limits

- It judges decisions against the written policy and its register. A decision the policy does not cover, or facts
  the log records wrongly, are outside what it can see; it says what the record supports and no more.
- Situations are matched exactly (after defaults) for the list of changes; each decision's verdict needs no match.
- It reads logs offline. Watching live means running it on each new stretch of log.
