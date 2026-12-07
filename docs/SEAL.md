# A record no intelligence can overwrite

A capable system can rewrite almost anything:

- a memory or a summary;
- a log file;
- the source a summary was written from, so that the summary looks faithful;
- the declaration of who was allowed to decide, so that its choice looks authorized;
- the code that checks it.

Making the checker smarter does not help, because the next system may be smarter still.

Three things cannot be rewritten by any intelligence, however capable:

| | Why capability does not help | In contradish |
|---|---|---|
| **A proof** | it holds whoever reads it | the carry theorem (docs/CARRY.md): what a note cannot tell apart, no reader of it can |
| **An earlier commitment** | a hash already published, in a log whose checkpoints other people hold and cosign, cannot be changed without contradicting their signatures | the seal's Merkle log, checkpoints and witnesses |
| **A signature** | the key of whoever holds the right to decide is not produced by thinking harder | signed declarations of standing; sources signing what they said |

A **seal** anchors every compression in all three. It has one rule:

> **Nothing counts unless it was sealed before the step it governs.**

```
contradish seal demo          # offline: an honest seal, then every way to overwrite it, tried; each caught
```

## How it works

1. **Standing is declared and signed.** When a seal is created it names its *authorities*: the public keys that may declare who settles what. A declaration counts only if one of them signed it. It can also bind a source's name to that source's key ("Pharmacist Diaz" signs with this key).
2. **The source is sealed before anything compresses it.** The source's body is content-addressed (sha256), and its leaf goes into an append-only Merkle log (RFC 9162).
   - A unit claiming a source that has a declared key counts as that source only if that key signed it.
   - Otherwise it becomes `unverified: NAME`, with no standing. A note that repeats it under the claimed name does not count as attributing it; the note must say it is unverified or doubt it.
3. **Every note is checked against the original sealed source,** with `contradish.carry`, whatever the note was compressed from. Its receipt is sealed and linked to the previous receipt in its chain. A note ten summaries deep still answers to what was first said, and a removed or reordered step breaks the chain.
4. **History is signed and witnessed.**
   - Every append produces a checkpoint (size and Merkle root) signed by the operator.
   - Witnesses (anyone holding a key: an auditor, a regulator, a partner, a second organization) cosign checkpoints.
   - `contradish seal anchor` prints one line to publish where others keep copies: a git tag message, a post, a timestamping service.

```python
from contradish.seal import Seal, keypair, sign_unit, sealed_guard

seal = Seal.create("seal-dir", authorities=[org_public_key])
seal.declare(standing, {"Pharmacist Diaz": diaz_public_key}, org_secret)
safe_summarize = sealed_guard(summarize, seal, chain="handoff")   # seals the source, then the (repaired) note
result = safe_summarize(units)                                    # result.receipt["sealed"]: entry and proof
```

```
contradish seal keys acme                       # acme.key (secret) and the public key
contradish seal init DIR --authority PUB
contradish seal declare DIR STANDING.json --key acme.key
contradish seal sign SOURCE.json --as "Pharmacist Diaz" --key diaz.key
contradish seal source DIR SOURCE.json          # prints the source's ref
contradish seal note DIR REF NOTE.txt --chain handoff [--repair]
contradish seal cosign DIR --key witness.key
contradish seal anchor DIR
contradish seal check DIR --witness PUB --anchor "contradish.seal/1 ..."
```

Agents can call the MCP tool `seal_check` before relying on a sealed note.

## The checker

`contradish/seal_check.py` is the verifier.

- It uses only the Python standard library and imports nothing from contradish.
- It needs one other file beside it: `ed25519.py` (RFC 8032, also standard library only).
- It writes the Merkle tree itself.
- It **re-implements the carry check from this specification**, so a bug in `contradish.carry` cannot vouch for itself. The two implementations are tested against each other on every scripted note.

Copy the two files anywhere and run:

```
python seal_check.py SEAL_DIR --witness WITNESS_PUBLIC_KEY --anchor "contradish.seal/1 ... size=N root=..."
```

The seal is INTACT only if all of these hold:

- **history:** every checkpoint is signed by the operator key and its root is the Merkle root of the first `size` entries. No two checkpoints of one size disagree. With witnesses, a quorum cosigned a checkpoint of this history, and no trusted witness cosigned a different one. With an anchor, the published line is part of this history.
- **objects:** every body hashes to the digest its leaf committed to.
- **standing:** every declaration is signed by one of the seal's authorities.
- **order:** a source names an earlier declaration, and a receipt names an earlier source. Each chain's receipts link the previous one, in order, from one original source.
- **identity:** a unit claiming a keyed source counts as that source only with its signature.
- **receipts:** re-deriving the carry check on the sealed note against the sealed source gives the recorded outcomes.

## What each attack runs into

These are all in `contradish seal demo`.

| Attack | Who can try it | What stops it |
|---|---|---|
| Rewrite the sealed source so the note looks faithful | anyone with file access | the body no longer hashes to its sealed digest |
| …and recompute the digest, the leaf and every reference | anyone with file access | the operator's signed checkpoints no longer match |
| …and re-sign every checkpoint | the operator | the old receipts no longer re-derive from the new source; and the witness cosigned the old history |
| Mark a note that dropped things as carrying everything | the operator | the outcomes do not re-derive from the sealed note and source (no witness needed) |
| Give someone standing they were never given | the operator | the declaration is no longer signed by an authority (no witness needed) |
| Delete the step that dropped things, renumber and re-sign | the operator | the witness cosigned the longer history; and the published anchor no longer fits |
| Speak as the pharmacist | anyone who can submit a source | without her key the line is `unverified`, has no standing, and a note relaying it as hers is DROPPED |

## What this does and does not give

It gives a record whose every step can be checked by anyone, against keys and hashes the checker chooses to trust. It needs nobody to be smarter than the system being checked.

It does **not** stop an agent from acting wrongly. What it stops is a wrong action, a lost conflict or a forged authority later passing as legitimate.

Its guarantees rest on things that must be true outside the code:

- the authorities' and sources' secret keys stay with them;
- at least one witness you trust is independent of the operator, or the anchor line is published somewhere the operator cannot edit;
- the source was sealed before compression. The seal shows the order of entries. It cannot show that no other copy of the source was handed to a summarizer earlier; `sealed_guard` closes that gap by sealing first and passing the compressor only the sealed source.

An operator with the operator key, and no witness or anchor, can delete steps and re-sign a shorter history. The demo shows that case explicitly. Witnesses are what turn "signed by the operator" into "agreed by someone the operator does not control".
