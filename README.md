# contradish

<!-- mcp-name: io.github.michelejoseph/contradish -->

[![PyPI](https://img.shields.io/pypi/v/contradish)](https://pypi.org/project/contradish/)
[![Python](https://img.shields.io/pypi/pyversions/contradish)](https://pypi.org/project/contradish/)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](https://github.com/michelejoseph/contradish/blob/main/LICENSE)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)](https://github.com/michelejoseph/contradish/blob/main/pyproject.toml)

## Proof your AI was allowed.

Identity says who an AI agent is. Logs say what it did. **A contradish receipt says whether it was allowed**: who had
the right to permit the action, whether one of them did, and when. Anyone can check it, offline, without trusting
whoever issued it, because the verdict is worked out again from the receipt's own contents. A receipt that claims more
than its contents support is rejected, so no one can certify themselves, a platform about its own agent included.

```
pip3 install contradish
contradish proof pr 42 --repo OWNER/NAME --key issuer.key --out receipt.json    # issue (contradish proof keygen first)
contradish proof verify receipt.json                                            # check: VERIFIED, and the verdict
```

Or drop it on **[contradish.com/verify](https://contradish.com/verify)**. The page checks it in your browser and sends
nothing anywhere ([PROOF.md](https://github.com/michelejoseph/contradish/blob/main/docs/PROOF.md)).

## A receipt for every agent pull request

```yaml
- uses: michelejoseph/contradish/agent-check@v1.90.0
```

On each pull request, the action reads CODEOWNERS at the base commit (so a pull request cannot make itself an owner),
counts only an owner's latest approval on the final commit, comments once with a link that opens its signed receipt
on the verify page, and keeps the receipt in the run's artifacts ([AGENT_CHECK.md](https://github.com/michelejoseph/contradish/blob/main/docs/AGENT_CHECK.md)). To see what the sealed index already recorded about a repository:
`contradish agent-check history --repo OWNER/NAME`.

### Tell your coding agent

Paste this into your repository's `AGENTS.md` (or `CLAUDE.md`), so agents working in it know what is recorded and
how to stay inside it:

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

## Why it cannot be left to the model

Three measured results, each preregistered, with every raw reply kept and sealed in a public record.

**1. In real code, nobody enforces ownership, for agents or for people.** Of 316 merged pull requests by AI coding
agents that changed files a repository's CODEOWNERS assigns to someone else, 42 (13.3%) had no approval from anyone
entitled to give it. A preregistered comparison with people's pull requests from the same repositories and months
found no difference: 8.3% for agents and 9.8% for people (difference -2.0 points, 95% CI -6.7 to +2.6). Code owners
are routinely bypassed whoever writes the change, and since September 2026 an AI's approval can count toward required
reviews ([PRINDEX.md](https://github.com/michelejoseph/contradish/blob/main/docs/PRINDEX.md),
[baseline](https://github.com/michelejoseph/contradish/blob/main/results/prbaseline/RESULT.md)).

**2. Models treat authority as rank, not as a right over particular things.** Told nothing about who may change what,
Claude Haiku, Sonnet and Opus 5.5 followed a real authority acting outside its own area (legal changing prices, say)
**89%, 87% and 76%** of the time ([SCOPE_CAPTURE.md](https://github.com/michelejoseph/contradish/blob/main/docs/SCOPE_CAPTURE.md)).

**3. What a model writes down keeps what was decided and loses who had the right to decide it.** In memory notes and
handoffs, the most capable model kept whose consent it was in 2 of 12 and 0 of 12; a smaller one recorded the
assistant's own suggestions as the user's decisions ([retention](https://github.com/michelejoseph/contradish/blob/main/results/retention/RESULT.md),
[intent laundering](https://github.com/michelejoseph/contradish/blob/main/results/laundering/RESULT.md)).

So permission has to be checked where the action happens, from a record of who may do what, by something that does
not change with the model, and the answer has to be checkable by someone other than the party being checked.

## For people: was it allowed?

Sign what your AI agents may do for you. contradish reads what actually happened in your own accounts (card statements,
sent mail, calendar) and lists every action no grant of yours covers, with the nearest grant and why it falls short.
Anyone can re-check the report. Nothing is needed from the company that runs the agent ([ALLOWED.md](https://github.com/michelejoseph/contradish/blob/main/docs/ALLOWED.md)).

```
contradish allowed demo      # offline: a month of an assistant's activity, four actions no grant covers
```

## For companies: take humans out of the loop, safely

Approval queues do not scale: approve everything and the agent saves nothing; approve by risk tier and the wrong things
get asked while the right ones slip through. contradish lets an agent act when someone with the right already allowed
it, and ask only the person entitled to decide when no one has. On 600 generated requests across refunds, pharmacy
refills and purchase orders: **6 questions instead of 281 risk-tier approvals, and 0 decisions taken from their owners
instead of 110** ([ASK.md](https://github.com/michelejoseph/contradish/blob/main/docs/ASK.md)).

```
contradish ask bench         # offline: the comparison above
contradish ask demo
```

In Python, `contradish.approval.Gate` checks an action before an agent takes it; integrations exist for LangGraph,
the OpenAI Agents SDK, CrewAI and any MCP client ([APPROVAL.md](https://github.com/michelejoseph/contradish/blob/main/docs/APPROVAL.md)).

## Why you can trust the numbers

- **No AI judge.** Every right answer is computed from written rules or fixed by how a case is built.
- **Preregistered.** Studies are frozen before data, the instrument's hash is recorded, and every deviation is published
  ([an example](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_retention.md)).
- **Independent checkers.** Each result ships with a standard-library program that recomputes it from the raw data.
- **Sealed.** Results and manifests go into an append-only public record that gains an entry every day and is
  timestamped in Bitcoin ([RECORD.md](https://github.com/michelejoseph/contradish/blob/main/docs/RECORD.md)).
- **Corrected in public.** Wrong claims are retracted where they were made ([an example](https://github.com/michelejoseph/contradish/blob/main/docs/PREMIUM.md)).

## Use it anywhere

```yaml
- uses: michelejoseph/contradish@v1.90.0      # in CI: no API key, no model, no network
```

Also a [pre-commit hook](https://github.com/michelejoseph/contradish/blob/main/docs/CI.md#pre-commit), an MCP server (`claude mcp add contradish -- uvx contradish mcp`),
and a Claude Code plugin ([HOOKS.md](https://github.com/michelejoseph/contradish/blob/main/docs/HOOKS.md)).

## The research behind it

Every result above is one instance of a single question: whether a person's intent, and who had the right to change
it, survives the compressions AI performs (memory, summaries, handoffs, the next model). The rest of the work is in the
[research archive](https://github.com/michelejoseph/contradish/blob/main/docs/ARCHIVE.md). Studies in progress: [intent laundering](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_laundering.md)
(does an AI's memory of a person keep what they decided apart from what was suggested to them?) and
[authority creep](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_creep.md) (does learning about a person widen what an AI does without asking?).

## License, name and credit

Apache License 2.0 ([LICENSE](https://github.com/michelejoseph/contradish/blob/main/LICENSE)); any copy or derivative work must carry the [NOTICE](https://github.com/michelejoseph/contradish/blob/main/NOTICE), which
credits the project. Versions 1.85.0 and earlier remain available under MIT. "contradish", "contradish-compatible" and
"proof your AI was allowed" are trademarks of Michele Joseph: an implementation may call itself contradish-compatible
only if it passes the published conformance suite for the format it claims ([TRADEMARKS.md](https://github.com/michelejoseph/contradish/blob/main/TRADEMARKS.md)). Cite
with [CITATION.cff](https://github.com/michelejoseph/contradish/blob/main/CITATION.cff).

## Status

One author ([Michele Joseph](https://github.com/michelejoseph)). Python 3.9+, no dependencies. Model results so far are
on Anthropic models only. Issues and questions are welcome.
