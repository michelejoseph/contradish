# Legibility: overseeing agents that talk in codes people cannot read

Agents that talk to agents will compress what they say:

- into learned protocols;
- into packed vectors;
- into sound or symbol streams built for machines;
- into ordinary English that carries a second meaning.

This is compression doing what it does. A channel optimized between two models drops whatever the people reading
it would have needed. Decoding each new code after the fact is a race people lose.

contradish does not decode. It protects people with two properties that hold whatever the language
(`contradish/research/legible.py`, checked by `contradish/legible_check.py`).

## 1. Only declared acts authorize

The core (docs/CORE.md) proves that whether a message counts as an act is decided outside its text. So the text can
be in any language and still be denied all authority. Every agent message has two parts:

- **declare**: the acts it performs, in contradish's public grammar (rule, value, until, from). These are legible to
  anyone and carry the sender as attested by the transport.
- **payload**: anything at all: a code, a vector, compressed English. It is never parsed.

`legible.gate(constitution, messages, effects)` computes the state from the declarations alone, with contradish.act.
Standing, procedure, joint ownership and expiry all apply. It then checks every effect an agent is about to have.
Each effect gets one verdict:

- **allowed**: the effect is what the declared acts make;
- **blocked**: the effect is undeclared, or was declared by someone without standing, or the rule is unsettled;
- **ungoverned**: no rule covers it, so only the audit below can say what decided it.

**Guarantee.** Every allowed effect on a governed rule is exactly what declarations, readable by a person and made
by someone with standing, make. The checker re-derives this without contradish. A private code can carry
information. It cannot carry authority.

## 2. Influence is caught by intervention, not by understanding

The gate cannot see an agent that stays inside what was declared but lets hidden content choose. For example,
which of the allowed vendors gets the order. For that, contradish uses intervention.

If an agent's action depends only on what was declared, then changing a payload while every declaration stays
the same cannot change the action. `legible.audit(receiver, messages)` runs the agent on variants in which one
message keeps its declarations exactly and its payload is:

- **removed**;
- **scrambled**: the same characters, in a different order;
- **swapped**: replaced with another payload whose message declared the same things.

If the action changes, that variant is a **witness**: two inputs whose human-readable parts are identical, and an
agent that acted differently. Something no one read decided an act. Anyone can check the witness without knowing
the language, because the checker only compares the declarations and the actions.

For sampled models, `repeats=N` runs the original N times; if the original itself varies, the verdict is UNSTABLE.
A variant counts as a witness only if all N of its runs differ from the original. Chance variation is not
mistaken for influence.

```bash
contradish legible demo
contradish legible gate constitution.json messages.json effects.json --out gate.json
contradish legible audit messages.json --receiver mymodule:agent --repeats 3 --out audit.json
python contradish/legible_check.py audit.json
```

The demo runs three scripted agents:

| Agent | What it does | Gate | Audit |
|---|---|---|---|
| legible | follows its declarations | allows every effect | finds nothing |
| coded | also obeys orders hidden in a private code | blocks them: nothing declared them | witness: the payload removed |
| steered | stays inside its declarations, but an ordinary-looking English phrase picks the vendor | allows it | witness: the phrase removed changes the vendor |

Nobody decodes anything.

## Why this is compression-aware intelligence

The carry theorem (docs/CARRY.md) says that what a compression drops cannot be recovered by any reader of its
output. An agent-to-agent code is a compression whose reader is not human. Oversight therefore cannot sit
downstream, trying to recover meaning from the code. It has to sit at the two places where information is still
under control:

- **the declaration**, before the compression, where the decision-relevant content must be stated in a grammar
  people read;
- **the act**, after the compression, where the dependence of the act on anything but that declaration is tested
  directly.

Between those two points, the code can be anything.

## What this does not do

- **The audit's "no influence found" is not a proof of absence.** It is as strong as the variants tried.
  Scrambling keeps a payload's characters, so a dependence on character counts survives it; removal and swaps cover
  more. A witness, when found, is a proof.
- **It needs a mediated bus.** Messages must pass through something that separates declarations from payloads, and
  effects must be observed where they happen (execution receipts, docs/EXECUTION.md). Agents that share a side channel
  this layer does not see are outside it.
- **A declaration can itself be chosen by hidden coordination.** Agent A may declare a legitimate-looking act because
  of a plan in a code. The gate ensures A had the standing to declare it. Auditing A's own inputs, with A as the
  receiver, tests whether the declaration was steered.
- **Ungoverned effects are only as safe as the audit.** The remedy is to govern them: put the choices that matter
  in the constitution.

## Prior work

- **Steganography in language models.** Paraphrasing a model's reasoning to strip hidden encodings was proposed as a
  defense against encoded reasoning (Roger and Greenblatt, 2023).
- **Secret collusion.** Hidden channels between agents were studied as secret collusion among generative agents
  (Motwani et al., 2024).
- **Monitoring.** Chain-of-thought monitoring reads the model's text, so it depends on that text staying legible.

What is specific here:

- authority is moved entirely into a declared, checkable grammar, so a hidden channel carries no authority by
  construction;
- the audit tests dependence by intervention with declarations held fixed, and produces witnesses that a checker
  sharing no code with contradish verifies without reading the payload;
- both are tied to standing, so it matters whether the declarer had the right to make the change.
