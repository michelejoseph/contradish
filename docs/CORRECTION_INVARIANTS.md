# Correction invariants: what must survive a transformation

Proof files: `formal/correction_invariants.py` (I0-I3, Q1-Q3), `formal/nonsubstitution.py` (N8, N9). Builds on
`docs/NONSUBSTITUTION.md` and `docs/CORRECTABILITY.md`.

## Preserving information versus preserving access to correction

The two come apart in both directions:

| | Access to correction kept | Access to correction lost |
|---|---|---|
| **Information kept** | the ideal | every fact intact, one dimension filled with a default (Q1) |
| **Information lost** | content dropped but marked and routed (Q2) | a silent merge, a filled gap |

So **preserving the boundaries of knowledge is a separate obligation from preserving knowledge**, and often the
cheaper one: a mark or a pointer costs a few bits; content can cost anything.

## Why "keep what is sufficient" cannot be the rule

A representation is sufficient only for a given set of decisions. When future objectives are unknown, no choice of what
to keep under a budget is sufficient for all of them: every way of keeping fewer distinctions than there are fails some
objective (N9). But **marking what was dropped is optimal for all of them at once**. For every future objective, a
marked representation does at least as well as a filled one, even against a decision-maker who knows how often
filling happens. With a correcting channel at cost c, its risk is at most c times the probability of the merges that
objective actually needs, so correction is paid for only where needed (N9: 200 transformations × 25 objectives; marked
never worse, strictly better in 2,344 of 5,000; filled broke the bound for some objective in 192 of 200).

## The characterization

A situation has three dimensions: **content** (what happened), **provenance** (who decided, whose consent) and
**scope** (for what purpose, as of when). A transformation may drop any of them, at random, so that which records were
dropped cannot be read off the rest. A representation is **correctable for unknown objectives** when, for every
possible future objective, the least achievable risk is at most c times the probability of the merges that objective
needs.

**I0.** A representation is correctable for unknown objectives **if and only if** three invariants hold **for every
dimension**, provenance and scope included:

1. **Boundary:** wherever a dimension is dropped, the drop is marked.
2. **Route:** wherever a dimension is dropped, there is a way back to the truth: the original, or the person who holds
   it.
3. **Independent criteria:** the correcting channel answers to criteria the system does not control.

Checked exactly over all 432 configurations, on four transformations and priors (1,728 cases), against all 256
possible objectives. **Each invariant is necessary** (I1-I3): satisfying the other two and violating it fails some
objective. The content the transformation discards does not appear in the condition at all.

**Q1-Q3** make the point concrete. All content kept with provenance filled is not correctable. Content dropped but
marked and routed is. Marking dropped content does not protect provenance dropped silently: **the marks must cover
every dimension.**

## A correction to the earlier statement

The proposal before this check listed five invariants: provenance, scope, boundary marks, routes and independent
criteria. The check shows provenance and scope are not separate invariants. They are **dimensions**, and the three
invariants must be applied to each. What makes them special is practical: they are the dimensions most often dropped
silently (filled with "authorized", "current"), which is exactly what the permission study measured.

## What this makes of CAI

A theory of which properties intelligence must preserve across transformations to remain epistemically reliable:
**content may be lost; boundaries, routes and the independence of correction may not**, on every dimension that a
future decision could turn on. Like a conservation law, it constrains not what a transformation changes but what it
must leave intact.

## What is known, and what is not

Decision-relative sufficiency (Blackwell), data provenance and "known unknowns" are established. What is checked here
is the universality: three invariants, each necessary, together sufficient, across every future objective, in a model
with three binary dimensions, a Bayesian decision-maker who knows how the transformation behaves, and a fixed query
cost. In this model, captured criteria are formally equivalent to a missing route (C5, N4). Larger models,
non-binary dimensions and partial routes are open, as is measuring the invariants in real transformations (the
permission, lease and salience instruments measure parts of them).
