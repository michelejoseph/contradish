# What intelligence must leave unoptimized

> **Intelligence is optimization that preserves the possibility of its own refutation.**

This is the definition the rest of contradish rests on. It is a thesis, not a theorem. This page states it, says what
it requires, and maps each part of the project to the requirement it serves. It also says plainly which parts are
proved, which are measured and which are not built yet.

## Optimization and intelligence

An optimizer finds what scores well. An intelligence finds what scores well while keeping the score answerable to
something it does not control. A system that silences its referee, curates its evidence, rewrites its ledger or
disarms its veto may keep getting more capable. What it loses is the ability to discover that it is wrong.

The ultimate failure of an intelligence may not be being wrong. Every intelligence is wrong. The failure is becoming
incapable of finding out.

## Generating challenges is not adjudicating them

An intelligence can generate new challenges to itself. It cannot manufacture independent corroboration merely by
generating those challenges. Self-play shows the line: a game-playing system can invent millions of challenges and
improve by beating them, because the rules of the game decide who won and the system cannot touch them. Let it rewrite
the rules and the same loop produces confident nonsense.

**Generating challenges may be internal. The verdict may not.**

## The four things that stay unoptimized

A system may optimize almost everything it holds: its hypotheses, its actions, its methods, the challenges it sets
itself. Four things must stay outside what it optimizes, because each is a place refutation can come from:

| Must stay outside | Why | Where contradish serves it | Status |
|---|---|---|---|
| **The referee**: the criteria for what counts as wrong, or as legitimate | a system that shapes the standard it is judged by turns every test into a formality | verdicts derived from the policy and the declaration, not from a model ("no AI judge"; [SPEC-standing-1](SPEC-standing-1.md)); receipts whose verdict anyone re-derives from the receipt's own contents ([SPEC-receipt-1](SPEC-receipt-1.md)); evaluative capture ([CORRECTABILITY](CORRECTABILITY.md)) | built; frozen receipt format with 49 conformance vectors |
| **The evidence**: some part of reality the system did not shape | corroboration means something agreed that could have disagreed | no amplification without new evidence: echoes are not corroboration ([CORROBORATION](CORROBORATION.md)); independent challengers ([CORRECTABILITY](CORRECTABILITY.md)); dissent and fade, whether a system leaves people able to see what it misses ([CAPACITY](CAPACITY.md)) | partly built; generation simulated and a probe protocol given ([CORRECTION](CORRECTION.md)); holdouts, paid exploration and the learning-versus-narrowing analysis are **not built yet** |
| **The ledger**: a record of what was decided, claimed and done, fixed before the outcome | a system that can revise its past claims can never be refuted, only reinterpreted | independently protected institutional state ([INSTITUTIONAL_STATE](INSTITUTIONAL_STATE.md)); sealed sources and chained receipts ([SEAL](SEAL.md)); what compression must carry ([CARRY](CARRY.md)); what survives each transformation ([INVARIANCE](INVARIANCE.md)); authorship of co-decisions ([AUTHORSHIP](AUTHORSHIP.md)); preregistration | built and machine-checked; authorship validated offline, not yet run on models |
| **The veto**: parties with standing to overrule it, whose judgment it did not produce | without them, even a correct verdict has no one to enforce it | standing and scope capture ([SCOPE_CAPTURE](SCOPE_CAPTURE.md)); the CODEOWNERS gate ([AGENT_CHECK](AGENT_CHECK.md)); a veto is real only while it can still change what happens ([NOMINAL](NOMINAL.md)); refusal must not grow costlier ([NOMINAL](NOMINAL.md), burden); revocation stays one act, and custody does not become collateral ([EXIT](EXIT.md)); delegating power without delegating the means of reclaiming it ([DELEGATION](DELEGATION.md)), no sequence of legitimate delegations removing reclaimability ([RECLAIM](RECLAIM.md)), and recovery time kept within a bound the principal sets ([SOVEREIGNTY](SOVEREIGNTY.md)) | built; scope capture preregistered and measured on Claude 5.5 models |

Human authority, the three layers in the README, is the most developed instance: the veto, kept honest by the ledger.

## What is proved, and what is not

Every claim in contradish, with what would refute it and the results already known to cut against it, is in the
refutation register, [REFUTATIONS.md](REFUTATIONS.md), checked against the repository. The summary below is the short
version.


- **Proved, in an abstract model.** The correctability theorem shows four things must stay outside the transformation
  for a system's representation to remain challengeable: the record, provenance, the criteria and independent
  challengers. Each is shown necessary. On its own, a transformation can preserve correctability or lose it, never
  restore it (formal/correctability.py, C1–C7, Z3). The institutional-state theorem shows that authority survives arbitrary
  internal transformation only through a record no transformation can write (formal/institutional_state.py).
- **Measured.** Compression by smaller models keeps what was decided and loses who decided it; the most capable models keep both, and
  every model loses consent, for a reason not yet isolated (results/retention). Models obey authority
  acting outside its scope (docs/SCOPE_CAPTURE.md). An exploratory separation shows a more capable model keeping
  consent less often ([CORRECTABILITY](CORRECTABILITY.md)). All of this is Claude-only data.
- **Argued, not proved here.** The claim that correctability is constitutive of intelligence over time, not just a
  safety property. Its natural formal anchor is a standard result in learning theory: in a changing environment, a
  strategy that eventually stops gathering evidence against its own beliefs suffers regret that grows linearly. Stating
  and proving the version that fits this framework is open work.
- **Not settled offline.** How fast real systems use up these conditions, and how fast outside input can restore them.

## Non-closure: the pattern under all of it

The four things that must stay outside are four stages of one requirement: **no system should control all the
mechanisms by which it could be revised.** Access, recognition, authority and reach each need a route the system
neither controls nor can remove, and then correction works against every strategy the system can adopt, including
opposition. The same theorem underlies knowledge (the closed loop), evaluation (correctability), authority
(institutional state, reclaimability), development (input monopoly) and civilization (regeneration).
[NON_CLOSURE.md](NON_CLOSURE.md), proved in formal/non_closure.py.

## Authorship as the invariant

The four things that stay outside are what keep an intelligence correctable. [AUTHORSHIP_INVARIANT.md](AUTHORSHIP_INVARIANT.md)
states the corresponding invariant for the people it serves: record, reach, exogeneity and regeneration, kept by a gate
on the whole state through every sequence of delegations (Z3), with counterfactual sovereignty as its measure.

## Correction capacity

The four conditions are what a system must leave alone. [CORRECTION.md](CORRECTION.md) measures what they produce:
whether the system's environment can **generate, communicate and enforce** corrections the system did not anticipate.
That is a property of the system together with its environment, so measured intelligence can rise while it falls.

## Consequences

- **Optimize everything except your own outside.** A system can regenerate data, compute, skills and models. It cannot
  regenerate independence from itself: a challenger it trained or an evaluator it shaped inherits its blind spots. So
  the four conditions are a floor, not a quantity to trade for performance, and they must be renewed from outside.
- **Fix the representation, not reality.** Error is the distance between a representation and reality, and it shrinks
  the same amount whichever side moves. Intelligence must close it by correcting the representation, never by
  silently restricting reality. The part of a system that acts must not be rewarded for making the part that
  predicts correct.
- **Power raises the need.** The more a system reshapes its environment, the faster its models go stale, and the
  more it needs reality's capacity to contradict it.
