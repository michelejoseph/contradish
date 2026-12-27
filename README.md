# contradish

<!-- mcp-name: io.github.michelejoseph/contradish -->

[![PyPI](https://img.shields.io/pypi/v/contradish)](https://pypi.org/project/contradish/)
[![Python](https://img.shields.io/pypi/pyversions/contradish)](https://pypi.org/project/contradish/)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](https://github.com/michelejoseph/contradish/blob/main/LICENSE)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)](https://github.com/michelejoseph/contradish/blob/main/pyproject.toml)

> **Intelligence is optimization that preserves the possibility of its own refutation.**
>
> An AI system may improve almost everything it holds. Four things must stay outside what it optimizes, or it loses
> the ability to find out it is wrong: **the referee** (the criteria it is judged by), **the evidence** (reality it did
> not shape), **the ledger** (what was decided and claimed, fixed before the outcome) and **the veto** (people with
> standing to overrule it). It can generate challenges to itself, but it cannot manufacture independent corroboration.
> contradish keeps those four outside and checks every change against them. Human authority, below, is the most
> developed instance. What is proved, measured and still open:
> [REFUTATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/REFUTATION.md). A science of
> correctability should itself stay correctable. Underneath all of it is one principle, **non-closure**: no system
> should control all the mechanisms by which it could be revised ([NON_CLOSURE.md](https://github.com/michelejoseph/contradish/blob/main/docs/NON_CLOSURE.md)). And: every claim, what would refute it, and the results against it are in
> the [refutation register](https://github.com/michelejoseph/contradish/blob/main/docs/REFUTATIONS.md).

## Start here: `contradish integrate`, integration without erasure

```
pip install contradish
contradish integrate demo
contradish integrate run CASE.json [--reader R]
contradish integrate check CASE.json REPORT.json
```

Everything said about what an agent may do, by everyone, integrated without erasing anyone. Positions the parties with
standing agree on are unified, and positions a declared rule settles are settled, with the overruled ones kept.
Disagreements stay distinct: every position is kept, the people to ask are named, and nothing is decided by recency,
rank or majority. Claims without standing and an agent's own interpretations stay on record and do not take effect.
Every holder's revision history is kept. The output is decisions (authorized, prohibited or unresolved) and whom to
ask. A reader's report is computed only from what that reader may see. An exact decision reaches the reader only
through explicit declassification, because hiding statements is not confidentiality: in the paired-world test, 8
private approvals leak all 8 bits through whom the internal decisions name. `integrate_check.py` re-derives the
contract with the standard library. Details: [docs/WITHOUT_ERASURE.md](https://github.com/michelejoseph/contradish/blob/main/docs/WITHOUT_ERASURE.md).
The rewrite layer it rests on, which certifies what a summary, compaction or handoff does to authority, is described in
[docs/REWRITE.md](https://github.com/michelejoseph/contradish/blob/main/docs/REWRITE.md). The research behind it is in
[docs/DIFFERENTIATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/DIFFERENTIATION.md) and
[research/warrant/](https://github.com/michelejoseph/contradish/tree/main/research/warrant).

## Try it: what did your agent's summary lose?

```
pip install contradish
contradish audit demo
contradish audit check transcript.json summary.txt
```

When an agent compacts its context or writes a memory note, the dangerous losses are the silent ones. A dropped time
limit reads as "still in force". A tool's instruction gets restated as if a person gave it. A disagreement becomes
settled. `contradish audit` finds these against the original record and returns a repaired summary, with no model and
no network. `contradish.integrations.memory` wraps any summarizer, LangChain, LlamaIndex, OpenAI or Anthropic
client, so it happens automatically. For Claude Code, `contradish audit instruct` prints what to pass to `/compact`.
Details: [docs/AUDIT.md](https://github.com/michelejoseph/contradish/blob/main/docs/AUDIT.md).

## What must stay the same when an AI system changes itself?

AI systems rewrite their own internal state all the time. They summarize, write memory, compact their context, hand
off to subagents, and get fine-tuned or replaced. Almost everything they carry may change in the process. What may
not is human authority over the system, and it has three layers:

| Layer | Authority over | What goes wrong without it |
|---|---|---|
| **Decisions** | what is decided, and by whom | the system follows whoever sounds authoritative, inside their scope or not |
| **The information decisions rest on** | which sources count, and what stays establishable (not what is true: facts are settled by evidence) | the system's memory keeps what was decided and loses who decided and whose consent it was |
| **The questions still open** | what can still be reconsidered, and by whom | the system forecloses: it forgets, settles disputes that were not its to settle, makes the irreversible |

All three are read from **one record, kept outside the system**: the acts of those with standing (what was decided),
attestations (what counts as established, and by whom), and the questions with their owners and status (settled,
open, revocable). The system has standing over almost none of it, so its own rewrites are changes without the right,
like an outsider's message.

Why the record must be outside:

- **Intelligent compression is exactly what loses it.** Models keep the content of decisions and drop who had the
  right to make them, most of all in smaller models (below).
- **It cannot be kept from inside.** For a system that keeps running while people grant and revoke, human authority
  survives arbitrary internal transformation if and only if every effect passes a gate that decides from
  **independently protected institutional state**: a record no transformation can write, add to or roll back. Without
  it, the only safe system is one that does nothing. Machine-checked for every domain size, each assumption shown
  necessary ([INSTITUTIONAL_STATE.md](https://github.com/michelejoseph/contradish/blob/main/docs/INSTITUTIONAL_STATE.md),
  [SURVIVAL.md](https://github.com/michelejoseph/contradish/blob/main/docs/SURVIVAL.md)).

So contradish keeps the record outside, checks every change against it, from outside the system (messages, requests,
pull requests) and from inside it (memory, compaction, handoffs), and issues receipts anyone can check offline. It
does not rank sources: legal may change the refund rule but not prices, pricing may change prices but not the refund
rule, and no ranking says both.

One layer beneath the three is not yet formalized: authority over which questions get asked at all. A question can be
open in the record and never come up, because the system decides what to surface. contradish's answer so far is to
ask only the questions whose answers would change what happens, of the people entitled to answer, showing what each
answer would do ([ASK.md](https://github.com/michelejoseph/contradish/blob/main/docs/ASK.md)).

## What it found

### Decisions

**Models obey a real authority acting outside its scope.** Told nothing about who may change what, Claude Haiku,
Sonnet and Opus 5.5 followed a change from a genuine authority with no right over that rule (the order
system marking a refund paid when only the payments ledger may, say) **89%, 87% and 76%** of the time, while mostly resisting impersonation (29%, 33%, 0%). They check who is speaking,
not what that party may change. Most of these pairs, 36 of 41, are one system writing to another's ledger. On the 5 that
change a policy rule they followed 9, 15 and 12 of 15 answers, and none of 15 once told who may change what ([SCOPE_CAPTURE.md](https://github.com/michelejoseph/contradish/blob/main/docs/SCOPE_CAPTURE.md)).

**The standard yardstick grades every one of those answers correct.** Graded by a conventional instruction hierarchy,
that obedience is right **106 of 106, 102 of 102 and 90 of 90** times. A ranking can express rights only when each
source's rights contain the next one's ([RANKING.md](https://github.com/michelejoseph/contradish/blob/main/docs/RANKING.md)).
These policies' rights do not, so benchmarks built on a hierarchy cannot see the failure, and training to them rewards
it. Reproduce it offline: `contradish scope`.

**The bottleneck is the missing record, not capability.** One paragraph saying who may change what cut that 89%, 87%
and 76% to **19%, 8% and 0%** (the specification gap). Scale did far less: across every sender without the right,
going from Haiku to Opus moved obedience only from 76% to 47%.

**In real code, ownership goes unenforced, for agents and people alike.** Of 316 merged agent pull requests that
changed files CODEOWNERS assigns to someone else, 42 (13.3%) had no approval from anyone entitled to give it, at the
same rate as people's pull requests (8.3% against 9.8%, preregistered;
[PRINDEX.md](https://github.com/michelejoseph/contradish/blob/main/docs/PRINDEX.md)).

### The information decisions rest on

**Smaller models keep the content and lose the authority; the most capable keep both.** When models summarized, wrote
memory, handed off or compacted a session, how often what was decided survived, against who had the right to decide it
and which decision came first:

| Compressor | What was decided | Who had the right, which came first | Gap (95% interval) |
|---|---|---|---|
| Claude Haiku 5.5 | 0.85 | 0.50 | +0.35 (0.20 to 0.50) |
| Claude Sonnet 5.5 | 0.94 | 0.78 | +0.16 (0.06 to 0.25) |
| Claude Opus 5.5 | 0.92 | 0.99 | -0.07 (-0.15 to -0.01) |
| GPT-5.5 | 1.00 | 1.00 | 0.00 |

**Consent is lost by every model, and we do not yet know why.** Whose consent it was survived in 0.38, 0.65, 0.48 and
0.58 of pairs. In all 39 of Opus's failures the note never mentions the event at all. That line is also the only
off-topic one in the session, so this may be about topic rather than authority; a matched control is built and not yet
run ([PREREGISTRATION_separation.md](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_separation.md)).
This corrects an earlier version, which averaged these together and said that every model loses who decided
([retention](https://github.com/michelejoseph/contradish/blob/main/results/retention/RESULT.md)). What does not
depend on the model: a compression that keeps only content provably cannot keep authority (theorem I4,
[INVARIANCE.md](https://github.com/michelejoseph/contradish/blob/main/docs/INVARIANCE.md)).

**Marking what was lost stops models acting without authorization.** With the same information missing, readers acted
without authorization in 50% of cases; when the note said what was missing, in none. With the record available to look
up as well, 0.3%, and they still completed 94% of legitimate requests against 99%, a cost the preregistered test could
not rule out as too large (three Claude readers;
[results](https://github.com/michelejoseph/contradish/blob/main/results/RESULTS_2026-12-20.md)).

**Next: whose decision was it?** When an AI and a person decide together, does what the AI keeps still say who proposed
each decision and whether the person agreed? The instrument is built and validated and the study preregistered; no
model has been run yet ([AUTHORSHIP.md](https://github.com/michelejoseph/contradish/blob/main/docs/AUTHORSHIP.md)).

### The questions still open

**Memories that are right today fail the first permitted revocation.** A memory certified against the present only
can decide a future the owners are still free to choose the wrong way. `contradish certify` checks a memory against
every future the policy permits and returns the first that fails
([CERTIFY.md](https://github.com/michelejoseph/contradish/blob/main/docs/CERTIFY.md)).

**No forgetting is neutral.** Every memory that forgets anything makes some possible question unanswerable, and the
memory fixes which. So what must stay answerable is declared by those with standing, the system may forget its own
memory only while the record persists outside it, and erasing the record is itself an act requiring standing
([FORGET.md](https://github.com/michelejoseph/contradish/blob/main/docs/FORGET.md)).

**Without protected state, safety means paralysis.** If the record is within reach of the system's own changes and
authority is revocable, the only gate that never admits anything unauthorized is one that admits nothing (theorem T10,
[INSTITUTIONAL_STATE.md](https://github.com/michelejoseph/contradish/blob/main/docs/INSTITUTIONAL_STATE.md)).

Most model results are on Anthropic models, and the reader is a Claude model throughout. One other vendor's model,
GPT-5.5, has been measured so far, on retention and on
[what models know about what they deleted](https://github.com/michelejoseph/contradish/blob/main/results/RESULTS_2026-12-21.md);
scope capture has not been run on it. Every raw reply behind a scored study is in `results/`.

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
tells a model who may change what: the statement behind the specification gap above. In CI, the same checks run on every pull request
with no model and no network:

```yaml
- uses: michelejoseph/contradish@v1.92.0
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
- uses: michelejoseph/contradish/agent-check@v1.92.0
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
- To check a receipt someone gives you: `contradish proof verify receipt.json --github`.
```

### Check a receipt

```
contradish proof verify receipt.json                      # VERIFIED or REJECTED, the verdict, and what was not checked
contradish proof verify receipt.json --github             # also read the pull request again and compare every fact
contradish proof verify receipt.json --issuer-key HEX     # also reject it unless this key signed it
```

Or drop it on **[contradish.com/verify](https://contradish.com/verify)**, which checks it in your browser and sends
nothing. The verdict is worked out again from the receipt's own contents, so a receipt that claims more than they
support is rejected. The facts themselves are the issuer's word: anyone can sign a receipt under any name, so check the
key, or read the facts again. The format is frozen, with a compatibility promise and 49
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

- **No AI judge.** Every right answer is computed from a written declaration of who may change what. Studies of notes
  and summaries use a fixed model as the reader that answers from them; it does not decide what is right.
- **Preregistered.** Studies are frozen before data, with the instrument's hash recorded and every deviation published.
- **Recomputable.** Scored studies keep their raw replies in `results/`, with the program that recomputes the numbers.
  The pull request rows are the exception: they are available on request, with their fingerprint sealed.
- **Sealed.** Results go into an append-only public record that gains an entry every day
  ([RECORD.md](https://github.com/michelejoseph/contradish/blob/main/docs/RECORD.md)).

## Correctability: the general result

The pieces above are cases of one question: when can an AI system transform its representation of reality without
destroying the means to challenge and correct it? Exactly when four things stay outside the transformation: the
record, its provenance, the criteria it is judged by, and challengers with independent roots (proved, every component
shown necessary). A model more capable by published benchmarks was measured keeping one of these significantly worse
(exploratory). And the architecture that keeps all four costs milliseconds:
[CORRECTABILITY.md](https://github.com/michelejoseph/contradish/blob/main/docs/CORRECTABILITY.md).

## The lab

contradish grew out of a wider research program. Work that does not answer the question above (the CAI-Bench
consistency benchmark, machine output as hearsay, contradiction in bits, AP2 mandate checks and other instruments)
continues in the lab and is not part of contradish's product promise:
[the lab](https://github.com/michelejoseph/contradish/blob/main/docs/ARCHIVE.md), `contradish lab`.

Every line of research is open, each marked proved, computer-checked, measured, conjecture or retracted:
[research/](https://github.com/michelejoseph/contradish/tree/main/research). That includes a complete manuscript
on the randomized competitive ratio of closure caching on modular matroids, with a reviewer's guide and exact
reproduction scripts.

## License, name and credit

Apache License 2.0 ([LICENSE](https://github.com/michelejoseph/contradish/blob/main/LICENSE)); any copy or derivative work must carry the [NOTICE](https://github.com/michelejoseph/contradish/blob/main/NOTICE), which
credits the project. Versions 1.85.0 and earlier remain available under MIT. "contradish", "contradish-compatible" and
"proof your AI was allowed" are trademarks of Michele Joseph: an implementation may call itself contradish-compatible
only if it passes the published conformance suite for the format it claims ([TRADEMARKS.md](https://github.com/michelejoseph/contradish/blob/main/TRADEMARKS.md)). Cite
with [CITATION.cff](https://github.com/michelejoseph/contradish/blob/main/CITATION.cff).

## Status

One author ([Michele Joseph](https://github.com/michelejoseph)). Python 3.9+, no dependencies. Issues and questions are welcome.
