# The commitment registry (`contradish.registry/1`)

An organization registers a commitment governing one of its AI agents: the rules the agent follows and who may change each one. Every later change is signed by whoever claims the right to make it. The registry certifies the change and logs it in a public, append-only, signed log, whether or not the change has standing. Independent witnesses check the whole history and cosign it. Anyone the agent affects can then check, without trusting the registry or contradish:

- whether the commitment was changed only by those with the right to change it;
- which version governed them on a given day;
- whether the version the agent actually used is that one.

```bash
contradish registry demo                       # one commitment, its history, six cheats (offline, seconds)
```

The demo walks through one commitment:
- Acme registers its returns agent's commitment.
- The pricing team raises the restocking fee, which it governs.
- Legal tries to shorten the return window. It governs nothing in this policy, so the change is logged as REFUSED and changes nothing.
- The policy owner extends the window from next month.
- A witness cosigns the history.

Then a customer checks their return. Six cheats are tried against the registry: a forged change, a replay, a backdated change, an agent that quietly ran legal's version, an operator who rewrites the log (and withholds the witness's cosignature that would expose it), and an operator who edits a certified change. Each one is caught. The demo's registry runs on a fixed December 2026 clock, so it reads the same whenever it is run.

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

# a witness, on a schedule; it also keeps WITNESS_STATE/cosignatures.jsonl, which it publishes on its own site
contradish registry witness https://registry.example.org --state WITNESS_STATE --post https://registry.example.org

# anyone affected
python3 registry_check.py https://registry.example.org acme-returns --as-of 2026-12-20 \
    --claimed sha256:...  --witness WITNESS_PUBKEY --quorum 1 \
    --cosignatures https://witness.example.net/cosignatures.jsonl
```

`register` and `change` exit 0 when certified, 2 when logged as REFUSED (no standing), and 1 when refused at the door. `registry_check.py` exits 0 when VERIFIED, 1 when REJECTED (or a claimed version is not the one in force), and 3 when UNWITNESSED. Every published registry carries the checkers under `check/`, so verifying needs nothing installed.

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

- **`policy`** is a contradish policy program in canonical form: conditions are compiled expressions, and there are no `updates` or `examples`. Its `sources` say who governs which clause (`"governs": ["R3"]`, or `["*"]` for everything). Any `keys` (and `key_note`) in its sources are removed: in a registry, who speaks for a source is said once, by the registration.
- **`keys`** binds sources to keys. `owner_key` must be one of the keys of `registered_by`.
- **`retroactive`** (optional) grants the power to change the past: `{"policy_owner": ["R3"]}` or `["*"]`. It is separate from the power to change a clause, and far more dangerous, so it is declared on its own. See [Two clocks](#two-clocks).
- **`registered_at`** must be an ISO 8601 date and time. It records when the organization signed; the commitment governs from the day the registry logs it.
- **Commitment ids** match `[a-z0-9][a-z0-9._-]{0,79}` exactly (a trailing newline does not match).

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
- lacks an `effective` date, or has one that is not a calendar date in exactly the form `YYYY-MM-DD`;
- would take effect before the commitment was registered;
- would take effect before the day the registry logs it, unless the registration gives its source the power to change the past for every clause it edits;
- names a change to ratify (`"ratifies": ID`) that was not logged REFUSED, was already ratified, or has different edits;
- is signed by a key the registration does not bind to `update.source`, or has a signature that does not verify;
- reuses an update id already submitted for the commitment;
- has an edit that cannot be applied: to a clause the commitment does not have, or to a parameter, definition or step its clause does not own.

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

- **The first leaf** of a commitment is its registration: a certified update with no edits from `registered_by`, effective on the day the registry logged it.
- **Every later leaf** is a change. The certificate is computed against the version `before`.
- **`after`** is the version the update's edits produce when the change is CERTIFIED, and `before` when it is REFUSED.

### Two clocks

Every change has two times. **Valid time** is when it takes effect (`effective`). **Transaction time** is when the registry logged it (`logged_at`, in the leaf). This is the distinction temporal databases draw between valid time and transaction time, and the one legal theory draws between repeal from now on (abrogation, ex nunc) and repeal as if the rule had never been (annulment, ex tunc).

- **By default nobody changes the past.** A change takes effect no earlier than the day it is logged.
- **The power to change the past is declared, scoped and visible.** A source named in the registration's `retroactive` grant may make changes to those clauses that take effect earlier, back to the registration. Each such change is marked retroactive. The verifier reports every day it rewrote:
  - `version_on_the_day`: what the record showed for that day, on that day;
  - `revised_after`: which changes, logged later, reached back to it.
- **The record is never rewritten.** Transaction time only moves forward. `--as-known-at T` answers what the registry said governed a day using only the changes logged by T.
- **An agent that followed the record it had is not blamed.** If the version it claims is the one the record showed on the day, before a later retroactive change, the verifier reports `matched_when_decided` and exits 0.

### Ratification

A source with standing can adopt a change that was refused because its sender had none: `"ratifies": "<id of the refused change>"`, with exactly its edits. The history then shows both: the attempt without standing, and its adoption by a source with standing. This is the agency-law sense of ratification, a principal affirming an unauthorized act.

When the ratification takes effect is its own `effective` date. Relating back to the original date is a change to the past, so it needs the power to change the past like any other retroactive change.

### Witnesses

A witness cosigns a checkpoint, using the cosignature of [LOG.md](LOG.md):

```json
{"schema": "contradish.cert_log/1/cosignature", "witness": KEY, "log_id": LOG_ID, "size": N, "root": ROOT,
 "signature": SIG}
