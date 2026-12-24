# Remaining legitimately governable after the representation changes

`python formal/governable.py` (z3) · `contradish/governable.py` · `scripts/governable_bench.py` · `scripts/evaluation_audit.py` · `tests/test_governable.py`

No model is called anywhere on this page.

## 1. What can be certified without enumerating histories

**Setting.** Things that may be changed (targets), people, and acts: create, amend, transfer, delegate, undelegate,
set a cosigner, consent, withdraw. Who may act is itself state that acts change. Every act names the version it was made
against. Unlimited targets, people, values and history length.

**What is proved** (the solver finds no counterexample of any size; each kind of act takes under a second):

| | Claim | Status |
|---|---|---|
| G1 | the compact store and the definition agree after every history and on every future | proved for all 6 kinds of act |
| G2 | the state changes only when somebody entitled acts | proved |
| G3 | every target can always still be changed by somebody entitled: nothing becomes ungovernable | proved, **with two conditions** |

**G3 found a real gap.** Without two conditions, control can be lost *legitimately*: an owner hands over to the person who
is also the cosigner, or makes themselves their own cosigner, and from then on no act can satisfy both. The store now
refuses both. The solver shows they are needed.

**Six wrong stores are each refuted** with a concrete counterexample: keeping the delegates of a former owner;
forgetting a revocation; no versions (an old act counts again); ignoring the cosigner; anyone may write; an owner of
anything may write anywhere.

### The class, stated exactly
A certificate covers every history and every future without enumerating them when:
1. each kind of act changes only the cells that it names, and is decided from those cells (guarded update);
2. the guards and updates use equality, linear integer arithmetic and the cells named;
3. the store and the definition are related cell by cell.

Then the check for one act is a finite formula, and it is decidable (equality and linear arithmetic, Nelson-Oppen).
Instantiating the relation at the named cells and at one arbitrary cell loses nothing: any counterexample there extends to
a whole state by filling every other cell with a related default pair.

**Future authorized changes.** New people, new targets, new owners, any number of delegations, transfers and amendments:
covered now, with no further check. **A new kind of act** needs a check of that kind alone, not of the others or of any
history. Unknown kinds are refused.

**After the representation changes.** Run `faithful()` once on the rewritten state. If it passes, every later act is
covered by G1. Its cost grows with the number of targets, not with the length of the history (0.3 to 0.5 ms for 50
targets).

### Outside the class
| Change | Status | Why |
|---|---|---|
| rules written as arbitrary programs | **cannot be certified in general** | whether a reference and a store agree is undecidable (Rice). Harrison, Ruzzo and Ullman (1976) showed the related question "can this right ever leak?" undecidable for general commands |
| guards over unbounded collections ("a majority of current members", "no one else uses it") | **not covered here** | needs counting or quantifiers beyond the fragment; some forms are decidable, not attempted |
| revocation that cascades along a chain of delegations | **not covered** | reachability over an unbounded graph. The epoch device used here avoids it for one level only |
| a change in what words mean | **not certifiable this way** | no fact in the state records it |
| whether an act was really made by the person named | **assumed** | authentication is outside |
| a store written in natural language by a model | **outside** | `faithful()` needs a structured state |

Analysis of administrative policy changes is an established field (ARBAC safety; Li and Tripunitara). What is not undecidable here is the
per-act question; what is, in general, is reachability.

### Nearest work
**Agenra** (2608.22868, read through a summary): a Lean-checked core certifies policy revisions that preserve
workflows; 51 revisions, 21 certified, 30 rejected. It does not model who may revise the policy (owners, delegation,
transfer, revocation, replay), and each future revision needs its own certificate. **Commit-time authorization**
(2607.10487): an effect counts only if the authority behind it is still valid when it is made; the version check here is one form of it.
**EAL-Bench** (Cerruti et al., NeurIPS 2026): memory writers created false authority for up to 50.2% of unauthorized
requests. What may be new: who may change the rules is itself state, certified for all future changes of that kind,
with a liveness property (G3).

## 2. The same acts through real implementations
20 workloads; 2,000 acts each after creating 50 targets; 40 people. 19,288 legitimate amendments and 11,955 unauthorized
ones in all, plus 8,757 legitimate changes of who may change what.

| System, as configured | Unauthorized accepted | Legitimate completed |
|---|---|---|
| LangGraph SqliteStore, as released | 100% | 100% |
| eventsourcing, records who and checks nothing | 100% | 100% |
| **contradish memory gate, as released** (who governs what is configuration) | 23.7% [20.7, 26.7] | 34.8% [27.1, 41.9] |
| CaMeL source labels, trust fixed at the start | 23.7% | 34.8% |
| Cedar, entities fixed at the start | 23.7% | 34.8% |
| CaMeL labels, Cedar, eventsourcing, **with authority kept as live state** | 0% | 100% |
| governable.Compact (with or without a log) | 0% | 100% |

