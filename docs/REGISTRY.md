# The commitment registry (`contradish.registry/1`)

An organization registers a commitment governing one of its AI agents: the rules the agent follows and who may change each one. Every later change is signed by whoever claims the right to make it. The registry certifies the change and logs it in a public, append-only, signed log, whether or not the change has standing. Independent witnesses check the whole history and cosign it. Anyone the agent affects can then check, without trusting the registry or contradish:

- whether the commitment was changed only by those with the right to change it;
- which version governed them on a given day;
- whether the version the agent actually used is that one.

```bash
contradish registry demo                       # one commitment, its history, four cheats (offline, seconds)
```

The demo walks through one commitment:
- Acme registers its returns agent's commitment.
- The pricing team raises the restocking fee, which it governs.
- Legal tries to shorten the return window. It governs nothing in this policy, so the change is logged as REFUSED and changes nothing.
- The policy owner extends the window from next month.
- A witness cosigns the history.

Then a customer checks their return. Four cheats are tried against the registry: a forged change, a replay, an agent that quietly ran legal's version, and an operator who rewrites or edits the log. Each one is caught.

## Roles

| Who | Holds | Does |
|---|---|---|
| **Organization** | an owner key, bound to the source that registers the commitment | registers the commitment, binding each source of authority in the policy to its keys |
| **Source** | a key the registration binds to it | signs changes to the clauses it governs |
| **Registry operator** | the log's signing key | certifies and logs every authenticated change, publishes everything else |
| **Witness** | its own key | checks the whole registry independently and cosigns checkpoints it verified |
| **Anyone affected** | nothing | runs `registry_check.py` against the published files |

## Running one

```bash
contradish registry init DATA --name "Example registry"
contradish registry witness-keygen WITNESS_STATE              # on the witness's machine
contradish registry add-witness DATA independent-witness WITNESS_PUBKEY --quorum 1
contradish registry serve DATA --host 0.0.0.0 --port 8080 --registration-token "$TOKEN"
```

The server is standard-library Python. Run it behind a TLS-terminating proxy. After every write it republishes the public files to `DATA/site/` and serves them from there. Those are plain static files, so any web host can mirror them, and verifiers need only them. The only secret is `DATA/log/operator.key`, which is never served.

```bash
# the organization
contradish registry keygen owner.key
contradish registry register https://registry.example.org policy.json --id acme-returns --key owner.key \
    --as policy_owner --bind pricing_team=PRICING_PUBKEY --bind legal=LEGAL_PUBKEY \
    --organization Acme --agent returns-agent --affects "Customers returning items" --token "$TOKEN"

# a source
contradish registry change https://registry.example.org acme-returns update.json --key pricing.key
#   update.json: {"id": "fee_20", "source": "pricing_team", "content": "...", "effective": "2026-12-10",
#                 "edits": [{"clause": "R3", "params": {"restocking_fee_pct": 20}}]}

# a witness, on a schedule
contradish registry witness https://registry.example.org --state WITNESS_STATE --post https://registry.example.org

# anyone affected
python3 registry_check.py https://registry.example.org acme-returns --as-of 2026-12-20 \
    --claimed sha256:...  --witness WITNESS_PUBKEY --quorum 1
```

`register` and `change` exit 0 when certified, 2 when logged as REFUSED (no standing), and 1 when refused at the door. Every published registry carries the checkers under `check/`, so verifying needs nothing installed.

## The protocol

### Encoding

- **Canonical JSON:** UTF-8, keys sorted, no whitespace (`json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`).
- **Keys** are Ed25519 (RFC 8032), written as hex.
- **A signature** covers a domain-separation prefix followed by the canonical JSON of the object without its `signature` field.
- **`sha(o)`** is the hex SHA-256 of `canonical(o)`.

### The commitment (registration)

Signed by `owner_key` with the prefix `contradish.registry/1/commitment\n`:

```json
{"schema": "contradish.registry/1/commitment", "commitment": "acme-returns",
 "organization": "Acme", "agent": "returns-agent", "title": "...", "affects": "...",
 "policy": POLICY, "keys": {"policy_owner": [KEY], "pricing_team": [KEY], "legal": [KEY]},
 "registered_by": "policy_owner", "owner_key": KEY, "registered_at": "2026-12-01T09:00:00+00:00",
 "signature": SIG}
```

- **`policy`** is a contradish policy program in canonical form: conditions are compiled expressions, and there are no `updates` or `examples`. Its `sources` say who governs which clause (`"governs": ["R3"]`, or `["*"]` for everything).
- **`keys`** binds sources to keys. `owner_key` must be one of the keys of `registered_by`.
- **Commitment ids** match `[a-z0-9][a-z0-9._-]{0,79}`.

The **version digest** of a policy is `"sha256:" + sha(policy)`.

### A change (submission)

Signed by `key` with the prefix `contradish.registry/1/change\n`:

```json
{"schema": "contradish.registry/1/change", "commitment": "acme-returns", "registration": SHA_OF_REGISTRATION,
 "update": {"id": "fee_20", "source": "pricing_team", "content": "...", "effective": "2026-12-10",
            "edits": [{"clause": "R3", "params": {"restocking_fee_pct": 20}}]},
 "key": KEY, "submitted_at": T, "signature": SIG}
```

**Applying an update.** For each edit, in order:
- every name in `params` and `define` must already belong to the clause, and is set to the new value;
- every step in `steps` must already belong to the clause, and its fields are updated;
- `text`, when present, replaces the clause's text.

Edits use canonical expressions. The client compiles readable conditions before signing.

