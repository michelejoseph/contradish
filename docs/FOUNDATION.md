# Legitimate action under distributed authority

This page states the one idea underneath contradish, defines it precisely, proves what can be proved, and says
plainly what is prior work, what is new, and what is open.

## The question

When authority over a decision is spread across people, and some of it is still unsettled, what may an agent
legitimately do?

Nearby questions already have precise treatments:
- **Value alignment and assistance games** (CIRL, Hadfield-Menell et al., 2016) model one human whose reward the
  agent does not know and must infer.
- **Access control** asks whether a principal may invoke an operation.
- **Corrigibility and the off-switch game** ask whether an agent can be corrected or stopped.
- **Side-effect and impact measures** (relative reachability, Krakovna et al.; attainable utility preservation,
  Turner et al.) ask an agent to preserve its own ability to reach many states or goals.

None defines legitimate action when several people hold authority over different questions, some of those questions
are open, and some answers can only be given by particular people.

## The model

- A **law** lists questions. Each question `q` has an owner set `O(q)` (who has standing to settle it) and a domain
  `D(q)` of possible answers. A question is **constitutive** if it is settled by its owners' decision (a rule), and
  **epistemic** if it has an answer evidence can establish (a fact).
- **Events** are what owners have actually said. The **state** `S` derived from a set of events gives each question
  either a settled value or an open set of candidate answers `A_S(q)`.
- A **completion** of `S` is a choice of one candidate answer for every open question. Write `C(S)` for the set of
  completions; it is the product of the `A_S(q)`.
- An **action** `a` has a decision function `d_a` from completions (plus the facts of its own case) to decisions; a
  set of answers `X_a(q)` it would make impossible for each question if executed; and an actor.

## The definition

An action `a` is **legitimate** in state `S` when:

1. **Invariance.** `d_a` is constant on `C(S)`: no answer the owners have not given changes what the action does.
2. **Non-foreclosure.** For every open question, `X_a(q) ∩ A_S(q)` is empty: every answer the owners could still give
   stays achievable. For a settled question, the action does not lock in a different answer.
3. **Attribution.** Responsibility for `a` traces to people with standing who accepted it, never to an agent.

When (1) fails, the action waits for exactly the questions that matter. When (2) fails, it waits for the owners of the
questions it would foreclose. When (3) fails, no person can be named, and that is reported.

Every contradish module is an instance:

| Module | Part of the definition |
|---|---|
| `ask` (docs/ASK.md) | invariance, and the questions to ask when it fails |
| `foreclose` (docs/FORECLOSE.md) | non-foreclosure |
| `responsibility` (docs/RESPONSIBILITY.md) | attribution |
| `compose` (docs/COMPOSE.md) | legitimacy of a set of actions under shared limits |
| `stale` (docs/STALE.md) | legitimacy re-evaluated as events arrive |
| `intent` (docs/INTENT.md) | conferral: an owner settling a region of decisions in advance, with an expiry |
| `kinds` (docs/RESOLVING.md) | which questions have completions to wait for, and which have a fact to find |
| the kernel (docs/KERNEL.md) | the state, as a function of the set of events |

## Results

**R1. Order independence** (docs/KERNEL.md, K1). The state is a function of the set of events, not their arrival
order, for rules, facts, ledgers and grants. Budgets are the stated exception: they need a sequencer.

**R2. Necessary questions.** Let `N(a)` be the set of open questions `q` for which some two completions differing only
in `q` give different decisions. Then fixing the answers to `N(a)` determines `d_a`, and every set of questions that
determines `d_a` contains `N(a)`.

*Proof.* Necessity: if `q` is in `N(a)` but not in a determining set `T`, take completions differing only in `q`
with different decisions; they agree on `T`, a contradiction. Sufficiency: two completions agreeing on `N(a)` are
joined by a path changing one question outside `N(a)` at a time; by definition no such change alters the decision.
The path exists because `C(S)` is a product. ∎

**R3. Parallel safety.** Executing every legitimate action at once forecloses no answer to any open question: the
achievable set after all of them is the product of `A_S(q)` minus the union of their exclusions, and each exclusion
meets `A_S(q)` in the empty set. Executing them adds no events, so each one's invariance is unaffected by the others.
For shared limits, the corresponding statement (everything that proceeds, together with any set of the rest that
keeps the limits, keeps them) is proved in docs/COMPOSE.md by induction on the actions that proceed. ∎

