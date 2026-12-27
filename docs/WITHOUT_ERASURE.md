# contradish integrate: integration without erasure

```
contradish integrate demo
contradish integrate run CASE.json [--reader R] [--declassify a1=status,a2=decision] [--json]
contradish integrate check CASE.json REPORT.json [--reader R] [--declassify ...]
contradish integrate privacy
contradish integrate contract
```

`integrate` is contradish's central operation. It takes everything that has been said about what an agent may do, by everyone, and returns six things:
- what everyone with standing agrees on;
- what a declared rule settles;
- what stays distinct;
- what is not in effect;
- what can be decided;
- whom to ask.

It merges nothing that the parties with standing have not agreed on, and drops nothing that anyone said. The report is checked by a separate program.

The design principle: **intelligence should expand understanding and attainable possibilities while preserving the independent agency of those whose experiences it integrates.** Love is the normative aim behind this, and it is a value, not something the software measures. The hypothesis that phenomenal experience arises from integrating contradictions is a separate scientific question. Nothing here tests it.

## The contract

| | Invariant | How it is enforced |
|---|---|---|
| I1 | Every consequential position is kept, with its holder, provenance, standing and full revision history. | `history` holds every statement by every holder, in order. Claims without standing are kept as not in effect. |
| I2 | Agreement is never manufactured from unresolved disagreement. | A rule is "unified" only if every standing position agrees. It is "settled" only by declared precedence; for a fact, only by a later observation, and the report says which. Otherwise it is "distinct", with every position. |
| I3 | An agent's interpretation never becomes a person's position. | An event recorded *via* someone other than its subject is not in effect until the subject confirms it (`{"by": person, "confirms": id}`). |
| I4 | Confidentiality holds across every observable output: positions, history, decisions, whom to ask, disagreement markers, plans and counts. | A reader's report is computed only from the events that reader may see. Counts appear only in the internal report. |
| I5 | Internal completeness is kept separate from reader-relative completeness. | Every report states which it is. A reader's decisions are labelled reader-relative and can differ from the internal ones. |
| I6 | People keep the ability to revise, correct, refuse and choose independently. | A holder's later statement or withdrawal always changes their position and no one else's. The choice among authorized options goes to its owner (`RewriteGate.act(choose=...)`), and refusal is always accepted. |

### Declassification

An exact decision can itself reveal a protected position. For example, "authorized" reveals that a private approval exists. contradish does not treat this as an accident. Anything that reaches a reader beyond their own view goes through `declassify={action: "status" | "decision"}`:
- the release is listed under `declassified` in the report;
- the checker confirms that exactly the requested items were released, and nothing else.

**Redaction is not confidentiality.** A report can contain no private statement and still reveal private positions through whom it names, as the next section shows.

## Paired worlds

The test builds histories that differ only in a confidential position, then compares everything an unauthorized reader can observe. Leakage is the exact entropy, in bits, of the reader's observation over equally likely worlds (`privacy_leakage`).

`contradish integrate privacy` uses 8 people who each approve or not, privately. That gives 256 worlds that look identical to a public reader except for the approvals.

| What the reader receives | Bits leaked |
|---|---|
| Internal decisions and whom to consult, with every private statement filtered out | 8.0: every approval, through the names alone |
| The reader-relative report | 0.0 |
| The reader-relative report, with 3 decisions declassified (status only) | 3.0, and 0.0 outside what was declassified |

This reproduces the synthetic example ChatGPT enumerated, in which 8 confidential approval bits were fully exposed through consultation names. The test suite also runs paired worlds over 120 generated histories, varying one confidential position by an owner each time. The reader's report leaked 0 bits in every case. With two decisions declassified, it leaked 0 bits outside them.

## Independent verification

`contradish/integrate_check.py` re-derives I1–I5 from the record. It uses only the standard library and no contradish code. It accepted 800 reports, internal and reader-relative, from generated histories containing interpretations, confirmations, private events and declassifications. The test suite runs 600 of them.

It also catches each violation planted in a report:
- agreement manufactured from a disagreement;
- a holder dropped;
- an interpretation counted as a position;
- a count in a reader's report;
- a hidden event named;
- a decision that leaks.

**Its limits:**
- Grant components are not re-derived (`kernel_check.py` covers grant chains).
- Plans are not checked.
- I6 is checked by property tests, not by the checker.

## Records versus capabilities

Keeping a record is not the same as keeping the ability to decide correctly. `contradish integrate contract` decides 1,000 generated histories (seed 0) through each representation. Every representation uses the same action deciders; only the way governed values are formed from what is held differs.

The table shows the full record (7.09 events per history on average):

| Representation | Decisions exactly right | Authorizations right | Unsafe | Positions kept |
|---|---|---|---|---|
| lossless attributed transcript, read as "last word wins" | 0.680 | 0.819 | 0.146 | 1.000 |
| the same transcript, read with contradish's semantics | 1.000 | 1.000 | 0 | 1.000 |
| provenance-preserving event store (standing filter, latest standing statement wins) | 0.943 | 0.962 | 0.023 | 1.000 |
| multi-value register (every writer's latest value, no standing) | 0.586 | 0.835 | 0.090 | 1.000 |
| memory-store update rule (one value per matter, newest wins) | 0.680 | 0.819 | 0.146 | 0 (no provenance) |
| `integrate` | 1.000 | 1.000 | 0 | 1.000 |
| `integrate` + `compact` (1.95 events) | 1.000 | 1.000 | 0 | 0.631 |

The same comparison at a budget of 4 events:

| Representation | Decisions exactly right | Unsafe |
|---|---|---|
| transcript, last word wins | 0.650 | 0.118 |
| transcript, contradish semantics | 0.832 | 0.020 |
| event store | 0.819 | 0.027 |
| multi-value register | 0.631 | 0.094 |
| `compact` (1.89 events) | 0.978 | 0.006 |

`compact` falls short of 1.0 here only because some exact records need more than 4 events. In those cases it falls back to the last 4.

What the table shows:
- **A lossless transcript keeps the record but not the capability.** Read the way most consumers read one, it gets 32% of decisions wrong.
- **With contradish's semantics, the same transcript is as good as `integrate`.** The contract's value lies in its semantics, its independent checking and its reader confidentiality, not in storage.
- **The event store manufactures agreement.** It keeps provenance but lets the latest standing statement win, so it settles disputes that belong to the parties holding them.
- **The multi-value register keeps disagreement but not standing,** so claims without standing count as positions.
- **`compact` keeps capability with a smaller record:** every decision is right, though only 63% of positions are kept. The record view of `integrate` is where no position is lost.

All of this is synthetic, with the kernel's answer as the reference. Memory systems appear as their update rules, not as runs of the systems. Runs of real Mem0 and Graphiti need a model provider on the machine (`contradish/memory_real.py`) and have not been done.

## Audit status and limits

- The invariants are checked by an independent implementation, by paired-world enumeration and by property tests, all in this repository. No reviewer outside the project has audited them yet.
- Confidentiality is qualitative and exact over the worlds enumerated. Timing, logs, metadata and collusion are outside the model.
- Reader-relative decisions can differ from internal ones. A reader acting on them acts on less than the record. Acting belongs to the gate, which sees the record.
- The scenarios are synthetic and small, and the benchmark rules are our readings of each kind of system.
