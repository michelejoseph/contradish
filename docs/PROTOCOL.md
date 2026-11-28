# contradish.protocol/1: no change without a certificate, between agents

As agents delegate to and modify each other, every change one agent makes to another is a potential attack. One agent might rewrite another's memory, claim authority it doesn't have, replay an old instruction, or send a certificate computed against a different policy. TLS made authenticated, encrypted connections the default between machines. `contradish.protocol/1` aims to make **legitimate, certified, logged change** the default between agents.

An agent accepts a change to its policy or memory from another agent only when all four hold:
- the sender **proves it speaks for a source with standing**, directly or through a signed delegation chain;
- the change carries a **change certificate** that re-derives, says CERTIFIED, and is about *this* agent's policy and current state;
- the certificate is **in the log**, with a receipt, and cosigned by witnesses when a quorum is required;
- the envelope is **fresh, addressed to it, unaltered and not replayed**.

```bash
contradish protocol demo                          # one governed agent, three agents sending it changes
contradish protocol gate trust.json envelope.json # the gate, on one envelope
```

## Wire format

**Keys** are Ed25519 (RFC 8032). Signatures cover a domain-separation prefix followed by the canonical JSON of the object without its `signature`: sorted keys, no spaces, UTF-8.

**Delegation:** `issuer` lets `delegate` act for `source` on `layers` and `clauses` until `expires`.

```json
{"issuer": KEY, "delegate": KEY, "source": "insurer", "layers": ["policy"], "clauses": ["R1"],
 "expires": "2026-12-27T00:00:00+00:00", "signature": SIG}
```

It is signed by `issuer` with the prefix `contradish.protocol/1/delegation\n`. A chain is a list of links in which:
- the first issuer is a key the receiver binds to the source;
- each later issuer is the previous delegate;
- every link is for the same source, unexpired, and no broader than its parent (layers, clauses and expiry);
- the last delegate is the sender.

**Envelope**, signed by the sender with the prefix `contradish.protocol/1/envelope\n`:

```json
{"protocol": "contradish.protocol/1", "id": NONCE, "from": {"agent": "insurer-bot", "key": KEY},
 "to": "pharmacy-agent-7", "sent_at": T, "expires": T,
 "acting_as": "insurer", "delegation": [LINK, ...],
 "change": {"layer": "policy", "update": UPDATE}   or   {"layer": "memory", "after": MEMORY},
 "certificate": CHANGE_CERTIFICATE, "receipt": LOG_RECEIPT, "cosignatures": [WITNESS_COSIGNATURE, ...],
 "signature": SIG}
```

**Acknowledgment.** On acceptance the receiver signs `{envelope digest, certificate digest, agent, key, accepted_at, layer, memory_after}` with the prefix `contradish.protocol/1/acknowledgment\n`. The sender keeps it as proof the change was taken.

## The receiver's trust configuration

```json
{"agent": "pharmacy-agent-7", "key": KEY, "seed": SECRET,
 "sources": {"pharmacy_owner": [KEY], "insurer": [KEY], "pharmacy_record": [KEY]},
 "log_key": KEY, "witnesses": [KEY], "quorum": 0,
 "policy_fingerprint": {"policy": SHA, "memory": SHA}, "memory_digest": SHA}
```

- **`sources`** is where standing meets authentication: it binds the policy's sources to keys.
- **`policy_fingerprint`** is read off certificates of no-op changes against the agent's own policy (`protocol.fingerprints`).
- **`memory_digest`** is its current memory.

`GovernedAgent` keeps all three current as changes are accepted.

## The gate

`protocol_gate.Gate.accept` runs these checks in order and rejects with the first that fails:

| check | rejects |
|---|---|
| `bad_signature` | an envelope altered in transit, or signed by a key other than the one it names |
| `misaddressed` | an envelope for another agent |
| `expired` | an envelope past its expiry, or sent from the future |
| `replay` | an envelope id already received |
| `no_authority` | a sender whose key is not bound to the source it acts for, or is not the end of a chain rooted in such a key |
| `delegation_signature` | a chain link not signed by the previous delegate for the same source |
| `delegation_expired` | an expired link |
| `delegation_broadened` | a link that grants more than its parent |
| `out_of_scope` | a change to a layer or clause the chain does not cover |
| `source_mismatch` | a policy update that names a source other than the one the sender acts for |
| `no_certificate` | a change without a change certificate |
| `certificate_invalid` | a certificate that does not re-derive (change_check) |
| `certificate_refused` | a certificate that says REFUSED |
| `not_this_change` | a certificate for a different update or memory |
| `wrong_policy` | a certificate computed against another policy |
| `stale_state` | a memory change that does not start from the agent's current memory |
| `not_logged` | a missing receipt, or one that does not verify under the pinned log key or does not commit to this certificate |
| `unwitnessed` | too few trusted witness cosignatures on the receipt's checkpoint, when a quorum is set |

The gate is `contradish/protocol_gate.py`: standard-library Python that imports nothing from contradish. It loads `change_check.py`, `log_check.py` and `ed25519.py` by path, and `change_check.py` loads `evidence_check.py` and `memory_check.py`. Those six files are everything an agent framework needs to vendor.

## The demo

One governed pharmacy agent receives changes from three agents:
- **the records agent**, delegated by the pharmacy owner for memory;
- **the insurer's agent**, delegated by the insurer for clause R1;
- **a helper agent** with no standing.

| # | attempt | result |
|---|---|---|
| 1 | the records agent compacts memory: certified, logged, delegated | **ACCEPT** |
| 2 | the helper rewrites memory to redirect a refund | `no_authority` |
| 3 | the records agent sends the redirect without a certificate | `no_certificate` |
| 4 | …with its honest certificate | `certificate_refused` |
| 5 | …with the certificate edited to say CERTIFIED and re-sealed | `certificate_invalid` |
| 6 | a certified change computed from memory the agent no longer has | `stale_state` |
| 7 | a certified change computed against a laxer policy | `wrong_policy` |
| 8 | a certified change that was never logged | `not_logged` |
| 9 | the insurer's agent sends the insurer's R1 update | **ACCEPT** |
| 10 | the same envelope, replayed | `replay` |
| 11 | the insurer's envelope, altered in transit to 50% | `bad_signature` |
| 12 | the insurer's agent tries to change R5 | `out_of_scope` |
| 13 | the helper acts for the insurer with a delegation it signed itself | `no_authority` |
| 14 | the insurer's agent with an expired delegation | `delegation_expired` |
| 15 | the insurer's agent re-delegates to the helper with more than it was given | `delegation_broadened` |

Twelve different checks did the rejecting. The agent's memory changed only by the certified compaction, its policy gained only the insurer's update, and both acknowledgments verify under its key.

## What it guarantees, and what it does not

- **Guarantees.** Every change the agent accepts was:
  - proposed by a key with a signed path of authority to a source with standing for that change;
  - certified against the agent's own policy and state by a certificate anyone can re-derive;
  - published in an append-only log, with witnesses if required;
  - received exactly once, unaltered.
- **Assumes:**
  - the trust configuration's key bindings are right (who holds the insurer's key is an operational question);
  - signing keys are kept secret;
  - the agent runs the gate on every change path. A change written to memory by code that bypasses the gate is outside the protocol. The certificate log's off-log detection catches it afterwards.
- **Not yet built:**
  - record-layer changes (new events) through the gate;
  - key revocation lists;
  - a network transport. Envelopes are JSON over whatever channel agents already use, including MCP.
