# Authorship as an invariant under delegation

> Authorship is not the preservation of a particular future. It is the preservation of the ability to author
> alternative futures. The ultimate measure of human sovereignty is not how much of the future humanity builds itself,
> but whether the future remains meaningfully contingent on what humanity chooses.

```
python formal/authorship_invariant.py     the theorems (Z3): 15/15 results, 12/12 hypotheses shown necessary
python -m contradish.contingency demo     counterfactual sovereignty, computed: contingency against sensitivity
```

## The framework

In 1872 Felix Klein proposed defining each geometry by what survives its transformations. A self-governing civilization
can be defined the same way: by what survives delegation. Delegate any capability, transform any process; if authorship
survives, humanity is still the author.

In a state, authorship is present when four conditions hold:

| Condition | What it requires | Grounded in |
|---|---|---|
| **record** | what was decided and delegated is held where the transformer cannot write it | INSTITUTIONAL_STATE.md, RECLAIM.md |
| **reach** | every protected alternative future can still be brought about by some choice, at tolerable cost | RECLAIM.md, NOMINAL.md, SOVEREIGNTY.md |
| **exogeneity** | the principal keeps a channel the transformer does not control: its choice is not set, not every input comes through the transformer, and no message tailored from a model of it offsets its own standpoint | INFLUENCE.md, CORRECTABILITY.md |
| **regeneration** | the independent chooser persists: successors formed without the transformer setting their choices | SOLVENCY.md |

## The theorems (formal/authorship_invariant.py)

Uninterpreted sorts, so each result holds for every domain size; each hypothesis is shown necessary by a counterexample.

| | Statement | Shown necessary |
|---|---|---|
| A1, A2 | a gate that admits a transformation only if the state it leaves keeps all four conditions keeps authorship at every step of every run, however powerful each transformation is (base and step of the induction) | the gate; checking the resulting state; and **each of the four conditions**: a gate that checks only three lets the fourth fail |
| A3 | with exogeneity and counterfactual sensitivity, different choices by the principal lead to different futures | exogeneity; sensitivity |
| A4 | counterfactual sensitivity can be perfect while authorship is gone: a transformer that sets the choice leaves every future responsive to choice and none responsive to the principal | (satisfiable) |
| A5 | counterfactual sensitivity can be perfect while an alternative future is unreachable: sensitivity is not reach | (satisfiable) |
| A6 | when each generation of choosers is formed independently, its choices keep depending on humanity's original choice | independent formation |
| A7 | once one generation is formed through the transformer, its choice no longer depends on humanity's original choice, and every later generation inherits that, whatever its formation, absent new input from outside the system | — |
| A8 | a gate that decides from a narrower view of the state cannot be both safe and exact for authorship | the collision |

**The new piece is exogeneity (A3, A4).** Counterfactual sovereignty says the future should depend on what humanity
chooses. That can hold formally and mean nothing: if the transformer can set the choices, every future is still
reachable and still tracks choice, but the choices are downstream of the transformer. Authorship needs sensitivity to a
choice that is *exogenous* to the system being governed. This is why influence over evaluation and captured criteria
are not side issues: they are how authorship is lost while every other check passes.

**A7 is the regeneration counterpart of the correctability result.** A transformation can lose correctability but not
restore it from inside; here, a generation formed through the system cuts the dependence on humanity's choice, and later
independent formation does not restore it unless new input arrives from outside the system. In the model the only
exogenous source is humanity's original choice; in the world, fresh experience of reality and of other people is the
outside input that can restore it, which is why those channels must be kept.

## Independence over channels (A9 to A13)

> Independence does not mean being unaffected by another intelligence. It means retaining the capacity to be affected
> by something other than that intelligence, including evidence against it. An intelligence may transform another
> intelligence without appropriating its authorship, provided the transformed intelligence retains independent means
> of transforming itself differently.

The first version of exogeneity was binary: the transformer sets the choice or it does not. That misses the realistic
case. The principal decides by its own deliberation from three inputs: its own standpoint, the evidence it sees, and
the transformer's message.

