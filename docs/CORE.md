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
channels through which it is changed) or that it is entrenched, and optionally who may revoke or suspend it; which
channels attest their senders; today's date; and optionally its time zone.

## When an utterance counts

`act.count(utterance, constitution)` applies Austin's conditions for a performative to succeed (docs/FELICITY.md),
in this order:

| Condition | Austin | Fails when |
|---|---|---|
| no_rule | A.1 | the constitution names no such rule, or no such act on it (an unknown op; revoking a rule that is not jointly owned; revoking or suspending a fact) |
| entrenched | A.1 | nobody can change the rule |
| insincere | G.1 | the channel attests no sender, or a different one from who the text claims |
| out_of_scope | A.2 | the attested sender has no right to this act on the rule (to set it: an owner; to revoke or suspend it: a declared holder of that right) |
| wrong_channel | B.1 | the rule's procedure (or, for a suspension or resumption, its emergency procedure) does not include the channel |
| malformed | B.1 | a time it carries (`effective`, `until`, the envelope's `at`, an obligation's `due`) is not a real date or time in the accepted form |
| not_yet | G.2 | it takes effect after today |
| lapsed | G.2 | its period ended before today |
| incomplete | B.2 | a proposal on a jointly owned rule that every owner never matched; it changes nothing |

### Time

`today` is a calendar day in the constitution's zone: `"timezone"` is `"UTC"` (the default), a fixed offset such as
`"-07:00"`, or an IANA name such as `"America/Denver"` (daylight saving followed). The register, `certify` and
`watch` compute today in that zone too. A time is a date `YYYY-MM-DD`, or `YYYY-MM-DDTHH:MM` with optional `:SS` and
a fraction of 1 to 6 digits, optionally followed by `Z` or an offset `+HH:MM`/`-HH:MM` (ASCII digits only; the same
on every Python version, and the same in `act_check.py`). Anything else makes the act `malformed`; it never stops
the rest from being read. A time with an offset is converted into the constitution's zone; a time without one is
read as already in it.

- **Has it begun?** An act takes effect on its `effective` time, else the time it was sent. It counts if that falls
  on or before today, by calendar day: a change sent at 02:49 today counts today.
- **Has it lapsed?** An act with `until` lapses only once that calendar day is before today; `until` is inclusive.
- **Which came first?** Acts on a rule are ordered by instant (in UTC, so the hour repeated when clocks go back is
  ordered correctly): effective time, then the time it was sent, then id.
  A bare date means the start of that day, so of two changes effective the same day the later-sent wins, and a
  change effective on a date sorts before one sent at a time of day on that date. Facts are ordered by when they
  were observed alone; records of the same moment that disagree stay unsettled.

### Acts on a rule

An act on a rule sets it (`"op": "set"`, the default), revokes a joint decision (`"revoke"`), or suspends or
resumes the rule (`"suspend"`, `"resume"`). These are different rights, declared separately; holding one does not
give another.

- **Ordinary amendment.** An owner sets the value. On a rule owned severally, each owner's latest act is their
  position; positions that agree are the value, and positions that differ leave it unsettled unless a precedence is
  declared.
- **Joint decision.** On a jointly owned rule (`"joint": true`), a decision takes effect at the moment every owner's
  latest proposal is the same value, and **stays in force until a later joint decision**. A proposal that every
  owner never matched changes nothing: it is reported as `incomplete`, with the decision that stays in force, and it
  cannot silently undo a decision already made.
- **Unilateral revocation.** Revoking a joint decision requires a joint decision unless the rule declares otherwise:
  `"revoke": ["name", ...]` (the holders need not be owners, for example a regulator) or `"revoke": "any_owner"`.
  A revocation returns the rule to `"revoke_to"` (default: its initial value) and spends the consents given before
  it, so the earlier decision returns only if every owner proposes it again. Revocation rights are declared only on
  jointly owned rules; the sole owner of a rule changes it directly. A revocation is not an amendment: a revoker who
  is not an owner cannot set a value.
- **Expiration.** An act with `until` stops counting after that day. A joint decision made of proposals that have
  lapsed no longer stands, and the rule falls back to the previous joint decision still in force (or the initial
  value). For a pause that should end, use suspension; for a decision that should end on a date, give its
  proposals `until`.
- **Emergency suspension.** `"suspend": ["name", ...]` with `"suspended_value"` (what holds while suspended) and,
  optionally, `"emergency_procedure"` (the channels suspensions and resumptions come through, in place of the
  ordinary procedure). The latest `suspend` or `resume` act by any holder decides whether the rule is suspended; a
  suspension may carry `until`. Facts cannot be suspended. A suspension
  overrides the value, an unsettled one included, and keeps what it paused: `govern(...)["suspended"][rule]` names
  who suspended it, since when, until when, and the underlying value. When the suspension ends, the underlying value
  holds again, including any joint decision made while it was suspended. In the kernel law a suspendable rule has a
  virtual owner `(suspension)` that takes precedence over every other, and `act.kernel_events(g)` gives the acts as
  kernel events, so the approval gate and every kernel module (ask, stale, foreclose, compose) see a suspension
  exactly as `govern` does.

Certificates made under these semantics are `contradish.act_cert/2`. `act_check.py` re-derives readings, state and
suspensions, and names a `contradish.act_cert/1` certificate as made under the earlier semantics.

### Corrections (December 2026)

A frozen external benchmark (60 synthetic cases, written blind from a one-page specification by an agent that never
saw this code) found two defects in the earlier behaviour. They are recorded here; the original results,
failures included, are kept unchanged with the benchmark in the private evaluation repository.

1. **Same-day changes.** The not-yet check compared the full timestamp of a message with today's date as strings,
   so `"2026-11-16T02:49" > "2026-11-16"` and a change sent earlier today was treated as not yet in force (when the
   caller passed a time of day and no `effective` date; `act_ingest` passes dates and was not affected). Times were
   also ordered as strings, so times in different offsets could be ordered wrongly.
2. **Joint decisions.** Only each owner's latest proposal was compared. A co-owner's later unmatched proposal
   therefore made every joint change fail, and the rule reverted to its initial value: one owner could undo a
   jointly agreed limit alone. Contradish scored 50 of 60 against 60 of 60 for the specification's reference and
   for three blind LLM critics; all 10 joint-persistence cases failed on this cause (one was masked by defect 1).

Both are fixed as described above, with regression tests in `tests/test_act_semantics.py`, and
`contradish/act_check.py` re-derives the corrected semantics independently. The fixes were designed after seeing
the failures, so a rerun of the same benchmark is not a held-out result.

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
