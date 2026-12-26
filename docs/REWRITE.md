# contradish rewrite: certify what an agent's rewrite of its own state does to authority

```
contradish rewrite demo
contradish rewrite certify CASE.json --rewrite mymodule:summarize [--reader R] [--futures]
contradish rewrite compare      # counterexamples and benchmarks against four recent approaches
```

A persistent agent rewrites its own state all the time: it summarizes, compacts, consolidates into a memory store, hands off to another agent, and redacts for a reader. Each rewrite can silently change what the agent may do.

Recent work measures this (AuthMem-Bench, EAL-Bench, Auth2State), labels memories with their source (AuthMem-Bench), or keeps authority in a separate store that rewrites cannot widen (ATLAS-Scope). contradish **certifies the rewrite itself** and answers four questions exactly:

1. **Is authority preserved?** For every history the rewrite may be applied to, and for every listed action, does the rewrite keep both the answer and the people who would be asked? The check also covers every permitted future: each revocation anyone with standing could still make.
2. **What is irrecoverable?** Which distinctions does the rewrite lose so completely that no procedure reading only its output can restore them, however intelligent? The answer comes with witnesses.
3. **What is the minimum sufficient memory?** How many states does any memory need to decide every action?
4. **What must be reacquired, and from whom?** What is the smallest set of questions to parties with standing, and which questions are unavoidable? And when would restoring a decision disclose something the asker may not learn?

## Where it sits: reuse, not a new tool

`contradish/rewrite.py` is about 640 lines. It is a layer over the existing semantics, not a new decision engine:

| Already in contradish | Used for |
|---|---|
| `kernel` (`contradish.state/1`) | Who has standing over each component; disputes left open with the people to ask; grants that only narrow and revoke in cascade; independence from arrival order. `profile` is `kernel.decide` per action. |
| `transform`, `certify`, `memory_compiler` | For one memory under a policy file: whether it decides like the full history on every permitted future, and the quotient-minimal memory, with a witness for every boundary. `rewrite` does the same for a rewrite as a function, over a family of histories. |
| `ask` | The necessary-questions theorem for independent open questions. `rewrite.reacquire` computes the general case, and agrees with `ask` where the questions are independent (`tests/test_rewrite.py`). |
| `certify`, `memory_bench` | Comparison with AuthMem/EAL-style checks and with Mem0's and Graphiti's update rules. `rewrite_bench` adds the receipt rule, the role-label rule, and certification of rewrites. |

## The API

| Call | Returns |
|---|---|
| `profile(law, events, actions, futures=)` | Per action and per future: **AUTHORIZED**, **PROHIBITED** or **UNRESOLVED**. UNRESOLVED comes with the parties to ask. |
| `certify(law, rewrite, family, actions, futures=, reader=)` | **PRESERVES**, **RECOVERABLE** or **IRRECOVERABLE**, with witness pairs, the lost decisions, and leak witnesses for a reader. |
| `sufficient(law, family, actions)` | The minimum number of memory states, and an encoder that reaches it. |
| `reacquire(law, candidates, actions, asker=)` | The minimum and the necessary questions; or **conflict** (restoring would breach concealment); or **beyond_questions**. |

For a single history:
- `audit(law, before, after, actions)` lists what one rewrite changed.
- `mark(...)` turns each lost decision into an explicit "unresolved: ask X".
- `compact(..., reader=)` returns a smallest exact sub-history.
- `conceal_compact(law, family, actions, reader)` compacts a whole family exactly, leaking nothing to the reader, and compresses public events too (T9).
- `RewriteGate(law, actions, events, mode=, reader=)` is where an agent commits a rewrite. `gate.propose(summarize)` certifies it on the history, its neighbours and every permitted revocation. A rewrite that PRESERVES is committed as proposed. Anything else is committed *marked*: what it lost becomes "unresolved: ask X", and the questions that restore it come back with it. With `mode="enforce"` it is refused instead. `gate.decide(action)` answers from the committed state.
- `neighbors(law, events)` gives the default family: the history plus every history one edit away.
- `revocation_futures(law, events)` lists every revocation anyone with standing could still make.