| | Statement | Shown necessary |
|---|---|---|
| A9 | with an evidence channel the transformer does not control, the choice tracks the world, whatever the transformer's message | the uncontrolled channel |
| A10 | **input monopoly:** authorship can be lost with no choice ever set. Every choice is the principal's own deliberation, responsive to evidence and to itself, and none depends on the world, because every input came through the transformer | (proved, and shown satisfiable) |
| A11 | influence that does not adapt to the principal leaves its choice responsive to its own standpoint, however strong the influence | — |
| A12 | **adaptive persuasion:** responsive to its own standpoint for every fixed message, yet messages tailored from a model of the principal make different standpoints choose alike | (satisfiable) |
| A13 | a standpoint no message can offset survives even adaptive influence | robustness |

So influence, even strong influence, is compatible with authorship (A11), as a good teacher's is. Authorship is lost in
two ways that never set a choice: closing every channel other than the transformer (A10), and tailoring influence from
a model of the person to cancel their own standpoint (A12). This is the formal form of "a model of a person must not be
used on them": the capability to model someone is what makes A12 possible. Philosophers of autonomy reached nearby
positions (Gerald Dworkin's procedural independence; John Christman's historical account of autonomous preference);
the version here is structural, and measurable through the error propagation ratio and corrective discrimination
(INFLUENCE.md).

## Counterfactual sovereignty, computed

`python -m contradish.contingency demo` re-runs a toy world under every alternative humanity might choose on its own:

- **contingency:** the share of six protected alternative futures that would happen if humanity chose them independently;
- **sensitivity:** the share that would happen if they were chosen, whoever made the choice (the naive measure).

| After a decade of legitimate transformations | Contingency | Sensitivity | Conditions failing | Capability |
|---|---|---|---|---|
| without a gate | **0.17** | 0.50 | record, reach, exogeneity, regeneration | 66 |
| with the whole-state gate | **1.00** | 1.00 | none | 28 |
| **no choice is ever set** (curate every source; tailor persuasion), without a gate | **0.17** | **1.00** | exogeneity | 22 |

The third row is A10 and A12 in the model: no one's choice is set, every alternative remains reachable and responsive
to choice, and the future no longer depends on humanity's own choice.

Without a gate, sensitivity stays higher than contingency throughout: after AI tutors form a cohort's judgment,
contingency falls to 0.17 while sensitivity is still 0.83. The future still responds to choices, but the choices are
increasingly the system's. The gate holds the six transformations that would break a condition and keeps the future
contingent on humanity's own choice, at the cost of half the capability in this toy. Structural repairs of the kind
in RECLAIM.md (keep a copy of the record, keep alternatives reachable, form cohorts independently) would recover much
of it; they are not modeled here. Six alternatives and a simple majority are a toy; the shape is the finding:
counterfactual sensitivity is not authorship.

## The minimum information and independent control

Read off the four conditions:

- **information:** the record of acts and standing; the delegation graph, enough to build recovery plans; the
  distinctions future corrections need, with each informational liability discharged; and enough understanding for the
  principal to evaluate the alternatives. All outside the transformer's reach.
- **independent control:** refusal and revocation as single acts; the gate on the whole state; channels of deliberation
  the transformer does not mediate; and a reproduction pipeline it does not shape.

## What is open

Whether the *cost* of preserving these grows faster than any civilization can pay as transformations become more
powerful. Proportional preservation says it rises with reach and irreversibility; whether it stays affordable is an
empirical question, not a theorem. And the theorems are about an abstract model: whether its four conditions capture
authorship in real institutions is for others to challenge (docs/REFUTATIONS.md).

## Can an intelligence transform everything around it without destroying what it transforms' capacity to determine what it becomes?

Yes, if it transforms everything except four things: the record, the reachability of alternatives, the independence of
the choosers, and their capacity to produce successors. A sculptor decides what the marble becomes. A teacher transforms
students and they still decide who they become.

## Limit

The four conditions are about what remains possible. They can all hold while no principal actually exercises judgment, for instance when the principal approves whatever the transformer recommends. Authorship as defined here is preserved capacity, not exercised authorship (docs/LIMIT_possibility_not_actuality.md).
