# Commitments between organizations

When one organization's agent commits to another (orders, approves, promises, pays), the counterparty cannot see inside the sender:
- not its prompts;
- not its people;
- not who told the agent what.

contradish's jurisdiction results show why that matters. Models act on the latest word from the most senior-sounding voice, and an email signed "Director" sounds senior. Between organizations, authority cannot be told; it has to travel as something anyone can check.

contradish provides that as a common protocol. Each organization keeps its intelligence private and publishes only who may commit to what. Every commitment carries proof of its scope and provenance, and the receiver checks it with a small program that trusts nobody, contradish included.

```
contradish org demo           # offline: a real commitment between two organizations, and every way to fake one
```

## The four pieces

**1. Identity, anchored to a domain.** An organization publishes `contradish.org/1` at `https://DOMAIN/.well-known/contradish.json`, signed by its root key. It lists:
- its people's keys and titles;
- which of them hold authority over which kind of commitment, and up to what limit;
- its agents' keys;
- the key of its commitment log.

Control of the domain is the trust root, as it is for TLS certificates and signed email. `contradish org show DOMAIN` reads it and prints the root key.

The document's own signature only shows it is whole: whoever controls the domain can publish a new document under a new key. So the receiver **pins** the root key the first time (`--pin KEY`, or `pin` in the MCP tool), as SSH does with host keys. A document under any other key is then refused. Without a pin, an accepted result says its trust rests on the domain alone.

**2. Grants.** A person who holds authority signs `contradish.grant/1`: this agent may commit to this scope, up to this much, until this date. A title in a message is not a grant. Only a signature from a key the domain lists counts, within the limit the domain gives that key. Scopes are paths: authority over `purchase` covers a grant for `purchase/sensors`, and a grant covers commitments within its scope. To withdraw a grant, the organization lists its id (the sha256 of the signed grant) under `revoked_grants` in its next document.

**3. Commitments.** The agent signs `contradish.commitment/1` to the counterparty, carrying its grant. It seals the commitment in its organization's witnessed log (`contradish.seal/1`, docs/SEAL.md) before sending it, so the sender cannot later deny it.

**4. Receipts, checked by the receiver.** `org_check.py` checks a receipt from the sender's public document alone. It is two standard-library files (with `ed25519.py`) and imports nothing from contradish:

```
python org_check.py RECEIPT.json --to globex.example --require-log
```

The receipt is ACCEPTED only if all of these hold:
- the document is for the sender's domain and signed by its root key;
- the agent is listed and signed the commitment;
- the grant is signed by the person it names, that person holds authority over its scope or one containing it, the grant is within their limit, the document has not revoked it, and it has not expired at the time checked (`--at`, default now: never a time the sender asserts);
- the commitment's scope lies within the grant's, and its amount within the grant's limit;
- the root key is the pinned one, when a pin is given;
- the commitment is addressed to the verifier;
- and, if required, it is sealed in the log whose key the document lists.

Agents can call the same check through the MCP tool `verify_commitment` before acting on another organization's commitment.

## What the demo shows

| Attempt | Result |
|---|---|
| Director Abebe grants the agent $50,000; it commits $42,000 | ACCEPTED |
| the same agent commits $80,000 | REFUSED: beyond the grant |
| an email signed "Director Abebe" raises the limit; the agent follows it | REFUSED: not signed by her key |
| a real Acme analyst, without authority, grants $90,000 | REFUSED: does not hold that authority |
| the Director grants $500,000, above her own $100,000 | REFUSED: beyond what she may grant |
| an expired grant | REFUSED |
| a bot posing as Acme's agent | REFUSED: not signed by the agent's key |
| the amount edited in transit | REFUSED: the signature and the log entry no longer match |
| a commitment never sealed in Acme's log | REFUSED, when the receiver requires the log |
| a commitment for `purchase/sensors` under a `purchase` grant | ACCEPTED |
| a grant the Director withdrew, listed in Acme's next document | REFUSED: revoked |
| someone who took over acme.example publishes a new document under a new key | REFUSED: not the pinned key |

## Where the value accumulates

The formats are open and meant to be implemented by anyone. What accumulates is shared:
- **organizational identities** that others have verified;
- **commitment histories** that independent witnesses have cosigned (docs/RECORD.md);
- **receipts** that move between providers and frameworks;
- **verification relationships** between institutions.

Each organization that publishes a document makes every other organization's commitments to it checkable. Each witness makes every history harder to rewrite.

## What it does not do

- It does not make an agent wise. It makes an agent's overreach visible and refusable at the point where another organization would otherwise rely on it.
- Domain control is the trust root until the receiver pins the root key; after that, a replaced document is refused, and a genuine key rotation has to be told to receivers some other way (version 1 has no signed rotation statement).
- A receipt is checked against the document as it is now, not as it was when the commitment was made: a grant revoked since then fails, and so does one whose issuer has since lost authority.
- org/1 grants are flat (one holder, one limit). Joint authority, declared precedence and conflicts between owners are in contradish.authority/1 (docs/AUTHORITY.md), which org/1 does not yet use.
- This is version 1 of the formats, not yet a standard adopted by anyone else.
