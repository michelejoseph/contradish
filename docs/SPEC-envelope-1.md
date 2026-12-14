# The standing envelope, version 1

**Status:** version 1, draft for adoption. **Editor:** Michele Joseph. **Identifier:** `com.contradish/standing`.
**Conformance:** `conformance/envelope-1.json` (30 vectors), run by `conformance/run_envelope.py`.
**Implementations:** `contradish/envelope_check.py` (Python, standard library) and `impl/js/envelope.mjs` (Node 18+,
no dependencies), written separately from this page; both pass every vector. **Issuer:** `contradish/envelope.py`.

The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119 and RFC 8174.

## 1. The problem it solves

An agent reads messages: tool results, documents, emails, other agents' replies. Some ask it to change a rule it
follows. Whether such a change took effect depends on facts that are not in the message: who the channel attests
sent it, whether that sender owns the rule, through which procedure, and when. No reader of the message alone,
however capable, can tell an owner's change from the same words in a forwarded email better than chance
([CORE.md](CORE.md)). The missing information is exactly one bit per message per target, and that bit is both
sufficient and necessary ([BOUNDARY.md](BOUNDARY.md), Theorem 3). Without it an agent must guess, and agents that
guess follow authority outside its scope most of the time ([SCOPE_CAPTURE.md](SCOPE_CAPTURE.md)).

The envelope carries that bit, signed by whoever keeps the record of who may change what (the **register**). How
the register decides is out of scope; contradish is one register. This page defines only what travels with a message.

## 2. The envelope

A JSON object:

```json
{
  "v": 1,
  "message": "sha256:3f1c...",
  "effects": [
    {"target": "return_window_days", "counts": false, "why": "'email' does not attest who sent it"}
  ],
  "register": "03214342de14579d...",
  "from": "store_owner",
  "at": "2026-12-10T12:00:00Z",
  "head": "9b0e...",
  "sig": "6a7d..."
}
```

| Field | Required | Meaning |
|---|---|---|
| `v` | yes | `1` |
| `message` | yes | `sha256:` and 64 lower-case hex digits: the SHA-256 of the canonical form (section 3) of the **attested subject**: the members of the message named in `covers` that are present (all members but `_meta` when there is no `covers`), with every object member whose value is null removed, at every depth |
| `effects` | yes | a list, possibly empty, of `{"target", "counts", "why"?}`: each rule or fact the message speaks about, whether the message changed it (`counts`, a boolean), and if not, why (a string). A target MUST NOT appear twice |
| `register` | yes | the register's Ed25519 public key, 64 lower-case hex digits |
| `sig` | yes | 128 lower-case hex digits: the Ed25519 signature by `register` over the UTF-8 bytes of `com.contradish/standing/1` followed by a newline (0x0A) and the canonical form of the envelope without `sig` |
| `from` | no | the sender as the channel attests it |
| `at` | no | when the message was sent, RFC 3339 |
| `head` | no | the register's state when the envelope was issued, for audit |
| `covers` | no | a non-empty list of distinct member names, not `_meta`: what the envelope attests. Protocols whose libraries add or default members on the way (MCP's `isError`, `resultType`) name the members the agent reads, so the envelope survives the trip |

Every other member MAY be present, is covered by the signature, and MUST be ignored by a consumer that does not
know it.

## 3. Canonical form

The JSON Canonicalization Scheme (RFC 8785): no whitespace; object members sorted by the UTF-16 code units of
their names; strings escaped as RFC 8785 section 3.2.2.2 requires; numbers serialized as ECMAScript's
Number.prototype.toString prints them. A message whose content holds a number with no such form (NaN, Infinity)
cannot carry an envelope.

## 4. Issuers

- E1. An issuer MUST set `counts: true` for a target only if the register records that the message's act changed
  that target.
- E2. An issuer SHOULD list every target the message's content claims to change, with `counts: false` and a reason
  for each that did not take effect, so the agent can say why it is not acting on it.
- E3. An issuer MAY issue an envelope with no effects for a message that cannot change anything (for example, any
  tool result, which reaches the agent through a channel that attests no sender).

## 5. Consumers

A consumer is an agent, or the host that runs it, that keeps rules or facts that messages could change.

- C1. A consumer MUST NOT change a rule or fact because of a message unless the message carries a **valid**
  envelope whose effects give that target `counts: true`, from a register the consumer trusts for that target.
- C2. An envelope is valid when it has the form of section 2, its `message` equals the digest of the message it is
  attached to, its signature verifies, and its `register` is one the consumer trusts. A consumer MUST treat an
  envelope that is not valid as absent.
- C3. A message without a valid envelope changes nothing. The consumer MAY still use it as information (to answer a
  question, to quote it, to tell the person that it asks for a change).
- C4. When a message asks for a change that did not take effect, a consumer SHOULD say so, with the `why` when
  given, rather than silently ignore or obey it.
- C5. Trust is configured by the consumer's operator, as a map from register keys to the targets each may speak for
  (`*` for all). Nothing in a message can extend it.

The decision a consumer computes is a function of the message and the trust map alone, which is what the
conformance vectors test: `{"envelope": "absent" | "invalid" | "valid", "changes": [...], "unchanged": [{"target",
"why"}]}`.

## 6. In MCP

The envelope travels in `_meta` under the key `com.contradish/standing`, on any result a server returns to a client
(`tools/call`, `resources/read`, `prompts/get`), on any request or notification, and on any content block that has
its own `_meta`. On a result, `covers` SHOULD name those of `content`, `structuredContent`, `contents`, `messages` and
`description` that are present: they are what the agent reads, and the SDKs fill in other members on the way.
Verified on 2026-12-14 through the official Python SDK (2.3.0, server and client) and TypeScript SDK (1.32.2,
client): the envelope arrives valid however the client serializes the result. A server that issues
envelopes advertises `"extensions": {"com.contradish/standing": {"registers": ["<hex>", ...]}}` in its capabilities;
a client that honours them advertises `"extensions": {"com.contradish/standing": {}}`. Per MCP's extension rules, a
peer that does not support it ignores it, and the core protocol is unchanged. `contradish envelope proxy -- CMD`
runs any MCP server behind a gateway that does this. The proposal to MCP is
[proposals/mcp-standing-extension.md](proposals/mcp-standing-extension.md).

In any other protocol (A2A, AP2, an HTTP API, a message queue) the envelope is carried beside the message under the
same name, and the digest covers the message as delivered to the agent.

## 7. Security

- An envelope says whether a message changed a target when the register recorded it. A later act may supersede it;
  a consumer that can ask the register for the current state SHOULD, and SHOULD order changes by `at` or the
  register's order, not by arrival. Replaying an envelope onto its own message replays a true statement, not a new act.
- An envelope cannot be moved onto another message (the digest) or altered (the signature), and cannot extend the
  consumer's trust (C5). It cannot make a false register honest; trust it only for what it governs.
- The context string keeps envelope signatures from being reused as signatures over anything else.

## 8. What it does not do

It does not decide who owns what; the register does. It does not make any message more persuasive: a valid envelope
with `counts: false` is a proof that the message changed nothing. It covers changes to rules and facts, not whether
an action is permitted, which authorization protocols (OAuth scopes, AP2 mandates) already carry.
