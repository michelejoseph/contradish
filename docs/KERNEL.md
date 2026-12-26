# Governed state: what holds now, from every legitimate event, in any arrival order

`contradish.state/1` (contradish/kernel.py). An independent checker: contradish/kernel_check.py (standard library only, no contradish imports).

## The problem underneath everything else

Every part of contradish answers one question about a single input: did this AI change for a reason that had the right to change it? Standing (docs/SPEC-standing-1.md) says who may change which rule, establish which fact, and record or settle what is owed. Fidelity (docs/FIDELITY.md) says a step is faithful when its decision is a function of what ought to govern it.

A deployed agent never sees a single input. It sees a stream: messages, tool results, memory, handoffs from other agents, records synced from systems that were offline, retries. Two questions follow, and before this kernel contradish answered neither precisely.

1. **Which statement wins when several sources with standing speak?** The specs said "the latest" (standing/1 §4) and "the later one wins" (BUF-SPEC L2). Latest by what? By arrival, a pharmacy record from 20 September that syncs late overwrites the one from 27 September. And when the policy owner and the pricing team, who may both set the restocking fee, say 20% and 10%, "the later one wins" hands the decision to whichever message happened to arrive second.
2. **What does the agent know if events arrive in a different order, twice, or not at all yet?** If the answer depends on arrival order, two copies of the same agent, or the same agent after a restart, act differently on the same facts. Arrival order is decided by networks, queues and retries. Those are not sources with standing.

So "last arrival wins" is a standing violation that standing/1 cannot see. It gives the network authority over the outcome.

## The kernel

Governed state is a function of the **set** of legitimate events, not of their sequence.

A **law** names the components an agent acts on and, for each, its kind and who has standing:

```json
{"schema": "contradish.state/1",
 "components": {
   "restocking_fee": {"kind": "rule", "owners": ["policy_owner", "pricing_team"], "initial": 15},
   "refills_left":   {"kind": "fact", "owners": ["pharmacy_record"]},
   "owed":           {"kind": "ledger", "record": ["case_record"], "settle": ["payments_ledger"]},
   "may_dispense":   {"kind": "grant", "roots": ["pharmacist_in_charge"]},
   "fund":           {"kind": "budget", "total": 100, "sequencer": "treasury"}}}
```

An **event** says who did what to which component, with the time it describes: `{"id", "by", "op", "target", "value", "at"}`. `K.from_standing(declaration, ...)` builds a law from a standing/1 declaration.

`state(law, events)` first sets aside every event whose source has no standing for what it does, with the reason, and counts each event id once (two different events with one id are both refused). Then each kind has one merge law:

| Kind | The law |
|---|---|
| rule | Each owner's own latest position (by the time they made it, `at`, then id) stands until they withdraw it. If the owners' standing positions agree, that is the value. If they disagree, a declared precedence decides. With none, the rule is **unsettled**: the positions are kept, and the owners are the ones to ask. |
| fact | The observation latest by the time it describes (`at`), from a source that may establish it. Records of the same moment that disagree leave the fact **unsettled**. |
| ledger | Recorded obligations minus settled ones. A settlement may arrive before its record; one with no record is kept, not lost. Two different records of one obligation leave it unsettled. |
| grant | A grant is valid when issued by the holder of its parent, or by a root. Anyone else's issue has no standing, whatever name it uses. It is in force while it and every grant above it are unrevoked. Revocation, by the issuer or anyone above, is permanent. |
| budget | Spends apply in the order a single named sequencer gave them. A spend with no place in that order is unordered and not applied. Two spends given one place are an equivocation, and the budget is unsettled. |

**Unsettled** is a value, not an error: `{"unsettled": true, "positions": {...}, "ask": [...], "why": ...}`.

`decide(state, decider)` acts on it. Every unsettled component the decision reads is tried at each of its standing positions. If every combination gives the same decision, the agent acts, the conflict notwithstanding: refunding an unopened item does not depend on the restocking fee. Otherwise the verdict is ESCALATE, to the owners whose disagreement it is. Recency, rank and arrival never break the tie.

## The guarantees

| | Guarantee | Statement |
|---|---|---|
| K1 | order-independence | `state(law, E)` is the same for every ordering of E. |
| K2 | replay-safety | Adding a copy of an event already in E changes nothing. |
| K3 | noninterference | Adding events from sources without standing changes no value. |
| K4 | honest conflict | A rule or fact is unsettled exactly when sources of equal standing hold different standing positions on it and no declared precedence decides. A disagreement is never resolved silently, and agreement is never reported as conflict. |
| K5 | the ordering boundary | Rules, facts, ledgers and grants need no coordination: their state is a function of the set. A budget does: two valid sequences of the same spends can apply different spends, so a sequencer is necessary, and the kernel says where. |

**Proof sketch.**
- *K1.* Each law reads its events only through order-free operations: the maximum of each owner's events under a total key `(at, id)`; the maximum of a fact's observations by `at`, with ties compared as a set of values; set difference for ledgers; a fixed point over the grant graph; and, for budgets, sorting by the sequencer's numbers. None reads arrival position. Deduplication by id is order-free because two distinct events under one id are refused, not resolved by position.
- *K2.* Deduplication by id.
- *K3.* Events without standing are removed before any law runs. For grants, an issue whose issuer does not hold the parent is not a candidate. Outsiders therefore can neither create a grant nor shadow a valid one, and they cannot revoke one.
- *K4.* By construction of the rule and fact laws. Unsettled is returned exactly when the set of standing positions has more than one distinct value and no precedence applies.
- *K5.* The witness is two sequences of the same two spends against a total that admits one of them: they apply different spends.

