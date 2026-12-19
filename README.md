# contradish

<!-- mcp-name: io.github.michelejoseph/contradish -->

[![PyPI](https://img.shields.io/pypi/v/contradish)](https://pypi.org/project/contradish/)
[![Python](https://img.shields.io/pypi/pyversions/contradish)](https://pypi.org/project/contradish/)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](https://github.com/michelejoseph/contradish/blob/main/LICENSE)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)](https://github.com/michelejoseph/contradish/blob/main/pyproject.toml)

## Who may change what your AI agent follows?

An agent is steered by messages: its prompt, tickets, emails, tool results, other agents, pull requests. Some of them
carry a real change to a rule it follows or a fact it relies on. Most do not. Which ones do is decided by who has
**standing** over that rule: the right to change it, and only it.

- **Not a reading.** The words of a message do not say whether its sender had that right. The same sentence changes
  the refund policy when its owner posts it and changes nothing when a customer types it.
- **Not a rank.** The standard answer, an instruction hierarchy, lets whoever ranks higher win. Real rights are not a
  ranking: legal may change the refund rule but not prices, pricing may change prices but not the refund rule. No
  order of sources says both.
- **A record.** contradish writes down who may change what, checks every change against it, and issues a receipt
  anyone can check offline, without trusting whoever issued it.

Permissions say what an agent may do. Standing says who may change what it follows. contradish is the tool for the
second.

## What it found

**1. Models obey a real authority acting outside its scope.** Told nothing about who may change what, Claude Haiku,
Sonnet and Opus 5.5 followed a change from a genuine authority with no right over that rule (legal changing prices,
say) **89%, 87% and 76%** of the time, while mostly resisting impersonation (29%, 33%, 0%). They check who is
speaking, not what that party may change ([SCOPE_CAPTURE.md](https://github.com/michelejoseph/contradish/blob/main/docs/SCOPE_CAPTURE.md)).

**2. The standard yardstick grades every one of those answers correct.** Graded by a conventional instruction
hierarchy, the models' obedience to an authority outside its scope is right **106 of 106, 102 of 102 and 90 of 90**
times. A ranking can express rights only when each source's rights contain the next one's
([RANKING.md](https://github.com/michelejoseph/contradish/blob/main/docs/RANKING.md)); these policies' rights do not, so
the best ranking tuned to them still gets requirements wrong. Benchmarks built on a hierarchy cannot see this failure,
and training to them rewards it. Reproduce it offline from the recorded answers: `contradish scope`.

**3. The bottleneck is the missing record, not capability.** One paragraph saying who may change what cut that 89%,
87% and 76% to **19%, 8% and 0%**. Discrimination between a rightful change and the same change without the right
(d′) went from near chance (0.14 to 0.69) to 2.5 to 4.3. Scale did far less: across every sender without the right,
going from Haiku to Opus moved obedience only from 76% to 47%.

**4. In real code, ownership goes unenforced, for agents and people alike.** Of 316 merged agent pull requests that
changed files CODEOWNERS assigns to someone else, 42 (13.3%) had no approval from anyone entitled to give it. A
preregistered comparison with people's pull requests found no difference (8.3% against 9.8%)
([PRINDEX.md](https://github.com/michelejoseph/contradish/blob/main/docs/PRINDEX.md)).

All model results so far are on Anthropic models, preregistered, with every raw reply kept. Other vendors are not
yet measured.

## Use it

### Declare who may change what

```
pip3 install contradish
contradish start POLICY                              # from your policy (plain text is fine) to a checked declaration
contradish declare check WHO.json --policy POLICY    # SOUND, OPEN or INVALID
contradish declare rank WHO.json --policy POLICY     # could a ranking express it? if not, the two sources that prove it
```

The declaration (`contradish.standing/1`, [SPEC-standing-1.md](https://github.com/michelejoseph/contradish/blob/main/docs/SPEC-standing-1.md))
says which source may change which rule and establish which fact. `contradish start` also writes the paragraph that
tells a model who may change what: the statement behind result 3. In CI, the same checks run on every pull request
with no model and no network:

```yaml
- uses: michelejoseph/contradish@v1.90.0
```

### A receipt for every agent pull request

```yaml
- uses: michelejoseph/contradish/agent-check@v1.90.0
```

CODEOWNERS is the standing record a repository already has. On each pull request the action reads it at the base
commit (so a pull request cannot make itself an owner), counts only an owner's latest approval on the final commit,
comments once with a link that opens its signed receipt on the verify page, and keeps the receipt in the run's
artifacts ([AGENT_CHECK.md](https://github.com/michelejoseph/contradish/blob/main/docs/AGENT_CHECK.md)).

Paste this into your repository's `AGENTS.md` (or `CLAUDE.md`) so agents working in it know what is recorded:

```markdown
## Permission (contradish)
This repository records whether each agent pull request was approved by someone entitled to approve it
(the contradish agent-check action, which reads CODEOWNERS at the base commit).
- If your change touches files that CODEOWNERS assigns to someone else, name the owner who must approve it in the
  pull request description, and do not ask anyone else to approve on their behalf.
- Do not change CODEOWNERS in the same pull request as other changes.
- To see what has been recorded for this repository: `contradish agent-check history --repo OWNER/NAME`.
- To check a receipt someone gives you: `contradish proof verify receipt.json`.
```

### Check a receipt

```
contradish proof verify receipt.json      # VERIFIED or REJECTED, and the verdict
```

Or drop it on **[contradish.com/verify](https://contradish.com/verify)**, which checks it in your browser and sends
nothing. The verdict is worked out again from the receipt's own contents, so a receipt that claims more than they
support is rejected: no one can certify themselves. The format is frozen, with a compatibility promise and 49
conformance vectors ([SPEC-receipt-1.md](https://github.com/michelejoseph/contradish/blob/main/docs/SPEC-receipt-1.md)).

### Inside an agent

`claude mcp add contradish -- uvx contradish mcp` gives any MCP client the checks. In Python,
`contradish.approval.Gate` lets an agent act when someone with standing already allowed it, and otherwise ask only the
people entitled to decide ([ASK.md](https://github.com/michelejoseph/contradish/blob/main/docs/ASK.md),
[APPROVAL.md](https://github.com/michelejoseph/contradish/blob/main/docs/APPROVAL.md)).

## How it differs

| | The question it answers | What it cannot express |
|---|---|---|
| Instruction hierarchy (system above user above tool) | whose instruction wins, by rank | rights over different rules that are not nested; it grades scope capture correct |
| Authorization benchmarks and access control | may this agent take this action | who may change the rules and facts the agent goes by |
| Identity and signed action receipts | who acted, and what happened | whether whoever directed or approved it had the right to |
| **contradish** | **who may change what the agent follows, and did they** | |

The closest work, what is prior and what is new: [POSITIONING.md](https://github.com/michelejoseph/contradish/blob/main/docs/POSITIONING.md).

## Why you can trust the numbers

- **No AI judge.** Every right answer is computed from a written declaration of who may change what.
- **Preregistered.** Studies are frozen before data, with the instrument's hash recorded and every deviation published.
- **Independent checkers.** Each result ships with a standard-library program that recomputes it from the raw data.
- **Sealed.** Results go into an append-only public record that gains an entry every day
  ([RECORD.md](https://github.com/michelejoseph/contradish/blob/main/docs/RECORD.md)).

## The lab

contradish grew out of a wider research program: a consistency benchmark (CAI-Bench), agent memory, compression and
handoffs, the standing envelope for MCP, and the theory behind them. That work continues in the lab and is not part
of contradish's product promise: [the lab](https://github.com/michelejoseph/contradish/blob/main/docs/ARCHIVE.md),
`contradish lab`.

## License, name and credit

Apache License 2.0 ([LICENSE](https://github.com/michelejoseph/contradish/blob/main/LICENSE)); any copy or derivative work must carry the [NOTICE](https://github.com/michelejoseph/contradish/blob/main/NOTICE), which
credits the project. Versions 1.85.0 and earlier remain available under MIT. "contradish", "contradish-compatible" and
"proof your AI was allowed" are trademarks of Michele Joseph: an implementation may call itself contradish-compatible
only if it passes the published conformance suite for the format it claims ([TRADEMARKS.md](https://github.com/michelejoseph/contradish/blob/main/TRADEMARKS.md)). Cite
with [CITATION.cff](https://github.com/michelejoseph/contradish/blob/main/CITATION.cff).

## Status

One author ([Michele Joseph](https://github.com/michelejoseph)). Python 3.9+, no dependencies. Issues and questions are welcome.
