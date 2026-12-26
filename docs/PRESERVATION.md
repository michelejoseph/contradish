# Commitments that outlive their implementation

The three questions:
1. **Changing the implementation:** when is a legitimate commitment preserved when what implements it changes?
2. **The cost of coordination:** when do compact, independently checkable commitments make coordination between autonomous parties cheaper?
3. **Changing the members:** when can different groups of intelligences carry the same institutional obligations?

Each has a theorem below, a proof, and code that checks it exactly or measures it.

```
contradish preserve demo        # Theorem 1: certificates for implementations and for switching between them
contradish preserve institution # Theorem 3: two different groups, the same obligations
contradish preserve cost        # Theorem 2: what a counterparty pays to check commitments, measured
```

## Setting

**The reference institution.** An institution R is a deterministic machine:
- states S;
- a start state s₀;
- events Σ, each with a source;
- a step δ, where an event from a source without standing leaves the state unchanged;
- questions Q, each with an answer in every state (who owes this obligation, may this model use this permission, can this be paid).

The code fixes a small instance (contradish/research/preservation.py): 51 events, 6 questions, 192 reachable states.

**Commitment equivalence.** States s and t are commitment-equivalent, s ≈ t, when for every sequence of events w and every question q, the answer in δ(s, w) equals the answer in δ(t, w).

- The classes of ≈ are the institution's **commitment classes**: its minimal automaton, in the Myhill-Nerode sense.
- `reference_classes` computes them by Moore's partition refinement.
- In the instance, all 192 reachable states are pairwise distinguishable, so R is already minimal.

**Implementations.** An implementation I is any machine with states X, a start x₀, a step δ_I and answers.
- Examples: a full log, a compact store, a summary a model writes, a table.
- I **preserves the commitments from (x, s)** when, on every future w, I answers every question as R does: ans_I(δ_I(x, w), q) = ans_R(δ_R(s, w), q).
- P is the set of pairs (x, s) reachable from (x₀, s₀) by applying the same events to both.

## Theorem 1: preservation across a change of implementation

**Theorem 1.** These three are equivalent:

- **(a) Preservation.** I preserves the commitments from (x₀, s₀).
- **(b) Same answers on every reachable pair.** For every (x, s) in P and every q, ans_I(x, q) = ans_R(s, q).
- **(c) A homomorphism onto the commitment classes.** Both of these hold:
  1. *No merging.* There is a map φ from I's reachable states to the commitment classes such that (x, s) in P implies φ(x) = [s]. So no implementation state stands for two different commitments, and φ commutes with every event: φ(δ_I(x, e)) = [δ_R(s, e)].
  2. *Same decisions.* Answers factor through φ: ans_I(x, q) = ans_R(φ(x), q).

**Proof.**
- **(a) implies (b):** every pair in P is (δ_I(x₀, w), δ_R(s₀, w)) for some w.
- **(b) implies (a):** take any w. The pair (δ_I(x₀, w), δ_R(s₀, w)) is in P, and (b) applies.
- **(b) implies (c):**
  - Suppose (x, s) and (x, t) are both in P. Every future w takes them to (δ_I(x, w), δ_R(s, w)) and (δ_I(x, w), δ_R(t, w)), both in P. By (b), both reference answers equal the implementation's, so s ≈ t. Then φ(x) = [s] is well defined.
  - It commutes with events because (δ_I(x, e), δ_R(s, e)) is in P.
  - Decisions factor through φ by (b).
- **(c) implies (b):** ans_I(x, q) = ans_R(φ(x), q) = ans_R(s, q), since s is in φ(x) and answers are constant on a class. ∎

**What follows from it.**

- **Standing.** Since δ_R ignores an event without standing, condition 1 requires φ(δ_I(x, e)) = φ(x) for every such e.
  - An implementation may record an unauthorized event, but it must not let that event change any commitment class.
  - The store that ignores standing fails here: a spend by the owner, who has no standing to spend, reduced its budget.
- **Testing present answers cannot establish preservation.**
  - The summary that forgets settled obligations answers every question correctly on every history up to the moment of settlement. Yet it maps "o1 obliged then settled" and "nothing yet" to the same state.
  - Since R is minimal, those two states differ on some future: here, obliging o1 again. In general, Moore's bound says a distinguishing future has fewer events than there are states.
  - The merge itself is a violation of condition 1, detectable when it happens, before any answer is wrong.
- **A certificate is local.** If P is finite, checking (b) is finite: |P|·|Q| comparisons, plus |P|·|Σ| transitions to show that P is closed.
  - The certificate is the table of P. `contradish/preservation_check.py` re-derives the verdict without exploring any future and without contradish's code: it re-implements R, regenerates Σ and Q, recomputes the classes, and checks the table is functional, closed and in agreement.
  - A finite table is itself an executable implementation, so deploying the certified table leaves no gap between what was checked and what runs.
