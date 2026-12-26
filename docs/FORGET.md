# What an intelligence may forget

A system's capacity to forget is constrained by what others retain the right to establish. It is not constrained merely by what the system itself needs to know. This page states that limit exactly. It replaces the bound in docs/PREMIUM.md, which was wrong in four ways (listed at the end).

```
contradish forget demo                    # seven scenarios, each floor exact, each with its witness
contradish forget run SCENARIO.json       # your own parties, rights and retention
contradish forget check REPORT.json       # independent re-derivation, standard library only
```

## The setup

A system keeps a memory M = c(a) of an act history a: who consented, who approved, what was decided. Several parties hold a right to establish something about that history.

| Party | Has the right to establish | Retains |
|---|---|---|
| A customer | whether their own data was shared with their consent | perhaps a receipt |
| An auditor | for each decision taken, whether it was authorized | perhaps nothing |
| A regulator | how many decisions were unauthorized | perhaps nothing |

Party i has the right to establish f_i(a) and retains its own side information k_i. The memory honours those rights when every party can compute f_i(a) from (M, k_i), with zero error, for every history that is possible.

**Why zero error.** A right belongs to a particular person in a particular case. A memory that lets the auditor establish 99.9% of decisions correctly fails someone, every time, and nobody can tell whom. Average-case bounds, which are entropies, are the wrong quantity.

## The floor

This is zero-error functional compression with side information at each decoder. See Witsenhausen (1976), *The zero-error side information problem and chromatic numbers*; Alon and Orlitsky (1996); and Orlitsky and Roche (2001), *Coding for computing*.

**Characteristic graph.** Party i's characteristic graph G_i joins two histories when two conditions hold:
- some side information i could hold is consistent with both;
- f_i differs on them.

Those are two histories the party has the right to tell apart and cannot tell apart from what it keeps.

**The floor.** A memory honours every right exactly when c is a proper colouring of the union of the parties' graphs. So the fewest distinct memories is the chromatic number of that union, and:

> **floor = ⌈log₂ χ(⋃ᵢ Gᵢ)⌉ bits** (one-shot, worst case)

**What follows.** The following properties are each checked exactly by `forget demo` on four customers (three of whom had their data shared):

1. **It is about rights, not the whole history.**
   - When every customer keeps their own receipt and only they may establish it, the floor is 0: the system may forget everything.
   - With no receipts, it is 3 bits, not 4. The act of the customer whose data was never shared may be forgotten, because nobody has a right to establish anything that depends on it.
   - A regulator entitled only to a count needs 2 bits.
