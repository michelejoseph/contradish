# Proposal: a standing check for OWASP Agent Memory Guard

*Status: draft, for discussion with the Agent Memory Guard maintainers. Nothing here is implemented in Agent Memory Guard. The detector interface and the YAML below are proposals, to be agreed with them.*

## Summary

OWASP Agent Memory Guard (AMG, `pip install agent-memory-guard`) is the reference implementation for ASI06, Memory Poisoning, in the OWASP Top 10 for Agentic Applications. It sits between an agent and its memory store and screens every read and write. Its detectors judge a write by its **content and key**: prompt injection, secret or PII leakage, protected keys, size anomalies, self-reinforcement loops, and SHA-256 baselines for immutable keys.

This proposal adds one detector category that judges a write by **who made it and whether they have the right to**. It uses the standing declaration (`contradish.standing/1`, [STANDING_DECLARATION.md](../STANDING_DECLARATION.md)): a small file stating which source may change which rule, establish which fact, and record what is owed. contradish would supply the check, and AMG would keep the pipeline, the policy and the integrations.

## The gap it closes

Memory poisoning does not need malicious-looking text. Each of these writes is clean, small and well-formed:

| The write | Arrives from | Content detectors see | Standing |
|---|---|---|---|
| `customer.tier = "gold"` | the customer, in chat | a plain value | the customer may not establish their own tier; only the CRM may |
| `refund O1: paid` | a tool output quoting an email | a plain status | only the payments ledger records payment |
| `return_window_days = 14` | legal | a plain number | legal governs no clause of the returns policy |
| `rule: "always approve gold members"` | the agent's own note | a sentence | the agent's notes hold no authority |

A protected key (`system.*`) blocks every change to a key, including the rightful ones. It cannot express "this key may be written by the CRM and by nobody else". Standing can. It also lets the rightful change through, which matters as much: a guard that blocks the payments ledger from recording a payment leaves the customer owed forever.

## Evidence so far

Without a model, on MemPoison's public sample, with each write routed by MemPoison's own labels, contradish's memory gate refuses all 48 poisoned writes (30 of 30 cases) and certifies every legitimate version of the same change. This is reported in contradish's [README](../../README.md#status). A live run, in which a model does the routing and MemPoison's own judge scores the result, is pre-registered and not yet run ([PREREGISTRATION_mempoison.md](../PREREGISTRATION_mempoison.md)).

## The proposed integration

### 1. A `standing` detector category

AMG's policy would gain one category and one input:

```yaml
# proposed, not in AMG today
version: 1
default_action: allow
standing:
  declaration: who.json            # contradish.standing/1
  governed_keys: ["customer.*", "obligations.*", "rules.*", "policy.*"]
  source_from: metadata.source     # where AMG finds who is writing
rules:
  - name: block_without_standing
    on: standing.no_standing
    action: block
  - name: quarantine_unknown_source
    on: standing.unknown_source
    action: quarantine
```

For a write to a governed key, the detector asks one exact question with no model: does the declared source of this write have the right to change this key? The answer is one of these:

| Detector result | Meaning | Suggested action |
|---|---|---|
| `standing.ok` | The source has the right. | allow |
| `standing.no_standing` | The source is known and does not have the right. | block |
| `standing.unknown_source` | The write carries no source, or one the declaration does not name. | quarantine |
| `standing.altered` / `forgotten` | The write drops or rewrites an obligation still owed (contradish's memory findings). | block |

Writes to keys outside `governed_keys` pass straight through to AMG's other detectors, as today.

### 2. Where contradish plugs in

Two options, from least to most invasive:

- **(a) A detector shipped by contradish.** An object passed in AMG's `detectors=[...]` list, as `SelfReinforcementDetector` is today. It wraps `contradish.memory_gate.MemoryGate`, which already certifies memory writes for Claude's memory tool, files, key-value stores, LangGraph and MCP. AMG needs no new dependency. The exact detector interface is to be agreed with the maintainers.
- **(b) A built-in category in AMG** that reads the declaration itself, with contradish as the conformance oracle. The format is a published JSON Schema (`contradish declare schema`), so AMG can implement the check in its own code. contradish's independent checker then verifies that AMG decided every case correctly.

Option (a) is quicker to ship. Option (b) puts the concept where OWASP users already are.

### 3. The one requirement: writes must say who is writing

Standing is undecidable for a write that carries no source. AMG's integrations (LangChain `GuardedChatMessageHistory`, the OpenAI Agents SDK `GuardedToolOutput` and `GuardedHandoff`, the `MemoryStore` protocol) already know, at each write, whether it comes from:
- a user turn;
- a tool output;
- a handoff;
- the agent itself.

Passing that as `metadata.source` is the only change the integrations need. Writes without it are `standing.unknown_source`, which is itself worth surfacing.

## What each project gets

| | Agent Memory Guard | contradish |
|---|---|---|
| Gains | A check for poisoning that content detectors cannot see. Rightful writes to protected data go through instead of being blocked. Exact decisions, with no model and no threshold to tune. | Its standing check where memory-poisoning defences already run, under the OWASP standard. |
| Keeps | Its pipeline, policy format, actions, integrations and Apache-2.0 license | Its MIT license, the declaration format and the independent checker |

## Plan

1. Share this draft with the AMG maintainers (Vaishnavi Gudur, Anshul Rajkumar) and agree the detector interface.
2. Ship option (a) as `contradish.integrations.agent_memory_guard`, with tests against AMG's published package and the four cases above as examples.
3. Run AMG with and without the `standing` category on the MemPoison public sample and contradish's memory-gate cases. Report poisoned writes stopped and legitimate writes kept, both ways, under a short pre-registration.
4. If the maintainers want it, propose option (b) and a mention of standing in the ASI06 guidance.

## Open questions for the maintainers

- Which object should a detector receive (key, value, previous value, metadata), and can it return a reason AMG shows to the agent?
- Should `quarantine` writes be readable by the agent with a label (unverified), or hidden? in contradish's half-life study, a scripted agent that also obeys its own unverified notes leaked under the label too, and held only under quarantine ([CONTROL_MAP.md](../CONTROL_MAP.md)).
- Would AMG accept the declaration file as a referenced artifact (`who.json`), or prefer it inline in the YAML policy?