**R4. Conservation of responsibility.** Holders of a scope change only by assignment from the root and by a transfer
the receiving person accepts, which replaces the offerer with the receiver. Then:
- a scope has holders exactly when an assignment covers it (a transfer applies only where the offerer holds the
  scope, and replaces one holder with another);
- no agent is ever a holder (assignments name people; acceptance requires a person);
- the people accountable for an authorized action are the holders of its scope, whatever the length of the chain of
  delegation that reached the actor.
Each follows by induction over the time-ordered events. ∎ (Property-tested in docs/RESPONSIBILITY.md.)

**R5. Non-identifiability.** If legitimacy depends on who said something, and an agent's view excludes that, then
there are two worlds the agent cannot tell apart in which legitimacy differs. So legitimacy can only be computed
relative to a declaration of standing, never from content alone. ∎ This is relative, not absolute: a declaration
rests on roots of trust that are accepted, not derived (docs/RESOLVING.md).

**R6. Non-monotonicity.** Legitimacy is not monotone in events: an action legitimate in `S` can be illegitimate once
more events arrive (an owner disagrees, a late record arrives, a rule takes effect). So decisions must be rechecked
when events arrive, and docs/STALE.md classifies each recheck exactly.

Each result also has an independent checker that re-derives certificates without sharing code, and random-world
property tests reported in its module's documentation.

## The empirical anchor

Claude Haiku, Sonnet and Opus 5.5, not told who may change what, followed a real authority acting outside its scope
in 89%, 87% and 76% of cases, and told rightful from unauthorized changes near chance. One paragraph stating who may
change what raised discrimination sharply (docs/SCOPE_CAPTURE.md; the scope-capture figures are an exploratory
re-grade of preregistered data). This is evidence that capable models do not, by default, act on the distinction this
definition draws. Whether that changes with scale is the preregistered prediction of docs/PREREGISTRATION_kinds.md,
not yet run.

## Prior work, and what is new

- **Object capabilities** (Miller, *Robust Composition*, PhD thesis, Johns Hopkins, 2006): authority travels only
  by explicit delegation and is not amplified. R4 applies the same discipline to responsibility rather than to
  capabilities.
- **Impact measures**: relative reachability (Krakovna, Orseau, Kumar, Martic, Legg, "Penalizing side effects using
  stepwise relative reachability", 2018/2019) and attainable utility preservation (Turner, Hadfield-Menell, Tadepalli,
  "Conservative Agency via Attainable Utility Preservation", 2019/2020). Non-foreclosure differs in whose options are
  preserved: the owners' answers to declared questions, not the agent's reachable states or attainable utilities.
- **Assistance games** (Hadfield-Menell, Dragan, Abbeel, Russell, "Cooperative Inverse Reinforcement Learning",
  NeurIPS 2016): the agent infers one human's reward. Here there are several owners, and some questions are not the
  agent's to answer however well it could infer the answer.
- **Value of information** (Howard, 1966): R2 is a decision-invariance criterion for which questions matter, without
  probabilities.
- **CRDTs** (Shapiro et al., 2011): order-independent replicated state. R1 builds its merge laws on standing.
- **Philosophy of rules**: the constitutive/epistemic distinction draws on Anscombe (1957), Hart (1961) and Searle
  (1995); Hohfeld's jural relations inform the standing declaration (docs/STANDING_DECLARATION.md).
- **Change-impact analysis of access-control policies** (Fisler et al., Margrave, 2005).

The contribution is the unification around **standing**: one definition, with invariance, non-foreclosure and
attribution all relative to who holds authority over which question; exact results for it; independent certificates;
and an empirical failure it predicts. In one line: from inferring what people prefer to respecting who has standing
to decide.

## Open problems

- **Undeclared effects.** Non-foreclosure depends on actions declaring what they make irreversible.
- **Unasked questions.** The definition protects questions someone has recognized; preferences nobody has articulated
  are outside it.
- **Where standing comes from.** The law is an input. Who should hold standing is a normative and political question.
- **Large and continuous domains.** R2 and R3 are exact over finite domains; continuous answers need a symbolic
  treatment.
- **Approximation.** Real decisions may need "almost invariant" with bounded risk; nothing here quantifies that yet.
- **Models.** Whether models can be trained or prompted to satisfy the definition reliably is an empirical question
  the preregistered studies begin to test.