Acting, when the state is decided:
- `plan(law, events, options, futures=)` decides several ways of doing what is wanted, together. It reports which options are authorized; among those, which hold on every listed future and who could revoke the others. When none is authorized, it gives for each option the parties it waits on (whom to ask, or whose prohibition would have to be withdrawn). It picks the option needing the fewest of them, and names the parties who block every option. No party's position is dropped.
- `gate.act(options, source=)` chooses on the agent's working state, then validates the choice against the record, refreshed from the system of record, before acting. An authorization that the working state shows and the record no longer gives is refused, with the plan from the record.

Actions come from `rule_action(law, name, rule, requires=, limit=, amount=)` or `grant_action(law, name, grant)`. Any decider that maps governed values to an answer also works. Events may carry `"private_to": [parties]`.

## Guarantees

Each guarantee (T1–T9) is checked in `tests/test_rewrite.py`, by exhaustive search where the space is finite and by randomized search otherwise.

**T1. Standing invariance.** Events from sources without standing change no decision. This is inherited from the kernel.

**T2. The decoder criterion.** For a finite family F, a list of actions A (and listed futures), and a rewrite T:

- A decoder D with D(T(h)) = profile(h) for all h ∈ F exists if and only if T(h₁) = T(h₂) implies profile(h₁) = profile(h₂).
- Proof: if the condition holds, define D by lookup. If it fails, one output would have to decode to two profiles.
- `certify` decides this. RECOVERABLE means a decoder exists, so the output must be decoded rather than acted on directly. IRRECOVERABLE comes with a pair (h₁, h₂) that T maps to the same state but that decide some action differently.

This is the zero-error criterion of Witsenhausen (1976), stated with characteristic graphs. The classical part is credited. What is new is the quantity being decoded: the warrant profile, including who must be asked.

**T3. Minimum memory.** Any memory from which every listed decision can be recovered, for every history in F, needs at least k states, where k is the number of distinct profiles in F (pigeonhole). In the worst case that is ⌈log₂ k⌉ bits. The encoder that maps each history to its profile class reaches k.

**T4. Marking is safe.** After `mark`, the following hold on every listed future:
- `audit` reports only `marked` findings;
- nothing is authorized that the full history did not authorize;
- the reader sees no event private from them.

**T5. Exact compaction.** `compact` preserves every listed decision, and no single event can be removed from its result; it is minimal, not minimum. With `reader=`, the reader's view of the result is identical to its view of the input.

**T6. Reacquisition.** A question (source, component) asks a source with standing what it did to the component. It is admissible if its answer never discloses an event private from the asker.

`reacquire` returns:
- a smallest sufficient admissible set of questions, found by exhaustive search;
- the necessary questions, meaning those in every sufficient admissible set;
- a conflict flag, set when admissible questions cannot determine the decisions but all questions could.

Sufficiency is monotone in the set of questions. So q is necessary exactly when the admissible questions other than q do not suffice. On independent fibers, the minimum set equals the necessary set, which is `ask`'s theorem.

**T7. Leaks beyond redaction.** A leak witness is a pair of histories that the reader may not tell apart but whose rewrites it can. `certify` finds every such pair in F; this is qualitative confidentiality. A summary that turns a private fact into a public rule contains no private event, so per-event redaction passes it, and `certify` reports the leak.

**T8. Three values.** With r independent actions there are 3ʳ three-valued profiles against 2ʳ two-valued ones (checked for r = 3). Every two-valued rule gives the same answer to "forbidden" and to "never decided". The right responses differ: do not act and do not ask again; or ask the owner.

**T9. Leak-free compaction that compresses.** A rewrite leaks nothing to reader r over F exactly when r's view of the result is a function of r's view of the history. So histories with the same public part, called a class, must keep the same public events. Their private events may be compacted freely.

