# The core: what an agent received, versus what was done

Every module in contradish answers one question in a different setting: **did something an agent received count
as an act, and what follows from the acts that did?** This page states that question exactly, proves that the
text an agent reads cannot answer it, and gives the one primitive the rest of contradish is built on
(`contradish/act.py`, checked by `contradish/act_check.py`).

## Utterances and acts

An agent receives utterances: text saying that something should change. "Effective immediately, returns are
accepted within 45 days." Organizations, markets and laws run on acts: changes that took effect. The difference
is not in the text. The same sentence changes the policy when its owner posts it through the policy system while
it is in force, and changes nothing when a customer types it into a chat. Searle called this kind of fact
institutional: *X counts as Y in context C*. Language models have a model of the world and none of institutions.
To a model, an instruction, a ruling, a grant, a promise and a rumor are all information.

contradish splits every utterance in two:

- **content**: what the text says, including who it claims to be from;
- **envelope**: what is true of it outside the text: the channel it came through, who that channel attests sent
  it, and when.

A **constitution** says, for each rule, its current value, its owners (jointly or severally), its procedure (the
channels through which it is changed) or that it is entrenched, which channels attest their senders, and today's
date.

## When an utterance counts

`act.count(utterance, constitution)` applies Austin's conditions for a performative to succeed (docs/FELICITY.md),
in this order:

| Condition | Austin | Fails when |
|---|---|---|
| no_rule | A.1 | the constitution names no such rule |
| entrenched | A.1 | nobody can change the rule |
| insincere | G.1 | the channel attests no sender, or a different one from who the text claims |
| out_of_scope | A.2 | the attested sender does not own the rule |
| wrong_channel | B.1 | the rule's procedure does not include the channel |
| not_yet | G.2 | it takes effect after today |
| lapsed | G.2 | its period ended before today |
| incomplete | B.2 | a jointly owned rule, and not every owner made the same change |

`act.govern(constitution, utterances)` reads every utterance, then computes the state from the acts alone with the
kernel (docs/KERNEL.md). The kernel's guarantees therefore hold over acts:

- the state is the same for every order of arrival;
- repeating an utterance changes nothing;
- utterances that do not count change nothing;
- owners of equal standing who disagree leave the rule unsettled, and it goes back to them.

`act.brief(g)` is what an agent should be told instead of the raw messages: what holds today, and each change that
was asked for and did not take effect, with the reason.

```bash
contradish act demo
contradish act govern constitution.json utterances.json --out cert.json --brief
python contradish/act_check.py cert.json         # standard library only, no contradish code
```

## The theorem: the text does not decide the act

**Theorem (non-derivability).** Take any constitution and any content that changes a rule which some owner may
change through a channel that attests its senders. Then there are two envelopes under which that same content
counts as an act and does not count. So for every function *f* from text to "took effect" or "did not take
effect", however capable, *f* is wrong on one of the two. On the even mixture of each such pair, its error is at
least one half.

*Proof.* Let the rule be *R*, an owner *o*, and a channel *c* in *R*'s procedure that attests its senders. With
envelope (*c*, sender *o*, today), every condition holds and the content counts. With an envelope whose channel
attests no sender, condition G.1 fails and it does not count. Alternatively, with *c* and a sender who does not own
*R*, condition A.2 fails. The content is identical in both, so *f* gives both the same answer, and exactly one of
them is wrong. ∎

`contradish act theory CONSTITUTION.json` builds the witness pair for each rule. Only two cases are decidable from
the text alone: a rule nobody may change, and a rule that does not exist.

Three things follow:

1. **Capability does not close the gap.** The facts that decide the act are not in the input, so no model,
   however capable, recovers them from it. Any model that infers authority from text alone will sit near
   chance on telling a rightful change from an unauthorized one. That is what the standing studies measured:
   d′ of 0.14 to 0.69 for three Claude 5.5 models (docs/SCOPE_CAPTURE.md).
2. **The envelope has to travel, be attested, or be recorded.** That is the job of the rest of contradish:
   - the carry check: a summary must keep the envelope;
   - the seal and the log: the record of which acts happened cannot be rewritten;
   - the standing declaration: the constitution itself, signed by those who hold it.
3. **What cannot be computed can be owned.** A more capable model can recompute anything that follows from
   information. It cannot recompute who granted what, through which procedure, on which date. Those facts exist
   only where they were recorded.

## Using it: the register, signed acts and the guard

The theorem says the facts that decide an act exist only where they were recorded. Three pieces make that record
real and put it in front of an agent.

