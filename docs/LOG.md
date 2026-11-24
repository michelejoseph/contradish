# The certificate log

A change certificate proves that **one change** was warranted. It cannot prove that you were shown **every** change, or that everyone was shown the same history. The certificate log does that for AI agents, the way Certificate Transparency does it for TLS certificates.

```bash
contradish log demo                      # one agent, four cheats, all caught (under a second)
contradish log init LOG                  # a new log; LOG/operator.key is the only secret
contradish log append LOG cert.json --receipt receipt.json
python3 log_check.py audit LOG --witness checkpoints.jsonl     # no contradish needed
```

## What it guarantees

| property | how |
|---|---|
| **append-only** | Leaves are hashed into a Merkle tree (RFC 9162). The operator signs checkpoints of the form (size, root, time) with an Ed25519 key. Anyone holding an earlier checkpoint can demand a consistency proof, and a log that dropped or rewrote a leaf cannot produce one. |
| **one history** | Two signed checkpoints of the same size with different roots are self-contained proof that the operator showed two histories. |
| **receipts** | Every logged certificate gets a receipt: its leaf, an inclusion proof and a signed checkpoint. A customer, an auditor or the agent itself checks it offline. |
| **no changes off the log** | Each leaf names its subject (the agent), a sequence number and the hash of the subject's previous leaf. For memory and record changes it also commits to digests of the state before and after. A certified change advances that state and a refused one does not. If the next logged change starts from a state no certified change produced, the agent was changed off the log, even when every certificate, checked alone, is valid. |
| **admission** | `cert_log.admit(cert, receipt, public_key)` is the rule a runtime enforces: commit a change only if it is CERTIFIED and its receipt verifies under the pinned log key. |

Refusals are logged too. A refused change that later shows up in the agent's state is what the off-log check catches.

## The demo

| | scenario | caught by | result |
|---|---|---|---|
| 1 | three changes logged: the insurer's rule change, a memory compaction, and a refund redirect that was refused | audit | VERIFIED |
| 2 | the runtime admits the compaction and refuses the redirect, whose receipt is valid but whose certificate says REFUSED | `admit` | ENFORCED |
| 3 | **cheat:** apply the refused redirect anyway, then log a valid certificate that starts from the redirected memory | audit | REJECTED: changed off the log |
| 4 | **cheat:** rebuild the log without the refusal and re-sign every checkpoint with the operator key | audit with a witness | REJECTED (alone it verifies; see the limits below) |
| 5 | **cheat:** show different people different histories | `equivocation` | PROVEN |
| 6 | **cheat:** edit the published refusal to say CERTIFIED and re-seal its digest | audit | REJECTED: does not re-derive |
| 7 | a customer checks one receipt offline | `receipt` | VERIFIED |

## Independent check

`contradish/log_check.py` is standard-library Python and imports nothing from contradish. It loads `change_check.py`, to re-derive every certificate, and `ed25519.py` (RFC 8032, pure Python) by path. Its Merkle code is written from RFC 9162 independently of `cert_log.py`, and tests check that the two agree at every size from 1 to 69.

Commands: `receipt`, `audit` (with `--witness`), `consistency` and `equivocation`.

## Formats

- **leaf:** `{schema, index, subject, seq, prev, cert_digest, verdict, layer, state: {layer, before, after} | null, logged_at}`
- **leaf hash:** `SHA-256(0x00 ‖ canonical JSON)`
- **node hash:** `SHA-256(0x01 ‖ left ‖ right)`
- **checkpoint:** `{schema, log_id, size, root, timestamp, signature}`, signed over `"contradish.cert_log/1/checkpoint\n" ‖ canonical JSON` without the signature.
- **log_id:** SHA-256 of the public key.
- **private entries:** `--private` logs the certificate's digest only. The operator can reveal the certificate to an auditor later, and the audit checks that it matches.

## Limits

- **Witnesses are required.** A log that has not yet been witnessed can be rewritten: the operator holds the key. At least one party outside the operator should keep checkpoints, such as a customer, an auditor or a public monitor. Gossip between witnesses is not built yet.
- **What continuity covers.** Off-log changes are detected for memory and record changes, through state digests. Policy changes are chained by sequence; their own continuity comes from the signed version chain (`contradish versions`).
- **A log proves what was shown, not what runs.** Binding the running agent to the log is the runtime's job: `admit` in the write path, or the guarded memory store.
- **Silence is a signal, not a proof.** If an operator stops logging, the log shows a stale head for that agent. That is evidence by absence, and it works only where something enforces admission.
- **Not yet built.** Timestamps are the operator's claim; there is no trusted time. Key rotation is not implemented.
