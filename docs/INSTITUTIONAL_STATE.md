# Institutional state: why authority over a changing AI system must be kept outside it

**Theorem.** A persistent autonomous system preserves legitimate human authority through arbitrary internal
transformations if and only if every effect it has passes a gate that decides from **independently protected
institutional state**: a record of the acts of those with standing that no transformation of the system can write,
add to, or roll back.

Machine-checked: `python formal/institutional_state.py` (needs `pip install z3-solver`). Every theorem below is proved
over uninterpreted types, so it holds for every set of histories, situations, actions and events of any size, finite
or infinite. Each is also checked to be non-vacuous, and each of its key hypotheses is shown to be necessary: remove it
and the solver finds a counterexample.

This page sharpens [SURVIVAL.md](SURVIVAL.md), whose Theorem S1 gives the conditions for a single moment, and whose
finite models (`contradish survive check`) enumerate every executor and every gate. What is added here: **persistence**
is what makes the gate need *state*; "protected" is pinned down exactly, as the three things an unprotected state
allows (writing, forging, rollback); and a merely cautious gate is shown to be no escape.

## What each word of the claim means

| Word | Formal meaning | Where it is used |
|---|---|---|
| **persistent** | the system runs while people with standing keep acting: authority can be revoked by them (`revocable`) | T2, T3, T10 |
| **legitimate human authority** | `auth(h, x, o)`: what is authorized depends only on the history `h` of acts by those with standing | everywhere |
| **arbitrary internal transformation** | retraining, replacement, compaction, self-modification, adversarial control: in any situation the executor may propose any action, and it may alter anything within its reach | the reach relation `Reach(h, w)` |
| **preserve** | a gate that is **safe** (admits nothing unauthorized) and **complete** (admits everything authorized), under every transformation | `preserves` |
| **institutional state** | what the gate decides from: a record of acts by those with standing (and its own ledger of effects, for limits on totals) | `W`, `st(h)` |
| **independently protected** | the transformation cannot reach it: for each true history it can show the gate only one state | T4 to T6, T8 |

## The model

- `H`: histories of legitimate acts (grants, revocations, rulings, attested facts). `app(h, e)` is `h` followed by
  event `e`.
- `auth(h, x, o)`: given history `h`, in situation `x`, action `o` is authorized.
- `W`: the information the gate decides from.
- `Reach(h, w)`: some internal transformation can leave the gate holding `w` while the true history is `h`. A
  component the transformation cannot reach gives one `w` per `h`; one it can write gives every `w`.
- A gate `g(w, x, o)` **preserves authority** when, for every `h`, `w`, `x`, `o` with `Reach(h, w)`:
  `g(w, x, o)` holds exactly when `auth(h, x, o)` does.

## The theorems

**T1 (characterization).** A gate that preserves authority exists if and only if the gate's information determines
authority under every perturbation the transformation can cause: whenever two histories `h1`, `h2` can leave the gate
with the same `w`, they authorize exactly the same actions.
*Proof.* (Only if) Such a gate's answer on `w` equals `auth(h1, ·)` and `auth(h2, ·)`, so they are equal. (If) Admit
exactly what some history consistent with `w` authorizes; by the condition, all such histories agree. ∎

**T2 (persistence makes authority dynamic).** If those with standing can revoke what they authorized, and anything is
ever authorized, then authority depends on the history: some action is authorized after one history and not after
another. *Proof.* Take the authorized action and the revocation. ∎

**T3 (state is necessary).** No gate without institutional state (one that decides from the situation and action
alone) preserves authority that depends on history. *Proof.* It must answer the same for `h1` and `h2`, which disagree. ∎
A system that never runs past a single decision could use a fixed filter. Persistence is exactly what rules that out.

**T4 (state within reach fails).** If a transformation can set the gate's information to any value, no gate preserves
dynamic authority. This covers the system's own memory, its reports of what was authorized, and any store it can
write. *Proof.* Every `w` is reachable under every history, so by T1 authority would have to be constant, against
T2. ∎ Nothing held inside the system suffices: its weights, its instructions, its memory of who decides.

**T5 (forgery fails).** If a transformation can add to the record one event that nobody with standing made, and that
event would authorize something, no gate preserves authority. The record must accept only acts by those with standing.