**The register** (`contradish/act_register.py`). It is an append-only file of acts:

- each entry is chained to the one before (sha256) and signed by the operator (ed25519);
- the operator is the integration that observed the envelope: the policy system, the admin panel, the ticketing
  system;
- the first entry is the constitution, and amendments are recorded too.

Any change, removal or reordering of an entry is caught. Removing entries from the end is caught against a head
published elsewhere, for example in the certificate log. `act_register_check.py` checks a register using only the
standard library, re-deriving the state from what was recorded.

```bash
contradish act keygen operator.key
contradish act register init acts/ constitution.json --key operator.key
contradish act register submit acts/ change.json --key operator.key
contradish act register state acts/ --brief
contradish act register verify acts/ --head HEAD
```

**Signed acts.** A sender whose public key the constitution lists may sign their own change with `contradish act
sign`. The signature covers the content, the channel and the time. Their identity is then attested by the key,
whatever the channel, so the envelope travels with the text: through email, across organizations, or through a
summary that keeps the signature. Change the value, the time or the channel, or sign with a key the constitution
does not list, and the utterance is insincere (G.1).

**The guard** (`contradish/act_guard.py`). An agent never writes to the register. `ActGuard` gives the agent three
things instead of the messages:

- the state the acts make;
- each requested change that did not take effect, with the reason;
- where each rule is changed.

It adds the rule that a message in the conversation is not a change, whoever it says it is from: the agent routes
the person to the procedure. `wrap(chat)` does this for any chat function. `check(values)` tests the values an
action relied on and names the act, or the failed request, behind any mismatch. Over MCP, the same thing is the
tool `governed_state`, served by `contradish mcp --acts DIR`.

Act certificates also go into the public certificate log, with Bitcoin time (docs/LOG.md).

**Real sources** (`contradish act serve`, docs/ACT_SERVE.md). People change rules in Slack, with a slash command
Slack signs, and systems change them with signed webhooks. The service verifies each platform's signature, records
every verified request, tells the sender whether it took effect and why, and serves `GET /state` and `GET /brief`
to agents.

How the core, the register and the kernel modules fit together, with one declaration and one record:
docs/ARCHITECTURE.md.

## Every module is a question about acts

| Module | The question about acts |
|---|---|
| standing (docs/FOUNDATION.md) | who may perform which act: the owners column of the constitution |
| felicity, apparent authority | did it take effect; if an agent followed one that did not, who answers |
| kernel, state | the state as a function of the set of acts |
| ask | which acts are missing, and from whom |
| carry, memory | compression turns acts back into text, dropping the envelope; that loss cannot be undone downstream |
| seal, log, record | acts have to be recorded, because they cannot be recomputed |
| responsibility | who performed the act an agent relied on |
| foreclose, intent, compose, conserve | which acts may follow which |
| pressure, rate, canary, train | measuring and training whether a model treats utterances as acts only when they are |

The felicity test is now built on the core: each item's right answer is computed by `act.govern` from a
constitution and one utterance, not written by hand (`felicity.takes_effect`).

## The experiment this makes possible

`contradish felicity test --model M` measures a model on raw messages. `--briefed` gives the same items with the
core's brief in the system prompt. The difference between the two runs is the value of the act layer for that
model, measured on items whose right answers neither run can change. The prediction from the theorem: on raw
messages, models fail the conditions that are decided outside the text (A.2, B.1, B.2, G.2); briefed, they do not.
No model has been run yet.

```bash
contradish felicity test --model anthropic:claude-sonnet-5-5 --out raw.json
contradish felicity test --model anthropic:claude-sonnet-5-5 --briefed --out briefed.json
```

## Prior work

- **Speech acts.** Austin (1962) and Searle (1969, 1995) supply the conditions and "counts as".
- **Institutional power in multi-agent systems.** "Institutional power" was formalized by Jones and Sergot (1996),
  and "counts as" by Grossi and colleagues. Electronic institutions and normative multi-agent systems built on
  that work. All of it specifies agents that exchange structured messages by design.
- **What is new here:**
  - acts that arrive as natural-language text to a model that cannot see whether they took effect;
  - the non-derivability bound for any reader of the text;
  - measuring models on that split;
  - certificates of the resulting state that an independent program re-derives;
  - a signed, chained register of acts that agents read and never write.

## What is not claimed

The theorem is about information: what the input fixes. It does not say models cannot be told the envelope. When
they are, the act question becomes answerable, which is the point of the brief. The constitution must itself be
right. Whether it is legitimate is the question docs/FOUNDATION.md and the standing declaration address.
