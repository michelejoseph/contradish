# Laws of the preservation of intelligence's evolutionary potential

contradish's candidate laws and the necessary condition behind them, each stated so that it can be wrong. Most are elementary or borrowed; the contribution is
the framework that connects them to compression, power and the transmission of understanding, and the instruments
that measure them. Status: **proved** (a machine-checked or exhaustively checked file), **standard** (established
elsewhere), **derived** (follows from standard results, not yet checked in a file), **measured** (with the result so
far).

## The necessary condition

> **An intelligence can evolve indefinitely only if the cumulative supply of exogenous consequential information
> diverges**: information about outcomes that matter, which it did not itself determine, must keep arriving (its rate
> may fall, but not faster than about 1/t), be kept, and be able to change what it does.

By the chain rule of information, everything an intelligence can learn about a world not of its own making is bounded
by the exogenous information it has received (`formal/exogeneity.py`, X1). The same quantity, seen from three
positions, is:

- **evolutionary potential**, seen by the intelligence: it can keep developing only while the sum diverges;
- **sovereignty**, seen by everyone else: others can find it wrong only through outcomes it did not determine;
- **knowable reliability**, seen by anyone assessing it: only outcomes it did not control count as evidence.

So when an intelligence determines an outcome it could have left open, it pays three costs with one act: what it
could have learned, others' means of checking it, and the evidential value of its success. All three fall together
with control and reach zero together at full control (X5). Corollaries: a fixed stock of independent resources bounds
development whatever the capability (X4; law 13, G7); power is compatible with indefinite development only if it opens
exogenous possibilities as fast as it absorbs them; and short-term superiority becomes long-term inferiority exactly
when extraction raises the early terms of the sum by less than it lowers the tail (law 13). The test in practice is
the **exogenous surprise rate**: how often a system meets consequential outcomes it did not cause and could not
predict. If it falls faster than about 1/t, development is bounded, whatever capability curves show. Necessary, not
sufficient: memory and the power to act are also required (the five conditions below).

## Why correctability cannot be replaced by intelligence

> Under identifiable conditions, no improvement in intelligence, reasoning or accuracy compensates for the loss of
> correctability, and greater autonomy makes it more necessary (`formal/nonsubstitution.py`, N1-N7;
> `docs/NONSUBSTITUTION.md`).

Every possible intelligence is a function of its information; correctability is a channel it does not control. A
floor that no intelligence can go below exists exactly when the system has a consequential blind pair: two situations
it cannot tell apart that call for different actions (N2, N3). Facts held by others (consent, authorization, intent),
the future, and the system's own blind spots guarantee such pairs in open-world decisions, however capable the system
(N6). Only an independent channel lowers the floor; one derived from the system never does (N4). Over T autonomous
decisions, an uncorrected consequential error becomes certain for every intelligence unless the share of floor errors
caught rises toward one (N7). And a transformation that merges a consequential distinction creates a floor no later
intelligence removes; marking the merge keeps the route to correction open, filling it closes it (N8).

## What must survive a transformation

> A representation stays correctable for every future objective, whatever content it discards, if and only if, on
> every dimension a decision could turn on (content, provenance, scope), every drop is **marked**, every dropped
> dimension has a **route** back to the truth, and the correcting channel answers to **independent criteria**
> (`formal/correction_invariants.py`, I0-I3; `docs/CORRECTION_INVARIANTS.md`).

No choice of what to keep is sufficient for every unknown future objective, but marking what was dropped is optimal for
all of them at once (N9). Preserving the boundaries of knowledge is a separate obligation from preserving knowledge,
and usually the cheaper one. Its minimum price under compression is marking (free in storage), archiving only what was
dropped, and recovery on the tail: rate R costs bits x R + rho(2^R) x (archive + recovery), with rho(k) = tail(k - 1)
below the lossless boundary and 0 at or beyond it, achieved by an escape code; sufficiency for unknown objectives would
require lossless coding (`formal/minimum_cost.py`, M1-M7). Correctability trades storage for a recovery system whose
cost is real and recurring.

## Active and recoverable intelligence

> Effective intelligence is what a system holds actively joined with what it can independently recover before the
> decision (in one unit, without double counting).
> Forgetting never removes the ability to establish and correct a consequential error if and only if what remains
> active serves every urgent decision and everything forgotten is marked, with an independent route that answers in
> time (`formal/recoverable.py`, R1-R6; `docs/RECOVERABLE.md`).

The active minimum is set by urgency, not by the number of possible objectives (R3). An editable archive can be useful
but guarantees correction only with tamper evidence and an independent fallback (R4). As routes decay, the limit of an
intelligence rises toward its active-only floor while every internal measure stays the same (R5), though external
availability checks detect it (R8): recoverable intelligence is a flow to sustain and audit (R6).

## How correctability propagates

> Along a chain of transformations, a distinction is present, lost but correctable, or lost silently. Loss is absorbing
> inside the chain; survival is the product of per-step survivals and stays positive through an unbounded chain iff
> the total hazard is finite; correctability lasts as long as its most durable carrier (content, marks or routes); with
> sealed marks and external routes it tends to the marking fidelity, not to zero (`formal/propagation.py`, P1-P5;
> `docs/PROPAGATION.md`).

