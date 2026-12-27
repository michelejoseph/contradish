# contradish integrate: integration without erasure

```
contradish integrate demo
contradish integrate run CASE.json [--reader R] [--declassify a1=status,a2=decision] [--json]
contradish integrate check CASE.json REPORT.json [--reader R] [--declassify ...] [--releases LOG.json] [--compaction CERT.json]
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
| I7 | Scoped confidentiality never manufactures global authority. | A reader's AUTHORIZED is scoped to the reader's view. It is executable only if the action is AUTHORIZED in every complete history compatible with that view. Otherwise acting goes through the gate, which holds the record. |
| I8 | Confidentiality composes across repeated interactions. | Every gate answer, denial and consultation request is a release. A reader-relative ledger checks each new release against the cumulative policy, and its refusals depend only on what the reader already knows. |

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

## I7: a reader's authorization is not executable authority

A reader-relative decision is computed from what the reader may see. If a confidential veto exists, the reader's view can say AUTHORIZED while the complete record does not. Acting on that view would turn a scoped report into global authority.

contradish now keeps the two apart. Every report has an `authority` section:
- **Internal report** (scope `complete`): exactly the AUTHORIZED actions are executable.
- **Reader's report** (scope `reader`): an action is executable only if it is AUTHORIZED in **every** complete history compatible with the reader's view. Otherwise it is marked `authorized_in_view` only, with `could_change` naming the components and parties whose unseen statements could change it.

**Compatible histories.** A compatible history is the reader's view plus at most one hidden latest statement by each party the law lets hold a confidential position on each component the action reads. The law can declare who that is:
- `"confidential": {component: [parties]}` for the law, or a `"confidential"` list on a component;
- undeclared, it is everyone with standing, which is the conservative assumption.

`could_change` is computed from the view and the law alone, so it reveals nothing the reader may not see.

**The declaration is a promise the record's keeper enforces.** A private statement by a party with standing who is not declared confidential breaks it. The internal report lists any such statement under `confidentiality_violations`, and the checker fails every report on a record that has one.

**The gate.** Acting belongs to the gate, which holds the complete record (`Gate`, `gate_outcome`). Its answers (EXECUTE, DENY, or CONSULT with whom to ask) are information about the record. So each answer is a release, and it reaches a reader only through that reader's ledger (I8).

**Paired histories** (`manufactured_authority_bench`, in `contradish integrate privacy`): 300 pairs of histories with identical public approvals and different confidential vetoes.

| Confidentiality | AUTHORIZED in the reader's view | Of those, not authorized by the record | Executable certificates | Wrong certificates | Reader reports differing within a pair |
|---|---|---|---|---|---|
| undeclared (anyone with standing may hold a confidential position) | 1,182 | 173 | 0 | 0 | 0 |
| declared (only compliance on `high`, alice and bob on `joint`) | 1,236 | 200 | 302 | 0 | 0 |

Treating the reader's AUTHORIZED as executable would have manufactured authority 173 and 200 times. With the scope rule it never does, and certificates are issued exactly where no permitted confidential statement could change the answer.

## I8: confidentiality across repeated interactions

Releases that are each allowed can together reconstruct what is protected. `ReleaseLedger` keeps a reader-relative history of released distinctions. That history is the set of complete histories still consistent with everything the reader has been told, and each new release is judged against the **cumulative** policy:

| Policy | What it means |
|---|---|
| `learn` | the reader may learn at most a given function of the record (exact) |
| `protect` | none of the listed distinctions may ever become determined, for example one party's confidential position ("no compromise") |
| `budget` | the reader's uncertainty may never fall below the starting worlds × 2^−budget |

The test looks only at the ledger's history and the release, never at which world is true. A refusal therefore reveals nothing beyond what the reader already knew. This is simulatable auditing (Kenthapadi, Mishra and Nissim, PODS 2005, who showed that denials themselves leak). Online query auditing goes back further: Dobkin, Jones and Lipton (1979); Chin and Özsoyoğlu (1982); Kleinberg, Papadimitriou and Raghavan (2000) for Boolean data.

**What composes and what does not.** Exact `learn` policies compose release by release: if each release is a function of what may be learned, so is any combination. `protect` and `budget` policies do not compose, which is why the check is cumulative. `contradish integrate privacy` shows both:

- **Budget.** 8 confidential approvals (256 worlds). The reader asks the gate about 8 actions, and each answer alone is within a 2-bit budget.

  | Audit | Bits leaked |
  |---|---|
  | none | 8 |
  | each release judged alone | 8 |
  | cumulative ledger | 2 |

  The ledger's pattern of refusals is the same in all 256 worlds, so the refusals reveal nothing.
- **No compromise.** Take three bits and the parities x1+x2, x2+x3 and x1+x2+x3. No parity alone determines any bit, yet all three together determine every bit. The ledger answers the first two and withholds the third.

**The checker replays release histories** (`integrate_check.py --releases LOG.json`, produced by `release_record`). It re-derives every gate answer from the record and checks three things:
- every answer was allowed by the cumulative policy given what came before;
- every refusal was required;
- the true world stays consistent.

It accepted 300 generated release histories over 27 worlds with budget and no-compromise policies. It caught all 1,500 single-step tamperings: a refusal turned into an answer, or an answer turned into a refusal.

### The audit-memory theorem (audited)

ChatGPT derived this result, and it is audited here independently. Its note, `cai_release_history/NOTE.md`, was not attached to this conversation, so the audit works from the statement alone.

**Statement.** The secret is n bits; each query is a parity (a vector in F₂ⁿ); the disclosure budget is rank k < n. The auditor answers every query that keeps the answered span at rank k or less, and denies the rest. With no access to its history outside its own state, it needs exactly

S(n, k) = Σ_{j=0..k} [n choose j]₂ control states,

where [n choose j]₂ is the Gaussian binomial coefficient, the number of j-dimensional subspaces of F₂ⁿ.

**Proof** (checked below):
- *Enough.* The span of the answered queries is a sufficient state. Every subspace of dimension at most k is reachable, by asking for its basis.
- *Necessary.* Take two distinct spans V ≠ W and, without loss of generality, x ∈ V \ W.
  - If dim W = k, the query x is answered from V and denied from W.
  - If dim W < k, choose a subspace W′ ⊇ W of dimension k that avoids x. It exists because k < n. Feed W′'s new basis vectors, which W answers. Then x is answered from V's state, which still contains x, and denied from W′.

  So all S(n, k) states are pairwise distinguishable.

**Computation** (`audit_memory_states`). For every n ≤ 6 and every k < n, 21 cases, the reachable span states were minimized exactly as a Mealy machine, with outputs answer or deny, by partition refinement. The minimal count equals S(n, k) in all 21 cases; the largest is 2,824 states for n = 6, k = 5. The test suite runs n ≤ 5.

**Asymptotics.** For 2 ≤ n ≤ 120 and 1 ≤ k ≤ n/2, log₂ S(n, k) − k(n − k) lies between 1.000 and 2.438. That confirms k(n − k) + O(1) bits.

**Standing.** Correct, and close to folklore. It is the Myhill–Nerode count of a span-tracking auditor, with classical subspace counting. The value for contradish is that it prices cumulative confidentiality: a rank-k linear budget needs about k(n − k) bits of memory per reader, while the general ledger keeps a set of worlds. `LinearAuditor` implements the linear case.

## Every position versus 63%: compaction across time

The two figures answer different questions:
- `integrate` keeps every position because the record must answer every future.
- `compact` kept 63% of positions because it was certified only for today's decisions.

To test the futures, `compact_for` certifies a compaction for a declared class of them (`future_classes`):

| Class | What changes |
|---|---|
| revisions | a party with standing states a new position, or withdraws |
| authority | a precedence is declared among co-owners, or an owner is removed |
| requirements | a new action reads a component, or the same action is asked for an amount just over a stated limit |
| isolation | for each standing position, every other holder withdraws and a new requirement reads that component |

`contradish integrate bench` (200 histories, seed 0) gives two results.

**A compaction certified for today, tested on each future:**

| Futures | Decided as the record decides |
|---|---|
| revisions (4,000) | 0.909 |
| authority changes (1,600) | 0.847 |
| new requirements (2,060) | 0.946 |
| isolation (989) | 0.643 |

**How much a compaction must keep to be certified for each class:**

| Certified for | Positions kept | Events kept |
|---|---|---|
| today | 0.643 | 3.18 |
| revisions | 0.929 | 4.60 |
| authority | 0.839 | 4.15 |
| requirements | 0.716 | 3.54 |
| isolation | 1.000 | 4.95 |
| all of these | 1.000 | 4.95 |

**There is no conflict between the two figures.** Under isolation futures, every latest standing position decides something:
- for a rule, others withdraw and a new action reads it;
- for a limit, a new action asks for just over it;
- for a fact, a new action requires it.

So a record certified for every future keeps every position. That is I1, and it is why `integrate` keeps the record. A smaller record is a certificate scoped to the futures it names.

`compaction_certificate` writes such a certificate as data, and `integrate_check.py --compaction CERT.json` re-derives every decision, today and in every listed future, from the compaction and from the record.

## Independent verification

`contradish/integrate_check.py` re-derives I1–I5 and I7 from the record, and I8 and compaction certificates when given them. It uses only the standard library and no contradish code. It accepted 800 reports, internal and reader-relative, from generated histories containing interpretations, confirmations, private events and declassifications. The test suite runs 600 of them.

It also catches each violation planted in a report:
- agreement manufactured from a disagreement;
- a holder dropped;
- an interpretation counted as a position;
- a count in a reader's report;
- a hidden event named;
- a decision that leaks.

It also re-derives I7, I8 and compaction certificates:
- **I7.** Every executable mark in a reader's report is checked against every compatible complete history, using its own enumeration. It accepted 1,000 reports (250 histories, two confidentiality models, internal and reader-relative). It catches a planted executable mark and a record that breaks its confidentiality declaration.
- **I8.** Release histories are replayed against the cumulative policy. It accepted 300 and caught 1,500 of 1,500 tamperings.
- **Compaction certificates.** Decisions are re-derived today and in every listed future. A certificate for today, presented as covering every future, is rejected whenever it is wrong.

**Its limits:**
- Grant components are not re-derived (`kernel_check.py` covers grant chains), and grant actions are not checked for I7 or I8.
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
- Reader-relative decisions can differ from internal ones, and are executable only under I7. Otherwise acting belongs to the gate, whose answers are releases under I8.
- I7 assumes the law's confidentiality declaration is true of the record. The keeper must enforce it when admitting statements, and the checker fails records that break it. The compatible histories allow one hidden latest statement per party and component. Hidden statements about grants are revocations only.
- I8's general ledger keeps a set of worlds, which is exponential in what is hidden. The linear case needs only S(n, k) states. Its policies are worst-case (no prior), with equally likely worlds where bits are counted.
- Compaction across time is certified only for the futures listed. The four classes here are single steps, plus isolation; longer sequences of changes are not enumerated.
- The scenarios are synthetic and small, and the benchmark rules are our readings of each kind of system.
- These are engineering guarantees: foundations for studying how integration supports later learning, not evidence of a universal law.
