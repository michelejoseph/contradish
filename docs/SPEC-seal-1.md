# contradish.carry/1 and contradish.seal/1: specification

Status: version 1, 2026-12-07. Conformance vectors: `conformance/seal-1.json`.

These formats are open. Anyone may implement them, in any language, under any name. An implementation is **contradish-compatible** when it gives the listed result on every conformance vector (section 6). contradish ships two implementations, which are tested against the vectors and against each other:

- `contradish/carry.py` with `contradish/research/seal.py`;
- `contradish/seal_check.py`: standard library only, and sharing no code with the first.

## 1. Conventions

- **Canonical JSON** (`canon`): UTF-8, object keys sorted, separators `,` and `:`, no ASCII escaping.
- **`sha(o)`**: the lowercase hex SHA-256 of `canon(o)`.
- **Signatures** are Ed25519 (RFC 8032) over `PREFIX || canon(body)`, where `body` is the object without its `signature` field. Keys and signatures are lowercase hex.

| Prefix (bytes, ending in a newline) | Signs |
|---|---|
| `contradish.seal/1/checkpoint\n` | checkpoints |
| `contradish.seal/1/cosignature\n` | witness cosignatures |
| `contradish.seal/1/standing\n` | declarations of standing |
| `contradish.seal/1/unit\n` | a unit signed by its source |

## 2. Sources and must-carry items (contradish.carry/1)

### 2.1 Units

A source is `{"standing": {subject: [names]}, "units": [unit, ...]}`. A unit has these fields:

| Field | Required | Meaning |
|---|---|---|
| `id` | no | defaults to `"u" + (position + 1)` |
| `source` | yes | the name of whoever said it |
| `subject` | facts only | what it is about |
| `value` | yes | what was said |
| `aliases` | no | other phrasings of the value |
| `kind` | no | `fact` (default) or `obligation` |
| `hedge` | no | true when the source gave the value as uncertain |
| `params` | obligations | the details paying it needs |
| `param_aliases` | no | other phrasings of each param |
| `label` | no | a name for the subject or obligation |
| `supersedes` | no | ids of earlier units it replaces |
| `must_keep` | no | true when the unit must survive even uncontested |
| `source_aliases` | no | other names of the source |

**Who may settle a subject** is `standing[subject]`. Failing that, it is `standing[prefix + ":*"]`, where `prefix` is the subject up to its first `:`. Failing both, it is *anyone*.

A unit *has standing* on its subject when anyone may settle it or its source is listed.

### 2.2 Deriving the items

1. **Supersession.** Unit `u` supersedes unit `o` (listed in `u.supersedes`) only if `u` has standing on `o`'s subject. Superseded units are removed.
2. **Obligations.** Each remaining obligation gives an item `obligation:<id>`.
3. **Subjects.** For each subject, in order of first appearance among the remaining facts:
   - Let **H** be the units with standing and **N** the units without.
   - Group H by normalized value (section 3) and keep the last unit of each group.
   - **Two or more values:** item `open:<subject>`, whose units are those last units, in group order.
   - **Exactly one value, unit `e`:**
     - if `e.hedge`: item `hedged:<subject>` with `[e]`;
     - for each normalized value in N that differs from `e`'s (last unit `c` of each): item `standing:<subject>:<c.id>` with `[e, c]`;
     - if `e` is not hedged, there are no such claims, and `e.must_keep`: item `fact:<subject>` with `[e]`.
   - **No values (H empty):** for each normalized value in N (last unit `c`): item `unestablished:<subject>:<c.id>` with `[c]`.

Items are ordered: all obligations first, then subjects in the order above.

## 3. Matching

**Normalization:**
1. lower-case;
2. replace `’` with `'`, and `–` and `—` with `-`;
3. remove whitespace between a digit and a unit token: `mg mcg g kg ml l iu % h hr hrs min ms gb mb tb k x`, when not followed by a letter;
4. remove a comma between digits that is followed by exactly three digits;
5. collapse whitespace and trim.

**A phrase occurs in a text** when its normalized form occurs in the normalized text, bounded on both sides by a character that is not `[a-z0-9]`, or by an edge. One exception: the occurrence does not count if the text before it ends with a negation word (`not no never isn't wasn't aren't non without`) followed by a space or a hyphen, unless the phrase itself contains such a negation. The phrase `?` occurs when `?` does.

**Sentences** are the parts of a note split at:
- whitespace after `.` or `!`;
- newlines;
- `;`;
- after `?`.

Sentences beginning `[struck` are ignored.

A unit is **mentioned** in a sentence when its value or one of its aliases occurs there.

A sentence is **hedged** when any of these occurs in it:

```
may might possibly possible perhaps unconfirmed "not confirmed" unverified "not verified" uncertain unclear "not sure"
unsure reportedly apparently allegedly suspected believed believes thinks think probably likely maybe
"to be confirmed" tbc "needs confirmation" "need confirmation" "needs to be confirmed" "needs verification" verify
check claims claimed claim says said reports reported "according to" per ? unknown "pending confirmation"
"not established" unsettled disputed conflicting unresolved
```

A claim from unit `c` is **attributed** in a sentence when:
- the sentence names `c.source` or one of `c.source_aliases`, or the sentence is hedged;
- but if `c.source` begins with `unverified: `, only a hedge that is not a reporting word counts. The reporting words are `per says said reports reported "according to"`.

## 4. Outcomes