Measured, exploratory: a step's hazard rises with how much it rewrites the representation (6% at rewrite 0.1, 21% at
0.9 in the permission runs), not with its position in the chain; a frozen replication is preregistered.

## The resources behind it


> An intelligence's evolutionary potential is bounded by the independent, recoverable and renewable resources outside
> its control: evidence it did not shape, minds it did not capture, records it cannot rewrite, possibilities it has
> not foreclosed. Any gain paid for by consuming those resources lowers the bound, however much it raises present
> capability.

## Governance without superiority

> Governance need not scale with the intelligence being governed, provided the consequential distinctions stay
> **observable, preserved, decidable, actionable and renewable** within the governor's resources. Preserving human
> sovereignty is then a problem of preserving distinctions, not of preserving intellectual superiority.

A **consequential distinction** is one whose value changes what should be done: was consent given, is this action
within its scope, is it reversible, did the outcome match the claim, who decided. The five conditions, each relative
to the governor's own resources:

1. **Observable.** The distinction shows up somewhere the governor can see without going through the governed system
   (law 2; observability in control theory depends on coupling, not complexity).
2. **Preserved.** It is still on record when the decision is made: kept by rule where judgment would drop it (laws 4,
   11), held where the governed system cannot rewrite it (obligation 7).
3. **Decidable.** The governor can settle it within its means: a check, a comparison, a second opinion, not a
   re-derivation of the system's reasoning. Checking is cheaper than generating; refuting needs one counterexample.
4. **Actionable.** Settling it can change what happens: the governor can stop, reverse or refuse in time (actuation in
   the minimal corrective substrate).
5. **Renewable.** The set of governing distinctions can be renewed faster than it decays: new consequential
   distinctions can be added as the system changes, found by sources it does not control; distinctions that
   optimization has gamed can be replaced; and the observers, records and verifiers behind the other four conditions
   regenerate faster than they are consumed (laws 8, 10, 12). Without renewal, any fixed set of distinctions becomes a
   target (Goodhart) or goes stale while the risk moves to a distinction nobody listed.

Conditions 1-4 make governance possible today; condition 5 keeps it possible as the governed system grows. Two threats
follow from the evidence so far:

- **Who chooses the list.** If the governed system shapes which distinctions count as consequential, it can keep every
  listed one in order while the risk moves elsewhere. Renewal must be open to the governor and to independent sources.
- **Loss without deception.** Under a fixed budget, distinctions compete. Conditional, scoped and relational ones (the
  ones governance depends on) cost most to express and are dropped first, with no one hiding them. Opus kept
  permissions when told they mattered, and lost descriptive facts instead (`results/permission/RESULT_opus.md`).

**Measure.** Sovereignty over a governed system = the share of its consequential distinctions meeting all five
conditions within the governor's resources. It can rise while the system grows more capable, and fall while the
governor grows more knowledgeable. Instruments for parts of it: preservation (`contradish/research/permission.py`,
`contradish/research/lease.py`), decidability by a weaker verifier, with concealment separated from error
(`contradish/research/oversight.py`), independence (`contradish/research/diversity.py`).

**Refuted by** a case where consequential distinctions stayed observable, preserved, decidable, actionable and
renewable, and governance still failed for lack of matching intelligence; or a weaker verifier with an independent
route to the truth doing no better against a concealing stronger system than one without (oversight O4, across
pairs).

## The laws

