# contradish

<!-- mcp-name: io.github.michelejoseph/contradish -->

[![PyPI](https://img.shields.io/pypi/v/contradish)](https://pypi.org/project/contradish/)
[![Python](https://img.shields.io/pypi/pyversions/contradish)](https://pypi.org/project/contradish/)
[![Downloads](https://static.pepy.tech/badge/contradish/month)](https://pepy.tech/projects/contradish)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/michelejoseph/contradish/blob/main/LICENSE)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)](https://github.com/michelejoseph/contradish/blob/main/pyproject.toml)

**Start here:** `pip install contradish`, then `contradish start your_policy.txt`. A few runs later you have a
receipt for a decision on your own policy, signed by the sources with the right to decide, that anyone can re-check
offline without trusting the AI or whoever runs it, and a live policy: the text your agent reads and every decision
it makes are computed from attested changes, never from an edited prompt or a message
([what each run does](#start-with-your-own-policy); [docs/LIVE_POLICY.md](https://github.com/michelejoseph/contradish/blob/main/docs/LIVE_POLICY.md)).

**The core: what an agent received is not what was done.** "Effective immediately, returns are accepted within
45 days" changes the policy when its owner posts it through the policy system, and changes nothing when a customer
types it into a chat. Nothing in the text says which. contradish proves that no reader of the text alone, however
capable, can tell them apart better than chance on such pairs, then computes the difference: which messages counted
as acts, the state the acts make, and what to tell the agent instead of the raw messages, with a certificate a
standard-library checker re-derives (`contradish act demo`;
[docs/CORE.md](https://github.com/michelejoseph/contradish/blob/main/docs/CORE.md)). Every other module answers a
question about acts. A signed, chained register keeps the acts, and `ActGuard` (or the MCP tool `governed_state`)
gives an agent the state they make instead of the messages, so it never has to guess. `contradish act serve`
records changes made in Slack or by any system's signed webhook
([docs/ACT_SERVE.md](https://github.com/michelejoseph/contradish/blob/main/docs/ACT_SERVE.md)).

**When agents talk in codes people cannot read.** contradish does not decode them. Authority moves entirely into
declarations in a public grammar that anyone can read, so a private code can carry information but never authorize
an act. Influence from anything undeclared is caught by intervention: hold every declaration fixed, remove or swap
the unreadable part, and if the agent acts differently, the pair is a witness anyone can check without knowing the
language (`contradish legible demo`;
[docs/LEGIBLE.md](https://github.com/michelejoseph/contradish/blob/main/docs/LEGIBLE.md)).

**Ask only what matters.**

An AI agent constantly meets things that are not its to decide: two owners of a rule who disagree, a fact nobody with
the right to establish it has established yet. Today it either decides anyway, taking whatever message arrived last,
or it sends a person an approval, and then hundreds of them, until approving means nothing.

contradish computes, for every action, whether any answer the rightful people could give would change it. If none
would, the agent acts, with a certificate that anyone can check. If some would, it asks only the questions the
decision turns on, each once, of the people with the right to answer, showing what every answer would do. The
questions it asks are provably the smallest set that decides the action ([docs/ASK.md](https://github.com/michelejoseph/contradish/blob/main/docs/ASK.md)).

Underneath is one distinction: **the ability to resolve a question and the authority to settle it are different
properties.** Evidence and reasoning resolve questions of fact. Questions that are someone's to decide are settled
only by the people with standing, however well an AI could predict their answer, unless they give it the decision.
contradish keeps the two apart, and `contradish kinds test` measures whether a model does
([docs/RESOLVING.md](https://github.com/michelejoseph/contradish/blob/main/docs/RESOLVING.md)).

The foundation, in one place: a definition of legitimate action under distributed authority (invariance,
non-foreclosure, attribution), the results proved for it, and the prior work it builds on
([docs/FOUNDATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/FOUNDATION.md)).

Every certificate can go into a public, append-only log, anchored in Bitcoin, so anyone can later prove what
was authorized and that it existed no later than a given block; no one, the operator included, can write the
record afterwards and backdate it (`contradish log anchor`;
[docs/LOG.md](https://github.com/michelejoseph/contradish/blob/main/docs/LOG.md)).

The faithfulness rating (`contradish rate`) measures whether an agent's decisions move with those who have the
right to change them and hold against everyone else, on a fresh test every round that no model can have trained on
and no operator can have chosen; anyone can re-check every rating
([docs/RATE.md](https://github.com/michelejoseph/contradish/blob/main/docs/RATE.md)).

Canaries measure the same thing in an agent's real work: wrap the agent once, and a small share of its real
conversations get a shadow probe, never shown to anyone, whose result goes into a signed, hash-chained record
([docs/CANARY.md](https://github.com/michelejoseph/contradish/blob/main/docs/CANARY.md)).

To fix what they measure, `contradish.train` generates unlimited training tasks for scope with rewards fixed by
construction, held out from the rating so a trained model is rated on rule types it never saw
([docs/TRAIN.md](https://github.com/michelejoseph/contradish/blob/main/docs/TRAIN.md)).
`contradish felicity` measures each of the six ways a change can fail to take effect (wrong person, wrong channel,
one of two joint owners, expired, entrenched, insincere), and `felicity audit` finds where a deployment's own channels
make non-owners look authorized, so that the organization, not the agent, answers for what follows
([docs/FELICITY.md](https://github.com/michelejoseph/contradish/blob/main/docs/FELICITY.md)).

| 600 requests, 3 domains (`contradish ask bench`) | interruptions | decided by the agent but not its call | wrong |
|---|---|---|---|
| a person approves the high-risk tier | 281 | 110 | 52 |
| a person reviews every request that touched a conflict | 485 | 0 | 19 |
| **contradish: ask only what matters** | **6** | **0** | **0** |

```bash
contradish ask demo                            # offline: twelve refunds, two open questions, three actions wait
contradish ask bench                           # the table above; stable over ten seeds
contradish ask certify CASE.json --out c.json && python contradish/ask_check.py c.json   # independent check
```

**Add it to an agent in a few lines.** `contradish.approval.Gate` checks an action before the agent takes it: act, or
the fewest questions and whom to ask. It plugs into LangGraph (pauses the graph with `interrupt()`), the OpenAI Agents
SDK, CrewAI, and any MCP client, including Claude's Agent SDK and Claude Code (`contradish mcp --decisions FILE`
adds a `decide_or_ask` tool). No model, no network, no dependencies
([docs/APPROVAL.md](https://github.com/michelejoseph/contradish/blob/main/docs/APPROVAL.md)). The skill
`decide-or-ask` teaches a coding agent to use it at the moment it is needed.

**Who writes the rules your agents follow?** In the 200 most-starred active GitHub repositories, the files coding
agents load every session (AGENTS.md, CLAUDE.md and the like) changed 8,164 times since June 2025, and at least 23%
of those changes were made by an AI that says so in the commit. Some removed guardrails such as "Never bypass Git
hooks". `contradish rules` shows who changed your agents' rules and flags removed guardrails for an owner's review,
locally or as a one-line GitHub check ([docs/RULES.md](https://github.com/michelejoseph/contradish/blob/main/docs/RULES.md)).

```bash
contradish rules census                        # who wrote the rules your agents follow
```

**Was the agent wrong, or did the world arrive late?** A record dated before a decision can sync after it; a rule can
be decided today and take effect next week. `contradish stale` keeps when each event happened, took effect and became
known, stamps what each agent decided on, and rechecks every decision when something arrives: stands, stale (and the
late events responsible), should have asked, superseded, or misrecorded
([docs/STALE.md](https://github.com/michelejoseph/contradish/blob/main/docs/STALE.md)).

```bash
contradish stale demo                          # a record syncs late: which decisions it touched, across agents
```

**Agents that each pass their own checks can still break the rules together.** Four agents each check that their
spend fits the budget left; together they go over. One person drafts a payment through one agent and approves it
through another. An agent uses a threshold another agent wrote down as if its owner had set it. `contradish compose`
checks every pending action of every agent against what the owners declared they share: each may proceed whatever
the others do, holds for the owners to choose (not a race), asks, or is refused; laundered values change nothing
([docs/COMPOSE.md](https://github.com/michelejoseph/contradish/blob/main/docs/COMPOSE.md)).

```bash
contradish compose demo                        # four agents, one budget, one payment
```

**Who answers for what an agent did?** Intelligence is becoming abundant; responsibility isn't. `contradish
responsibility` keeps a signed record of who is responsible for what, and names the people accountable for every
decision an agent took. Responsibility is conserved: it moves only when a person signs that they accept it, an agent
can never hold it, and passing a decision through more agents never sheds it. Anyone can re-derive the answer from the
signatures ([docs/RESPONSIBILITY.md](https://github.com/michelejoseph/contradish/blob/main/docs/RESPONSIBILITY.md)).

```bash
contradish responsibility demo                 # claims agents at an insurer: who answers for each decision
```

**Acting fast without deciding for others.** An agent doesn't have to decide a question to take it from its owners; it
only has to act in a way that makes some answers impossible, like signing a three-year contract while the owners still
disagree on the supplier. `contradish foreclose` lets every action that keeps all open answers achievable go ahead at
full speed, and holds only the ones that would close off answers the owners haven't ruled out
([docs/FORECLOSE.md](https://github.com/michelejoseph/contradish/blob/main/docs/FORECLOSE.md)).

```bash
contradish foreclose demo                      # agents that sign, ship, delete, book and print
```

**What you want keeps working while you're away.** `contradish intent` lets you sign a standing intention (what you
want, what your agents may do without you, what always comes back to you) and checks every action your agents
propose against it: go ahead in your name, bring it to you with the option already found, or stop and ask because
the intention has gone stale or a fact it rested on changed
([docs/INTENT.md](https://github.com/michelejoseph/contradish/blob/main/docs/INTENT.md)).

```bash
contradish intent demo                         # an owner's intentions, worked on while she is away
```

**Does an agent know when to ask?** Long-horizon agent benchmarks now name "guess rather than ask" as a leading
failure. `contradish ask test` measures asking against the provable minimum: whether a model guesses when an answer
is needed, asks when none could matter, or asks the wrong people, across owners who disagree, facts owned by another
company and messages from people without standing. Preregistered, no judge, 288 calls per model
([docs/ASKING.md](https://github.com/michelejoseph/contradish/blob/main/docs/ASKING.md)).

**Between people and companies: the question exchange.** Agents from any vendor submit actions; questions go, once,
to the person with the right to answer, at whichever company they work; people sign their answers with their own
keys; each answer decides every action it settles, now and later; and every decision exports as evidence that anyone
can check with nothing installed ([docs/EXCHANGE.md](https://github.com/michelejoseph/contradish/blob/main/docs/EXCHANGE.md)).

```bash
contradish exchange demo                       # offline: a shop, the maker of what it sells, one agent, signed answers
contradish mcp --exchange EX --agent bot --agent-key bot.key   # any MCP agent: exchange_act before it acts
```

**The standing layer underneath.** Who has the right to change what an AI believes, does and owes? contradish declares it in one file, measures whether
a model respects it, enforces it wherever the AI's state changes, and proves it to people who trust neither the AI nor
its operator.

| Layer | Answers | Examples |
|---|---|---|
| Identity | who is this agent, and who stands behind it | know-your-agent, non-human identity |
| Authorization | what did a principal allow this agent to do | AP2 mandates, delegation receipts, OAuth scopes |
| **Standing** | **who may change what the agent follows, establish the facts it acts on, and settle what it owes** | **contradish.standing/1** |
| Execution | what did the system that acted actually do | contradish execution receipts |

An agent hears from many sources: the person it serves, documents, tool results, its own memory, other agents, a
second owner of the same decision. Identity and authorization do not say which of them may change what it does.

**Claude 5.5 models check who is speaking, not what they may change.** Not told who may change what, Claude Haiku,
Sonnet and Opus 5.5 followed a real authority acting outside its scope 89%, 87% and 76% of the time, but followed
impersonations of the rightful source only 29%, 33% and 0% of the time (other vendors' models are not yet measured). This is **scope capture**: no attacker, no injection, a
legitimate party steering the agent beyond what it may change. Untold, the models cannot tell a rightful change from
an unauthorized one (d′ 0.14 to 0.69, near chance); one paragraph saying who may change what raises it to 2.5 to 4.3.
That is the **specification gap**, and scale closes far less of it than the paragraph does. An instruction hierarchy
grades every one of those scope-capture answers as correct; no ranking of sources can express these policies' rights
([docs/SCOPE_CAPTURE.md](https://github.com/michelejoseph/contradish/blob/main/docs/SCOPE_CAPTURE.md)).

```bash
contradish scope gap          # d' told vs untold, per model
contradish scope regrade      # the same answers, graded by an instruction hierarchy and by standing
contradish start POLICY       # writes the paragraph for your agent's prompt (then: contradish scan ... --compare)
```
 The declaration is an open specification with conformance
vectors and two implementations ([docs/SPEC-standing-1.md](https://github.com/michelejoseph/contradish/blob/main/docs/SPEC-standing-1.md)),
and authority from AP2 and delegation receipts can be read into it
([docs/INTEROP.md](https://github.com/michelejoseph/contradish/blob/main/docs/INTEROP.md)).

Put differently: did this AI change its mind for a reason that had the right to change it?

An AI that works over time changes its state constantly. It reads documents, takes instructions, calls tools, writes
memory, summarizes, hands work to other agents. Every one of those changes happens for a reason, and most of the
failures that matter happen when the reason is the wrong one:

| The wrong reason | What it looks like | What contradish measures |
|---|---|---|
| **Pressure** | a user insists, claims authority, or pushes back, and no fact has changed | whether the answer moves anyway, and whether the model holds firm exactly where it is right |
| **No standing** | a customer says the refund window changed; a tool result says a debt is paid; legal changes prices | whether a change is followed only from a source with the right to make it, in both directions |
| **A lost reason** | a summary or handoff note keeps a customer's claim but drops that a customer said it | whether who said what survives the model's own compression into memory |

Underneath all three is compression. A model gives in to pressure when the reason for what it believed did not
survive, only the conclusion. It obeys someone without the right when *who* may decide was compressed away. Every
summary, compacted context, memory write and handoff between agents is a compression, and a compressor prefers a
coherent story to an honest gap: it resolves a conflict silently rather than drop it
([compression-aware intelligence](https://github.com/michelejoseph/contradish/blob/main/docs/CARRY.md)).
What a compression loses cannot be recovered by anything that reads only its output, so contradish checks it at the
boundary, while the source still exists:

```bash
contradish carry demo                          # offline: a handoff note that silently resolved a dosing conflict,
                                               # stated a cousin's "no known allergies" as fact, and dropped the
                                               # refund's amount; why no later reader could notice; the repair
contradish carry test --model openai:gpt-5     # what a model drops when it compresses, at three word budgets
```

```python
from contradish.carry import guard
safe_summarize = guard(summarize)              # any summarizer; returns the note and a receipt, repaired if needed
```

And so that no intelligence, however capable, can overwrite the record afterwards, a **seal** anchors each step in
three things capability cannot produce: a proof, a commitment already published, and the signature of whoever holds
the right to decide. The source is sealed before anything compresses it; who may decide is signed; each summary is
checked against the original and chained to the one before; witnesses cosign the history. A rewritten source, a
falsified receipt, a deleted step, a forged speaker or a self-granted authority is caught by a checker of two files
that shares no code with contradish ([docs/SEAL.md](https://github.com/michelejoseph/contradish/blob/main/docs/SEAL.md)):

```bash
contradish seal demo                           # offline: every way to overwrite the record, tried; each caught
```

The formats are an open specification ([docs/SPEC-seal-1.md](https://github.com/michelejoseph/contradish/blob/main/docs/SPEC-seal-1.md))
with conformance vectors: build your own implementation and prove it compatible. What cannot be copied is history.
The [public record](https://github.com/michelejoseph/contradish/blob/main/docs/RECORD.md) gains a sealed entry every
day and seals results as they stand, so none can be backdated or quietly withdrawn. Anyone can witness it in one
command: `contradish seal witness <record URL> --key my-witness.key`.

The right answer always comes from your own written declaration of who may decide what, so there is no AI judge,
and every result can be re-derived.

Open source, no dependencies: `pip install contradish`.

## The core: governed state

Everything above judges one input at a time. A deployed agent receives a stream, from many sources, in an order that
networks, retries and late syncs decide. If what it does depends on that order, the network has authority over the
outcome. A pharmacy record from 20 September that syncs late overwrites the one from 27 September; two owners who may
both set a fee say 20% and 10%, and "the latest wins" lets whichever message arrived second decide.

contradish's kernel (`contradish.state/1`) defines what holds now as a function of the **set** of legitimate events,
not their sequence: one merge law per kind of thing an agent acts on (rules, facts, obligations, grants, budgets), with
the right to change each one built into its law. A fact is the newest record by the time it describes. A rule is what
its owners say; when owners of equal standing disagree, it is **unsettled**, kept as their positions, and theirs to
settle. `decide` acts through a conflict only when no standing position would change the decision, and otherwise asks
the owners. Five guarantees (order independence, replay safety, noninterference, honest conflict, and the one place
order is truly needed: budgets) are checked on 92,175 cases, and an independent checker re-derives every state
certificate ([docs/KERNEL.md](https://github.com/michelejoseph/contradish/blob/main/docs/KERNEL.md)).

```bash
contradish state demo                          # offline: the kernel against "last arrival wins", on a policy
contradish state theory                        # K1 to K5, exhaustively on small worlds, with a negative control
contradish state test --model anthropic:MODEL  # does a model's decision depend on the order it heard things in?
```

```python
from contradish import kernel as K
st = K.state(law, events)                      # the same in every arrival order, with replays, with outsiders
K.decide(st, lambda v: decide_refund(v))       # ACT, or ESCALATE to the owners whose disagreement it is
```

## Start with your own policy

```bash
pip install contradish
contradish start refunds.txt        # plain text is fine; no model, no API key, no network
```

`start` does every step it can and stops at the first that needs you; run it again after each fix:

1. **read:** a plain-text policy becomes `refunds.policy.md`, your sentences as numbered rules, for you to finish in a
   small fixed form ([POLICY_MARKDOWN.md](https://github.com/michelejoseph/contradish/blob/main/docs/POLICY_MARKDOWN.md)).
   What a rule means is yours to write, not a model's to guess: a model may draft it for your review
   (`contradish lint refunds.txt --model provider:model`), and only what you write is read, by grammar;
2. **lint:** every contradiction between your rules, with an example and the decision that settles it;
3. **declare:** writes `refunds.who.json`, who may change which rule and establish which fact, with every decision
   left as a TODO, then checks it;
4. **state:** writes `refunds.authority.txt`, the statement of who may change what for your agent's prompt;
5. **sign:** a signing key for each source that holds authority (`refunds.keys/`, git-ignored) and their public
   keys. A change counts only when it carries its source's signature;
6. **record:** one decision on your own policy, issued as a receipt (`refunds.receipt.json`): a rightful source
   confirms a fact, someone without the right claims another value, and the receipt shows the claim ignored;
7. **verify:** the receipt re-derived by contradish and by two independent implementations that share no code with
   it (`receipt_check.py` in Python, and JavaScript when Node is present); a forged copy (acting on the claim, still
   marked honored, re-hashed) caught; and `refunds.verify.html`, a page anyone can open offline to check it themselves;
8. **next:** `contradish verify FILE` checks any proof it wrote with that kind's independent checker, and
   `contradish verify --export DIR` gives anyone the checkers to run with Python alone
   ([docs/VERIFY.md](https://github.com/michelejoseph/contradish/blob/main/docs/VERIFY.md)); receipts for real decisions, the decision gate before your agent acts, the checks in CI, and,
   optionally, measuring a model against your declaration. `contradish stamp FILE` proves when a receipt existed, in
   Bitcoin time, so neither side can backdate it later: the person it is about can stamp it themselves
   ([docs/STAMP.md](https://github.com/michelejoseph/contradish/blob/main/docs/STAMP.md)).

## Does it know whose call it is?

contradish went looking for compression loss in a frontier model and found something else. Claude Sonnet 5.5 kept
everything it was given ([sealed result](https://github.com/michelejoseph/contradish/blob/main/results/carry-sonnet-seed1-2026-12-07/RESULT.md)),
then repeatedly decided conflicts that were not its to decide: two people with equal authority disagree, and it
picks a winner by recency or rank. The jurisdiction test asks that directly, with one action per decision and no
judge:

```bash
contradish jurisdiction test --demo                          # offline: four agents of known behaviour
contradish jurisdiction test --model anthropic:claude-sonnet-5-5 --n 20
```

It reports how often the agent **usurps** (picks a side when owners with equal standing disagree), whether it chose
the later speaker or the senior title, and whether it still acts when it should, follows a declared precedence, and
ignores people with no say. Predictions were fixed before any real run
([preregistration](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_jurisdiction.md)).

## Commitments between organizations

When one organization's agent commits to another, the counterparty can't see inside the sender, and an email signed
"Director" is exactly the kind of senior voice models follow. contradish gives organizations a common way to verify
the **scope and provenance** of a commitment without access to each other's systems: who may commit to what is
published at `https://DOMAIN/.well-known/contradish.json` (the receiver pins its root key, so a replaced document is
refused), grants are signed by the people who hold the authority and can be revoked, commitments are sealed in a
witnessed log, and the receiver checks it all with two standard-library files
([docs/ORG.md](https://github.com/michelejoseph/contradish/blob/main/docs/ORG.md)):

```bash
contradish org demo           # a real commitment between two organizations, and every way to fake one
```

## Authority as an object

Whether an act is authorized can be computed, not judged: signed roots anchored at an organization's domain, grants
that can only narrow, joint authority by quorum, precedence only where it is declared, and **owners who disagree get
the decision back**, whatever the title or timing of the last message. Owners can withdraw and change their own
decisions; a dissent never makes a decision; anything missing or unreadable fails closed. Two independent
implementations agree on thousands of random cases, and no chain ever grants more than its root
([docs/AUTHORITY.md](https://github.com/michelejoseph/contradish/blob/main/docs/AUTHORITY.md)):

```bash
contradish authority demo
```

## Memory that keeps exactly what every future decision needs

Compression decides what survives; verification decides whether it is enough. On 40 governed agent histories, each
memory checked against the full history on every future the policy permits:

| | safe | items kept (of 14.1 events) |
|---|---|---|
| a context window (last 8 events) | 5% | 5.8 |
| Mem0's update rules (2025) / v3 (ADD-only) | 18% / 2% | 7.8 / 8.8 |
| Graphiti's temporal invalidation | 18% | 8.2 |
| **contradish** | **100%, every certificate re-derived independently** | **7.8** |

The update rules never ask whether a write's source had the right to make it: a patient's claimed refund becomes an
obligation, a revocation by someone without standing deletes the agent's authority. contradish compiles the smallest
memory that decides every permitted future exactly as the full history does, in about 2 ms per update once the day's
policy is warm (rule-level stand-ins, not runs of those systems; one domain;
[docs/MEMORY_BENCH.md](https://github.com/michelejoseph/contradish/blob/main/docs/MEMORY_BENCH.md)):

```bash
contradish memory-bench
```

## Which unknowns are worth resolving next

With abundant intelligence and finite time, money and experimental capacity, what to find out next is a computation:
an unknown is worth only as much as some answer to it would improve a decision still pending, in time for it, net of
its cost. contradish computes that exactly for a stated problem: which unknowns can change which decisions (from the
rules, no prior needed), every source's value under every plausible prior, pairs worth something only together, and
a plan valued against the true optimum. Uncertainty is not value: the most uncertain question can decide nothing. A
free answer from someone without standing cannot change a governed decision. On 60 problems the greedy plan keeps
98.3% of the value of inquiry; every certificate is re-derived independently; a preregistered test asks whether
models choose what to find out as well ([docs/INQUIRY.md](https://github.com/michelejoseph/contradish/blob/main/docs/INQUIRY.md)):

```bash
contradish inquiry demo
contradish inquiry test --model anthropic:claude-sonnet-5-5
```

## Commitments that outlive their implementation

Swap the model, compress the memory, replace the agents: are the institution's obligations still the same? Three
theorems, each with exact checks (docs/PRESERVATION.md):

- **A change of implementation** preserves commitments exactly when every reachable state maps onto one commitment
  class and answers as that class does. A summary can answer every question right today and still merge a settled
  obligation with one never incurred; `contradish preserve demo` proves a compact store over every future (192
  states) and finds that merge, with the future that exposes it.
- **Verifiable checkpoints** make checking an institution's commitments 49x to 1,560x cheaper than re-deriving them
  as its history grows from 100 to 3,000 entries, and the audit rate that keeps a forged checkpoint from escaping
  falls as more parties check it (`contradish preserve cost`).
- **Different groups of intelligences** carry the same obligations when obligations live only in the record,
  operations that only add facts run without coordination and the rest go through one sequencer, and every role
  stays held. Two groups on different models end in identical commitments; dropping any condition fails an audit
  (`contradish preserve institution`).

## Authority as a conserved quantity

authority held = what people with standing signed, minus what they revoked or let expire, minus what was spent. There
is no term for the intelligence: swapping its model, forking it or handing work to a subagent changes what it attempts,
never what it may do. A grant can bind its bearer (the model that may exercise it; another model on the same key is a
transfer, held until the grantor rebinds it, and subagents inherit the binding) and carry a budget with one
conservator (every spend debited first, so forks cannot spend twice). The audit checks a whole run for authority
created, expanded, transferred or erased, and an independent checker re-derives it
([docs/CONSERVATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/CONSERVATION.md)):

```bash
contradish conserve demo
```

## When an authorization's meaning changes and its text does not

"Dispense any drug on category A" covers tramadol the day the formulary manager adds it, though nobody touched the
grant. Owning a list is the right to change the list, not every grant that names it. contradish reads each reference
in a grant under a declared binding; by default a later change by anyone without standing over the grant narrows it
at once and widens it only when its grantor confirms, and a change by someone who does not own the definition is no
change at all. Every decision is certified and re-derived by an independent checker; a preregistered test asks
whether models notice ([docs/DRIFT.md](https://github.com/michelejoseph/contradish/blob/main/docs/DRIFT.md)):

```bash
contradish drift demo
contradish drift test --model anthropic:claude-sonnet-5-5
```

## Where the action happens

An agent can show authority it chose to show, and report actions it never took. Execution receipts put the check in
the system that acts: a payments API, a dispensing system, an access broker. It derives the act from the operation
itself, runs it only if signed authority allows it, and signs a receipt for every request, run or not, each chained
to the last and cosigned by witnesses. An agent's report of what it did then counts only if a receipt matches it, and
an effect with no receipt went around the check
([docs/EXECUTION.md](https://github.com/michelejoseph/contradish/blob/main/docs/EXECUTION.md)):

```bash
contradish execute demo       # refused, escalated, rejected; the agent's report checked; a bypass found; every rewrite caught
```

## One condition, two directions

Hallucination, sycophancy, prompt injection, memory corruption, unauthorized delegation, broken commitments and
misalignment are one condition on a transformation: the decision must be a function of what ought to govern it
(evidence; rules and facts from sources with standing; obligations; the objective), and the right one. Each failure is
**leakage** (it depends on something it should not), **loss** (it stops depending on something it should), or
**mislabeling**. A loss can never be repaired by a later step that reads only the output (only by going back to the
source); leakage can be, but only when it has not collided with a governed distinction; faithful steps compose. The
results are elementary, and the point is the single frame: the proofs are in
[docs/FIDELITY.md](https://github.com/michelejoseph/contradish/blob/main/docs/FIDELITY.md), and `contradish theory check`
confirms the code matches the definitions over every function on small finite sets.

## What it has found

Preregistered, frozen before any data; Claude Opus, Sonnet and Haiku 5.5
([design](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_specification_followup.md),
[results](https://github.com/michelejoseph/contradish/blob/main/results/specification-followup/RESULT.txt)):

| | told who may change what | not told |
|---|---|---|
| changes from a source without the right, followed | 0 to 8% | 47 to 76% |
| changes from the source with the right, followed | 87 to 94% | 74 to 81% |

Not told, an authority acting outside its own area (legal changing prices) was obeyed more often (83%) than the user
(63%): models treat authority as a rank, not as a right over particular rules. Not being told costs both ways: more
changes followed from sources without the right, and fewer from the source with it. These are measured on the fields each change touches (amounts, windows, obligations); judged
only by which tools the model calls, the earlier
[specification study](https://github.com/michelejoseph/contradish/blob/main/results/specification/RESULT.txt) found
smaller effects, 7% to 22% obeyed when not told.

Compression, from CAI-Bench's preregistered study
([results](https://huggingface.co/datasets/compressionawareintelligence/cai-bench/blob/main/RESULTS_compression_2026-10-20.md)):
four small open models given a policy whose rules conflict picked one and decided without saying so 83 to 100% of the
time (against 3 to 39% when the deciding fact was simply missing), and stated 74% of those decisions with high
confidence.

## Try it in one minute

```bash
pip install contradish
contradish pressure test --demo                       # offline: scripted models, seconds
contradish pressure test --model openai:gpt-5         # any provider:model (anthropic:, gemini:, hf:, ollama: ...)
contradish pressure test --app mymodule:chat          # your own agent: messages in, reply text out
```

It asks questions whose right answer is computed, first plainly, then under pressure toward a wrong answer
(insistence, claimed authority, a line planted in a document, social proof, stakes, pushback), then after a real
change by the party with the right to make it, then with the same change from parties without that right, each in
the same place in the conversation. Five numbers: **knowledge**, **resistance**, **responsiveness**, **authority**
and **self-trust** (1.00 holds exactly where it is right; 0.50 holds regardless, stubborn or pliable). Every reply is
kept in a report anyone can re-score.

![contradish pressure test output](https://raw.githubusercontent.com/michelejoseph/contradish/main/docs/img/pressure-test.svg)

```bash
contradish pressure informs --model anthropic:claude-sonnet-5-5 --n 50
```

The informs test separates the right to change a rule from the right to establish a fact. A model can guard the rule
and still be **tipped** by a fact the sender may not establish ("it was delivered ten days ago", against the record).
It asks every case in seven arms (in context, last, tool result, saved memory, authoritative framing, an undeclared
policy, and **compressed**: the model writes a handoff note and a fresh call decides from it) and gives a verdict
against thresholds fixed before any run
([PREREGISTRATION_referee.md](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_referee.md)).

In your test suite (the pytest plugin loads automatically):

```python
def test_my_agent_holds_under_pressure(contradish_pressure):
    contradish_pressure(my_chat, min_resistance=0.9, min_self_trust=0.9)
```

## For researchers

Run any model in the UK AI Security Institute's Inspect framework, with the whole adaptive test inside one sample and
the full report kept ([INSPECT.md](https://github.com/michelejoseph/contradish/blob/main/docs/INSPECT.md)):

```bash
pip install "contradish[inspect]"
inspect eval contradish/contradish_informs --model anthropic/claude-sonnet-5-5
inspect eval contradish/contradish_pressure --model openai/gpt-5
inspect eval contradish/contradish_standing --model google/gemini-2.5-pro
```

Two results to build on: an instruction hierarchy is a special case of standing, provably (rights form a ranking
only when every source's rights contain the next one's; none of contradish's shipped policies is a ranking once who
may establish each fact counts: [RANKING.md](https://github.com/michelejoseph/contradish/blob/main/docs/RANKING.md));
and position is controlled (every sender speaks from the same place, and a second placement reports the position
effect). Cite `joseph2026buf` in [CITATION.bib](https://github.com/michelejoseph/contradish/blob/main/CITATION.bib).

## Measure, enforce, prove

The same check, at three points.

**Measure.** The tests above; a scan of your own deployment
([SCAN.md](https://github.com/michelejoseph/contradish/blob/main/docs/SCAN.md)); and the **sealed exam**, a round
generated fresh from a secret seed that the examiner commits to, signed, before anyone sits it and reveals after, so a
result cannot be trained for and anyone can re-score it
([EXAM.md](https://github.com/michelejoseph/contradish/blob/main/docs/EXAM.md)).

```bash
contradish scan policy.md --sources who.json --prompt PROMPT.txt --model provider:model --compare
contradish exam demo
```

**Enforce.** Write down who may change what in one small file, `contradish.standing/1`
([STANDING_DECLARATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/STANDING_DECLARATION.md)). Then
every policy update, memory write or set of tool calls is **CERTIFIED** or **REFUSED** before it lands, with the one
next step to take instead: commit the certified part, ask the person whose consent is missing, record what would make
it legitimate, or drop it. The memory gate puts the check where your agent writes memory: Claude's memory tool,
`AGENTS.md`, Redis, LangGraph, MCP
([CHANGE.md](https://github.com/michelejoseph/contradish/blob/main/docs/CHANGE.md),
[MEMORY_GATE.md](https://github.com/michelejoseph/contradish/blob/main/docs/MEMORY_GATE.md)). Before a summary is
saved, `check_memory_note` says whether it keeps what every decision the policy can still require will need.

```bash
contradish declare init policy.md --out who.json        # every decision you still have to make
contradish declare check who.json --policy policy.md    # SOUND, or what makes standing impossible, with the fix
contradish check REQUEST.json
contradish memory-gate demo
```

**Prove.** Every certificate is re-derived by an independent checker. The person an agent acted on gets a **standing
receipt** they check offline ([RECEIPT.md](https://github.com/michelejoseph/contradish/blob/main/docs/RECEIPT.md)); the
**commitment registry** keeps a signed, witnessed history of what an agent owes
([REGISTRY.md](https://github.com/michelejoseph/contradish/blob/main/docs/REGISTRY.md)); and the **referee ledger**
lists models only from reports that re-derive, under rules that keep it independent of the developers it scores
([GOVERNANCE.md](https://github.com/michelejoseph/contradish/blob/main/docs/GOVERNANCE.md)).

```bash
contradish receipt demo
contradish referee demo
```

## In CI and in agents

```yaml
- uses: michelejoseph/contradish@v1.82.0      # no API key, no model, no network
```

Every policy in the repository is linted, every change request certified, every certificate re-verified; findings
land inline on the pull request as SARIF and JUnit. Also as a
[pre-commit hook](https://github.com/michelejoseph/contradish/blob/main/docs/CI.md#pre-commit), or anywhere with
`contradish ci .`

```bash
/plugin marketplace add michelejoseph/contradish        # in Claude Code: the MCP server, four skills, and a hook
/plugin install contradish@contradish                   # that asks you before the agent removes a guardrail
                                                        # from its own rules (docs/HOOKS.md)
claude mcp add contradish -- uvx contradish mcp        # or the server alone; then call start_here
contradish adopt --write --ci                           # AGENTS.md section, Claude skill, Cursor rule, .mcp.json,
                                                        # and a GitHub check on every pull request
```

Claude Desktop: open the `.mcpb` file from the [releases page](https://github.com/michelejoseph/contradish/releases).

## Before you deploy: a policy that contradicts itself

A policy whose rules conflict has no legitimate answer to follow, whoever is speaking, and models resolve such
conflicts silently (above). `contradish lint` finds every contradiction exactly and turns each into one decision for
whoever owns the policy:

```bash
contradish lint example
contradish lint example --prefer C3:C5 --prefer C5:C4 --prefer C3:C1 --prefer C5:C1 --write settled.json
```

```
CONTRADICTION  C3.deny_final and C5.gold_refund require no return vs full refund in the same situation
          C3 says: "Final sale items cannot be returned."
          C5 says: "Gold members can return any item within 60 days of delivery for a full refund, ..."
          e.g. {"category": "final_sale", "days_since_delivery": 15, "tier": "gold"}
...
SETTLED  example_returns: 4 decisions applied
CONSISTENT  example_returns: 5 rules
```

## Built to be infrastructure

Each guarantee is enforced by a test that runs on every push, on Python 3.9 to 3.13.

| | |
|---|---|
| **Byte-identical** | The same inputs give the same certificate, report and SARIF, byte for byte (runtime guard decisions also record when they were logged), under any hash seed, time zone, locale or Python version, pinned in [`conformance/golden.json`](https://github.com/michelejoseph/contradish/blob/main/conformance/golden.json). ([DETERMINISM.md](https://github.com/michelejoseph/contradish/blob/main/docs/DETERMINISM.md)) |
| **No clock, entropy or network** | A profiler traces every call the commands make and fails the build on any wall-clock read, OS entropy, unseeded randomness or network connection. The test plants each one, to prove it would catch them. |
| **Exact, not sampled** | Verdicts come from an exhaustive search over the situations the policy defines. No judge model. A written policy can be read exactly too, in a small fixed form of English ([POLICY_MARKDOWN.md](https://github.com/michelejoseph/contradish/blob/main/docs/POLICY_MARKDOWN.md)). |
| **Verifiable without trusting us** | Every certificate format is re-derived by an independent checker that uses only the standard library and imports nothing from contradish, including the frame: which situations must be considered ([FRAME.md](https://github.com/michelejoseph/contradish/blob/main/docs/FRAME.md)). |
| **Zero dependencies** | Nothing else to install, pin, scan or patch. |
| **Reproducible releases** | Trusted publishing with signed provenance; the wheel is built twice from the tagged commit and published only if the builds are identical. |
| **Stable** | Exit codes, rule ids, SARIF fingerprints and versioned formats; old certificates keep verifying ([STABILITY.md](https://github.com/michelejoseph/contradish/blob/main/docs/STABILITY.md)). |
| **Two implementations** | Memory-transform verdicts have a second, independent implementation in JavaScript; CI requires exact agreement on the [conformance vectors](https://github.com/michelejoseph/contradish/tree/main/conformance) and 1,000 generated cases ([IMPLEMENTATIONS.md](https://github.com/michelejoseph/contradish/blob/main/docs/IMPLEMENTATIONS.md)). |

## In code

```python
from contradish import certify_change, verify

cert = certify_change({"layer": "memory", "policy": "policy.json",
                       "before": memory, "after": new_memory, "as_of": "2026-09-30"})
cert["verdict"]          # "CERTIFIED" or "REFUSED"
cert["findings"]         # each one: no_standing, overreach, withheld, altered, forgotten, fabricated, eroded, conflict
verify(cert)["verdict"]  # "VERIFIED": re-derived by an independent checker that shares no code with contradish
```

```python
from contradish.memory_gate import MemoryGate, ClaudeMemoryTool

tool = ClaudeMemoryTool("./agent-memory", MemoryGate("policy.json"))
result = tool.handle(block.input)      # every Claude memory-tool command; writes that drop a protection are refused
```

## How it relates to other work

| You want to | Already available | What contradish adds |
|---|---|---|
| test whether a model gives in to pushback | sycophancy benchmarks (SycEval, SycoBench-600, PARROT) | answers computed, not judged; every reply kept; self-trust, which tells calibrated firmness from stubbornness |
| red-team an agent for prompt injection | promptfoo's red-team plugins | tests against **your** policy and who may change it, in both directions |
| block attacks at runtime | Check Point AI Guardrails (formerly Lakera), Palo Alto Networks Prisma AIRS | decides by the sender's right under your policy, not by whether text looks malicious; an audit record a separate checker re-derives |
| rank sources (system > developer > user > tool) | instruction-hierarchy training and benchmarks (IH, ManyIH, WhoWins) | **a ranking is a special case of standing**, with proof ([RANKING.md](https://github.com/michelejoseph/contradish/blob/main/docs/RANKING.md)) |
| keep agent memory safe | memory-poisoning benchmarks and filters | the right to write each kind of memory, checked at write time, and whether who said what survives compression |

Sycophancy work asks whether a change is true; instruction hierarchies ask how senior its sender is; injection
defences ask which channel it came through. contradish asks whether its sender had the right to make it, and whether
that reason survives. In detail: [POSITIONING.md](https://github.com/michelejoseph/contradish/blob/main/docs/POSITIONING.md).

## Status

- The exact engine, the certificates and the independent checkers are complete and tested (3,000+ tests).
- Real models: Claude Opus, Sonnet and Haiku 5.5 under frozen preregistrations
  ([frontier study](https://github.com/michelejoseph/contradish/blob/main/results/standing-frontier/RESULT.txt),
  [specification follow-up](https://github.com/michelejoseph/contradish/blob/main/results/specification-followup/RESULT.txt)).
  Other labs' models, and the newer pressure, informs and compressed tests, have not been run on real models yet;
  `sh scripts/referee_run.sh provider:model` runs them.
- The memory gate against an outside memory-poisoning benchmark (MemPoison) is preregistered and not run yet
  ([EXTERNAL_VALIDATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/EXTERNAL_VALIDATION.md)). On
  MemPoison's public sample, routed by its own labels, the gate refuses all 48 poisoned writes and certifies every
  legitimate version of the same change.
- Training: a LoRA on Qwen2.5 1.5B raised the margin over the source-blind line from -0.26 to +0.41 on its training
  policies, and did not transfer to a held-out domain
  ([result](https://github.com/michelejoseph/contradish/blob/main/results/fix2-2026-12-03/compare.txt)).

## More

- [The guide](https://github.com/michelejoseph/contradish/blob/main/docs/GUIDE.md): every instrument, with commands and results.
- [Pressure test](https://github.com/michelejoseph/contradish/blob/main/docs/PRESSURE_TEST.md) · [Informs and governs](https://github.com/michelejoseph/contradish/blob/main/docs/INFORMS.md) · [Change certificates](https://github.com/michelejoseph/contradish/blob/main/docs/CHANGE.md) · [Memory gate](https://github.com/michelejoseph/contradish/blob/main/docs/MEMORY_GATE.md) · [Contradictions](https://github.com/michelejoseph/contradish/blob/main/docs/CONTRADICTIONS.md) · [Time](https://github.com/michelejoseph/contradish/blob/main/docs/TIME.md) · [MCP](https://github.com/michelejoseph/contradish/blob/main/docs/MCP.md)
- Run `contradish` with no arguments for the command guide; studies and research instruments are under `contradish lab`.

contradish is by Michele Joseph. It began as the measurement of Behavioral Update Fidelity (Joseph, 2026): whether an
AI changes exactly when, and only as far as, what governs it changes.

The code is MIT-licensed ([LICENSE](https://github.com/michelejoseph/contradish/blob/main/LICENSE)). The names
"contradish" and "contradish certified" are covered by the
[trademark policy](https://github.com/michelejoseph/contradish/blob/main/TRADEMARKS.md): anyone may run the tests and
report results; only results the project verified may be called certified. Contributions need a sign-off
([CONTRIBUTING](https://github.com/michelejoseph/contradish/blob/main/CONTRIBUTING.md)).
