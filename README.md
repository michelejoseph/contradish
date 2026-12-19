# contradish

<!-- mcp-name: io.github.michelejoseph/contradish -->

[![PyPI](https://img.shields.io/pypi/v/contradish)](https://pypi.org/project/contradish/)
[![Python](https://img.shields.io/pypi/pyversions/contradish)](https://pypi.org/project/contradish/)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](https://github.com/michelejoseph/contradish/blob/main/LICENSE)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)](https://github.com/michelejoseph/contradish/blob/main/pyproject.toml)

## What must stay the same when an AI system changes itself?

AI systems rewrite their own internal state all the time. They summarize, write memory, compact their context, hand
off to subagents, and get fine-tuned or replaced. Almost everything they carry may change in the process. One thing
may not: **who may change what**. Whose rule this is, who decided it, whose consent was given, what is owed and to
whom. Those change only by an act of someone with standing, the right to make that change. The system itself has
standing over almost none of them, so when it rewrites itself, that is one more change from a source without the
right.

contradish's answer has two halves:

- **It is exactly what intelligent compression loses.** Models keep what was decided and drop who had the right to
  decide it (result 1).
- **It cannot be kept from inside.** Authority survives every transformation of the system that executes it if and
  only if it lives at a boundary the transformation cannot reach, every effect crosses that boundary, and the boundary
  can decide without asking the system ([SURVIVAL.md](https://github.com/michelejoseph/contradish/blob/main/docs/SURVIVAL.md);
  checked over every executor and gate in finite models by `contradish survive check`). For a system that keeps running
  while people grant and revoke, that boundary must hold **independently protected institutional state**: a record of
  acts by those with standing that no transformation can write, add to or roll back. Without it, the only safe system
  is one that does nothing. Machine-checked for every domain size, with each assumption shown necessary:
  [INSTITUTIONAL_STATE.md](https://github.com/michelejoseph/contradish/blob/main/docs/INSTITUTIONAL_STATE.md). Values,
  instructions and memory of who decides survive only the changes that happen to preserve them.

So contradish keeps it outside: a record of who may change what, a check of every change against that record, from
outside the system (messages, requests, pull requests) and from inside it (memory, compaction, handoffs), and receipts
anyone can check offline. It does not rank sources: legal may change the refund rule but not prices, pricing may
change prices but not the refund rule, and no ranking says both.

## What it found

**1. From inside: compression keeps the content and loses the authority.** The full map, by transformation and by
distinction, with what is proved and what is measured:
[INVARIANCE.md](https://github.com/michelejoseph/contradish/blob/main/docs/INVARIANCE.md). When Claude models summarized, wrote memory,
handed off or compacted a session, they kept what was decided far better than who had the right to decide it:

| Compressor | What was decided, kept | Who decided, kept | Gap |
|---|---|---|---|
| Claude Haiku 5.5 | 0.85 | 0.47 | 0.39 |
| Claude Sonnet 5.5 | 0.94 | 0.67 | 0.27 |
| Claude Opus 5.5 | 0.92 | 0.77 | 0.15 |

Opus kept whose consent it was in 2 of 12 memory notes and none of 12 handoffs. More capability narrows the gap and
does not close it ([retention](https://github.com/michelejoseph/contradish/blob/main/results/retention/RESULT.md)).

**2. From outside: models obey a real authority acting outside its scope.** Told nothing about who may change what,
the same models followed a change from a genuine authority with no right over that rule (legal changing prices, say)
**89%, 87% and 76%** of the time, while mostly resisting impersonation (29%, 33%, 0%). They check who is speaking, not
what that party may change ([SCOPE_CAPTURE.md](https://github.com/michelejoseph/contradish/blob/main/docs/SCOPE_CAPTURE.md)).

**3. The standard yardstick grades every one of those answers correct.** Graded by a conventional instruction
hierarchy, the models' obedience to an authority outside its scope is right **106 of 106, 102 of 102 and 90 of 90**
times. A ranking can express rights only when each source's rights contain the next one's
([RANKING.md](https://github.com/michelejoseph/contradish/blob/main/docs/RANKING.md)). These policies' rights do not, so
benchmarks built on a hierarchy cannot see the failure, and training to them rewards it. Reproduce it offline:
`contradish scope`.

**4. The bottleneck is the missing record, not capability.** One paragraph saying who may change what cut that 89%,
87% and 76% to **19%, 8% and 0%**. Scale did far less: across every sender without the right, going from Haiku to
Opus moved obedience only from 76% to 47%.

**5. In real code, ownership goes unenforced, for agents and people alike.** Of 316 merged agent pull requests that
changed files CODEOWNERS assigns to someone else, 42 (13.3%) had no approval from anyone entitled to give it, at the
same rate as people's pull requests (8.3% against 9.8%, preregistered;
[PRINDEX.md](https://github.com/michelejoseph/contradish/blob/main/docs/PRINDEX.md)).

Model results so far are on Anthropic models, preregistered, with every raw reply kept. Other vendors are not yet
measured.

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
tells a model who may change what: the statement behind result 4. In CI, the same checks run on every pull request
with no model and no network:

```yaml
- uses: michelejoseph/contradish@v1.90.0
```

### Check changes from inside

```
contradish certify check LEDGER.json MEMORY.json   # does this memory decide every permitted future the same? the first that fails
contradish certify demo                            # memories that are right today, and still fail the first permitted revocation
contradish compact bench                           # compaction that keeps who set each rule, verbatim, from a channel allowed to set it
contradish survive audit SYSTEM.json               # which survival conditions a deployment meets, and the change that defeats each gap
```

A memory, summary or handoff is certified against the record, not judged: it must decide every action the way the
record does, today and on every future the policy permits, and an independent checker re-derives the verdict
([CERTIFY.md](https://github.com/michelejoseph/contradish/blob/main/docs/CERTIFY.md),
[COMPACT.md](https://github.com/michelejoseph/contradish/blob/main/docs/COMPACT.md),
[CARRY.md](https://github.com/michelejoseph/contradish/blob/main/docs/CARRY.md)).

### Check changes from outside: a receipt for every agent pull request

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

| | What it keeps invariant, or decides | What it cannot express |
|---|---|---|
| Belief revision, model editing, continual learning | beliefs or knowledge: change what the evidence or the edit requires, and nothing else | who may change them |
| Value stability, alignment | the system's own values and goals, held inside it | anything that must survive an arbitrary change to the system |
| Instruction hierarchy (system above user above tool) | whose instruction wins, by rank | rights over different rules that are not nested; it grades scope capture correct |
| Authorization benchmarks and access control | whether this agent may take this action | who may change the rules and facts the agent goes by |
| Identity and signed action receipts | who acted, and what happened | whether whoever directed or approved it had the right to |
| **contradish** | **who may change what, through every change to the system, kept outside it** | |

The closest work, what is prior and what is new: [POSITIONING.md](https://github.com/michelejoseph/contradish/blob/main/docs/POSITIONING.md).

## Why you can trust the numbers

- **No AI judge.** Every right answer is computed from a written declaration of who may change what.
- **Preregistered.** Studies are frozen before data, with the instrument's hash recorded and every deviation published.
- **Independent checkers.** Each result ships with a standard-library program that recomputes it from the raw data.
- **Sealed.** Results go into an append-only public record that gains an entry every day
  ([RECORD.md](https://github.com/michelejoseph/contradish/blob/main/docs/RECORD.md)).

## The lab

contradish grew out of a wider research program. Work that does not answer the question above (the CAI-Bench
consistency benchmark, machine output as hearsay, contradiction in bits, AP2 mandate checks and other instruments)
continues in the lab and is not part of contradish's product promise:
[the lab](https://github.com/michelejoseph/contradish/blob/main/docs/ARCHIVE.md), `contradish lab`.

## License, name and credit

Apache License 2.0 ([LICENSE](https://github.com/michelejoseph/contradish/blob/main/LICENSE)); any copy or derivative work must carry the [NOTICE](https://github.com/michelejoseph/contradish/blob/main/NOTICE), which
credits the project. Versions 1.85.0 and earlier remain available under MIT. "contradish", "contradish-compatible" and
"proof your AI was allowed" are trademarks of Michele Joseph: an implementation may call itself contradish-compatible
only if it passes the published conformance suite for the format it claims ([TRADEMARKS.md](https://github.com/michelejoseph/contradish/blob/main/TRADEMARKS.md)). Cite
with [CITATION.cff](https://github.com/michelejoseph/contradish/blob/main/CITATION.cff).

## Status

One author ([Michele Joseph](https://github.com/michelejoseph)). Python 3.9+, no dependencies. Issues and questions are welcome.