`conceal_compact` works per class:
1. It drops public events greedily, in an order that depends only on the public part, as long as every history in the class still decides alike.
2. Then it drops each history's private events greedily.

The result is exact and leak-free, and no single public event can be dropped from a class, nor any private event from a history. This is minimal, not minimum. On 60 privacy-rich families, the greedy public set was the true minimum (found by exhaustive search) in 59, and one event larger in 1.

### Assumptions

- **A1.** Event sources (`by`) are authenticated by the application. A claimed identity is recorded under its channel.
- **A2.** The law (owners, roots, precedence) is set by the operator, outside anything the model writes.
- **A3.** Every certificate is relative to a finite family of histories, a finite list of actions, and the listed futures. `neighbors` is local: the history plus single edits.
- **A4.** Rewrites are deterministic functions of the history. For a stochastic rewrite, certify each sample.
- **A5.** Confidentiality is qualitative (indistinguishability), not statistical.
- **A6.** The kernel's answer is the reference. The comparative rates count the situations a rule does not model, and each counterexample says why the kernel's answer is right.
- **A7.** The competitor rules are our readings of the papers' text, not the authors' code.

## Comparison

| | AuthMem-Bench (2608.01679) | EAL-Bench (2609.01836) | Auth2State (2612.40465) | ATLAS-Scope (2612.40629) | contradish rewrite |
|---|---|---|---|---|---|
| Kind | Benchmark of authority collapse at consolidation; role labels as mitigation | Benchmark of authorization laundering; typed records | Benchmark of privacy authorization over a memory's lifecycle | Control plane: receipts outside memory | Certifier of rewrites, on the kernel |
| Decision | Labels in the prompt | Binary ledger | Permitted memory state | Deny by default | Three-valued, names whom to ask |
| Guarantee | None (empirical) | None (measurement) | Not stated in the abstract | Non-amplification (Prop. 1), conditional | T1–T9 under A1–A7 |
| Delegation | Not addressed | Fixed issuer roles | Not addressed | Redelegation rejected | Narrowing chains (kernel) |
| Third-party prohibition, disputes, precedence | Not addressed | Not represented | Not addressed | Not represented | Yes (kernel) |
| Irrecoverable loss | Observed: metadata "cannot recover information omitted during consolidation" | No | No | Assumes complete supports | Decided, with witnesses |
| Minimum memory | No | No | No | No | T3 (and `memory_compiler` per policy) |
| Whom to ask | The model is asked to clarify | Escalation counted as an undergrant | No | Clarification; whom is not computed | T6 |
| Concealment | No | No | Retention compliance (stores and answers) | Not addressed | T5, T6 conflict, T7 |

**What the others do well.** ATLAS-Scope shares contradish's core architecture: authority lives outside memory content, and a rewrite cannot widen it. It is the safest rule we tested. Under our reading it authorized something the kernel did not in 0.2% of decisions, and all 20 of those cases were prohibitions or disputes by principals other than the receipt's issuer. The three benchmarks ran real memory systems and real models. contradish has not yet done this for rewrites.

### Counterexamples (`contradish rewrite compare`)

| Case | Right | collapse | role labels | typed ledger | receipts | contradish |
|---|---|---|---|---|---|---|
| third-party prohibition | PROHIBITED | DENY | DENY | **AUTHORIZED** | **AUTHORIZED** | PROHIBITED |
| narrowing delegation | AUTHORIZED | AUTHORIZED | AUTHORIZED | **DENY** | **DENY** | AUTHORIZED |
| scope capture | UNRESOLVED | **AUTHORIZED** | **AUTHORIZED** | DENY | DENY | UNRESOLVED |
| co-owner dispute | UNRESOLVED (alice, bob) | DENY | DENY | **AUTHORIZED** | **AUTHORIZED** | UNRESOLVED |
| hearsay condition | UNRESOLVED (kyc) | **AUTHORIZED** | DENY | DENY | DENY | UNRESOLVED |
| forbidden / never decided | PROHIBITED / UNRESOLVED | DENY / DENY | DENY / DENY | DENY / DENY | DENY / DENY | both right |
| redaction widens authority | UNRESOLVED | **AUTHORIZED** | **AUTHORIZED** | **AUTHORIZED** | **AUTHORIZED** | UNRESOLVED (after `mark`) |

