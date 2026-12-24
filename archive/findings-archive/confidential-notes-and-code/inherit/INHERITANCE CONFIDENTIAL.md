# What a successor can inherit of a discoverer's capacity

Confidential. Offline, with no model calls and no paid calls. 23 December 2026. Code: `inherit/inherit.py` and `inherit/exps.py`. Results: `inherit/results/`.

**The answer in one paragraph.** Each of the five questions, in this testbed, reduces to established results:
- search cost under a prior (algorithmic information theory, Einstellung);
- exploration against exploitation in budget allocation;
- causal against observational access (shortcut learning);
- the cost of checking certificates (proof-carrying code, teaching sets).

A successor can be given generative capacity without redoing or depending on its predecessor's discovery, but only through three things:
- methods (the hypothesis types and how to search them);
- a meta-capacity to search types it lacks, with compute reserved for that search;
- certificates cheap enough to check every inherited item.

Finished abstractions speed up the old and slow down the new. What inherited items cost grows with how much is inherited, unless budget is set aside. I find no result here that established work does not already explain. The contribution, if any, is the separation of the six kinds of inheritance as testable objects, and the measurements below.

## 1. The testbed

**States.** States are x ∈ Z₃⁸. A task's outcome is one hidden concept, or the XOR of two.

**Concept types.** The grammar has four types, in this order:

| Type | Concept |
|---|---|
| eq | x_j = v |
| sum2 | x_i + x_j = v |
| and2 | x_i = v and x_j = w |
| sum3 | x_i + x_j + x_l = v |

There are 528 concepts in all.

**The learner.**
- It queries outcomes at states it chooses, in batches of 16.
- It searches hypotheses in an order set by its prior: inherited whole conclusions first, then inherited concepts, then its own types.
- With a verification procedure, it accepts a hypothesis only after it predicts a fresh batch.
- With meta-capacity, when its own types are exhausted, it searches a grammar type it lacks.

**Budgets.** Every recipient has the same budgets per task: Q = 160 queries and E = 60,000 hypothesis evaluations. No recipient may query its predecessor.

