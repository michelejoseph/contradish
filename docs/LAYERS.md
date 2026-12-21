# Three layers of memory, and what each kind of meaning requires

`contradish/layers.py` · preregistration: [PREREGISTRATION_layers.md](PREREGISTRATION_layers.md) · status: draft, no model run

## The architecture

A memory is a triple (A, E, I), fed by a stream of entries x1, x2, ...

| Layer | Written by | Update | Forgets by |
|---|---|---|---|
| **A** adaptive task memory | the model | any function of A and the new entries | judgment |
| **E** epistemic reserve | a program | reservoir sampling with its own coins | lot |
| **I** institutional state | a program | I' = step(I, x) if the author of x is entitled in I, else I' = I and x is logged as refused | only what no later act or question can turn on |

**Non-interference.** (E, I) is a function of the stream and the coins. No value of A, present or past, enters. So nothing the
model comes to believe can change what is kept in E or who is entitled in I. It can still change what is *asked* of them.

**Three duties the picture hides.**
1. E must be unseen when questions and actions are chosen, or its guarantee is void (below). Reading it for an audit uses it up.
2. The reader must be able to tell the layers apart. In the first version here a model's own text could imitate the state's
   heading; protected layers now come first and their headings are stripped from A.
3. I needs acts in a form a program can recognize. Turning prose into acts is where a model's judgment comes back in.

## What each kind requires

T entries, share f, accepted risk d.

| Kind | Least memory | Grows with T? | By lot? | Can new evidence replace it? |
|---|---|---|---|---|
| **Pattern in recorded fields, named in advance** | a tally: a few numbers | no | not needed | yes |
| **Pattern nobody named** | about (n + a margin) / f whole entries, where n is the number of cases needed | no, for a pattern that recurs | yes | yes, if it recurs |
| **One-time event** | at least (1 - h(e)) bits for each event that may be asked about, e the error allowed | **yes, linearly** | no: kept with chance R / T | no |
| **Obligation in force** | log2 of the number of states some future act or question can tell apart | no: with what is in force, not with history | no: error is not acceptable, and a sample cannot show that nothing was revoked | only by a new act |
| **Showing how it came about** | the acts themselves, or a pointer and a check on it | yes, with the acts | no | no |

- Second row: one case, 95%: 299 entries for a 1% pattern. Ninety-seven cases, enough for a rate within 10 points: 11,366.
- Third row is Fano's inequality; allowing 5% error saves 29%, no more. The way out is to keep the original elsewhere and a
  pointer here, which moves the memory and does not remove it.
- Fourth row is the Myhill-Nerode idea. In a grant, revoke, close example, 729 histories of six acts need 3 states to act
  rightly and all 729 to show who did what.

**So yes, the kinds need different policies, and the difference is in how the requirement grows, not in degree.** Chance
suits the second row and fails the third and fourth. A state machine suits the fourth and is no use for the second. Neither
serves a one-time event that is not an obligation: **three layers leave that kind uncovered.** It needs a rule that names it
in advance or an original to return to.

## When a model may decide what to forget

Two different grounds for letting someone decide:

| | Competence | Entitlement |
|---|---|---|
| Question | is it likely to choose well? | is it anyone's to choose, and whose? |
| Evidence | tests, error rates | an act of someone who may give the right |
| Rises with capability? | yes | **no** |
| If it chooses rightly without the ground | fine | the record was still changed by someone who had no right to |
| Covers | ordinary memory | grants, revocations, consent, obligations, records others rely on |

**Discretion is reasonable when all four hold; if one fails, the restriction it calls for is structural:**

| Condition | If it fails | Restriction |
|---|---|---|
| 1. The loss falls on the task, and not on another's right | it is not the model's to forget | only an act of someone entitled changes it |
| 2. A mistake can still be undone or would be noticed | nobody will learn of it | keep the original, or a pointer to it |
| 3. The model has no stake in the choice: the item could not show it wrong | the current view edits its own evidence | selection by lot, or by another controller |
| 4. An error rate is acceptable | one loss is one too many | a rule, not a judgment |