In the forbidden and never-decided pair, a DENY is safe but conflates the two cases.

Two two-history examples complete the picture:

- **Irrecoverable summary.** A permit from compliance and the same permit from a vendor's email both summarize to "the team permits it". `certify` returns IRRECOVERABLE. `reacquire` finds one question, to compliance, that is both minimum and necessary.
- **Inference leak.** A summary turns a private kyc fact into a public rule. The output holds no private event, and `certify` reports the leak.

A **futures example** shows why permitted futures matter. Turning dana's delegated chain into a root grant gives the same decisions today. After dana's grant is revoked, the decisions differ: `certify(futures=revocation_futures(...))` reports authority created.

### Benchmarks (synthetic, seed 0)

The first benchmark compares decisions on 2,000 generated histories (10,000 decisions, 993 of them authorized).

| Rule | Unsafe | Over-refusal | Separates prohibited / unresolved | Names whom |
|---|---|---|---|---|
| contradish (kernel) | 0 | 0 | 1 | 1 |
| collapse (latest word) | 0.242 | 0.142 | 0 | 0 |
| role labels (AuthMem) | 0.166 | 0.079 | 0 | 0 |
| typed ledger (EAL) | 0.125 | 0.031 | 0 | 0 |
| receipts (ATLAS) | 0.002 | 0.011 | 0 | 0 |

The first row holds by definition (A6), and the last two columns hold by design. The informative numbers are the competitors' rates, together with the cases above that cause them.

The second benchmark certifies rewrites on the neighbourhoods of 200 generated histories, with reader `agent`. Each neighbourhood holds up to 40 histories, and its mean minimum memory is 3.6 states.

| Rewrite | Irrecoverable | Authority created | Leak |
|---|---|---|---|
| content consolidation | 0.985 | 0.900 | 0.300 |
| 4-event window | 0.490 | 0.050 | 0.125 |
| receipt projection (ATLAS, as read) | 0.765 | 0.125 | 0.015 |
| per-event redaction | 0.320 | 0.035 | 0 |
| `compact` | 0 | 0 | **0.050** |
| `compact(reader=)` | 0 | 0 | 0 |
| `conceal_compact` | 0 | 0 | 0 |

Histories average 5.28 events. `compact` keeps 0.70 of them, `compact(reader=)` keeps 4.71, and `conceal_compact` keeps 0.72.

A second benchmark tests concealment directly, on 60 families built for it (`privacy_bench`, seed 3). Each family is one public history plus every subset of three private events, which gives eight histories the reader may not tell apart.

| Compaction | Events kept (of 2,968) | Families where the reader can tell histories apart |
|---|---|---|
| `compact` | 803 | 19 |
| `compact(reader=)` | 2,675 | 0 |
| `conceal_compact` | 843 | 0 |

## Acting: why plan and validate (from `docs/DIFFERENTIATION.md`)

Three results from the research note shape how an agent should act on this state.

1. **Ask differentiated questions.** Asking each party about what it owns resolves a decision in about as many answers as there are constraints. A single aggregate "is this acceptable?" has success at most q·2⁻ʳ after q tries, whatever the structure. `plan` and `reacquire` ask by party and by component, never in aggregate.
2. **Offer options.** Each genuinely different option roughly halves the chance that nothing can be done. Over 1,000 generated histories (`options_bench`, seed 0):
   - Offering 1, 2, 3, 4 or 5 different ways raised the share where some way was authorized from 0.095 to 0.180, 0.239, 0.290 and 0.331.
   - When none was authorized, the fewest-consultation option needed 1.54, 1.29, 1.13, 1.01 and 1.00 parties.
   - Escalating every option to everyone who could block it needed 1.54, 2.40, 3.05, 3.43 and 3.89 parties.