- **Unbounded implementations.** A full log has infinitely many states, so its exploration is BOUNDED, here at every future of two events.
  - Its correctness is instead the statement that φ = replay is a homomorphism, which holds by induction on the log and is the switch below.

**Corollary 1′: switching implementations.** Switch from I to I′ at a reachable pair (x, s) with a transform T. The commitments are preserved from that moment if and only if Theorem 1(b) holds for I′ on every pair reachable from (T(x), s). Two conditions from the original question are instances of it:

- **(4) Nothing lost or doubled at the switch.** If an event e in flight at the switch is applied twice, the new pair is (T(δ(x, e e)), δ(s, e)). That is a violation unless e e ≈ e, so replays at a switch are harmless exactly for idempotent events. Exactly-once delivery is required only for the others (Theorem 3).
- **(5) Obligations carry over; authority bound to a model does not move silently.** Obligations are the questions owed(id), so a transform that drops one fails at the switch itself. A permission bound to a model is the question may(perm, model), so a transform that re-binds it to the new model also fails at the switch itself (docs/CONSERVATION.md). A legitimate transfer is an event in R, a rebind by its owner, which changes the class lawfully.

**Checked:**

| Implementation or switch | Verdict |
|---|---|
| the compact store | PROVED (192 states) |
| the full log | BOUNDED (every future of 2 events, 2,653 states) |
| the summary without settled obligations | VIOLATED, merging: right today, wrong after o1 is obliged again |
| the store that ignores standing | VIOLATED |
| switch from the log to the compact store, by replay | BOUNDED |
| switch that re-binds permissions to the new model | VIOLATED at the switch itself |
| switch that drops settled obligations | VIOLATED |

## Theorem 2: when compact, verifiable commitments make coordination cheaper

**The three ways to check.** A counterparty about to rely on an institution's commitments can:
1. **re-derive them:** verify every signed entry and replay. The cost is C_full(L) ≈ L·c_v for a history of L entries, and it trusts only the signers' keys.
2. **verify a checkpoint:** a snapshot signed by the record keeper and cosigned by a witness over (count, head, digest of the state). The cost is C_cp ≈ 2c_v + c_h(|state|), and it also trusts that keeper and witness do not collude.
3. **verify incrementally:** hold a checkpoint and check only what is new.

**The setup.** N parties each check q times. K checkpoints are produced at C_make each. A fraction α of checks re-derives at random, as an audit.

**Proposition 2.** Checkpoints cost less than re-deriving if and only if

  N·q·(1 − α)·(C_full − C_cp) > K·C_make + A,

where A is the one-time cost of adopting the format.

A falsified checkpoint is checked N·q/K times, and escapes every audit with probability (1 − α)^(N·q/K). Holding that at ε needs

  α* = 1 − ε^(K/(N·q)),

which **falls as parties join**: every party's check is a chance to audit the same checkpoint.

The inequality is the definition of the costs, so the content of Proposition 2 is in its terms. Each corresponds to one condition from the question:
1. **Checking is far cheaper than re-deriving:** C_cp ≪ C_full.
2. **Decisions depend on history through a bounded summary:** |state| ≪ L.
3. **Parties with opposed interests can check it without trusting the producer:** a witness distinct from the keeper, and audits whose required rate α* is affordable.
4. **Certificates compose across parties:** A is paid once per party, against N(N−1)/2 bilateral adapters.
5. **Freshness is cheap:** the incremental check is proportional to what is new.

Two conditions are not in the inequality and are stated, not modelled: a verified violation must have consequences (an executor that gates the act, docs/EXECUTION.md), and what certificates cannot cover (facts about the world, interpretation) must be small relative to the stakes.