```

It is signed with the prefix `contradish.cert_log/1/cosignature\n` over `canonical({log_id, size, root})`. A witness cosigns only after it has checked every commitment and the log against the last checkpoint it verified. A cosignature of size `n` attests every leaf before `n`.

Cosignatures are published twice: by the registry in `cosignatures.jsonl`, and by each witness itself (`WITNESS_STATE/cosignatures.jsonl`, on a host the registry does not control). The second copy matters: a registry that rewrote its history would simply stop publishing the cosignature that exposes it. Readers pass the witness's copy with `--cosignatures`.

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
2. **The log.** It is signed by the declared log key. Every checkpoint is the root of that prefix of the log, so the log is append-only. Leaves chain per commitment. Every certificate of the commitment is published and re-derives. Leaves are logged in time order, and none is logged before a checkpoint that already existed without it.
3. **Each change:**
   - its certificate is for this commitment and registration;
   - it is signed by a key the registration binds to its source;
   - the certified update is exactly the signed one;
   - no update id appears twice;
   - it was computed against the current version;
   - `after` is the version its edits produce, or `before` if it was refused;
   - it takes effect no earlier than the day it was logged (a backdated change is a problem).
4. **Witnesses.** The verifier reads cosignatures from the registry and from every `--cosignatures` source, counts those from the witnesses you trust (`--witness`; by default those the registry lists), and finds the largest log size cosigned by a quorum of them. A valid cosignature whose root differs from this log's root at that size, or whose size this log does not reach, proves the registry showed the witness a different history. A quorum is required when you pass `--witness` or `--quorum`, or when the registry declares one (`--quorum 0` turns it off, and the report says so). If it is required and the commitment's latest leaf is beyond the witnessed size, the verdict is **UNWITNESSED**, not VERIFIED: the history checks out, but nobody independent has seen it yet. A witness run fixes that within a schedule; a registry that never gets there is withholding something.
5. **The governing version** on `--as-of` is the registration plus every certified change effective by then, applied in log order. Before the day the registration was logged, no version governs.
6. **The claimed version.** With `--claimed DIGEST`, the verifier says whether that digest is the governing version, another legitimate version (out of date, or not yet in force), or no version any certified history produces. The last means the agent ran a commitment changed outside the registry.

The verdict is VERIFIED, UNWITNESSED or REJECTED. The verifier exits 0 when the history verifies and is witnessed and, if a version was claimed, that version is the governing one; 1 when it is rejected or a claimed version is not the governing one; 3 when it is unwitnessed.

## Trust model

| The registry operator tries to | Caught because |
|---|---|
| log a change from someone without the right to make it as having standing | the certificate does not re-derive: the source does not govern the clause |
| forge a change from a source | the submission's signature does not verify under a key the organization bound to that source |
| edit a logged change, its version or its verdict | the certificate's digest, the leaf, the signed submission or the version chain no longer agree |
| drop a refused change, or rewrite history and re-sign it | a witness holds a cosignature of the history it verified, and the new log is not consistent with it; if the registry withholds that cosignature, the rewritten history has none from a quorum and is UNWITNESSED, and the witness's own copy (`--cosignatures`) makes it REJECTED |
| backdate a change, so a past day was governed by a version nobody could have known | refused at the door unless the registration grants that power for those clauses; a backdated change logged anyway, or leaves logged out of time order, are problems for the verifier; a permitted retroactive change is shown with every day it rewrote |
| grant itself the power to change the past after the fact | the grant is part of the signed registration; editing it breaks the signature |
| show different people different histories | two valid cosignatures, or checkpoints, of the same size with different roots |
| replay a change | the update id is used twice in the commitment's history |
| let an agent run a version the registry never produced | the version the agent reports matches no certified history |

## Limits

- **Authority is fixed at registration.** Updates change clauses, not who governs them. Changing `sources` or the keys means registering a new commitment. Amending authority under a charter, as policy versions already do in `contradish change`, is the next step.
- **Keys are bound by the organization's own signature.** Nothing ties `owner_key` to the real organization. Publish it where the organization controls the content, for example its own website, and verify with `--org-key`.
- **Witnesses must be independent, and publish their own cosignatures.** With no witnesses, or witnesses the operator controls, nothing stops the operator rewriting history before anyone saw it. Readers should pass `--witness` keys they trust rather than the registry's list, and `--cosignatures` from each witness's own site. A registry can also edit `registry.json` to declare no witnesses and no quorum; a reader who passes `--witness` and `--quorum` is not affected.
- **The time a leaf was logged is the operator's word,** bounded by the checkpoints a witness has already cosigned: a leaf cannot claim a time before a checkpoint that existed without it, and leaves stay in time order. Between two witness runs, an operator could still stamp a change a little earlier than it really arrived.
- **A version the agent reports is only as honest as the agent.** The registry proves which version was legitimate, not which one the agent ran. Pair it with the guard's decision certificates, which carry the policy each decision applied.
- **The server republishes every file on each write.** That is fine for thousands of changes; beyond that, publishing should become incremental.
- **Open registration can be spammed.** Set `--registration-token` and register organizations deliberately.
