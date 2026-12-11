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

## Trusted time: anchoring in Bitcoin

A signed checkpoint says when it was made, but that time is the operator's claim. Whoever holds the key could
write a log today and date it last year. Anchoring removes that power, from the operator and from everyone else.

```bash
contradish log anchor LOG                 # writes LOG/anchors/SIZE-DIGEST.checkpoint: the exact signed checkpoint
pip3 install opentimestamps-client
ots stamp LOG/anchors/SIZE-DIGEST.checkpoint          # only its SHA-256 leaves your machine
ots upgrade LOG/anchors/SIZE-DIGEST.checkpoint.ots    # a few hours later, once it is in a block
contradish log attach LOG LOG/anchors/SIZE-DIGEST.checkpoint.ots
contradish log block HEIGHT                           # the block's merkle root; two explorers must agree
python3 log_check.py audit LOG --blocks blocks.json
```

[OpenTimestamps](https://opentimestamps.org) aggregates digests through public calendar servers into one Bitcoin
transaction. The proof is a chain of hash operations from the checkpoint's digest to the merkle root of a block.
If the chain is valid and the block really has that merkle root, the checkpoint existed no later than the block,
and because every later checkpoint must be consistent with it, so did every entry it covers. No one can produce
such a proof after the fact: it would mean changing a block already mined.

The audit then reports, for example, `anchored: the first 3 entries existed no later than Bitcoin block 900000`.
It rejects:

| case | why it is caught |
|---|---|
| a proof whose block has a different merkle root | the proof is false |
| a proof of a checkpoint the log no longer contains | the log dropped or rewrote history it had anchored, even if every remaining checkpoint is re-signed |
| a checkpoint or entry whose time is later than the block that proves it existed | its time is false |

Without `--blocks`, the audit lists each proof's claimed block and merkle root as notes: the claim is shown, not
trusted. The merkle root of a block is the one fact a checker must get from outside, from any block explorer or
from `bitcoin-cli getblockheader`, so the person checking chooses whom to trust for it. `contradish log block`
is the only command that uses the network, and it refuses unless blockstream.info and mempool.space agree.

`contradish/ots.py` reads the proof format with the standard library only (RIPEMD-160 and Keccak-256 are written
out for Python builds that lack them). It is checked against the reference library's reading of real proofs and
against the real merkle root of Bitcoin block 358391, and no single-bit corruption of a real proof makes a
different file look anchored. The format is OpenTimestamps', by Peter Todd and contributors; contradish only
verifies it.

What an anchor does not do: it proves entries existed by a time, not that they were true, and not that nothing
else existed. A log can still claim times earlier than its first anchor; those remain the operator's word until
the next block.

## Every certificate kind

Besides change certificates, the log takes every contradish certificate: `responsibility`, `intent`,
`foreclose`, `compose` and `stale` (recheck). They are logged as attestations: the leaf names the kind and
commits to the SHA-256 of the whole certificate, under a subject you choose (`--subject`). The certificate must
re-derive before it is logged, and the audit re-derives it again with that kind's standalone checker, so an
operator who later swaps a published certificate is caught. Receipts, witnesses, consistency and anchoring work
the same for every kind.

## Independent check

`contradish/log_check.py` is standard-library Python and imports nothing from contradish. It loads `change_check.py`, to re-derive every certificate, and `ed25519.py` (RFC 8032, pure Python) by path. Its Merkle code is written from RFC 9162 independently of `cert_log.py`, and tests check that the two agree at every size from 1 to 69.

Commands: `receipt`, `audit` (with `--witness` and `--blocks`), `anchor`, `consistency` and `equivocation`. For attestations it also loads each kind's standalone checker, and for anchors `ots.py`, all by path.

## Hosting and monitors

A log is static files, so any web host can serve one, including GitHub Pages, S3 or a plain server. There is no server software to run.

```bash
contradish log publish LOG site/                  # everything except the signing key, plus an index.html
contradish log witness-keygen state/              # a monitor's own key, for cosigning
contradish log monitor https://host/agent-log --state state/ --cosign --peer https://other/witness/state
```

The monitor is `contradish/log_monitor.py`, a standard-library file that imports nothing from contradish. Each run it:

1. **pins the log's key** on first sight (trust on first use) and alerts if the key ever changes;
2. **audits the whole log** with `log_check`, against the last checkpoint it verified, so history rewritten since the last run is caught;
3. **gossips** with peer monitors by reading their published state. Same size with a different root saves `equivocation-proof.json`, two signed checkpoints that prove a split view. A smaller peer checkpoint must be a prefix of this log;
4. **records and cosigns** the newest checkpoint as verified, if everything holds. With `--cosign` it signs every verified checkpoint it has not signed yet.

It writes `report.json`, listing new entries, new refusals, problems and notes, and exits 1 on any alert. Run it on a schedule and alert on the exit code.

`docs/examples/log-monitor.yml` runs a public witness for free on GitHub Actions. It runs every hour, fails the run on any alert (GitHub emails you), and commits its verified checkpoint and cosignatures back to its repository. That repository is then the witness's public state, readable by other monitors and by runtimes.

### Witness quorum

```python
admit(cert, receipt, log_key, witnesses=[w1, w2, w3], cosignatures=cosigs, quorum=2)
```

With a quorum, a runtime commits a change only if its certificate is CERTIFIED, its receipt verifies, and the receipt's checkpoint was cosigned by at least `quorum` witnesses it trusts. An operator then cannot show the runtime a history those witnesses did not check. This is the defense against a split view that does not depend on anyone comparing notes later.

## Formats

- **leaf:** `{schema, index, subject, seq, prev, cert_digest, verdict, layer, state: {layer, before, after} | null, logged_at}`
- **leaf hash:** `SHA-256(0x00 ‖ canonical JSON)`
- **node hash:** `SHA-256(0x01 ‖ left ‖ right)`
- **checkpoint:** `{schema, log_id, size, root, timestamp, signature}`, signed over `"contradish.cert_log/1/checkpoint\n" ‖ canonical JSON` without the signature.
- **cosignature:** `{schema, witness, log_id, size, root, signature}`, signed by the witness over `"contradish.cert_log/1/cosignature\n" ‖ canonical {log_id, size, root}`.
- **log_id:** SHA-256 of the public key.
- **private entries:** `--private` logs the certificate's digest only. The operator can reveal the certificate to an auditor later, and the audit checks that it matches.

## Limits

- **Witnesses are required.** A log that has not yet been witnessed can be rewritten: the operator holds the key. Run at least one monitor outside the operator, or better, require a witness quorum at admission.
- **The key is trusted on first use.** A monitor pins the log key the first time it sees the log. Publish the key somewhere the operator cannot quietly change, such as your site, a README or a signed release.
- **What continuity covers.** Off-log changes are detected for memory and record changes, through state digests. Policy changes are chained by sequence; their own continuity comes from the signed version chain (`contradish versions`).
- **A log proves what was shown, not what runs.** Binding the running agent to the log is the runtime's job: `admit` in the write path, or the guarded memory store.
- **Silence is a signal, not a proof.** If an operator stops logging, the log shows a stale head for that agent. That is evidence by absence, and it works only where something enforces admission.
- **Time.** A time is trusted only up to the newest anchor in a Bitcoin block (above); after it, timestamps are the operator's claim until the next anchor. Anchoring is a step you run (`log anchor`, then `ots stamp`), not automatic.
- **Not yet built.** Key rotation is not implemented. The monitor does not yet fetch anchors.