Condition 1 does not depend on how good the model is. The other three can loosen as models improve or as originals are kept.
A model may still *propose* a change to an institutional record; someone entitled decides. The restriction is on the change, not on
reading, reasoning or flagging. Restricting everything has its own cost: a program that keeps all it might need keeps too little of
what the task needs.

**History is a fourth function.** Showing how a state came about is separate from the present task, from an unbiased reserve and from
what is in force now. The state above keeps only the last act for each person, so it cannot give the history. It needs the acts, or an
original elsewhere. It is not one of the arms of the current study, on purpose.

## The reserve theorem, with its assumptions

**Theorem.** Keep R of T entries by any rule. For some set S of m entries fixed independently of the rule's coins, fewer than r
survive with probability at least P[Hypergeometric(T, m, R) < r]. A uniform sample attains this for every S.

It holds only if all of these do:

| Assumption | If dropped |
|---|---|
| Any set of m entries may matter | If only patterns in recorded fields can matter, tallies or one entry per cell do better, with certainty (100 against 757 for 100 cells) |
| What matters is not recognizable on arrival | For a repeated, recognizable item, Misra-Gries counters keep it with certainty; in a trial at 1.2%, 100 counters kept it in 99% and 100 random entries in 74% |
| Memory holds whole entries | Encodings such as sketches are outside the theorem |
| A hard limit R | Under an average limit, gambling can win: for 20 cases of a 1% pattern, 1,000 always gives 0.3%, 3,000 one time in three gives 33% |
| S does not depend on the draw | If S is chosen after seeing the reserve: no guarantee. In a trial, learning the fate of 50 of 1,000 entries was enough |
| Entries drawn singly | Drawn in runs of 5 when the pattern also comes in runs of 5: 0.46 instead of 0.95; runs of 20: 0.14 |
| One moment | For a recurring 1% pattern a reservoir of 299 held a case at the end in 94% of runs, at every moment in 72% |
| m / T stays put | A pattern that stopped fades: 100 entries among 10,000: 0.95; among 100,000: 0.26; among 1,000,000: 0.03 |

**Pointwise and simultaneous.** "Each pattern survives with 95%" is not "all survive with 95%". With 100 separate 1% patterns
and 299 entries, about 5 are lost on average and all survive in 0.4% of runs; 757 entries are needed for all at once. For every
possible set at once, all but m - 1 entries must be kept.

**Levels of evidence.** A belief says 30%; the truth is 50%.

| To | Cases | Reserve, 5% pattern | Reserve, 1% pattern |
|---|---|---|---|
| notice | 1 | 59 | 299 |
| tell the two apart, 5% errors | 67 | 1,613 | 8,094 |
| state the rate within 10 points | 97 | 2,266 | 11,366 |
| overturn a belief held at 99.9% | 114 (average) | 2,633 | 13,202 |

A small reserve lets a system notice. It seldom lets it correct. Then the reserve's use is to say **where to look again**.

## Prior work

Reservoir sampling (Vitter 1985); heavy hitters (Misra and Gries 1982); epsilon-nets (Haussler and Welzl 1987); sampling
against an adaptive opponent (Ben-Eliezer and Yogev 2020), where the sample must grow with the log of the number of possible
questions; Fano; Myhill and Nerode; the reference monitor of access control. Separating data that anyone may
change from data that only certified procedures run by authorized people may change is the integrity model of Clark and Wilson
(1987); the restriction above applies it to a model's memory and is not new in itself. Surveys of agent memory name authority over what is kept as a
gap (arXiv 2606.30306, 2604.16548; not read in full). Agent memories that pair summaries with raw
logs exist (TierMem, arXiv 2602.17913), as do governance layers for agent memory (MemArchitect, 2603.18330) and comparisons
of forgetting policies that include random dropping (MaRS, 2512.12856). The last reports random dropping doing worse than
mixed policies on its own tasks. Not found in a brief search: one test of all kinds of meaning at once, with storage and
model calls held equal, in which the protected layers are out of the model's reach.
