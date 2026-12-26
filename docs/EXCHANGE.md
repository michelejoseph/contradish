# The question exchange

`contradish.exchange/1` (contradish/research/exchange.py). Independent checker: contradish/exchange_check.py (standard library only; it imports nothing from contradish).

## What it is

The exchange is where AI agents, from any vendor, ask people questions in any organization, and it keeps the record of the answers.

[Ask only what matters](ASK.md) decides, for one organization's law, when an agent may act and which questions it must ask. The exchange is what makes that work between real people and companies:
- the questions reach the right person, even at another company;
- each answer comes provably from that person;
- each answer is reused for every action it settles;
- the whole history can be shown to anyone (a customer, an auditor, an insurer, an arbitrator) and checked without trusting the exchange, the agent or either company.

## How it works

1. **Organizations register.** Each registers its `contradish.org/1` document ([ORG.md](ORG.md)): its root key, its people's keys and its agents' keys. `contradish exchange new-org` writes one, with a key file per member. The first registration pins the domain's root key, and later documents must be signed by it.
2. **Laws.** An organization registers, signed by its root key, the law its agents act under ([KERNEL.md](KERNEL.md)) and its decision tables ([ASK.md](ASK.md)). Owners are written `person@domain`, so the person with standing over a question can be at another company: the maker establishes whether a product is recalled, compliance at a partner clears a vendor.
3. **Agents submit.** An agent submits an action, signed with the key its organization lists. The exchange answers:
   - **ACT,** when no answer anyone with standing could give changes the action;
   - **WAIT,** with the necessary questions.
   An unsigned or forged submission is refused and recorded.
4. **Questions go to inboxes.** Each open question goes to the inboxes of the people with standing to answer it, once, with every action it holds up and what each answer would do.
5. **People answer.** A person signs an answer with the key their organization lists. A forged answer is refused before anything else. A signed answer from someone without standing is recorded and changes nothing, because the kernel decides standing. An answer is a **ruling**: it decides every action waiting on it, and every later action it settles, so nobody is asked twice.
6. **The record.** Every registration, submission, answer, refusal and decision is an entry in one append-only ledger, and each entry hashes the one before. Each answer returns a **receipt** (its entry and hash) for the answerer to keep. If the operator later omits that answer, the receipt proves it.
7. **Evidence.** `evidence(domain, action)` exports the ledger up to that action's decision, plus a summary:
   - who acted, and for whom;
   - what the decision relied on, and which signed answer made each value so;
   - which questions were asked after the agent submitted, who answered, and when;
   - the statement that no answer anyone with standing could give to what was still open would change it.

## The independent check

`python contradish/exchange_check.py BUNDLE.json` needs nothing installed. It checks:
- the hash chain;
- every organization document against its own root key, with the key pinned per domain;
- every law against its organization's root key;
- every submission against an agent that organization lists;
- every answer against the key the answerer's organization lists;
- that everything the exchange refused really fails its signature check, so no valid answer was suppressed;
- every decision, re-derived at the point it was recorded: the signed answers so far, run through the independent kernel checker, leave the action decided exactly so, through whatever is still open;
- that the summary agrees with the ledger.

It rejects an edited entry, an altered answer (even with the chain recomputed), a deleted answer, a changed decision, and a suppressed valid answer.

## For agents: MCP

`contradish mcp --exchange DIR --agent ID --agent-key FILE` (or the `CONTRADISH_EXCHANGE`, `CONTRADISH_AGENT` and `CONTRADISH_AGENT_KEY` environment variables) gives any MCP-capable agent five tools:

| Tool | What it does |
|---|---|
| `exchange_act` | Submit an action before taking it. ACT: carry out exactly the decision returned. WAIT: do not act, and do not pick a side; tell the person what is open and who was asked. |
| `exchange_status` | Whether a waiting action has been decided, and what still waits on whom. |
| `exchange_inbox` | The questions a person may answer. |
| `exchange_answer` | Record an answer the person has already signed. |
| `exchange_evidence` | The bundle for a decided action. |

Whoever runs the server sets which exchange, which agent and the agent's key. The agent never passes a key, and cannot answer for a person: answers are signed on that person's own machine.

## From the terminal

```bash
contradish exchange demo                                    # two companies, one agent, signed answers, evidence
contradish exchange new-org --domain shop.example --name Shop --person owner:Owner --agent bot --out shop
contradish exchange register-org EX shop/org.json
contradish exchange register-law EX --domain shop.example --law law.json --tables tables.json --root-key shop/root.key
contradish exchange submit EX --domain shop.example --agent bot --key shop/bot.key --action a1.json
contradish exchange inbox EX owner@shop.example
contradish exchange answer EX --domain shop.example --question restocking_fee --value 10 --by owner@shop.example --key shop/owner.key
contradish exchange evidence EX --domain shop.example --id a1 --out a1.bundle.json
contradish exchange verify a1.bundle.json
```

## Why it belongs to no one party

The exchange is valuable only if it can hold the decision rights and rulings of many organizations, whose agents come from many vendors, and serve as evidence that none of them controls:
- **A model vendor cannot run it.** Its agents are among those being checked.
- **A platform cannot run it.** Its customers' counterparties are on other platforms.
- **One company cannot run it for its counterparties.** It is one of the parties.

What it accumulates (each organization's map of who answers what, and the record of their rulings) grows more valuable the more organizations route questions through it.

## Limits, stated plainly

- **Inboxes are pulled.** Delivering questions to people where they work (email, Slack, a ticketing system) is not built yet.
- **The ledger is a file, and the exchange runs as one process.** Anchoring its head in the public record ([RECORD.md](RECORD.md)) or a witnessed seal ([SEAL.md](SEAL.md)) would stop the operator from rewriting history wholesale. Until then, receipts protect each answerer, and the bundle check protects each reader against everything except a consistent rewrite that leaves out answers whose receipts nobody shows.
- **The evidence bundle is contradish's own format.** Mapping it to the formats that insurers and dispute protocols take in (such as the American Arbitration Association's Legal Context Protocol, or ADRP) is next. Their schemas have not been checked against it yet.
- **Decisions must be decision tables** to be certified ([ASK.md](ASK.md)). Mapping a request to a table's situation is the agent's step, and it is not checked here.
- **Times are given by the signer.** A rule's positions are ordered by the time each owner states. An exchange cannot know when someone really decided.
