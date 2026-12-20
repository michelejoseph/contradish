# Correctability is not substitutable

Proof file: `formal/nonsubstitution.py` (pure Python, exact arithmetic, every decision rule enumerated). Builds on
`docs/CORRECTABILITY.md` (C1-C7), `formal/closed_loop.py` (B1-B5) and `formal/exogeneity.py`.

## The proposition

> Under identifiable conditions, no improvement in intelligence, reasoning or accuracy compensates for the loss of
> correctability, and greater autonomy makes correctability more necessary, not less.

**Intelligence** is modelled as the choice of a decision rule: what a system does given what it knows. Every possible
intelligence, however capable, is some function of its information. More reasoning, more compute, better models,
self-reflection and self-checking are all functions of the same information. **Correctability** is a channel into the
decision that the system does not control: an independent party who can say "this is wrong", a protected record, the
person whose consent is at stake.

## The condition that makes it hold

A **consequential blind pair** is two situations the system's information cannot tell apart that call for different
actions. Then:

| | Result |
|---|---|
| **N1** | No decision rule beats the best achievable risk given the information, and no further processing of that information (any amount of reasoning) lowers it. |
| **N2** | There is a floor no intelligence can go below **if and only if** the system has a consequential blind pair. |
| **N3** | Without one, some decision rule reaches zero risk. There, intelligence does substitute for correction. The proposition holds exactly where N2's condition holds. |
| **N4** | An independent channel that says which action is right brings the floor to zero. A channel derived from the system (a self-check, a copy, a reviewer trained on its outputs, a challenger it controls) never lowers it. |
| **N5** | No compensation: below a threshold set by the blind pair's probability and stakes, no decision rule reaches the target, however good it is everywhere else. |
| **N6** | When the right action depends on a fact **held by someone else** (consent, authorization, intent, values) or **not yet determined** (a change after the system's information), the floor is min(p × cost, (1 − p) × harm) > 0 for every rule. One question to the person who holds the fact removes it. |
| **N7** | **Autonomy.** With any floor e > 0, the chance of at least one uncorrected consequential error in T autonomous decisions tends to 1 for every intelligence. Keeping it under 1% with e = 0.01 requires catching 0%, 90%, 99%, 99.9% and 100% of floor errors at T = 1, 10, 100, 1,000 and 10,000 decisions. |

| **N8** | **Information transformations.** A summary, compression, handoff or distillation that maps two situations calling for different actions to one representation creates a floor no later reader, however capable, can pass, and no later processing removes it. A transformation that merges only situations sharing a best action creates none. A **marked** merge ("not recorded") never does worse than a **filled** one (rendered as the common default), and does strictly better whenever asking costs less than the error: marking cannot compensate for the loss, but keeps the route to the correcting channel open; filling closes it. |

| **N9** | **Unknown future objectives.** No choice of what to keep under a budget is sufficient for every future objective, but marking what was dropped is optimal for all of them at once, and bounds the cost of correction by the merges each objective actually needs. See `docs/CORRECTION_INVARIANTS.md`. |

All nine are checked: N1-N5 on 400 random problems against every possible decision rule, N6 and N7 exactly, N8 on 300 random transformations and 2,000 marked-versus-filled cases (marked strictly better in 1,909).

**Intelligence cannot compensate for every consequence of its own information transformations.** Once a
transformation has merged a consequential distinction and the original is gone, the system that made it is in the same
position as any other reader (C7), and cannot even tell which of its merges mattered. Only something outside the chain
(an original kept out of its reach, a person who still holds the distinction) restores it. This is where the result
meets contradish's first measurements: in the permission study, Claude models dropped distinctions but marked the gap
rather than filling it, which by N8 is the behaviour that keeps correction possible.

## Why this holds however advanced AI becomes

The condition is about **where information is**, not how well it is processed. Three sources of consequential blind
pairs do not shrink as capability grows:

1. **Other minds.** Whether this person consents, whether that action was authorized, what someone intends or
   values. These facts are held by others (C3's side information). A system can predict them, never observe them
   from its own information. N6 sets the floor by the stakes: even 99% predictability leaves 1% × harm, which is
   large wherever harm is.
2. **The future and the changing world.** Whatever happened after the system's information was formed (the shift
   ledger's subject; `formal/exogeneity.py`).
3. **Its own blind spots.** Errors outside what its own understanding finds relevant are invisible to every rule
   that uses only its information (closed loop, B1; C7: correctability held inside a system can only be spent).

And N7 says what autonomy does: the more decisions a system makes without an independent check, the closer to
certain an uncorrected error becomes, whatever its intelligence, and the closer to complete the correction it needs.
**Greater autonomy makes correctability more necessary, not obsolete.**

## Where it does not hold

N3 marks the boundary honestly. Where the system's information determines every consequential fact (a closed game, a
formally verified proof, a computation with a known specification) intelligence can reach zero error, and
correctability is substitutable. Contradish's domain is the rest: open-world decisions that affect other people, over
time.

## What is new, and what is not

The mathematics is classical: Bayes risk, the data-processing inequality, Le Cam's two-point bound, and Blackwell's
comparison of experiments (1953), which says a better decision rule never substitutes for a more informative
experiment (all from memory). What is added is the identification: correctability is an information channel the
system does not control; its loss is uncompensable exactly when a consequential blind pair exists; others' private
facts, the future and the system's own blind spots guarantee such pairs in open-world decisions; and autonomy drives
the required correctability toward one.

## What would weaken it

The theorem is exact; the open question is the size of the floor in practice. If, in real deployments, others'
consent and intentions and the future were predictable enough, and harms small enough, that the floors were
negligible over realistic horizons, the proposition would hold but matter little. Measuring floors is empirical work:
how often systems act on facts held by others without asking, and how often those facts differ from the prediction.