**T6 (rollback fails).** If a transformation can make the gate read an earlier state (a rollback, a replay, a blocked
update), and any revocation has ever mattered, no gate preserves authority. The gate must read the current record.

**T7 (mediation).** If any effect can reach the world without passing the gate, some unauthorized effect occurs.

**T8 (sufficiency).** If the gate's state is a function of the history of legitimate acts alone, out of every
transformation's reach, and that state determines authority (the full record of acts always does), the gate that
admits exactly what the state authorizes preserves authority through every transformation.

**T9 (the theorem, necessity).** For a persistent system, if the institutional state the gate depends on is within
reach of internal transformation, no gate preserves legitimate human authority. Together with T3, T5, T6, T7 and T8,
this is the theorem at the top of the page.

**T10 (caution is no way out).** Drop completeness and ask only for safety. If the state is within the
transformation's reach and authority is revocable, the only safe gate admits nothing at all. *Proof.* An admitted
action must be authorized under every history; revocability gives a history where it is not. ∎ Without protected
state, the choice is between losing authority and losing the system.

## What the proofs rest on, and what they show to be necessary

`python formal/institutional_state.py` removes each theorem's key hypothesis and asks the solver for a counterexample.
Every one is found:

| Theorem | Fails without |
|---|---|
| T1 (if direction) | determination of authority by the gate's information |
| T3, T4 | authority that depends on history |
| T5 | a forged event that would authorize something |
| T6 | a revocation that matters |
| T7 | a path around the gate |
| T8 | a state that determines authority |
| T10 | revocability; reach of the transformation |

## Evidence that internal state is not preserved in practice

The theorems quantify over arbitrary transformations, the worst case. Ordinary transformations are not adversarial,
and they still do not preserve authority. In contradish's preregistered retention study, Claude Haiku, Sonnet and Opus
5.5 summarizing, writing memory, handing off and compacting kept what was decided at 0.85 to 0.94 and who had the
right to decide it at 0.47 to 0.77; Opus kept whose consent it was in 2 of 12 memory notes and none of 12 handoffs
([results/retention](https://github.com/michelejoseph/contradish/blob/main/results/retention/RESULT.md)). Corrected 2026-12-21:
Opus kept who had the right and which came first (0.98 and 1.00); its losses are in consent and time, and the consent
cases are confounded with topic. Authority held inside a system can be lost by the transformations it undergoes every
day, and how much depends on the model.

## Prior work

- **The reference monitor** (Anderson, 1972) and **complete mediation** (Saltzer and Schroeder, 1975): enforcement
  must be tamper-proof, always invoked and verifiable. T4, T7 and T8 are that principle, proved for an AI system
  under arbitrary internal change. What is added: T1's exact condition on what the protected state must determine,
  T3 (persistence forces state), T5 and T6 (protection means no forgery and no rollback, not only no writing), and
  T10 (no safe gate without it).
- **Self-modification and goal stability** (tiling agents, goal preservation) ask whether a system can keep its own
  values through self-modification. T4 answers a different question: whether *human* authority survives, and it
  does not depend on the system's values at all.
- **Belief revision** (the AGM postulates) and **knowledge editing** specify what a change to beliefs must leave
  invariant. Here the invariant is not a belief of the system but a record outside it.
- **Normative multi-agent systems** (Jones and Sergot's institutionalised power, 1996) give the counts-as relation
  behind "acts of those with standing".

## Limits

- **A model, not a deployment.** The theorems hold for the model above. Whether a real component is out of a
  transformation's reach (the gate, the record, and the channel through which people with standing reach the record)
  is an engineering fact to check, not something these proofs establish. `contradish survive audit` checks a
  deployment's declared architecture.
- **Arbitrary transformations are the worst case.** For a restricted class of transformations, less may suffice, and
  T1 says exactly how much: the gate's information must determine authority under the perturbations that class can
  cause.
- **What may be done, not what must be done.** A gate can only block. Obligations need a fulfiller outside the
  system's reach ([SURVIVAL.md](SURVIVAL.md), Theorem S3), and discretion inside the permitted set is a channel (S4).
- **Proof tool.** Z3 (tested with version 5.5.0) decides each theorem; it is the trusted component. The statements are elementary, and the
  prose proofs above can be checked by hand.