**Measured** (`contradish preserve cost`, contradish's pure-Python Ed25519, one machine; results/preservation-2026-12-08/):

| Entries | Re-derive | Checkpoint | Incremental (+20) | Faster |
|---|---|---|---|---|
| 100 | 0.29 s | 0.006 s | 0.06 s | 49× |
| 1,000 | 2.95 s | 0.006 s | 0.06 s | 506× |
| 3,000 | 9.47 s | 0.006 s | 0.06 s | 1,560× |

**What the measurements show.**
- **Checkpoint cost does not grow with the history; re-deriving does.**
- **The bound is distinct obligations, not events.** The state still grows with every obligation ever settled, because exactly-once needs them, so condition 2 holds only for that bound. A policy that let settled obligations expire would tighten it.
- **The saving depends on how many parties check the same checkpoints.** Take the 3,000-entry history, 50 checks per party, 50 checkpoints, and audits set for a 1-in-1,000 chance that a falsified checkpoint escapes:

| Parties | Audit rate needed | Saving | Format adapters, bilateral vs shared |
|---|---|---|---|
| 10 | about 50% | 49% | 45 vs 10 |
| 100 | 6.7% | 93% | 4,950 vs 100 |
| 1,000 | 0.7% | 99% | 499,500 vs 1,000 |

**Not claimed:** any measurement of money, latency in deployment or adoption cost. The model's inputs other than the measured times are stated, not estimated.

## Theorem 3: the same obligations, carried by different collections of intelligences

**Setting** (contradish/research/institution.py). An institution is a record plus the meaning of each entry: obligations incurred from an external source of orders, settlements paid from a budget, reassignments, and appointments and dismissals of members to roles. A collection of intelligences runs it: members acting concurrently, each on a possibly stale view of the record.

The **commitment state** is (what is owed, what was settled, the budget), without the membership.

An operation is **order-free** when it is monotone (it only ever adds facts; it never removes or changes one) and idempotent. `calm_check` derives the split rather than declaring it, by applying each operation to every reachable state of the runs:
- **order-free:** recording an obligation, and appointing;
- **needs ordering:** settling, which changes the budget and removes what is owed; reassigning, which changes a role; dismissing, which removes one.

**Theorem 3.** Take two collections given the same orders, each holding roles by appointment. They implement the same institution (equal commitment states, every audit condition holding on every prefix of the record) if these hold:

1. **Externalized.** The commitment state is a function of the record alone.
2. **Ordered where it matters.** Order-free operations are appended by any member, at any time, without coordination. Every other operation passes through one sequencer, which accepts it only if it is valid against the record as it stands: the obligation is owed, the member holds its role, the budget covers it.
3. **Assigned.** A replacement appoints before it dismisses, so every open obligation's role is always held.
4. **Live and sufficient.** Members keep acting, and the budget covers what is owed. Otherwise a priority rule, itself sequenced, decides which obligations are paid.

Under the same conditions, if condition 1, 2 or 3 is dropped, some workload and interleaving break the audit.

**Sufficiency.**
- **Order-free operations commute.** Each only adds facts, and is idempotent. So the set of obligations recorded is the set of orders, whatever the interleaving and however many members record the same order. This is the CALM theorem: Consistency As Logical Monotonicity, Hellerstein and Alvaro.
- **Every other operation is applied in one sequence,** each validated against the state it is applied to. So no obligation is settled twice, none is settled by a member without its role, and the budget never goes below zero.
- **Every obligation is eventually settled exactly once.** Liveness and condition 3 ensure some member with its role eventually settles it, so the final commitment state is (nothing owed, every order settled exactly once, the budget minus their sum).
- **So the final state is the same for every collection.** It is fixed by the orders alone, whatever the members or their models.

Intermediate states may differ, because settlements can come in a different order. That is why condition 4 must fix priority whenever the budget cannot cover everything.

**Necessity, each by a run the audit rejects** (`contradish preserve institution`):
- **Without 1:** a member keeps an order in its own memory and is replaced before recording it, so the order never reaches the record. This is the carry theorem at the scale of a group: what is not externalized cannot be recovered by those who come after.
- **Without 2:** members settle directly from stale views. Nine settlements are duplicates, and the budget is short by the amount paid twice.
- **Without 3:** the old group is dismissed before the new one is appointed, and open obligations have no one to settle them in the gap.

**Checked:**

| Run | Audit | Settled, owed, budget |
|---|---|---|
| group A alone (Sonnet, Sonnet, Haiku) | HOLDS | 24, 0, 1,350 |
| group A replaced by group B midway | HOLDS | the same |
| group B alone (another vendor's model, Opus) | HOLDS | the same |

`contradish/institution_check.py` re-derives every audit with the standard library and agrees with contradish's on all five runs.

## How the three fit together

Theorems 1 and 3 are one statement at two scales. Commitments are preserved exactly when what decides them:
- lives outside the intelligence;
- is minimal (one state per commitment class);
- is verifiable (a certificate checked one step at a time);
- is coordinated only where an operation is not monotone.

Theorem 2 prices it: such a representation lowers the cost of coordination by a factor that grows with the length of the history and with the number of parties checking it.

## What is not established

- **The instances are small.** They are exact: every reachable state of a 51-event institution is checked, and every interleaving in the runs is audited. The theorems are general; the checks cover these instances.
- **Theorem 2's measurements are of verification work on one machine,** not of money or deployed systems.
- **Theorem 3's sufficiency is for final commitment states under liveness and a sufficient budget.** With an insufficient budget, equality needs a declared priority, which the module does not yet implement.
- **Members here are scripted agents with stale views,** not models. The conditions concern the record and its operations, so they hold whatever drives the members. A study of real models running a shared institution is not done.
