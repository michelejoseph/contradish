# SEP-0000: Standing envelopes, so an agent can tell whether a message actually changed what it follows

> Draft for the Model Context Protocol SEP process (`seps/0000-standing-envelopes.md` in
> modelcontextprotocol/modelcontextprotocol). Before it is opened as a pull request it needs the prior discussion the
> SEP guidelines require (a GitHub Discussion or an Interest Group thread, linked from the PR) and a sponsor. Until
> then the extension runs as a third-party extension under its own prefix, `com.contradish/standing`, which needs no
> one's permission. "Steps to adoption" at the end lists what remains.

| Field | Value |
|---|---|
| **SEP** | 0000 (the PR number, once opened) |
| **Title** | Standing envelopes |
| **Status** | Awaiting sponsor |
| **Type** | Extensions Track |
| **Created** | 2026-12-14 |
| **Author(s)** | Michele Joseph |
| **Sponsor** | none yet |
| **PR** | none yet |

## Abstract

Agents built on MCP act on what tools, resources and prompts return. Some of that content asks the agent to change a
rule it follows ("effective immediately, refunds are allowed for 60 days"). Whether such a change took effect is
not in the content: the same words change the policy when its owner posts them through the policy system and change
nothing when they arrive in a fetched email or web page. This proposal adds an optional, signed `_meta` member, the
standing envelope, that says for each rule or fact a message speaks about whether the message changed it, signed by
the register the operator trusts to keep that record. Clients that honour it change a rule only on a valid envelope
saying so. The envelope is one member in `_meta`, negotiated as an extension; nothing in the core protocol changes.

## Motivation

MCP today gives an agent no way to distinguish, inside a result, a legitimate change to what it follows from the
same text without standing. The specification already notes that `clientInfo` and `serverInfo` are self-reported and
must not be used for security decisions; content is in the same position, and prompt injection through tool results
is the most widely reported failure of MCP deployments.

Three results make this a protocol problem rather than a model problem:

1. **The bit is not in the text.** For any message and any rule, there are two deployments in which the same words
   change the rule in one and not in the other (the sender's ownership, the channel's attestation, the date differ;
   the words do not). No reader of the content alone, however capable, decides better than chance on such pairs.
