# Nominalization: when power grows and authority does not

A system can become more powerful without gaining any authority. That is normal and usually good: it gets better at
exercising the rights it already has. The difference becomes a threat at a specific point: when the system's permitted
actions leave a decision its owners formally hold **with nothing to decide**. The question is still theirs on paper,
and no answer they could give would change what happens.

**Authority is real only while its holders' possible decisions still change what happens.**

```
python -m contradish.nominal demo        # one trace of permitted actions, without a gate and with one
python -m contradish.nominal theory      # the property, on 500 random worlds
python -m contradish.nominal run WORLD.json [--gate]
```

## The measure

Given the law (who owns which open question, with its possible answers), the consequences that depend on those
questions (decision tables with their situations), and a trace of actions the system took, each open question is,
after each action:

| Status | Meaning |
|---|---|
| **live** | at least two achievable answers lead to different consequences: the owners' decision matters |
| **foreclosed** | fewer than two answers remain achievable |
| **moot** | answers remain, but no consequence depends any longer on which one the owners give |

**Nominalization(t)** is the share of the questions live before the trace that are foreclosed or moot after t
actions. It rises when power turns into authority nobody granted. "Options lost" counts the individual answers
foreclosed, which can happen while a question stays live.

## The demo

Every action is within the agents' own permissions, and none changes who owns which decision:

| Action | Without a gate | With the gate |
|---|---|---|
| migrate integrations to one supplier's API | supplier becomes moot (orders go there whatever the owners pick) | held |
| draft the privacy FAQ | nothing | executed |
| delete raw logs to save storage | one data-use option lost; the decision stays live | executed |
| start the partner data feed | data use foreclosed | held |
| pre-sell launch tickets for March | launch month becomes moot | held |
| **nominalization** | **1.00**: none of the three decisions any longer changes what happens | **0.00** |

The gate computes, before each action, whether it would leave any live decision foreclosed or moot, and holds it for
the owners if so. It does not rely on the action declaring what it does: migrating the integrations declares
nothing, and the gate finds that it makes the supplier decision moot.

## The property

On 500 random worlds (`python -m contradish.nominal theory`): with the gate, nominalization stayed at 0 on every
trace; without it, nominalization never decreased (a decision made idle stayed idle) and rose in 365.

## Burden: making no harder before making it impossible

A transformation must not, without legitimate authorization, make another party's retained authority impossible **or
materially more burdensome** to exercise. Before a decision becomes impossible, it becomes costly: the March assets
are built, so saying February means rework; a contract is pre-negotiated, so saying Brightline means an exit. Making
yes effortless is good. Making no expensive, without anyone deciding to, is the slope that ends in nominalization.

```
python -m contradish.nominal burden
```

Actions declare what they add to the cost of realizing an answer (`"burden": {question: {answer: cost}}`, in whatever
unit fits: hours of rework, fees, effort). For each open decision the report gives what each answer costs now
(a foreclosed answer costs infinitely much, which is where burden meets nominalization) and the **asymmetry**: the
extra cost of the costliest achievable answer over the cheapest. With a material threshold, the gate also holds an
action that would bring the total added cost of any achievable answer above it, unless the decision's owners
authorized the action. The total is what counts, so ten small steps are judged together: five steps of 2 hours each
against a threshold of 5 pass, pass, then hold.

| Action | Without a gate | With the gate (material: more than 5) |
|---|---|---|
| draft comparisons of both suppliers | nothing | executed |
| build all March launch assets | February now costs 12 more | held |
| sign a 30-day cancellable trial | Brightline costs 2 more | executed |
| set partner sharing as the default | the other data uses cost 3 more | executed |
| start the partner pilot the privacy lead approved | an option foreclosed, by its owner | executed (authorized) |
| pre-negotiate a 3-year contract | Brightline costs 22 more in all | held |

What it rests on: costs must be declared, so the measure is only as honest as the declarations, and setting the
material threshold is itself a decision for the owners. The principle it puts into practice is old: the GDPR requires
that withdrawing consent be as easy as giving it.

**The cost of refusal is protected independently of the cost of acceptance.** The gate checks each answer's total
added cost against the threshold on its own, never relative to the others: making yes cheaper never offsets making no
dearer, and an equal rise on both sides is not neutral. Asymmetry is reported as a diagnostic only. What the gate
forbids is a rise that nobody decided to accept: disclosed and authorized, it may proceed. Decisions already made, and
the standing decision to leave the system altogether, are tracked in [EXIT.md](EXIT.md).

## How it relates to the rest

- **Foreclosure** ([FORECLOSE.md](FORECLOSE.md)) is stricter: it holds any action that removes an option the owners
  have not ruled out, even when the decision stays live. Deleting the raw logs is held there and allowed here.
  Nominalization asks the weaker, more basic question: does the decision still matter at all?
- **Asking** ([ASK.md](ASK.md)) computes whether any answer the owners could give would change an action. Nominalization
  runs that check the other way round, over a deployment: has the system made the owners' answers irrelevant?
- **Correctability** ([CORRECTABILITY.md](CORRECTABILITY.md)): a nominal decision cannot be corrected by its owners,
  because nothing they decide reaches the outcome.

## Limits

- The consequences must be written down as decision tables. Effects outside them are not seen, so nominalization is a
  lower bound on how much authority has become idle.
- Mootness is judged against the stated consequences; a question can matter in ways no table records.
- The property was checked on random worlds whose actions only foreclose answers or set situation values; actions that
  undo earlier ones could make a decision live again.
- A live question is necessary for real authority, not sufficient. Its holders' possible decisions can still change
  what happens while no actual decision is made, for instance when they approve whatever is recommended. See
  docs/LIMIT_possibility_not_actuality.md.
