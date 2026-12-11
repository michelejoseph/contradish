# Standing intentions (`contradish intent`)

**What you want keeps working while you're away, and comes back to you for what only you can do.**

Instead of a computer that waits for you to tell it what to do, the things you want to accomplish keep finding their
way toward becoming possible. People already let intentions outlive their attention: a standing order with a broker,
a power of attorney, an employee told "keep finding us suppliers under $10 a unit". A standing intention is that,
made exact and checkable.

A person doesn't have to be present for most of the work an intention needs: finding options, getting quotes,
running small trials. They do have to be present for three things:
- **settling** what's genuinely undecided;
- **revising** what they want;
- **answering** for what was done.

A standing intention lets agents work on everything else, continuously, and brings those three back. Intentions
prepare; they don't decide what's undecided. The leverage is that when you come back, the options are already found,
priced and lined up, and you choose in a minute instead of a week.

## An intention

Signed by its owner (Ed25519, with a key from `contradish responsibility keygen`):

| Field | Meaning |
|---|---|
| `want` | what they want, in their words |
| `scope` | the area it covers (`procurement/suppliers`); actions outside it aren't covered |
| `pursued_by` | the agents that may work on it |
| `authorizes` | what those agents may do without asking: `[{"kind": "trial_order", "max_amount": 500}, ...]`. A kind may carry `"irreversible": true` only if the owner explicitly allows irreversible steps of it |
| `reserve` | kinds that always come back to the owner, whatever else it says (`sign_contract`) |
| `basis` | the facts it rests on (`{"current_supplier": "acme"}`): if one changes, the intention is rechecked |
| `reaffirm_days` | how long it stays fresh without the owner saying it still holds |
| `expires` | a hard end |

Later records, each signed by the owner:
- `reaffirm`: it still holds;
- `revoke`;
- a new intention with `replaces`, which retires the old one.

An intention can outlive the wanting. You wanted a cheaper supplier in March; by June you've decided to keep the
current one, for reasons you never wrote down. Reaffirmation and the basis exist so that an intention stops and asks
instead of continuing on autopilot.

## Four verdicts

For each action an agent proposes (`{id, intent, agent, kind, scope, amount, irreversible, at}`), given the facts
known at the time:

| Verdict | When |
|---|---|
| `GO` | the intention is valid and fresh, the agent pursues it, and the action is authorized within its limits. The owner is named as responsible |
| `BRING` | it's within the intention's scope but needs the owner: not authorized, over a limit, irreversible without explicit permission, or a reserved kind. It comes back with what the agent prepared |
| `STALE` | the intention has gone without reaffirmation too long, or a fact it rests on has changed. Nothing proceeds until the owner reaffirms or revises it; the changed facts are named |
| `NO` | no valid intention covers it: unknown, wrongly signed, revoked, replaced, expired, outside its scope, or the agent isn't one that pursues it |

## From the terminal

```bash
contradish responsibility keygen sam --out sam.key            # your signing key, readable only by you
contradish intent new spec.json --key sam.key --out intent.json
contradish intent reaffirm intent.json --key sam.key --out reaffirm.json
contradish intent revoke intent.json --key sam.key --out revoke.json
contradish intent check world.json                            # {"records", "actions", "facts"}
contradish intent certify world.json --out cert.json && python contradish/intent_check.py cert.json
contradish intent demo
contradish intent theory
```

`spec.json` holds the fields above. Reaffirming or revoking with a key that isn't the owner's is refused.

## The demo

Maya signs three intentions:
- **A cheaper supplier:** quotes and trial orders up to $500 without her; contracts always come back.
- **Office space:** her team was 12 when she signed it.
- **A conference booth:** she revokes it.

She reaffirms the supplier intention on November 20, and agents work on the three while she's away:
- **The quote and the $300 trial go ahead** without her, in her name.
- **The $800 trial and the two-year contract come back to her**, with the option already found: Brightline, $8.90
  a unit, 10-day delivery.
- **An agent that doesn't pursue the supplier intention is refused**, and so is a booth quote under the revoked
  intention.
- **By January the supplier intention is stale:** it has gone a month without her saying it still holds.
- **The office search is stale too:** it rested on a team of 12, which is now 20.

## Properties

`contradish intent theory` checks these on random worlds:

1. **Arrival order.** Shuffling the records and the actions changes no verdict.
2. **The person keeps what's theirs.** Every GO is an authorized kind within its limits, not reserved, and not
   irreversible unless irreversible steps of that kind were explicitly authorized.
3. **Freshness.** Every GO falls within the intention's validity: signed; not revoked, replaced or expired;
   reaffirmed within its window; its basis unchanged; by an agent that pursues it; inside its scope.
4. **Reaffirmation.** The owner's reaffirmation on the action's date turns a STALE that was only a lapse into
   something else. A reaffirmation signed by anyone else changes nothing.
5. **Forgery.** Changing any field of a signed record without re-signing has the same effect as deleting it.
6. **Responsibility.** Every GO names the intention's owner as responsible.

On seeds 0, 1 and 2 with 600 worlds each, all six hold, over 8,074 proposed actions: 1,573 GO, 2,215 BRING, 1,846
STALE and 2,440 NO.

## Certificates

`contradish intent certify` writes a `contradish.intent_cert/1`. `contradish/intent_check.py` uses only the standard
library and loads only `ed25519.py` from beside it. From the signed records, the proposed actions and the facts alone,
it re-derives each action's verdict, and that every GO names the owner as responsible. It agreed with contradish on
500 random certificates. It rejects:
- a reserved contract marked GO;
- a stale intention marked GO;
- responsibility shifted onto the agent;
- any edit to the inputs.

## How it fits with the rest

- **Responsibility** (docs/RESPONSIBILITY.md): what is done under an intention is the owner's, because they signed
  what they authorized.
- **Foreclosure** (docs/FORECLOSE.md): irreversible steps come back unless explicitly authorized.
- **Stale decisions** (docs/STALE.md): the same idea one level up. An intention whose basis has changed is rechecked
  rather than pursued.

## Limits

- **One person's intentions, pursued by their own agents.** Intentions finding each other ("I want to sell X" meeting
  "I want to buy X") would turn this into a marketplace. That's valuable, but it brings spam, manipulation and
  platform economics, so it's deliberately not here yet.
- **Facts are what the caller supplies.** If the facts passed in are wrong, a changed basis goes unnoticed. Facts with
  provenance (docs/ASK.md, docs/EXCHANGE.md) narrow that.
- **Kinds and amounts are as honest as the agent's declaration.** An agent that calls a contract a quote is outside
  what this can see; execution receipts (docs/EXECUTION.md) put the check where the action happens.
- **It does not judge whether an authorized step is wise**, only whether it is within what the owner signed.
