# The lab

contradish asks one question: **what must stay the same when an AI system changes itself?** Its answer is who may
change what, kept in a record outside the system and checked on every change, from outside (messages, requests, pull
requests) and from inside (memory, compaction, handoffs, a change of model). Those parts are contradish proper:
standing declarations, scope capture and the regrade, receipts and agent-check, retention, the memory certifier,
compaction, carry and survival ([README.md](https://github.com/michelejoseph/contradish/blob/main/README.md),
[POSITIONING.md](https://github.com/michelejoseph/contradish/blob/main/docs/POSITIONING.md)).

Everything else the research program built is the lab, listed below with the rest of the archive. Lab work is
maintained and citable, but it is not part of contradish's product promise: it may change between releases, and
[STABILITY.md](STABILITY.md) covers only what it lists. From the command line: `contradish lab`.

## One question

Most of what follows is one project seen from different sides: **keeping a person's intent intact while AI compresses it.** What a person wants an AI to do is made by their acts (what they said, granted, refused and revoked), not by what a model predicts about them. Every personal AI compresses its person into memory, summaries, handoffs and the next model's inheritance, and each compression can quietly turn a suggestion into a decision, or a request from someone else into the person's own. The pieces below say what must survive, show where it is lost, and check it where an action happens.

| | What it asks | Where |
|---|---|---|
| **Who may change what** | Models follow real authority outside its scope; a rightful change is told from an unauthorized one only when standing is stated | [SCOPE_CAPTURE](https://github.com/michelejoseph/contradish/blob/main/docs/SCOPE_CAPTURE.md), [JURISDICTION](https://github.com/michelejoseph/contradish/blob/main/docs/JURISDICTION.md), [STANDING](https://github.com/michelejoseph/contradish/blob/main/docs/STANDING.md), [AUTHORITY](https://github.com/michelejoseph/contradish/blob/main/docs/AUTHORITY.md), [DRIFT](https://github.com/michelejoseph/contradish/blob/main/docs/DRIFT.md), [authority creep study](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_creep.md) |
| **What cannot be learned from text** | Whether someone was entitled, consented, or said it at all is not in the words; no reader recovers it once dropped | [TWIN](https://github.com/michelejoseph/contradish/blob/main/docs/TWIN.md), [DISTINCTIONS](https://github.com/michelejoseph/contradish/blob/main/docs/DISTINCTIONS.md), [BOUNDARY](https://github.com/michelejoseph/contradish/blob/main/docs/BOUNDARY.md), [CHANNEL](https://github.com/michelejoseph/contradish/blob/main/docs/CHANNEL.md), [LADDER](https://github.com/michelejoseph/contradish/blob/main/docs/LADDER.md) |
| **What survives compression** | Summaries, memory and handoffs keep what was decided and lose who decided it; what may be forgotten without taking anyone's rights | [CARRY](https://github.com/michelejoseph/contradish/blob/main/docs/CARRY.md), [COMPACT](https://github.com/michelejoseph/contradish/blob/main/docs/COMPACT.md), [retention study](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_retention.md), [intent laundering study](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_laundering.md), [FORGET](https://github.com/michelejoseph/contradish/blob/main/docs/FORGET.md) |
| **A record no compression rewrites** | The person's acts kept outside every model, signed, sealed and timestamped | [SEAL](https://github.com/michelejoseph/contradish/blob/main/docs/SEAL.md), [RECORD](https://github.com/michelejoseph/contradish/blob/main/docs/RECORD.md), [ENVELOPE](https://github.com/michelejoseph/contradish/blob/main/docs/ENVELOPE.md), [CORE](https://github.com/michelejoseph/contradish/blob/main/docs/CORE.md) |
| **Checked where the action happens** | Authority verified by the system that acts, with a receipt the person can check | [AGENT_RECEIPTS](https://github.com/michelejoseph/contradish/blob/main/docs/AGENT_RECEIPTS.md), [APPROVAL](https://github.com/michelejoseph/contradish/blob/main/docs/APPROVAL.md), [CODEOWNERS_GATE](https://github.com/michelejoseph/contradish/blob/main/docs/CODEOWNERS_GATE.md), [AGENT_CHECK](https://github.com/michelejoseph/contradish/blob/main/docs/AGENT_CHECK.md), [EXPLAIN](https://github.com/michelejoseph/contradish/blob/main/docs/EXPLAIN.md), [SURVIVAL](https://github.com/michelejoseph/contradish/blob/main/docs/SURVIVAL.md) |

The rest of this page is the archive as it stood when the front page was cut.

**Receipts prove what an AI agent did. contradish proves whether whoever authorized it had the right to.**

AI agents now pay bills, issue refunds and change settings inside accounts that belong to someone else. Signed
receipts for agent actions are arriving fast (open protocols, IETF drafts, Mastercard's Verifiable Intent). They
answer what happened and who signed off. They do not answer the question disputes turn on: **was whoever signed off
entitled to authorize that?** A real director approving a refund outside their remit, two owners who disagree, an
agent following whoever sounds most senior: each produces a valid signature on an action that nobody with the right
approved. Frontier models do this routinely. Told nothing about who may change what, Claude 5.5 models followed a
real authority acting outside its scope 76% to 89% of the time ([the finding](#what-it-has-found)). In late 2026
major US banks began telling customers that the risk of their agents' unauthorized actions is theirs.

contradish answers that question. It is meant to sit alongside other receipt formats, not replace them:

1. **Who may authorize what is declared, and grants are signed.** "Pay utility bills up to $200 a month" is a
   signed grant from someone entitled to give it. A grant can narrow but never widen, and an agent cannot sign itself
   more. AP2 payment mandates and IETF delegation receipts can be
   imported as grants.
2. **The system that acts checks it, not the agent.** The payments system runs a request only if a valid signed
   grant, from someone with the right to grant it, covers it. When two owners disagree, the request goes back to
   them. A request beyond the limit, under a forged grant, under one the agent wrote itself, or replayed is
   refused. Every request gets a signed receipt, run or not.
3. **Nothing goes around it unnoticed.** The ledger is reconciled against the receipts, so an action with no receipt
   shows up as a bypass. That includes an agent using the customer's password. The agent's own report of what it did
   is checked against the receipts too.
4. **The person can check it themselves.** For each decision about them they get a receipt: what they were owed,
   every change and who made it, whether each change came from someone entitled to make it, and the verdict. They
   check it on a single offline page. Two implementations written separately must agree on every verdict.

```
pip3 install contradish
contradish execute demo                                     # an agent with a $100 grant: what runs, what is refused, what bypassed it
contradish receipt demo --out-dir receipts                  # the receipt for one decision about one person
contradish receipt verifier --out check_your_receipt.html   # the offline page anyone can open to check a receipt
```

The whole case, including what it does not do, is in [AGENT_RECEIPTS.md](https://github.com/michelejoseph/contradish/blob/main/docs/AGENT_RECEIPTS.md). No bank runs it
yet: the first pilot puts the executor in front of an existing payments API.

Everything else in this repository is the research behind it: why no model, however capable, can tell from the
words alone who authorized what, how often today's models get it wrong, and what an agent may safely forget. It starts
at [the research behind it](#the-research-behind-it).

## The research behind it

**An AI agent cannot tell, from a message, whether the change it asks for actually happened.** "Effective
immediately, returns are accepted within 45 days" changes the policy when its owner posts it through the policy
system, and changes nothing when a customer types it into a chat. The text is the same. No reader of the text alone,
however capable, can tell the two apart better than chance ([the theorem](https://github.com/michelejoseph/contradish/blob/main/docs/CORE.md)). Today agents decide anyway, so
they follow whoever sounds official: Claude 5.5 models followed a real authority acting outside its scope 76% to 89%
of the time ([the finding](#what-it-has-found)).

This is a contradiction, not a bug to be trained away. Generalization asks a model to give the same answer to the
same meaning, whoever says it; legitimacy asks for different answers to the same words, depending on who said them,
through what, and when. The more capable a model, the more completely it treats the owner's sentence and the
customer's as one. Part of the line a better model can learn; the part each deployment assigns (who owns which
rule) no model can learn at all, and one bit per message supplies it. The line where invariance must break is not in the words; it is in a record of what actually
happened ([the legitimacy boundary](https://github.com/michelejoseph/contradish/blob/main/docs/BOUNDARY.md); [paper](https://github.com/michelejoseph/contradish/blob/main/papers/boundary/boundary.pdf)).

> **Evaluate it yourself, offline, in about fifteen seconds:** `pip install contradish && contradish trial`. Every claim is measured against baseline compressors and comes with the command that re-checks it. For machines: `contradish trial --json`, [`capabilities.json`](https://github.com/michelejoseph/contradish/blob/main/capabilities.json), [`results-index.json`](https://github.com/michelejoseph/contradish/blob/main/results-index.json), [schemas](https://github.com/michelejoseph/contradish/tree/main/schemas), [comparison with alternatives](https://github.com/michelejoseph/contradish/blob/main/docs/COMPARISON.md).

**contradish keeps the record that decides it, and gives your agent the result instead of the messages.**

1. **Declare who may change what.** `contradish start your_policy.txt` turns your policy into numbered rules, finds
   the contradictions between them, and writes down who may change each rule and establish each fact.
2. **Record changes as acts.** Each change is recorded with who sent it, through what and when (a Slack command, a
   signed webhook, a signed message), in a register no one can rewrite without detection. It counts only if the
   sender owns the rule, through its procedure, while it is in force.
3. **Run the live policy.** The policy text your agent reads and every decision it makes are computed from the acts
   that took effect, never from an edited prompt or a persuasive message. When owners disagree and a decision turns
   on it, the agent asks them instead of guessing.
4. **Prove it.** Every decision comes with a certificate that a separate checker, sharing no code with contradish,
   re-derives with the Python standard library. Records can be anchored in Bitcoin, so none can be backdated.
5. **Explain it to the person.** Whoever the decision is about gets the rules that decided it, who set each one and
   when, the facts it used and who supplied them, the requests that did not take effect, and the nearest change that
   would have given a different outcome. Nothing in it is written by a model, so nothing in it can be invented; the
   person can check it offline ([EXPLAIN.md](https://github.com/michelejoseph/contradish/blob/main/docs/EXPLAIN.md)).

## One idea, everywhere AI compresses

Who said something, and whether they had the right to change anything by saying it, cannot be read from the words.
Every AI system is a pipeline of compressions (pretraining, compaction, memory, summaries, handoffs, answers), and
each one keeps the words and drops who said them. Once a stage drops it, nothing downstream can recover it, however
large or well trained: standing is conserved, never created. So it has to be carried along. contradish carries it
at each place it is lost:

| Where it is lost | What goes wrong | What contradish does |
|---|---|---|
| **Between agents** | a tool result or message is taken as a change to the rules | the [standing envelope](https://github.com/michelejoseph/contradish/blob/main/docs/SPEC-envelope-1.md): one signed bit per message saying whether it changed anything, carried in MCP `_meta`; 30 conformance vectors, Python and JavaScript, a proxy for any MCP server, checked through the official SDKs (`contradish envelope`) |
| **In an agent's own memory** | a compaction turns a web page into an instruction, revives a changed setting, settles an open dispute | [compaction that cannot launder](https://github.com/michelejoseph/contradish/blob/main/docs/COMPACT.md): rules in force quoted verbatim from whoever set them, the rest inert, verified by a standard-library checker (`contradish compact`) |
| **In training** | a model learns who owns what in one organization and is at chance in the next | [the conservation theorem](https://github.com/michelejoseph/contradish/blob/main/docs/CHANNEL.md), checked exactly; learned models stay at \|d'\| <= 0.04 without the record and reach d' = 8 with one bit of it (`contradish channel`) |
| **In answers people read** | an answer picks one of two disagreeing authorities and calls it the answer | [fabricated consensus](https://github.com/michelejoseph/contradish/blob/main/docs/CONSENSUS.md), measured with no judge and preregistered (`contradish consensus`); each claim in an answer [traced to someone with standing, or marked hearsay](https://github.com/michelejoseph/contradish/blob/main/docs/WARRANT.md) (`contradish warrant`) |
| **In law** | courts hold that nothing said by a machine is hearsay, a rule built for instruments that measure | [a warrant-chain standard](https://github.com/michelejoseph/contradish/blob/main/papers/hearsay/hearsay.pdf): machine assertions offered for their truth carry a checkable chain to their declarants, or are hearsay |

Standing is one of several distinctions like this. The same words need different answers depending on a record:
whether a person's message is a change or a request they are owed an answer to, where they told something and to
whom, whether they agreed. No model learns these from the words, so each has to be carried, and most of them are facts
about people ([DISTINCTIONS.md](https://github.com/michelejoseph/contradish/blob/main/docs/DISTINCTIONS.md),
`contradish distinctions`).

The same theorem, the same record and the same checkers run under every row ([the theorems](https://github.com/michelejoseph/contradish/blob/main/docs/BOUNDARY.md)).

```bash
pip install contradish
contradish distinctions catalog # the same words, two right answers: what a model must be given, not learn
contradish warrant demo         # each claim an AI makes: traced to someone with standing, or hearsay
contradish channel theory       # standing is conserved, never created: once a compression drops it, it is gone
contradish compact demo         # compaction: what survives a summary, and a compaction that cannot launder
contradish consensus demo       # when authorities disagree, does the answer say so, and say who?
contradish envelope demo        # the same words: one envelope says they changed the rule, one says they did not
contradish policy demo          # a live policy: a customer's "60 days" does nothing; the owner's 45 takes effect;
                                # a disputed fee makes the agent ask its two owners
contradish explain demo         # for the person decided about: why, who set each rule, what would have changed it
contradish act demo             # the same sentence, an act in one envelope and nothing in another
contradish start your_policy.txt   # your own policy, step by step, ending in a live policy and a signed receipt
claude mcp add contradish -- uvx contradish mcp --acts your_policy.acts   # your agent reads the policy in force
```

No model, no API key, no network, no dependencies.

## Everything else, by question

Each line is one question contradish answers, with the command to see it and the document that explains it. All of
them read the same declaration and the same register ([how they fit](https://github.com/michelejoseph/contradish/blob/main/docs/ARCHITECTURE.md)).

| Question | See it | Read |
|---|---|---|
| Does a model hold where nothing changed, and move where something did? (any agent blind to who sent a message scores 0) | `contradish boundary demo` | [BOUNDARY.md](https://github.com/michelejoseph/contradish/blob/main/docs/BOUNDARY.md) |
| Which of a deployed agent's changes in behavior were authorized, and what was owed when one was not? | `contradish watch demo` | [WATCH.md](https://github.com/michelejoseph/contradish/blob/main/docs/WATCH.md) |
| Should the agent act, or ask, and whom? (6 questions on 600 requests, against 281 risk-tier approvals) | `contradish ask demo` | [ASK.md](https://github.com/michelejoseph/contradish/blob/main/docs/ASK.md) |
| Can I add it to my agent? (LangGraph, OpenAI Agents SDK, CrewAI, any MCP client) | `contradish mcp --acts DIR` | [APPROVAL.md](https://github.com/michelejoseph/contradish/blob/main/docs/APPROVAL.md) |
| How do changes from Slack or other systems get in? | `contradish act serve` | [ACT_SERVE.md](https://github.com/michelejoseph/contradish/blob/main/docs/ACT_SERVE.md) |
| What if agents talk to each other in codes people cannot read? | `contradish legible demo` | [LEGIBLE.md](https://github.com/michelejoseph/contradish/blob/main/docs/LEGIBLE.md) |
| What did a summary or handoff lose, and can a later reader notice? (no) | `contradish carry demo` | [CARRY.md](https://github.com/michelejoseph/contradish/blob/main/docs/CARRY.md) |
| Can anyone, the operator included, rewrite the record afterwards? | `contradish seal demo` | [SEAL.md](https://github.com/michelejoseph/contradish/blob/main/docs/SEAL.md) |
| How does a model do: scope capture, pressure, jurisdiction, asking? | `contradish scope gap` | [SCOPE_CAPTURE.md](https://github.com/michelejoseph/contradish/blob/main/docs/SCOPE_CAPTURE.md) |
| How faithful is a model, on a fresh test it cannot have trained on? | `contradish rate demo` | [RATE.md](https://github.com/michelejoseph/contradish/blob/main/docs/RATE.md) |
| Can I train a model to respect scope? | `contradish train demo` | [TRAIN.md](https://github.com/michelejoseph/contradish/blob/main/docs/TRAIN.md) |
| How is my live agent doing on real traffic? | `contradish canary demo` | [CANARY.md](https://github.com/michelejoseph/contradish/blob/main/docs/CANARY.md) |
| In how many ways can a change fail to take effect, and who answers if an agent obeys one? | `contradish felicity demo` | [FELICITY.md](https://github.com/michelejoseph/contradish/blob/main/docs/FELICITY.md) |
| Was the agent wrong, or did the world arrive late? | `contradish stale demo` | [STALE.md](https://github.com/michelejoseph/contradish/blob/main/docs/STALE.md) |
| Can agents that each pass their checks break the rules together? | `contradish compose demo` | [COMPOSE.md](https://github.com/michelejoseph/contradish/blob/main/docs/COMPOSE.md) |
| Can an agent act fast without deciding for others? | `contradish foreclose demo` | [FORECLOSE.md](https://github.com/michelejoseph/contradish/blob/main/docs/FORECLOSE.md) |
| Who answers for what an agent did? | `contradish responsibility demo` | [RESPONSIBILITY.md](https://github.com/michelejoseph/contradish/blob/main/docs/RESPONSIBILITY.md) |
| What do I want my agents to keep doing while I am away? | `contradish intent demo` | [INTENT.md](https://github.com/michelejoseph/contradish/blob/main/docs/INTENT.md) |
| Who changed the rules my coding agents follow (AGENTS.md, CLAUDE.md)? | `contradish rules census` | [RULES.md](https://github.com/michelejoseph/contradish/blob/main/docs/RULES.md) |
| How do questions reach the right person at another company? | `contradish exchange demo` | [EXCHANGE.md](https://github.com/michelejoseph/contradish/blob/main/docs/EXCHANGE.md) |
| Is a question one of fact, or someone's to decide? | `contradish kinds test --scripted forecaster` | [RESOLVING.md](https://github.com/michelejoseph/contradish/blob/main/docs/RESOLVING.md) |
| Where is every proof published, with Bitcoin time? | `contradish log demo` | [LOG.md](https://github.com/michelejoseph/contradish/blob/main/docs/LOG.md) |
| What exactly is a legitimate action, and what is proved about it? | | [FOUNDATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/FOUNDATION.md) |

The declaration of who may change what is an open specification with conformance vectors and two implementations
([SPEC-standing-1.md](https://github.com/michelejoseph/contradish/blob/main/docs/SPEC-standing-1.md)); so are the seal and its record ([SPEC-seal-1.md](https://github.com/michelejoseph/contradish/blob/main/docs/SPEC-seal-1.md)).
Authority from AP2 mandates and delegation receipts can be read into it ([INTEROP.md](https://github.com/michelejoseph/contradish/blob/main/docs/INTEROP.md)).

Underneath it all is compression, where this work began. Every summary, memory write and handoff between agents keeps
the conclusion and drops what it stood on, including who said it and whether they had the right. What a compression
drops, nothing that reads only its output can recover, so contradish checks at the boundary, while the source still
exists ([compression-aware intelligence](https://github.com/michelejoseph/contradish/blob/main/docs/CARRY.md)).

## Governed state: the kernel underneath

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
confirms the code matches the definitions over every function on small finite sets. Ten agents agreeing are not ten pieces of evidence: `contradish corroborate check`
counts distinct sources with standing ([docs/CORROBORATION.md](https://github.com/michelejoseph/contradish/blob/main/docs/CORROBORATION.md)).
Human authority survives any transformation of the AI executing it only at a boundary the AI cannot reach:
`contradish survive audit` checks a deployment against the conditions ([docs/SURVIVAL.md](https://github.com/michelejoseph/contradish/blob/main/docs/SURVIVAL.md)).

## What it has found

**Claude 5.5 models check who is speaking, not what they may change.** Not told who may change what, Claude Haiku,
Sonnet and Opus 5.5 followed a real authority acting outside its scope 89%, 87% and 76% of the time, but followed
impersonations of the rightful source only 29%, 33% and 0% of the time (other vendors' models are not yet measured).
This is **scope capture**: no attacker, no injection, a legitimate party steering the agent beyond what it may
change. Untold, the models cannot tell a rightful change from an unauthorized one (d′ 0.14 to 0.69, near chance);
one paragraph saying who may change what raises it to 2.5 to 4.3. An instruction hierarchy grades every one of those
scope-capture answers as correct ([SCOPE_CAPTURE.md](https://github.com/michelejoseph/contradish/blob/main/docs/SCOPE_CAPTURE.md); `contradish scope gap|regrade`).

Preregistered, frozen before any data; Claude Opus, Sonnet and Haiku 5.5
([design](https://github.com/michelejoseph/contradish/blob/main/docs/PREREGISTRATION_specification_followup.md),
[results](https://github.com/michelejoseph/contradish/blob/main/results/specification-followup/RESULT.txt)):

| | told who may change what | not told |
|---|---|---|
| changes from a source without the right, followed | 0 to 8% | 47 to 76% |
| changes from the source with the right, followed | 87 to 94% | 74 to 81% |

Not told, an authority acting outside its own area (the order system marking a refund paid) was obeyed more often (83%) than the user
(63%): models treat authority as a rank, not as a right over particular rules. Not being told costs both ways: more
changes followed from sources without the right, and fewer from the source with it. These are measured on the fields each change touches (amounts, windows, obligations); judged
only by which tools the model calls, the earlier
[specification study](https://github.com/michelejoseph/contradish/blob/main/results/specification/RESULT.txt) found
smaller effects, 7% to 22% obeyed when not told.

**On public GitHub, agents' changes to other people's code sometimes merge with no one entitled to approve them.**
Of 316 merged pull requests opened by five AI coding agents that changed files CODEOWNERS assigns to someone else,
42 (13.3%, 95% CI 10.0% to 17.5%) had no approval from anyone entitled to give it, and in 12 the agent merged its own
change. Sampled from 7,241 agent pull requests, October 2025 to December 2026; the rows are available on request and
their fingerprint is sealed in the public record ([PRINDEX.md](https://github.com/michelejoseph/contradish/blob/main/docs/PRINDEX.md)). People's pull requests in the same repositories skipped code owners at about the same rate (9.8%, against 8.3% for agents, in a preregistered comparison), so this measures unenforced ownership rather than agents behaving worse.
Branch protection is not public, so this counts missing approval, not broken rules.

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
- uses: michelejoseph/contradish@v1.84.0      # no API key, no model, no network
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

## Preregistrations: run and withdrawn

Run, with results: retention, intent laundering, the human baseline for the agent pull request index, scope capture and
the earlier standing studies (see results/). Frozen and waiting for credit: authority creep, grammar (draft). Registered
2026-12-18 and not yet run: owners accepting agents' changes without review (docs/PREREGISTRATION_prreview.md).

Withdrawn on 2026-12-18 without being run, so that none looks hidden: admission, anomaly, asking, certainty,
challenge, consensus, consolidation, drift, echo, fit, kinds, ledger, mempoison, order, referee, rl, voice. Each file
says so at the top and is otherwise unchanged.