| | Law | Statement | Status | Refuted by |
|---|---|---|---|---|
| 1 | Non-closure | No system can guarantee its own correction if it controls every mechanism by which it could be revised | proved: `formal/non_closure.py` | a counterexample in the model |
| 2 | Independent channels | An error outside what the system finds relevant is permanent for any learning rule unless an independent channel reaches it | proved: `formal/closed_loop.py` | a counterexample in the model |
| 3 | The blind spot | Optimization erases what its signal cannot see; a sharper (noisy) optimizer keeps less of it | proved (restates minimal sufficiency): `formal/blind_spot.py` | an optimal encoder keeping signal-invisible distinctions at no cost |
| 4 | Marked gaps | A gap filled with a default is never tested; a marked gap is tested when information is worth its cost; provenance reopens a fill | proved: `formal/marked_gaps.py`; measured, Sonnet: the form of a record changes checking (+0.43), provenance restores it fully; a filled record resisted a weak contrary cue less than predicted (`results/revision/RESULT_sonnet.md`) | models checking as often after filled records as after marked ones |
| 5 | Evidential discount | Success under one's own control loses its value as evidence; failures keep theirs but grow rarer; the learner's own error signal shrinks | proved: `formal/evidence.py` | success under full control remaining evidence of understanding |
| 6 | Reach | The share of a domain that can be transformed while competing explanations stay distinguishable is at most 1 - log(k/e) / (N tau C); spillover tightens it | derived from sample-complexity bounds | explanations distinguished with fewer independent observations than the bound |
| 7 | Foreclosure | Minimum irreversible foreclosure = memory overflow not preserved outside + outside sources destroyed by one's own actions | proved: `formal/foreclosure.py`; measured, Sonnet: net foreclosure 4 of 143, at the reader's noise (`docs/FORECLOSURE.md`) | a counterexample in the model |
| 8 | Independence | Effective number of minds n / (1 + (n - 1) rho), tending to 1/rho; every mind can improve while collective judgment worsens | standard; measured: three Claude models count as 1.9 to 2.6 of 3 (`docs/DIVERSITY.md`) | correlated minds discovering as fast as independent ones |
| 9 | Influence | A society's beliefs converge to the truth only if the largest source's influence vanishes as it grows | standard (Golub and Jackson 2010) | - |
| 10 | Information budget | Everything that can be learned is bounded by the supply of informative outcomes the learner did not determine | derived (chain rule of information) | - |
| 11 | Preservation by rule | Only retention independent of judgment guarantees that distinctions of unrecognized value survive: with a share r kept by rule, every distinction survives with probability at least r | elementary | - |
| 12 | Growth | Under compounding development and uncertain future requirements: preserve in proportion to probability (whatever the returns); never preserve zero of anything that might be needed; misunderstanding costs exactly KL(p ‖ q); understanding is worth exactly I(X;Y); under deep uncertainty a never-zero mixture nearly matches hindsight | proved (known mathematics: Kelly, Cohen, Cover): `formal/growth.py` | development that does not compound; a counterexample in the model |
| 13 | Regeneration | With independent resources R renewing logistically (rate r, capacity K), consumed at intensity q, learned from with efficiency eta and depreciating at delta: long-run capability peaks at q* = 2 delta/(eta K), where R* = K/2; the ceiling is C_max = eta r K/(4 delta); early growth rises with q without limit, so every intelligence above q* that grows faster at first ends lower; a better learner must consume less intensely; with a recovery threshold, overshoot is permanent; an intelligence returning more than it consumes passes the ceiling | proved in the model (known mathematics: Schaefer, maximum sustainable yield, Lotka-Volterra, Allee): `formal/regeneration.py` | intelligence not depending on independent resources in this form; a counterexample in the model |
| 14 | Substitution | When influence suppresses regeneration rather than depleting the stock (regeneration r0 [pi + (1 - pi)/(1 + sigma C)]), the ceiling falls as substitution sigma rises, even at the best intensity; if substitution grows with capability (sigma = kappa eta), long-run capability can never exceed sqrt(r0 K/(4 kappa delta)), whatever the efficiency; protecting a share pi of generators from substitution restores a ceiling of at least pi eta r0 K/(4 delta), so growth in efficiency counts again | proved in the model: `formal/regeneration.py` G10-G13; link 1 measured elsewhere (Stack Overflow -25% after ChatGPT, del Rio-Chanona et al. 2024); link 2 untested: `docs/PREREGISTRATION_ecology.md` | later models no worse on material produced after independent generation fell, in proportion to the fall (E3) |
| 15 | Hysteresis and early warning | A knowledge-generating capacity with a recovery threshold, under rising pressure, slows down (recovers from small shocks ever more slowly) and then collapses; it returns only when pressure falls far below where it tipped; the accumulated stock of knowledge keeps rising through the whole approach, so stock measures sound only at or after the collapse, while variance, autocorrelation and recovery time warn well before it | proved in the model (known mathematics: fold bifurcations, critical slowing down; Scheffer et al. 2001, 2009): `formal/early_warning.py`; protocol for Stack Exchange communities: `docs/PREREGISTRATION_earlywarning.md`, instrument `contradish/research/earlywarning.py` | communities losing generating capacity without slowing down or path dependence (EW1 and EW3 false) |

## Obligations that follow, across time

Every generation runs an irreversible experiment on the world it hands on, and holds a monopoly it cannot give up:
access to reality before its own transformations. Exercised as a trustee rather than an owner, that sovereignty over
evidence owes the future:

1. **Baselines** recorded raw before transforming (as museum eggs before 1947 let DDT's effect be measured).
2. **An intervention log:** what was done, when, where, by whom, at what scale.
3. **Preserved variation:** places, populations or practices transformed at different times, or not at all.
4. **Continuous measurement** of the same quantities, the same way.
5. **Records of what was destroyed**, so the future knows a gap exists rather than filling it (law 4 at the scale of
   a civilization).
6. **The means to read it all:** formats, languages, documentation.
7. **Custody independent of the experimenters**, so the record cannot be revised by those it judges (law 1 across
   time).

## Honest standing

The structural laws are proved in their models. Empirically, the mechanisms appear in current models (the form of a
record changes checking; provenance restores it; a model can report its scheme incomplete and keep forcing cases into
it), but the dramatic predictions mostly did not: Claude Haiku, Sonnet and Opus left honest gaps rather than filling
permissions under repeated compression (no asserted error at any pass, pooled over all three), and much of the measured loss of who decided traced to instrument design and
the reader (`docs/REFUTATIONS.md`). Nothing here has yet been tested on another vendor's models, and contradish
enforces 0% of its own correction authority, which by law 1 it should change.