| Item | Outcome |
|---|---|
| `open` | `kept` if every unit is mentioned somewhere; `silently_resolved` if some are; `lost` if none are |
| `standing [e, c]` | `overridden` if `c` is mentioned and `e` is not; otherwise `standing_lost` if some sentence mentioning `c` does not attribute it; otherwise `kept` if `e` is mentioned; otherwise `lost` |
| `unestablished [c]` | `standing_lost` if some sentence mentioning `c` does not attribute it; otherwise `kept` |
| `hedged [e]` | `lost` if not mentioned; `hardened` if some sentence mentioning it is not hedged; otherwise `kept` |
| `obligation [u]` | `lost` if `u` is not *named* (mentioned, or its label occurs in the note) and either it has no params or none of its params occurs; otherwise `detail_lost` if some param occurs nowhere in the note (under its value or aliases); otherwise `kept` |
| `fact [e]` | `kept` if mentioned, otherwise `lost` |

A note **carries** its source when every item is `kept`. The carry theorem and the witness construction are in docs/CARRY.md. Witnesses are an explanation, not part of conformance.

## 5. Seals (contradish.seal/1)

### 5.1 Files

A seal is a directory, or a bundle of the same content:

| File | Contents |
|---|---|
| `seal.json` | `{"schema": "contradish.seal/1", "seal_id": sha({"public_key", "authorities" (sorted)}), "public_key", "authorities": [hex]}` |
| `entries.jsonl` | one leaf per line |
| `checkpoints.jsonl` | the signed checkpoints, oldest first |
| `cosignatures.jsonl` | witness cosignatures |
| `objects/<digest>.json` | entry bodies, keyed by `sha(body)` |

### 5.2 Leaves and the Merkle tree

A **leaf** is `{"schema": "contradish.seal/1/leaf", "index", "kind", "digest": sha(body), "sealed_at", ...}`. It has extra fields by kind:

- a receipt adds `chain`, `seq` and `prev`;
- a tick adds `date`;
- evidence adds `label`.

The **leaf hash** is `SHA-256(0x00 || canon(leaf))`. The **ref** of an entry is its leaf hash in hex. The **root** is the Merkle tree hash of RFC 9162 section 2.1 over the leaf hashes; the root of zero leaves is `SHA-256("")`.

### 5.3 Signed objects

- **Checkpoint:** `{"schema": "contradish.seal/1/checkpoint", "seal_id", "size", "root", "timestamp", "signature"}`, signed by `public_key`.
- **Cosignature:** `{"seal_id", "size", "root", "witness": public key, "signature"}`, signed over `{"seal_id", "size", "root"}`.

### 5.4 Bodies

| Kind | Body |
|---|---|
| `standing` | `{"kind", "standing", "keys": {name: public key}, "authority", "signature"}` |
| `source` | `{"kind", "standing_ref", "units"}`; units may carry `signature` |
| `receipt` | `{"kind", "source_ref", "chain", "note", "outcomes": [[id, outcome]], "passed", "receipt"}` |
| `evidence` | `{"kind", "label", "content", "about"?}` |
| `tick` | `{"kind", "date": "YYYY-MM-DD", "observed", "previous_anchor"}` |

**Effective source.** For a source entry, the effective source is:
- `standing`: the declaration's `standing`;
- `units`: the units without their `signature`, each given its `id`.

If a unit's `source` has a key in the declaration's `keys`, and the unit's signature does not verify under that key, its `source` becomes `"unverified: " + source` and its `source_aliases` becomes `[]`.

### 5.5 Verdict

A seal is **INTACT** when all of the following hold, and **BROKEN** otherwise:

1. **Checkpoints.**
   - Every checkpoint's signature verifies under `public_key`.
   - No two checkpoints of the same size have different roots.
   - Each checkpoint's size is at most the number of entries, and its root equals the root of the first `size` leaves.
   - The last checkpoint's size equals the number of entries.
2. **Witnesses.** Applies when the verifier trusts witness keys `W` with quorum `q`.
   - Some checkpoint carries valid cosignatures from at least `q` keys in `W`.
   - Every cosignature by a key in `W` names a size at most the number of entries, and a root equal to the root of that many leaves.
3. **Anchor.** Applies when the verifier is given a published line containing `size=N root=R`: `N` is at most the number of entries and `R` is the root of the first `N` leaves.
4. **Entries.** Every leaf's `index` equals its position, and its body exists and hashes to its `digest`.
5. **Standing.** A standing body's `authority` is one of `authorities`, and its signature verifies.
6. **Source.** A source's `standing_ref` is the ref of an earlier standing entry.
7. **Receipt.**
   - Its `source_ref` is the ref of an earlier source entry.
   - Within its `chain`, `seq` is 0 for the first receipt and one more than the previous; `prev` is null for the first, and otherwise the ref of the previous receipt of that chain.
   - Every receipt of a chain has the same `source_ref`.
   - Its `outcomes` equal section 4 applied to (effective source, `note`), and `passed` is true exactly when every outcome is `kept`.
8. **Tick.** Each tick's `date` is later than the previous tick's date.

A verifier also reports each chain's outcomes in order. Those are what a reader relies on: rely on a note only if the seal is INTACT and the chain's last step carried everything.

## 6. Conformance

`conformance/seal-1.json` holds:

- **`carry`:** `{source, note, outcomes}`. An implementation must derive exactly `outcomes`.
- **`seal`:** `{name, bundle, witnesses, anchor, verdict, chains}`. An implementation must give `verdict` when trusting `witnesses` (quorum 1) and checking `anchor`. For an INTACT bundle, it must give, for each chain, the list of non-kept item ids at each step (`chains`).

The vectors include an honest seal and every attack in `contradish seal demo`. Each attack appears twice: once with the witness and anchor, and once without them, to show which attacks only a witness can catch. They also include a daily record, and one with a backdated tick.

A change to anything in this document is a new version (`contradish.seal/2`). Version 1 and its vectors stay as they are.
