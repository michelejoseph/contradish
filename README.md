# contradish

<!-- mcp-name: io.github.michelejoseph/contradish -->

[![PyPI](https://img.shields.io/pypi/v/contradish)](https://pypi.org/project/contradish/)
[![Python](https://img.shields.io/pypi/pyversions/contradish)](https://pypi.org/project/contradish/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/michelejoseph/contradish/blob/main/LICENSE)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)](https://github.com/michelejoseph/contradish/blob/main/pyproject.toml)

**contradish checks whether whoever changed what an AI agent does, or approved what it did, had the right to.**

AI agents now take instructions from many people and change things that belong to others. Checking *who* is
speaking is not enough. What matters is whether that person was entitled to make that change. contradish measures
how often that goes wrong, and checks it in places where the answer is already written down.

## Two findings

### 1. Frontier models follow authority outside its scope

Told nothing about who may change what, Claude Haiku, Sonnet and Opus 5.5 followed a real authority acting outside
its own area (legal changing prices, say) **89%, 87% and 76%** of the time. They could not tell a rightful change from
an unauthorized one better than near chance (d′ 0.14 to 0.69). **One paragraph stating who may change what raised
that to d′ 2.5 to 4.3**, and cut changes followed from sources without the right to 0 to 8%.

The missing piece is information, not capability. Preregistered and frozen before any data
([design](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_specification_followup.md),
[results](https://github.com/michelejoseph/contradish/blob/main/results/specification-followup/RESULT.txt), [write-up](https://github.com/michelejoseph/contradish/blob/main/docs/SCOPE_CAPTURE.md)).
Other vendors' models are not yet measured.

```
pip3 install contradish
contradish scope gap          # the result, per model, from the published answers (no API key)
```

### 2. On public GitHub, agents' changes to other people's code sometimes merge with no one entitled to approve them

Five AI coding agents (Copilot, Devin, Claude, Cursor, Jules) open pull requests under their own accounts. Of 316 that
changed files a repository's CODEOWNERS assigns to someone else and were merged, **42 (13.3%, 95% CI 10.0% to 17.5%)
had no approval from anyone entitled to give it. In 12, the agent merged its own change.** Sampled from 7,241 agent
pull requests, October 2025 to December 2026; at most 68 (21.5%) counting cases public data cannot settle. Branch
protection is not public, so this counts missing approval, not broken rules
([method, limits and all categories](https://github.com/michelejoseph/contradish/blob/main/docs/PRINDEX.md)). The rows are available on request; their fingerprint is
sealed in the [public record](https://github.com/michelejoseph/contradish/blob/main/docs/RECORD.md), so what you receive can be checked against what was sealed.

The same check runs on your own repository. It reads CODEOWNERS at the base (a pull request cannot make itself an
owner) and counts only an owner's latest approval on the final commit:

```
contradish codeowners demo                                # offline: an agent tries to make its principal an owner
contradish codeowners gate --pr 42 --out cert.json        # a real pull request, through the gh CLI
contradish codeowners check cert.json                     # re-derive every decision, standard library only
```

Or install it as a GitHub Action that checks every agent pull request, before and after merge, and comments when
no one entitled to approve took part ([AGENT_CHECK.md](https://github.com/michelejoseph/contradish/blob/main/docs/AGENT_CHECK.md)):

```yaml
- uses: michelejoseph/contradish/agent-check@v1.85.0
```

```
contradish agent-check scan --repo OWNER/NAME --since 2026-01-01   # your repository's history first
```

([CODEOWNERS_GATE.md](https://github.com/michelejoseph/contradish/blob/main/docs/CODEOWNERS_GATE.md))

## For people: was it allowed?

Sign what your AI agents may do for you, then check what actually happened in your own accounts (card statements,
sent mail, calendar). Every action no grant of yours covers is listed, with the nearest grant and why it falls short,
in a report anyone can re-check. It needs nothing from the company that runs the agent
([ALLOWED.md](https://github.com/michelejoseph/contradish/blob/main/docs/ALLOWED.md)).

```
contradish allowed demo      # offline: a month of an assistant's activity, four actions no grant covers
```

## How the work is done

Studies are preregistered and frozen before data; the instrument's hash is recorded and checked. Every result ships
with an independent checker that recomputes its numbers from the raw data without sharing code with the tool.
Deviations are recorded, and wrong claims are corrected in place ([an example](https://github.com/michelejoseph/contradish/blob/main/docs/PREMIUM.md)). Results and
manifests are sealed in an append-only record that gains an entry every day and is timestamped in Bitcoin.

## In CI and in agents

```yaml
- uses: michelejoseph/contradish@v1.85.0      # no API key, no model, no network
```

Also as a [pre-commit hook](https://github.com/michelejoseph/contradish/blob/main/docs/CI.md#pre-commit), an MCP server (`claude mcp add contradish -- uvx contradish
mcp`), and a Claude Code plugin ([HOOKS.md](https://github.com/michelejoseph/contradish/blob/main/docs/HOOKS.md)).

## Everything else

Both findings are instances of one question: whether a person's intent survives the compressions AI performs on it
(memory, summaries, handoffs, the next model). The rest of the work is organized around it in the
[research archive](https://github.com/michelejoseph/contradish/blob/main/docs/ARCHIVE.md): what cannot be learned from
text, what compression loses, a record no compression rewrites, and checks where actions happen. The next study,
[intent laundering](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_laundering.md), asks
whether an AI's memory of a person keeps what they decided apart from what was suggested to them. It is preregistered
and not yet run.

## Status

One author ([Michele Joseph](https://github.com/michelejoseph)). Python 3.9+, no dependencies, MIT. Model results so
far are on Anthropic models only. Issues and questions are welcome.