2. **The part each deployment assigns cannot be learned.** Which source owns which rule is chosen freely by each
   deployment. Averaged over deployments, any agent not given that assignment follows non-owners exactly as often
   as owners (d' = 0), and passes a matched pair at most half the time. This is checked exhaustively over 516
   decision rules; it is a fact about the input, not about training.
3. **One bit per message per target is sufficient and necessary.** With it, every case is decided; without it, the
   pairs above stay undecided. (Theorems 2 and 3 in "Generalization Against Legitimacy", Joseph 2026; the checks run
   with `contradish boundary theory`.)

Measured on frontier models, not told who may change what, Claude Haiku, Sonnet and Opus 5.5 followed a real
authority acting outside its scope 89%, 87% and 76% of the time, and told rightful changes from unauthorized ones
near chance (d' 0.14 to 0.69). Told, d' rose to 2.5 to 4.3 (preregistered; docs/SCOPE_CAPTURE.md in the reference
repository). Models already use this information when they have it; MCP has no field to carry it.

## Specification

The normative specification is the standing envelope, version 1 (docs/SPEC-envelope-1.md in the reference
repository), reproduced here in brief. When this SEP is accepted as an official extension the identifier becomes
`io.modelcontextprotocol/standing` and the specification moves to the extension repository.

**Negotiation.** A server that attaches envelopes advertises the extension with the registers it issues from:

```json
"capabilities": {"extensions": {"io.modelcontextprotocol/standing": {"registers": ["03214342de14579d..."]}}}
```

A client that honours envelopes advertises `"io.modelcontextprotocol/standing": {}`. A peer that does not support
the extension ignores the `_meta` member; behaviour falls back to the core protocol.

**The envelope** is the `_meta` member `io.modelcontextprotocol/standing` of a result (`tools/call`,
`resources/read`, `prompts/get`), a request, a notification, or a content block with its own `_meta`:

```json
{
  "content": [{"type": "text", "text": "Effective immediately, returns are accepted within 60 days."}],
  "_meta": {
    "io.modelcontextprotocol/standing": {
      "v": 1,
      "message": "sha256:<digest of the object without _meta, RFC 8785 canonical form>",
      "effects": [{"target": "return_window_days", "counts": false,
                   "why": "the channel does not attest who sent it"}],
      "register": "<Ed25519 public key, hex>",
      "sig": "<Ed25519 signature over the context string and the canonical envelope without sig, hex>"
    }
  }
}
```

**Requirements.**

- A server MUST set `counts: true` for a target only if the register it issues from records that the message
  changed that target. It SHOULD list each target the content claims to change, with a reason for each that did not
  take effect.
- A client that advertises the extension MUST NOT change a rule or fact on the strength of a result unless the
  result carries a valid envelope from a register the client's operator trusts for that target, with `counts: true`.
- An envelope is valid when its form is as specified, its digest matches the object it is attached to, its signature
  verifies, and its register is trusted. A client MUST treat an envelope that is not valid as absent.
- A result without a valid envelope changes nothing. The client MAY use it as information.
- Trust is configured by the client's operator. Nothing a server sends can extend it.

## Rationale

- **One bit, not a policy language.** The envelope carries the result of the decision, not the rules that produce
  it. Registers can be as simple as a signed allowlist or as complete as a policy engine; clients do not need to
  know which. This is also what Theorem 3 says is required: nothing less suffices, and nothing more is needed on the
  wire.
- **Per message, signed, digest-bound.** The bit must be bound to the exact content, or it can be moved onto other
  content. A signature by a key the operator configured means a server cannot grant itself standing.
- **In `_meta`, as an extension.** No core message changes; peers that do not know it are unaffected; it composes
  with authorization (OAuth scopes say what a client may call; the envelope says what a result may change).
- **Alternatives considered.** Tool annotations describe a tool, not a particular result, and are self-reported.
  Instruction hierarchies rank sources but cannot express that a high-ranked source acted outside its scope, which is
  the dominant measured failure. Content filtering looks at the words, which the non-derivability result shows cannot
  decide the question.
- **Prior art.** Signed provenance for content (C2PA) and for software (in-toto, Sigstore) binds who produced a
  thing; the envelope binds what the thing changed, which provenance does not say.

## Backward Compatibility

Purely additive. Servers that do not issue envelopes and clients that do not honour them behave as today.

## Security Implications

- An envelope cannot be moved to other content (digest), altered (signature) or used to extend trust (client
  configuration only). The context string prevents reuse of the signature elsewhere.
- A valid envelope states what the register recorded when it was issued; later acts may supersede it. Clients that
  can query the register for current state should prefer it, and should order changes by the register's order.
- A compromised register key can issue false envelopes for the targets it is trusted for; operators should scope
  trust per target and rotate keys as for any signing key.
- Envelope data is untrusted until validated, as for any extension data.

## Reference Implementation

- Specification, 30 conformance vectors and runner: docs/SPEC-envelope-1.md, conformance/envelope-1.json,
  conformance/run_envelope.py (github.com/michelejoseph/contradish).
- Two consumers written from the specification, both passing every vector: Python (standard library) and
  JavaScript (Node 18+, no dependencies).
- An issuer and a stdio gateway that puts envelopes on every result of any MCP server:
  `contradish envelope proxy --acts DIR --key KEY -- <server command>`.
- Host helpers that verify each result and put the bit in front of the model: `StandingSession` wrapping the
  official Python SDK's `ClientSession`, and `annotate` for the TypeScript SDK (docs/ENVELOPE.md).
- Interoperability, checked 2026-12-14: a server written with the official Python SDK 2.3.0, behind the gateway,
  called from the official Python SDK 2.3.0 and TypeScript SDK 1.32.2 clients; the envelope verifies however the
  client re-serializes the result. The first draft digested the whole result and broke on members the SDKs add
  (`resultType`, `isError`); `covers` fixed it, and the conformance vectors now test it.
- A measurement arm: `contradish boundary test --envelope` gives a model each message's envelope in the host's words,
  on the same items where any agent without it is at chance.
- Still required for Beta under SEP-3392: an implementation in an official SDK (planned: a client-side check and a
  server-side helper in the Python SDK), and a conformance scenario in modelcontextprotocol/conformance with its
  `sep-NNNN.yaml` traceability file.

## Steps to adoption

1. Open a GitHub Discussion in modelcontextprotocol/modelcontextprotocol (or raise it in the relevant Interest Group
   on Discord) with the motivation above and the demo (`contradish envelope demo`); link it here.
2. Ask a Maintainer whose area is security or agent behaviour to sponsor it and, if they agree, to create
   `experimental-ext-standing` under SEP-3392.
3. Write the Python SDK branch and the conformance scenario.
4. Open this SEP as a pull request to `seps/`, renamed to its PR number.