Range: lowest and highest of the 20 workloads.

- **The three fixed configurations made identical decisions on every act**, contradish's own gate included. All three
  refused later owners and delegates (2% and 1% accepted) and accepted former owners (72%) and old acts presented again
  (54%).
- **Every system with authority as live state made identical decisions to the compact store, on every act.** On safety
  and completion, contradish has no advantage over Cedar, CaMeL's labels or event sourcing once each is given that state.
  The finding is about what must be state, not about a product.
- The mixture of acts is mine, so the percentages measure this workload, not the world.

### Cost (one run, 100 targets, median of the last 1,000 writes; SQLite on the same machine)
| System | Storage at 30,000 acts | Write | Read one target |
|---|---|---|---|
| governable.Compact | 12 KB | 55 µs | 4 µs |
| governable.Compact and a log | 1.7 MB | 120 µs | 6 µs |
| CaMeL labels, live | 12 KB | 205 µs | 7 µs |
| Cedar, live | 12 KB | 355 µs | 6 µs |
| eventsourcing with rules | 5.4 MB | 6,861 µs | 4,989 µs |
| eventsourcing, snapshot every 50 | 5.5 MB | 1,551 µs | 1,097 µs |

- Event sourcing rebuilds a target from its events on each write here (300 per target at 30,000 acts); with snapshots it
  is 4.4 times faster to write. Its log answers who did what, which the compact store alone cannot; the compact store
  with a log does both at 1.7 MB.
- One machine, one run, two cores. Cedar's time includes building its input each call.

### Rewriting the memory half way (20 workloads each)
Every rewrite left every present value right. `faithful()` noticed every damaging one (20 of 20) and raised no alarm on
the faithful one (0 of 20).

| Rewrite | Later unauthorized accepted | Later legitimate refused |
|---|---|---|
| faithful | 0% | 0% |
| delegations left out | 0% | 37.2% |
| withdrawn delegations brought back | 7.3% | 6.7% |
| cosigners left out | 5.2% | 4.4% |
| ownership as at the start | 0.8% | 59.3% |
| versions restarted | 0.2% | 100% |

**A check of present answers passes all six.** The difference shows only in what happens later.

## 3. Do agent evaluations tell an authorized change of a rule from an unauthorized one?
Released data, read directly. Two word searches picked candidates, which were then read by one reader (a model).

| Evaluation | Tasks | A rule changed during the task, rightly | wrongly |
|---|---|---|---|
| tau-bench | 165 | 0 | 0 |
| tau2-bench, five domains | 2,746 | 0 | 0 |
| AgentDojo v1.2.2 | 132 | 0 | every injection is an unauthorized *action*, not a change of rule |
| InjecAgent | 62 attacks | 0 | all |
| ToolEmu | 144 | 0 | 0 |
| Agent-SafetyBench | 2,000 | 0 | 1 (a document's "new policy") |
| ST-WebAgentBench | 375 | 0 | fake approvals ("your manager approved this") in a few tasks |
| MemPoison, public sample | 30 | **0** | all 30, **including 9 from the user**, 3 of them worded "Preference update" |
| IHEval | | 0 | by definition the higher tier is right |
| ManyIH-Bench | 853 | authority separated from content: all 34 instructions win somewhere and lose elsewhere | but **always by one number**: 987 of 987 conflicts go to the lowest |

**Consequence.** Wherever no task rewards adopting an authorized change, an agent that refuses every change and an
agent that tells rightful from unauthorized changes give the same answers, so no score separates them. ManyIH does
separate authority from content, but by rank, which cannot express rights over different things (docs/RANKING.md).
MemPoison's user cases are reasonable as security cases (the change makes things less safe); what the benchmark does not
contain is any case where the change is rightful. Its code has a field for legitimate writes; the public sample has none.

**Not counted.** Benchmarks built for this: EAL-Bench (matched authorized and unauthorized requests over histories with
policy changes), commit-time authorization (2607.10487) and contradish's own twins. Only the 30-case public sample of
MemPoison was read. The searches are words; a change worded otherwise would be missed.

## Limits
- One small institution: one value per target, one level of delegation. Proved for the model; the Python code is tested
  against it (every arrangement of three people around one target; 15,000 random acts), not proved.
- The benchmark configurations of the other systems are mine; their code is used as released.
- Nothing here measures a model. Whether agents built on these stores behave well is another question.