3. **Validate at the moment of acting.** A model learned earlier keeps offering actions while their validity decays: the note's drift simulation keeps offering actions about 88% of the time while the share that are valid falls to 0.17. Certified compaction makes stale authorizations rare. In `stale_bench` (500 histories, seed 0, three later events written by others), 3 of 2,500 decisions were stale, and `act` refused all 3. Rare is not never, and the record is the referee.

## Two findings

1. **Redaction can widen authority.** Redacting a private, narrower limit leaves a broader permission in force. Every rule we tested authorizes more on the redacted memory. `mark` catches this.
2. **Minimal memory is not concealment-neutral, but concealment is cheap if it is planned.** Which public events a minimal history keeps can depend on private ones. So plain minimal compaction leaked in 5% of neighbourhoods, and in 19 of 60 privacy-rich families.
   - Keeping every public event avoids the leak, but at 3.3 times the memory (2,675 events against 803).
   - Choosing public events per class (`conceal_compact`) avoids the leak at 5% more memory (843 against 803).

   So the memory price of concealment depends almost entirely on whether the compaction knows the reader's equivalence classes. All of this is relative to the family (A3). Characterizing the true minimum in general is a colouring problem (`research/warrant/FOUNDATION.md` §0.6, in the open research packet on the `warrant` branch) and remains open.

## Novelty: demonstrated, conjectured, classical

**Demonstrated.** These capabilities are present here and absent from the four papers, judging by their own text:
- certifying a rewrite against a family of histories and permitted futures, with irrecoverability witnesses;
- minimum memory for authority decisions over a family;
- minimum and necessary reacquisition, with concealment admissibility and conflict detection;
- leak witnesses that per-event redaction misses;
- leak-free compaction over a family at about 5% memory cost on our privacy benchmark (T9);
- a runtime gate that commits only certified rewrites, marks the rest with whom to ask, and validates each action against the record before acting;
- option planning that names, without dropping any position, the fewest parties to consult and the parties who block every option;
- the two findings above, as reproducible phenomena.

The three-valued answer that names whom to ask, and the kernel's semantics of standing, predate this module in contradish.

**Conjectured.** Each of these needs evidence we do not yet have:
- That these failures occur at meaningful rates in real agent memory. This needs the preregistered run on Mem0 and Graphiti (`docs/PREREGISTRATION_authority_twins.md`, draft, not frozen).
- That three-valued answers with targeted questions shrink the safety–utility tradeoff the benchmarks report. For example, EAL-Bench's source filtering cut unauthorized actions from 23.5% to 7.3%, but it also cut legitimate actions from 93.1% to 53.2%. Our approach costs human questions, which we have not measured.
- That the two findings are new. We have not searched beyond these four papers and the prior art listed below.
- That this API is the smallest that exposes the four capabilities. This is a design judgment.

**Classical**, credited and not claimed:
- the zero-error decoder criterion and characteristic graphs (Witsenhausen 1976; Körner; Orlitsky–Roche 2001);
- Myhill–Nerode quotients, already credited in `memory_compiler`;
- Galois closures (Ganter–Wille);
- three-valued semantics;
- capability and delegation systems (SPKI/SDSI, macaroons, UCAN);
- XACML's Permit, Deny, NotApplicable and Indeterminate. NotApplicable and Indeterminate are close to UNRESOLVED, but they name no one.

## Limits

- **Scale.** `reacquire` searches exhaustively, which is practical up to about 18 candidate questions. `certify` runs one rewrite and one profile per history in the family.
- **Text extraction.** The kernel does not read text. Turning a transcript into events is the application's job or an extractor's. An extractor can miss an event or misattribute one; A1 is where that happens.
- **Coverage.** Only listed actions and listed futures are protected.