**The door.** The registry refuses, without logging, a submission that:
- is malformed;
- is for a commitment or registration it does not hold;
- lacks an `effective` date;
- is signed by a key the registration does not bind to `update.source`, or has a signature that does not verify;
- reuses an update id already submitted for the commitment;
- has an edit that cannot be applied.

**Standing.** Every authenticated submission is certified and logged. The change certificate (`contradish.change_certificate/1`, layer `policy`) is REFUSED, with a `no_standing` finding, when any edit lies in a clause its source does not govern. A refused change is part of the public history and leaves the commitment's version as it was.

### The log

The registry's log is a contradish certificate log ([LOG.md](LOG.md)):
- leaves are hashed into a Merkle tree (RFC 9162);
- checkpoints are signed by the log key;
- each leaf names its commitment, its sequence number and the hash of the commitment's previous leaf.

Every leaf is an ordinary change certificate, so `log_check.py` and `change_check.py` verify the registry unchanged. The registry adds a subject to each certificate:

```json
{"agent": "acme-returns",
 "registry": {"schema": "contradish.registry/1/subject", "commitment": "acme-returns",
              "registration": SHA_OF_REGISTRATION, "kind": "registration" | "change",
              "submission": SIGNED_SUBMISSION | null, "before": VERSION_DIGEST, "after": VERSION_DIGEST}}
```

- **The first leaf** of a commitment is its registration: a certified update with no edits from `registered_by`, effective on the registration date.
- **Every later leaf** is a change. The certificate is computed against the version `before`.
- **`after`** is the version the update's edits produce when the change is CERTIFIED, and `before` when it is REFUSED.

### Witnesses

A witness cosigns a checkpoint, using the cosignature of [LOG.md](LOG.md):

```json
{"schema": "contradish.cert_log/1/cosignature", "witness": KEY, "log_id": LOG_ID, "size": N, "root": ROOT,
 "signature": SIG}
```

It is signed with the prefix `contradish.cert_log/1/cosignature\n` over `canonical({log_id, size, root})`. A witness cosigns only after it has checked every commitment and the log against the last checkpoint it verified. Cosignatures are published in `cosignatures.jsonl`. A cosignature of size `n` attests every leaf before `n`.

### Published files

```
registry.json                 {schema, name, log_id, log_key, witnesses: [{name, key}], quorum}
commitments/index.json        commitment ids
commitments/ID.json           signed registrations
cosignatures.jsonl            witness cosignatures
log/log.json, log/entries.jsonl, log/checkpoints.jsonl, log/certs/DIGEST.json
check/registry_check.py (with log_check.py, change_check.py, memory_check.py, evidence_check.py, ed25519.py)
```

### Verifying a commitment

`registry_check.py` uses only the standard library and imports nothing from contradish. It applies updates with its own code. For one commitment it checks the following:

1. **The registration.** Its signature verifies under `owner_key`, which is bound to `registered_by`. If you pass `--org-key`, the owner key must be that key.
2. **The log.** It is signed by the declared log key. Every checkpoint is the root of that prefix of the log, so the log is append-only. Leaves chain per commitment. Every certificate of the commitment is published and re-derives.
3. **Each change:**
   - its certificate is for this commitment and registration;
   - it is signed by a key the registration binds to its source;
   - the certified update is exactly the signed one;
   - no update id appears twice;
   - it was computed against the current version;
   - `after` is the version its edits produce, or `before` if it was refused.
4. **Witnesses.** The verifier counts cosignatures from the witnesses you trust (`--witness`; by default those the registry lists) and finds the largest log size cosigned by a quorum of them. A valid cosignature whose root differs from this log's root at that size proves the registry showed the witness a different history.
5. **The governing version** on `--as-of` is the registration plus every certified change effective by then, applied in log order.
6. **The claimed version.** With `--claimed DIGEST`, the verifier says whether that digest is the governing version, another legitimate version (out of date, or not yet in force), or no version any certified history produces. The last means the agent ran a commitment changed outside the registry.

The verifier exits 0 when the history verifies and, if a version was claimed, that version is the governing one.

## Trust model

| The registry operator tries to | Caught because |
|---|---|
| log a change from someone without the right to make it as having standing | the certificate does not re-derive: the source does not govern the clause |
| forge a change from a source | the submission's signature does not verify under a key the organization bound to that source |
| edit a logged change, its version or its verdict | the certificate's digest, the leaf, the signed submission or the version chain no longer agree |
| drop a refused change, or rewrite history and re-sign it | a witness holds a cosignature of the history it verified, and the new log is not consistent with it |
| show different people different histories | two valid cosignatures, or checkpoints, of the same size with different roots |
| replay a change | the update id is used twice in the commitment's history |
| let an agent run a version the registry never produced | the version the agent reports matches no certified history |

## Limits

- **Authority is fixed at registration.** Updates change clauses, not who governs them. Changing `sources` or the keys means registering a new commitment. Amending authority under a charter, as policy versions already do in `contradish change`, is the next step.
- **Keys are bound by the organization's own signature.** Nothing ties `owner_key` to the real organization. Publish it where the organization controls the content, for example its own website, and verify with `--org-key`.
- **Witnesses must be independent.** With no witnesses, or witnesses the operator controls, nothing stops the operator rewriting history before anyone saw it. Readers should pass `--witness` keys they trust rather than the registry's list.
- **A version the agent reports is only as honest as the agent.** The registry proves which version was legitimate, not which one the agent ran. Pair it with the guard's decision certificates, which carry the policy each decision applied.
- **The server republishes every file on each write.** That is fine for thousands of changes; beyond that, publishing should become incremental.
- **Open registration can be spammed.** Set `--registration-token` and register organizations deliberately.