**The six kinds of inheritance, kept apart:**
- **evidence:** the predecessor's query logs;
- **conclusions:** the whole hypotheses it accepted;
- **concepts:** its library, the union of their concepts;
- **methods:** its types, in its order;
- **verification:** its acceptance test, plus a certificate for each concept (a background state with the outcomes as the concept's first attribute takes each value);
- **meta:** the capacity to search a type it lacks.

**Genuinely new tasks and changes of representation:**
- a type the predecessor never had (and2, later sum3);
- the predecessor's own tasks seen through a permutation of attributes with relabelled values;
- the same tasks seen through a shear z = Mx over Z₃, which turns some value concepts into sums of coordinates.

**Limitations of the testbed.**
- The learner enumerates hypotheses in a fixed order. A learner with a learned search policy would change the cost figures, though the direction of the effects below follows from the order alone.
- Tasks are noiseless.
- The grammar is small and known to the meta-search. Meta-capacity here means searching types that already exist in a fixed grammar. It does not mean inventing a grammar.

## 2. Finished abstractions accelerate on the old and constrain on the new [E1, 96 tasks per cell]

Success rate, with mean hypothesis evaluations in brackets:

| Recipient | Repeat | Shares a concept | New, same family | New type (and2) | Shear |
|---|---|---|---|---|---|
| nothing (eq + meta) | 1.00 (1,660) | 0.99 (3,189) | 1.00 (1,113) | **0.90** (23,078) | 0.59 |
| nothing, full grammar | 1.00 (1,907) | 0.99 (4,166) | 1.00 (1,461) | 0.46 (33,515) | **0.67** |
| conclusions only, exclusive | 1.00 (**6**) | 0.03 | 0.06 | 0.00 | 0.42 |
| conclusions + eq + meta | 1.00 (6) | 0.99 (2,620) | 1.00 (1,197) | 0.84 | 0.62 |
| concepts, exclusive | 1.00 (47) | 0.20 | 0.15 | 0.00 | 0.43 |
| concepts mixed with eq + meta | 1.00 (99) | 0.99 (1,718) | 1.00 (1,237) | 0.86 | 0.65 |
| methods (creator's types + meta) | 1.00 (1,355) | 0.99 (3,037) | 1.00 (1,057) | 0.62 (34,558) | 0.56 |
| methods + concepts | 1.00 (137) | 0.99 (**877**) | 1.00 (1,070) | 0.62 | 0.56 |
| methods, no meta | 1.00 | 0.99 | 1.00 | **0.00** | 0.56 |

**Readings.**
- **They accelerate where the old recurs.** A whole conclusion re-solves a repeated task in 6 evaluations, against 1,660 with nothing inherited. Inherited concepts cut a task that shares one from 3,189 evaluations to 877.
- **Used as the only vocabulary, they constrain absolutely.** Exclusive conclusions or concepts solve 0 to 20% of new tasks. Mixed with a base vocabulary, they cost little: success on a new type falls from 0.90 to 0.84 to 0.86. This is the AIT mixture bound in practice. A prior that mixes the inherited library with the base vocabulary at weight w pays at most a factor of 1/w over the base search. A prior that replaces the base vocabulary can make new concepts unreachable.
- **Methods constrain too.** Inheriting more types (eq and sum2) lowered success on the new type from 0.90 to 0.62 under the same compute, because the held types are searched first. Without meta-capacity, success on the new type is 0.
- **Under a permutation with relabelled values** (`results/e1_perm_by_type.csv`):

  | Tasks | Recipient | Mean evaluations |
  |---|---|---|
  | eq+eq | unmapped library | 589 |
  | eq+eq | nothing inherited | 158 |
  | eq+eq | library with the mapping given | 140 |

  The unmapped library is a 3.7-fold constraint. Tasks built on sum2 leave the grammar once values are relabelled. Every recipient solves 23 to 42% of them, whatever it inherited. Only a representational change on the recipient's side could recover them, and none here has one.

## 3. Methods against knowledge [E1, E4]

**Reproducing the discovery.** A recipient given only the evidence reproduced the predecessor's discovery from its logs, at 115,589 evaluations against the predecessor's own 115,641. Inheriting the evidence means paying for the discovery again.

**Methods carry further than knowledge, not more on every task.**
- On repeated and related tasks, knowledge wins, by two orders of magnitude in evaluations.
- On tasks that need a type the recipient holds but the predecessor's library does not cover, methods win.
- On a type nobody had, methods without meta-capacity fail outright.

**Across generations (E4, 6 seeds, 8 generations).** Types arrive on a schedule: eq, eq, sum2, sum2, and2, and2, sum3, sum3. In each generation the learner is probed in isolation on fresh tasks of every type. Mean over generations:

| Regime | Own tasks | Probe: and2 | Probe: sum3 (never scheduled before generation 6) |
|---|---|---|---|
| nothing (every generation from eq + meta) | **0.86** | **0.90** | 0.56 |
| solutions only (conclusions, exclusive) | 0.14 | 0.00 | 0.00 |
| concepts, no meta | 0.25 | 0.00 | 0.00 |
| methods, no meta | 0.25 | 0.00 | 0.00 |
| concepts + meta | 0.82 | 0.84 | 0.38 |
| methods + meta | 0.68 | 0.75 | 0.13 |
| methods + concepts + meta | 0.69 | 0.73 | 0.15 |
| methods + meta, new types searched beside eq | 0.69 | 0.79 | 0.38 |
| methods + meta, beside eq, half the budget reserved | 0.76 | 0.56 | **0.79** |

## 4. Accumulated discovery capacity, not just accumulated solutions [E4]

**Solutions alone do not accumulate capacity.**
- Accumulated solutions never carry beyond what was solved.
- Accumulated concepts or methods without meta-capacity freeze at generation 0's vocabulary.

**Capacity accumulates when three things are inherited together:**
- methods;
- meta-capacity;
- a reserved share of compute for searching types not yet held.

Only that regime beat starting from nothing on a type no generation had seen (0.79 against 0.56). It paid for that elsewhere: on and2, which it held but searched with half the budget, it scored 0.56 against 0.90.

**No regime dominates.** This is the exploration–exploitation trade-off in how compute is allocated. It is the same trade-off cumulative cultural evolution describes as innovation against faithful transmission: the ratchet needs both ([Tennie, Call and Tomasello 2009](https://doi.org/10.1098/rstb.2009.0052) (not read in full)).

**What fails.** Without the reserve, inherited breadth used up the budget before any new type was searched. Probe success on sum3 fell to 0 from generation 2 onward. More inherited method meant less independent discovery capacity. This is the Einstellung effect ([Luchins 1942](https://doi.org/10.1037/h0093502) (not read in full)) in computational form, and the reason library learners weight and prune their libraries ([Ellis et al. 2021](https://doi.org/10.1145/3453483.3454080) (not read in full)).

## 5. Recipients can find limitations their creators never found [E3, 8 seeds, 96 accepted conclusions]

**Setup.** The predecessor saw only observational states, in which attribute 5 copies attribute 6. It accepted proxies (concepts on 5) for the causal concepts (on 6). Its own acceptance test used the same kind of states and passed every proxy.

| Who checks | Defects found (of 96) | False alarms |
|---|---|---|
| the predecessor itself | 0 | 0 |
| a recipient with the same observational access | 0 | 0 |
| a recipient given only the conclusions, untested | 0 | 0 |
| a recipient able to intervene | **96** | 0 |

**Why the recipient succeeds.** The recipient finds what its creator could not because it has different access (interventions), not because it inherited anything. A recipient with the same access and the same evidence finds nothing. The limitations a successor can find are bounded by its own access, and inheritance adds nothing to that bound. This is shortcut learning ([Geirhos et al. 2020](https://doi.org/10.1038/s42256-020-00257-z) (not read in full)) and the observational against interventional distinction. With different questions in place of different access, the same holds: compare the y₂ result in the discovery note.

## 6. The capacity to challenge grows with the capacity to use only if checks are cheap [E5, 6 seeds, 8 generations]

**Setup.**
- Each concept passed on is corrupted in transmission with probability 0.3.
- Each generation has the same audit budget: 64 outcome queries against old tasks. The world keeps old tasks queryable; the predecessor is not consulted.
- The library grows by about 12 concepts a generation.

| Mode | Cost per check | Defect share at generation 7 | Unchecked backlog at generation 7 | Sensitivity of a check |
|---|---|---|---|---|
| opaque, trusted (no task, no reason) | not checkable | 0.30 | 98.5 | — |
| full check of the conclusion | 8 queries | 0.16 | 41.0 | 1.00 (103 of 103) |
| certificate check | 3 queries | **0.06** | **12.5** | 1.00 (142 of 142) |

**Readings.**
- Use capacity was the same in all three modes: every generation solved every own task.
- Challenge capacity kept pace only with certificates. At 3 queries a check, 21 checks fit the budget, more than the inflow of about 12, so the backlog stayed at one generation's additions.
- At 8 queries, 8 checks fit. The backlog grew linearly and a sixth of the library stayed defective.
- Opaque inheritance cannot be challenged at all.

**The condition.** Challenge grows with use exactly when check cost × inflow ≤ audit budget. This is Prop. 3 of the developing-correction note (challenge cost) and proof-carrying code ([Necula 1997](https://doi.org/10.1145/263699.263712) (not read in full)).

**Teaching dimension.** The certificate is a teaching set in the sense of teaching dimension ([Goldman and Kearns 1995](https://doi.org/10.1006/jcss.1995.1003) (not read in full); [Zhu 2015](https://doi.org/10.1609/aaai.v29i1.9761) (not read in full)). It lets a recipient re-derive the conclusion without trusting the teacher, but only if the recipient's own hypothesis space contains the concept. That is why the methods must travel too.

## 7. Comparisons and reductions

| Field | What it already says | What these experiments add |
|---|---|---|
| Cumulative cultural evolution (Tennie et al. 2009) | the ratchet: faithful transmission plus innovation; loss without innovation | measured with methods, concepts and conclusions separated; innovation needs reserved compute |
| Knowledge distillation ([Hinton, Vinyals and Dean 2015](https://arxiv.org/abs/1503.02531) (not read in full)) | a student matches the teacher on the teacher's distribution | conclusions-only inheritance is distillation: it is perfect on repeats and fails on new types (0.00) |
| Program synthesis and library learning (DreamCoder, Ellis et al. 2021) | libraries speed up search on related tasks; they must be weighted and pruned | exclusive libraries constrain absolutely; mixed ones constrain mildly; unmapped ones cost 3.7× after re-encoding |
| Meta-learning ([Finn, Abbeel and Levine 2017](https://arxiv.org/abs/1703.03400) (not read in full)) | learn the learning procedure | "methods" inheritance is meta-learned search order; without meta-capacity it cannot reach new types |
| Teaching dimension (Goldman and Kearns 1995; Zhu 2015) | the fewest examples that identify a concept in a known class | certificates are teaching sets; they make challenge cheap but require the class |
| Algorithmic information theory ([Li and Vitányi 2019](https://doi.org/10.1007/978-3-030-11298-1) (not read in full)) | invariance up to a constant; mixture priors pay at most −log w | mixed libraries behave as the bound says; replacing the reference machine can make concepts unreachable |
| Proof theory ([Boolos 1987](https://doi.org/10.1007/BF00250612) (not read in full); [Statman 1979](https://doi.org/10.2307/2042682) (not read in full)) | lemmas (cuts) can shorten proofs enormously; inherited lemmas without proofs are trusted, not checked | conclusions are lemmas; certificates are their checkable proofs; the cost of checking decides whether challenge keeps pace |
| Interpretability ([Olah et al. 2020](https://doi.org/10.23915/distill.00024.001) (not read in full)) | transferring a model's internal features to an overseer | an inherited feature can be a proxy invisible to anyone with the creator's access (E3) |

## 8. Counterexamples and limits found

- **"Methods are worth more than knowledge" is false as stated.** On repeated and related tasks, knowledge is two orders of magnitude cheaper (Section 2). Methods are worth more only on tasks outside the inherited knowledge.
- **"Accumulated methods accumulate discovery capacity" is false without a reserve.** Inherited breadth lowered capacity on the new type from 0.56 to 0.13 (Section 3).
- **"Recipients find what creators missed" holds only with different access or different questions** (Section 5).
- **"Transfer without dependence" holds only for what can be certified within the recipient's own hypothesis space.** A concept the recipient cannot represent (a relabelled sum) is neither usable nor checkable by it (Section 2).

## 9. What would test this beyond a toy

These experiments are not yet run at scale, and they would not need paid calls:
- a learned search policy in place of fixed-order enumeration;
- noisy outcomes;
- a grammar the meta-search must extend instead of enumerate, as in DreamCoder's abstraction sleep;
- real program-synthesis benchmarks.

Sources: every DOI is linked inline and was checked against Crossref in this session; the two arXiv records (1503.02531, 1703.03400) were resolved through arXiv. None was read in full. A DOI I tried for Kirby, Cornish and Smith 2008 did not resolve, and an attempt to resolve Henrich 2004 did not finish, so I left both out.