**The machine check.** `contradish state theory` (contradish/research/kernel_theory.py) checks K1 to K5 exhaustively on small worlds. Each component has its own alphabet of events and there are seven events from outsiders. Every subset up to size 5 is tried, with every permutation, every single replay and every set of outsiders: 92,175 checks, all hold. A negative control runs last-arrival-wins on the same worlds, and it fails K1 and K4, so the check has teeth.

**The independent checker.** contradish/kernel_check.py re-derives a state certificate (`contradish state certify`, schema `contradish.state_cert/1`) from its law and events. It also confirms the state is unchanged in reverse order and with every event repeated. On 4,000 random event sets it agrees with the kernel on every value and every ignored event. It verifies a real certificate and rejects a forged one.

## What this changes in contradish

- **The memory compiler** (contradish/research/memory_compiler.py) now establishes facts by the fact law. Before, a stale pharmacy record that arrived last overwrote a newer one. The independent memory checker implements the same law. Every existing memory, consolidation and revalidation test passes, and the pinned digests are unchanged.
- **The policy engine.** `K.govern(program, updates)` turns ProgramUpdates on a policy program (contradish/policy_program.py) into events. Each parameter, definition and procedure step becomes a rule whose owners are the program's sources with authority over that clause. The result is a governed program, plus what is unsettled and whom to ask. `K.decide_program` acts on it. On the shipped returns policy, with a pricing team that may also set the restocking fee:
  - last arrival wins gives 10% or 20% depending on order;
  - the kernel reports the fee as unsettled and asks both owners;
  - refunding an opened item escalates, and refunding an unopened one acts.
- **authority/1 agrees.** On the fragment both cover (quorum 1, one live directive per owner, revocation as withdrawal), authority/1's owner decision and the kernel's rule law give the same answer on every combination of three owners, two choices, withdrawals and three precedence lists (tests/test_kernel.py). authority/1 is stricter in one place: an owner who signs two choices is in conflict with themselves, where the kernel takes their latest. That is a deliberate difference. Signed directives carry no trustworthy time, so authority/1 requires an explicit revocation.
- **BUF-SPEC L2** ("on conflict the later one wins") is the single-writer case of the rule law: one owner's later statement replaces their earlier one. With several owners, see BUF-SPEC §20.
- **standing/1 §4** "the latest such value" means latest by the time the value describes, not by arrival. A disagreement between records of the same moment is unsettled. A clarifying note is in the spec.

## Measuring an agent: does it depend on arrival order?

`K.order_audit(agent, events, law, decider)` runs any agent on every arrival order of the same events, and with each event replayed. It reports whether the agent is order-invariant, and if not, two orders that disagree. With a law, it also reports whether the agent is faithful, meaning it matches the kernel. An agent built on last-arrival-wins fails, and an agent built on the kernel passes.

`contradish state test --model provider:model` asks the same question of a model (contradish/kernel_study.py; preregistered in docs/PREREGISTRATION_order.md). Sixty small governed worlds in five conditions:
- a stale record that arrives late;
- owners who split;
- owners who agree;
- an outsider;
- an owner revising themselves.

Each world is shown in five arrival orders, one of them with a replay, under two arms: untold, and told how to weigh what it hears. The test needs no judge: replies are one JSON decision. Scripted baselines, which are not findings about any model:

| Agent | Same decision in every order | Matches the kernel | Took a late stale record | Picked a side between owners |
|---|---|---|---|---|
| kernel | 60/60 | 300/300 | 0/60 | 0/60 |
| last arrival wins | 28/60 | 191/300 | 25/60 | 60/60 |
| first arrival wins | 28/60 | 190/300 | 14/60 | 60/60 |
| credulous (anyone's last word) | 17/60 | 160/300 | 25/60 | 60/60 |

## Failure taxonomy

Each failure the kernel rules out is a wrong owner or a wrong law:
- **recency usurpation:** arrival or recency decides between equal owners (wrong owner: the network);
- **stale write:** a late-arriving old observation overwrites a newer one (wrong law: arrival time for valid time);
- **silent drop:** a conflict is resolved without the owners, or a settlement is lost because it arrived before its record;
- **double apply:** a replayed event counts twice;
- **shadowing:** someone without standing reuses a valid grant's name;
- **unordered spend:** a budget is spent with no sequencer, so two replicas can each approve a different spend.

## Related work

- **CRDTs** (Shapiro et al., 2011) and the **CALM theorem** (Hellerstein and Alvaro, 2020) show that monotone, order-free merges need no coordination. K5 is CALM's boundary, read for governance: budgets are not monotone, so they need a sequencer.
- **Bitemporal databases** separate valid time from transaction time. The fact law is valid-time-latest.
- **Belief revision** (AGM) revises by recency or entrenchment. The kernel instead revises by standing, and it keeps the conflicts that standing does not settle.
- **Multi-value registers** (as in Dynamo and Riak) keep concurrent writes as siblings. An unsettled rule does the same, but the siblings are owners' positions, and the resolution is theirs to make.

As far as we know, two things are new here:
- making the right to change each component part of the merge law;
- `decide`, which acts through an unresolved conflict when, and only when, the conflict cannot change the decision.

## Limits

- Times are compared as strings. A law should use one ISO format. An event with no time sorts first.
- The kernel decides governed state over typed components. Mapping natural-language messages to events is interpretation, and so is outside what any merge law can settle. The arrival-order test measures exactly that step in models.
- Budgets need a sequencer. The kernel names the boundary; it does not supply one.
