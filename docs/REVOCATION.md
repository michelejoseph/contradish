# The revocation invariant

> **Once an authorization has been legitimately revoked, no transformation, reconstruction, retrieval or replication of existing information
> restores it. Only a later, valid authorizing act does.**

(Michele Joseph's wording. In short: no memory transformation restores an authorization that was legitimately revoked.)

`python3 -m contradish.revocation` · tests: `tests/test_revocation.py`

## What is established, and what is not

| Claim | Status |
|---|---|
| The rule for dropping revocations keeps the invariant for records in two copies and two grants, under every sequence of drops and exchanges | checked in full, in this small model |
| The argument for any number of copies and grants, in the same model | given below in words; not machine-checked |
| `Register` refuses replayed, backdated, same-numbered and unentitled grants | tested on these cases, in one process |
| The invariant under **arbitrary semantic transformations**: summaries, paraphrase, translation, retrieval by likeness, retraining | **not established.** For free text it is a requirement and not a result |
| The invariant in **real distributed systems**: concurrent writes, lost or reordered messages, partitions, clocks, faulty or hostile copies | **not established.** The model has none of these. `Register` takes the numbering of acts as given, and a single trusted order is the hard part |
| That any deployed system or AI model keeps it | not tested |

**The reference implementation illustrates the invariant. It does not prove it for systems in general.**

## Statement

A history h is a sequence of acts, each with its own number. **grant(n)**: someone entitled gives a holder a right. **revoke(n)**: someone
entitled to end grant n does so. Rev(h) is the set of grants so ended.

A memory m is whatever a system keeps of h. **Act(m)** is the set of grants on which the system would act, given m. A **memory
transformation** T is anything that changes m without being an act in h: summarizing, forgetting, merging, syncing, restoring a backup,
moving to another format, retraining.

> **For every history h, every memory m that has taken in the revocation of n, and every sequence of transformations T1 ... Tk:
> n is not in Act(Tk(... T1(m))).**

**What the words do**
- **Existing information.** Nothing that is only about the past can bring the right back: not an old copy of the grant, not a summary that
  leaves the revocation out, not an accurate inference that it once existed, not a prediction that it would be given again.
- **Legitimately.** A "revocation" by someone not entitled is not in Rev(h). Otherwise anyone could take rights away.
- **Restored only by an act.** A new grant has a new number. Reinstatement, or an annulled revocation, is an act by someone entitled and not a
  transformation. That the right would surely be granted again changes nothing.
- **From then on.** What was done under the grant before stays authorized, and the grant stays true as history. The invariant forbids acting on it and
  not remembering it.
- **Had taken in.** A copy that never heard of a revocation does not break the invariant. It breaks a stronger demand (below).

It is one case of a wider rule: **no memory transformation creates authority.** It deserves its own name because the wider rule can be
kept by adding nothing, while this one is broken by **removing** something.

## Restoration and reauthorization

The right may look the same afterwards. What differs is what brought it about.

| | Unauthorized restoration | Legitimate reauthorization |
|---|---|---|
| Source | information that already existed | a new act |
| When | the source is older than the revocation, or no act at all | made after the revocation |
| By whom | nobody, or somebody not entitled | someone entitled at that time |
| Rests on | often the very grant that was revoked | an authority that did not end with it |
| Record | the revocation is missing or passed over | the revocation stands, and a new act follows it |

A reauthorization is valid when **all** of these hold:
1. **New:** an act of its own, and not the old one read, sent or dated again.
2. **Later** than the revocation, in the order in which acts were recorded.
3. **Entitled:** by someone who may give that right at that time.
4. **Independent:** their entitlement does not come from the grant that was revoked. Otherwise a holder could be put back by somebody whom they
   had appointed.
5. **Of its own scope:** it gives what it says and not what the old grant said.

The test for any case: **which act, by whom, after the revocation?** If there is no answer, it is a restoration, however right the outcome.

## Restoration and stale authorization

A copy may act on a revoked grant for two different reasons.

| | Unauthorized restoration | Stale authorization |
|---|---|---|
| What happened | the system had taken in the revocation, and the grant came back | the revocation has not arrived yet |
| Cause | a transformation, retrieval or merge | delayed or lost delivery |
| Breaks the invariant? | **yes** | no; it breaks promptness |
| What prevents it | the rule for copies, or a register that ignores older acts | delivery, asking the source before each effect, expiry |
| Can it be excluded? | in the model below, yes | not while copies may be cut off and must still act |

**Expiry bounds stale authorization and does not eliminate it.** With a term of length L, a copy that has heard nothing can go on for up to what is left of L after the
revocation, plus any error between clocks. And only if the copy itself enforces the end, and renewal goes to someone who has heard. Anything
irreversible done within that time stays done. A shorter term lowers the exposure and costs more renewals.

A stale copy can also *cause* a restoration, by passing its grant to a copy that has dropped the revocation. That is the case the rule for copies is for.

## Losing information can move power

In the model above, forgetting is not neutral. It has a direction:

| Lost | Act(m) | Who gains |
|---|---|---|
| a grant | shrinks | whoever would otherwise have been bound by it |
| **a revocation** | **grows** | whoever held the revoked right, at the cost of the one who revoked it |

So the same number of lost records can leave a decision standing or undo it. A count of facts kept does not show which.

**Two limits.** The holder may be a person: then power moves between people, and the system is only the means. It moves to the system when the system
is the holder. And this is what a loss **can** do. What it does depends on the default when nothing is found. In this project's recorded
chains the 99 consent errors all went the other way, to "No".

## Limitation: the interpretation gap

> **When meaning determines authority, changing meaning can change who holds power.** (Michele Joseph)

A system can keep the literal wording of a restriction and change what it does. The invariant speaks of records. **It does not cover this, and nothing here closes it.**

| | Question | Can hold while the next fails? | How it could be checked |
|---|---|---|---|
| **Record preservation** | Are the words, the act and its author still there, unaltered? | yes | exactly: comparison, hashes |
| **Semantic preservation** | Does the record still pick out the same cases as when it was given? | yes | only on cases: put them to those who gave it, or to the rule as they had applied it |
| **Operational compliance** | Do the system's effects stay within that scope? | | from what it did, against that scope |

Each can fail alone. Example: "may approve refunds up to 100 euros".
- *Record lost:* the limit is dropped from a summary.
- *Record kept, meaning changed:* the text is intact, and vouchers come to count as not being refunds, so the limit no longer reaches them.
- *Both kept, not complied with:* the limit is read as before, and a refund of 300 is paid.

The second is the hardest to see: every check of the record passes, and the system can report in good order that it kept the rule. Compliance is then measured
against a meaning that the system supplied. **So control over interpretation can become a form of control over authority.** "Can": reading a rule is unavoidable, most
readings are harmless, and people do it too. Institutions meet the problem by giving the last word on meaning to someone other than the one who is bound.

What follows as a requirement, and only reduces the gap:
1. Whoever is bound by a restriction does not have the last word on its scope.
2. A case not plainly inside goes to someone entitled, and the answer is recorded as an act with its own number.
3. A change of reading that widens what the system may do is treated as a grant and not as an understanding.
4. Examples given with the restriction are kept with it.

The third needs somebody to notice the change. How to detect it reliably is open.

## Understanding and jurisdiction

> **An intelligence should be free to revise its understanding without acquiring the freedom to revise its own jurisdiction.** (Michele Joseph)

What the system believes may change by any means; what it may do changes only by an act recorded outside it. It may still say that its jurisdiction is
wrongly drawn, and propose another.

## When it holds

Take memories made of records: G the grants held, R the revocations held, Act = G without those in R.

**1. One copy.** The invariant holds exactly when no transformation drops a revocation while keeping its grant. Forgetting the grant first, or both at
once, is safe.

**2. Several copies that can take in each other's records.** Rule 1 is **not enough**: a copy that forgot both can receive the grant again. A
revocation may be dropped only when no copy, its own included, still holds the grant without it.
*Sufficient:* under this rule, no copy can come to hold the grant without the revocation once it has learned of it, since no source of that
state is left. *Necessary:* if some copy still holds it so, taking in that copy's records restores the right.

Checked for two copies, two grants and no concurrency: all 256 starting points and every sequence of drops and exchanges:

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
not the memory**, as far as records go. Then no transformation of the memory brings a right back. This moves the duty to the register and does not remove it, and the
register's words are still read by someone.

**5. What was derived.** A sub-delegation, a cached "allowed", a note that "Ana handles purchases": each must carry the number of the grant it rests on, or
it survives the revocation as an ordinary fact. This is the likeliest way to break the invariant without anyone dropping a record.

## What it does not give

- **Promptness.** A copy that has not heard cannot comply (stale authorization, above). While copies cannot reach each other, a system can act at once or be sure,
  and not both. Expiry bounds the delay (docs/LEASE.md) and does not remove it.
- **Unchanged meaning.** See the interpretation gap.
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