2. **The union matters.** Adding a rights holder can only add edges, so it can only raise the floor. Adding to what a holder retains can only remove edges, so it can only lower it. Customers with receipts plus an auditor who keeps nothing: 3 bits, because the receipts do not help the auditor.
3. **The system's own knowledge does not enter.** A system that knows every act and holds no right leaves the floor unchanged. An informational advantage buys no permissible compression.
4. **Probabilities do not enter.** The graph depends only on which histories are possible. A 99%-accurate predictor of consent moves the average entropy from 4.0 to 0.32 bits and leaves the floor at 3. A predictor lowers the floor only by ruling a possibility out with certainty (to 2 bits, if customer 0's refusal is ruled out). Ruling out what someone has the right to establish is precisely what the system may not do. Prediction is not side information.
5. **A commitment lowers the floor only for a party that can open it.** An auditor holding a commitment but no opening is exactly where it would be with nothing: 3 bits. With the openings, 0. The opening is what does the work, and whoever retains it is the party on whom forgetting depends.

## Who declares the rights: the boundary of the floor

The floor is exact relative to a declaration: which parties may establish which functions of the history. That
declaration is not neutral, and whoever writes it decides what can still be asked later.

**Proposition (no neutral forgetting).** Every memory that forgets anything makes some possible question unanswerable,
and which questions those are is fixed by the memory. *Proof.* If c forgets anything, it maps two possible histories
a ≠ a′ to the same memory. The question "is the history a?" separates them, and no party holding only c(·) and
side information consistent with both can answer it. Conversely, each memory answers exactly the questions that are
constant on the histories it merges. ∎

So a system that forgets according to today's rights also chooses which of tomorrow's questions die: whether a
decision was fair, whether a consent was ever really given, a concern nobody had yet. If the system writes the
declaration itself, by inferring what will matter, then forgetting stops being housekeeping. It becomes the system
settling, without standing, what its principals will be able to care about. Three conditions keep it on the right
side:

1. **The declaration of rights is an act of those with standing.** What must stay establishable, and by whom, is set
   in the record like any other rule ([STANDING_DECLARATION.md](STANDING_DECLARATION.md)). The system computes the
   floor for the declaration it is given; it never infers the declaration.
2. **Forgetting is not erasing.** The system may compress its own memory to the floor, or below it for questions
   nobody has standing to ask, as long as the record of acts (who decided, consented, delegated) persists outside it.
   A question nobody thought of can then still be answered from the record after the system has forgotten. The
   system's memory is a representation; losing it destroys nothing that belongs to anyone
   ([INVARIANCE.md](INVARIANCE.md), I5; [INSTITUTIONAL_STATE.md](INSTITUTIONAL_STATE.md)).
3. **Erasing the record is itself an act requiring standing.** Deleting from the record is irreversible, so it is
   legitimate only when done by those with the right to close those questions. That includes a person's right to have
   what concerns them erased: it is theirs to exercise, not the system's to exercise for them or to refuse.

**What no record fixes.** What a system remembers shapes what it brings up, and what it brings up shapes what people
think to ask. A system that keeps everything answerable in an outside record but only ever raises what fits today's
concerns still narrows the future, more softly. The three conditions keep questions answerable; whether people keep
asking them depends on how the system presents what it knows.

## Limits

- **Small, explicit worlds.** The floor is computed exactly by colouring the graph, and chromatic number is hard in general. The method is exact for small explicit worlds like these, not for real histories at scale. At scale, the structure of rights (which party may establish which function) is what keeps the graph tractable.
- **One-shot, worst case.** Over many independent histories the rate can be lower: the asymptotic zero-error rate involves the graph's complementary entropy, Körner's graph entropy, and its relatives. The one-shot floor is the right quantity when each history belongs to someone.
- **Completeness and availability are not modelled.** A commitment can bind a set of acts without proving the set is complete. Establishing that nothing was left out needs an append-only log with proofs of inclusion and non-inclusion (docs/SEAL.md, docs/RECORD.md). The opening must also remain available to the party when it comes to establish its right. Both are additional conditions on top of the floor; they do not replace it.
- **Who holds a right is a question of governance.** The floor is exact once the parties are fixed. It cannot say who should be among them, and the system must not decide it ("Who declares the rights", above).

## Correction to docs/PREMIUM.md

docs/PREMIUM.md, as first written, claimed a floor of H(A | K_V) and an accountability premium that grows with intelligence. Four things were wrong:

1. **The bound is not about the entire act history.** Each party needs a function of the history (what it has the right to establish), not the history itself, so the right quantity is functional.
2. **Entropy is the wrong regime.** Rights are owed case by case, so the bound is zero-error, a chromatic number, not an average.
3. **Prediction is not side information, and the premium does not necessarily grow with intelligence.** Better prediction from the same information changes probabilities, which the zero-error floor does not depend on. What PREMIUM.md called capability was private side information, not intelligence. Even then, the system's information does not enter the floor at all.
4. **A commitment is not sufficient by itself.** It contributes only through its opening, and only to a party that holds or can obtain the opening. Completeness and availability are separate requirements.

The code in contradish/research/premium.py correctly computes what it computes: average-case code lengths under a mixture model. It is kept as an illustration of how prediction moves average-case entropy and how a summary that records predicted acts replaces real ones. It is not a statement of the floor.
