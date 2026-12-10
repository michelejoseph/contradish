# Responsibility, conserved (`contradish responsibility`)

Intelligence is becoming abundant. Responsibility isn't. When an agent acts, someone has to answer for it, and today
nobody can prove who. Responsibility disappears into "the agent decided", or lands on whoever happens to be nearest.

`contradish responsibility` keeps a signed record of who is responsible for what. For every decision an agent or a
person took, it names the people accountable for it, with the chain that makes them so. Anyone can re-derive that
answer from the signatures, without trusting contradish or the organization.

## One rule: responsibility is conserved

It can be transferred, but it is never created, split away or dropped.

- **No orphans.** Every decision names people. An agent is never the last name on the record: it cannot be held
  responsible, so it cannot hold responsibility, and it cannot accept it.
- **Transfer needs acceptance.** Delegating authority moves no responsibility. Responsibility moves only when the
  person receiving it signs that they accept it. An offer nobody accepted changes nothing.
- **No laundering.** Passing a decision through agents, or agents of agents, never sheds responsibility. It stays with
  whoever holds the scope, however long the chain of delegation.
- **Deployment.** Whoever deploys an agent co-signs its entry, and answers for anything it does outside the authority
  it was delegated.

This is the principle that the absence of a prohibition is not a grant (docs/DELEGATION.md), applied to
accountability: nothing becomes someone's responsibility unless they took it on.

## Records

Each record is signed (Ed25519) by the party it binds.

| Record | Fields | Signed by |
|---|---|---|
| `member` | name, key, kind (person or agent), operator | the organization's root key; an agent's entry also by its operator |
| `assign` | scope, holders, at | the root key: these people hold this scope |
| `transfer` | scope, from, to, at | `from`, a holder: an offer only |
| `accept` | transfer, at | `to`, a person: only now does responsibility move |
| `delegate` | scope, from, to, at | `from`, a holder or delegate: authority to act, not responsibility |
| `decision` | id, scope, actor, action, at, basis | the actor; `basis` can name a contradish certificate |

Scopes are paths: `claims` covers `claims/auto` and `claims/auto/eu`. A transfer of a narrower scope moves only that
part.

## Four verdicts

| Verdict | When | Who answers |
|---|---|---|
| `ACCOUNTABLE` | the actor held the scope, or was delegated it by a chain from a holder | the holders of the scope |
| `OUTSIDE` | the actor acted without authority over the scope | an agent's operator; a person acting outside their scope answers themselves. The scope's holders are named too |
| `ORPHANED` | the actor is not a known member, or is an agent nobody co-signed as its operator | nobody can be named: the failure this record exists to catch |
| `MISRECORDED` | the decision's signature does not check, or its fields are malformed | |

Offers nobody accepted are listed as pending. Records that don't count (a bad signature, an agent accepting
responsibility, a transfer offered by someone who didn't hold the scope) are listed as set aside, with the reason.

```bash
contradish responsibility demo
contradish responsibility trace contradish/templates/responsibility_example.json
contradish responsibility certify FILE --out cert.json && python contradish/responsibility_check.py cert.json
contradish responsibility keygen dana --out dana.key        # a new key; prints the public key
contradish responsibility theory
```

## The demo

Northwind gives Dana responsibility for claims. Dana hands auto claims to Lee, who accepts, and offers home claims to
Sam, who never accepts. Lee deploys two agents and delegates auto claims to one, which delegates on to the other. Lee
also tries to hand glass claims to the first agent itself. A fourth agent, which nobody deployed, decides a travel
claim.

- **c-101** (an auto claim, paid by the first agent): Lee, by delegation.
- **c-103** (a glass claim, paid by the second agent through two delegations): still Lee. The chain doesn't shed it.
- **c-102** (a home claim, paid by the first agent, which had no authority over home claims): **OUTSIDE**. Lee
  answers, as the person who deployed it. Home claims are still Dana's, because Sam never accepted.
- **c-104** (the travel claim): **ORPHANED**. Nobody can be named, and the record says so.
- Lee's attempt to hand glass claims to an agent is set aside: an agent cannot accept responsibility.

## In code

```python
from contradish import responsibility as R

dana = R.load_key("dana.key")                       # from contradish responsibility keygen
t = R.transfer("claims/auto", "dana", "lee", "2026-11-02", dana)
a = R.accept(t, "2026-11-03", R.load_key("lee.key"))
...
res = R.trace(ROOT_PUBLIC_KEY, records)
res["results"]        # per decision: verdict, accountable, why, and the delegation chain
```

## Properties

`contradish responsibility theory` checks these on random organizations:

1. **Arrival order.** Shuffling the records changes nothing.
2. **No orphans.** Every decision that is not ORPHANED or MISRECORDED names at least one person, and never an agent.
3. **Acceptance.** With every acceptance removed, who holds what is exactly what the assignments alone give.
4. **Conservation.** A scope has holders exactly when an assignment covers it: transfers never empty a scope, and
   never fill one nobody was given.
5. **No laundering.** Handing an authorized decision on through one more agent changes nobody's accountability.
6. **Forgery.** Changing any field of a signed record without re-signing has the same effect as deleting it. A forged
   decision is still listed, as MISRECORDED.

All six hold on seeds 0, 1 and 2 with 300 organizations each: 3,623 decisions, of which 451 were accountable, 2,693
outside and 479 orphaned. The random organizations are deliberately disorderly, so most decisions fall outside
authority.

## Certificates

`contradish responsibility certify` writes a `contradish.responsibility_cert/1`. `contradish/responsibility_check.py`
uses only the standard library and loads only `ed25519.py` from beside it. From the root key and the records alone, it
re-derives:
- membership;
- which transfers were accepted;
- who held each scope when each decision was taken;
- who was authorized to act;
- every verdict, every accountable person and the pending offers.

It checks each delegation chain shown link by link. It agreed with contradish on 300 random certificates. It rejects:
- blame moved to someone else;
- an orphaned decision presented as accounted for;
- hidden pending offers;
- a forged delegation chain.

## Limits

- **Keys stand in for people.** The record shows that the holder of a key signed. Binding that key to a person (key
  custody), and the organization's root key to the organization, happens outside it; docs/ORG.md anchors a root key to
  a web domain.
- **Responsibility is not liability.** The record establishes who took on responsibility for a scope, and how. Whether
  that person is legally liable for a given outcome is for contracts, law and courts.
- **Revocation and expiry are not modeled yet.** A delegation lasts until the record is replaced; a holder gives up a
  scope by transferring it, accepted.
- **Only signed decisions are covered.** An agent that acts without writing a decision record is outside it. Pairing
  the record with execution receipts (docs/EXECUTION.md), where the system that acts refuses unrecorded actions,
  closes that gap.
- **Times are what the records say.** A seal (docs/SEAL.md) or the public record (docs/RECORD.md) makes the history
  tamper-evident.
