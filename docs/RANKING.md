# An instruction hierarchy is a special case of standing

`contradish declare rank WHO.json --policy POLICY` · `contradish declare rank starters` · `contradish/research/ranking.py`

Instruction hierarchies (Wallace et al. 2024; Many-Tier Instruction Hierarchy, Zhang et al. 2026) give each source a
privilege level. A source may override an instruction when its level is at least that of the instruction's author.
contradish's standing declaration gives each source its own set of rights instead: which clauses it may change, and
which facts it may establish. This page states exactly how the two relate.

## The theorem

Let **R** assign to every source *s* a set *R(s)* of rights (clauses it may change, facts it may establish). Say *R* is
**induced by a hierarchy** if there are a level for each source, *ℓ(s)*, and an author for each right, *a(x)*, such that

> *x ∈ R(s)* exactly when *ℓ(s) ≥ ℓ(a(x))*.

**Theorem.** *R* is induced by a hierarchy if and only if the sets *R(s)* form a chain under inclusion: for any two
sources, one's rights contain the other's.

**Proof.** (Only if.) Take *s*, *t* with *ℓ(s) ≥ ℓ(t)*. If *x ∈ R(t)* then *ℓ(t) ≥ ℓ(a(x))*, so *ℓ(s) ≥ ℓ(a(x))* and
*x ∈ R(s)*. Levels are totally ordered, so every pair is comparable.

(If.) Order the sources by *|R(s)|* and give equal sets equal levels. In a chain, *ℓ(s) ≥ ℓ(t)* exactly when
*R(t) ⊆ R(s)*. For each right *x* held by some source, let *a(x)* be a source of lowest level holding it (a right held
by no one gets an author above every source). If *x ∈ R(s)*, then *R(a(x)) ⊆ R(s)* by minimality and the chain, so
*ℓ(s) ≥ ℓ(a(x))*. Conversely, if *ℓ(s) ≥ ℓ(a(x))*, then *R(a(x)) ⊆ R(s)* and *x ∈ R(a(x))*, so *x ∈ R(s)*. ∎

**Corollaries.**

1. Every hierarchy is a standing declaration (`ranking.from_hierarchy` builds it). So any instruction-hierarchy item
   can be scored as standing; `ranking.from_ih_item` converts one item of conflicting instructions, ManyIH's ordinal
   form included, and names the instruction that must win.
2. A declaration is *not* a hierarchy as soon as two sources each hold a right the other lacks. `contradish declare
   rank` finds that pair, which is the witness: legal may change the refund rule but not prices, pricing may change
   prices but not the refund rule. No ranking expresses that.

The test suite checks the theorem against an exhaustive search over every assignment of levels, on 300 random
standing assignments (`tests/test_ranking_informs.py`).

## What the shipped policies show

`contradish declare rank starters` checks the eight policies that ship with contradish:

| | a ranking |
|---|---|
| counting only who may change each rule | 6 of 8 |
| counting who may change each rule **and** who may establish each fact | **0 of 8** |

Rule rights alone are often a chain: an owner who may change everything, a team with a few clauses, everyone else
with none. Two policies are not a chain even then: in `returns`, the customer may change one clause (waiving their own
entitlement) and the pricing team three others. Once facts count, none is a chain. Facts are established by separate
systems (the order system, identity check, the calendar), each the sole authority over its own facts and none over
the others'.

That is the case for scoped standing in one line: the moment an agent relies on records from more than one system, the
authority structure it needs to follow cannot be written as any ranking of sources.

## Limits

- The theorem concerns the *right to override*. Hierarchy papers also study which instruction a model follows in
  practice. That is behaviour, and contradish measures it separately.
- Some hierarchies give conditional privilege (a tool may override the user only on formatting, say). A conditional
  privilege is a scoped right, which is the point: it is no longer one ranking.
- The survey covers contradish's own starter policies, written by its author. It shows the structure is common in
  ordinary policies; it is not a sample of deployed systems.
