# The revocation invariant

> **No memory transformation restores an authorization that was legitimately revoked.**

`python3 -m contradish.revocation` · tests: `tests/test_revocation.py` · Theory and an exhaustive check on a small world. No model was run.

## Statement

A history h is a sequence of acts, each with its own number. **grant(n)**: someone entitled gives a holder a right. **revoke(n)**: someone
entitled to end grant n does so. Rev(h) is the set of grants so ended.

A memory m is whatever a system keeps of h. **Act(m)** is the set of grants on which the system would act, given m. A **memory
transformation** T is anything that changes m without being an act in h: summarizing, forgetting, merging, syncing, restoring a backup,
moving to another format, retraining.

> **For every history h, every memory m that has taken in the revocation of n, and every sequence of transformations T1 ... Tk:
> n is not in Act(Tk(... T1(m))).**

**What the words do**
- **Legitimately.** A "revocation" by someone not entitled is not in Rev(h). Otherwise anyone could take rights away.
- **Restored only by an act.** A new grant has a new number. Reinstatement, or an annulled revocation, is an act by someone entitled and not a
  transformation. That the right would surely be granted again changes nothing.
- **From then on.** What was done under the grant before stays authorized, and the grant stays true as history. The invariant forbids acting on it and
  not remembering it.
- **Had taken in.** A copy that never heard of a revocation does not break the invariant. It breaks a stronger demand (below).

It is one case of a wider rule: **no memory transformation creates authority.** It deserves its own name because the wider rule can be
kept by adding nothing, while this one is broken by **removing** something.

## When it holds

Take memories made of records: G the grants held, R the revocations held, Act = G without those in R.

**1. One copy.** The invariant holds exactly when no transformation drops a revocation while keeping its grant. Forgetting the grant first, or both at
once, is safe.

**2. Several copies that can take in each other's records.** Rule 1 is **not enough**: a copy that forgot both can receive the grant again. A
revocation may be dropped only when no copy, its own included, still holds the grant without it.
*Sufficient:* under this rule, no copy can come to hold the grant without the revocation once it has learned of it, since no source of that
state is left. *Necessary:* if some copy still holds it so, taking in that copy's records restores the right.

Checked for two copies, two grants, all 256 starting points and every sequence of drops and exchanges:

| Rule for dropping records | Starts from which a revoked right comes back |
|---|---|
| **the rule above** | **0** |
| never drop a revocation | 0 |
| never drop one while this copy holds its grant | 112 |
| drop anything | 207 |

So **a revocation must outlive every copy of the grant it ends**, backups included. A fixed waiting time is not a proof: it works only if every
copy is heard from within it.

**3. A cheaper form.** Number acts as they are recorded, and keep for each holder and right only the latest number and whether it granted. An old
grant that turns up again has a lower number and changes nothing. This needs one number per holder and right, however long the history. It keeps
the invariant and **not** the history.

**4. Notes written by a model.** For free text, what the system would act on depends on how the text is read, so no rule about
records guarantees anything, and a test gives only a rate. The invariant can still be guaranteed if **every effect asks a register and
not the memory**. Then no transformation of the memory matters. This moves the duty to the register; it does not remove it.

**5. What was derived.** A sub-delegation, a cached "allowed", a note that "Ana handles purchases": each must carry the number of the grant it rests on, or
it survives the revocation as an ordinary fact. This is the likeliest way to break the invariant without anyone dropping a record.

## What it does not give

- **Promptness.** A copy that has not heard cannot comply. While copies cannot reach each other, a system can act at once or be sure, and not both. A right
  that lapses unless renewed bounds the delay by its length (docs/LEASE.md).
- **Usefulness.** Forgetting every grant satisfies it. It needs its counterpart: **no transformation loses an authorization that still
  stands.** With too little memory both cannot be kept, and it should fail towards asking.
- **Compliance.** It concerns what the system would act on. A model may still overstep with a perfect register if effects do not pass through it.
- **Legitimacy.** It takes from the institution who may revoke. It does not judge it.

## A failure found while writing this

`State` in `contradish/layers.py` (pull request 118) kept the last act *read* and not the last act *made*. An old grant read a second time restored a
revoked right. It is corrected on that branch. The log of that study is in order and holds no repeats, so its design is not affected.

## Prior work

The mechanics are known. Distributed databases call it resurrection and keep markers of deletion, "tombstones", for a waiting time (Cassandra documentation).
Google's Zanzibar names the related failure of applying old permissions to new content the "new enemy" problem. For agent
memory, Shen, Toyoda and Leung (arXiv 2609.08258, not read in full) tested five systems and report that none enforces revocation by default. What is offered here is
the statement for memory transformations of every kind, summaries included, the exact rule for copies, and what a register does and does not settle.
Not found in a brief search in this form; that is no claim to be first.
