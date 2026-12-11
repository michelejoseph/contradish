# Stamp: when a proof existed, so no one can backdate it

Every receipt and certificate contradish writes carries a date: `issued_at`, `at`. That date is its author's word.
A signature proves who wrote a file, not when: whoever holds the key can sign any date today, and nothing in the
file lets a reader, however capable, tell an honest date from a backdated one.

A stamp fixes that. `contradish stamp FILE` sends a salted fingerprint of the file to public
[OpenTimestamps](https://opentimestamps.org) calendars, which put it into a Bitcoin transaction. The proof, `FILE.ots`,
is a chain of hashes from the file to a Bitcoin block. If the chain holds, the file existed no later than that block
was mined. Making such a proof for an earlier block after the fact means changing a block already buried under every
block since, which no one can do, the file's author included.

## For the person a decision is about

The person keeps the receipt (and the digest of the opening statement, as before). They can stamp it themselves, the
day they get it, without asking whoever issued it:

```bash
contradish stamp receipt.json              # writes receipt.json.ots; only a salted hash leaves the machine
contradish stamp upgrade receipt.json.ots  # a few hours later: the proof is now tied to a Bitcoin block
```

From then on, the issuer cannot hand over a different receipt with the same date and claim it was the one they
gave: the stamped one existed first, and the stamp says when. The operator can stamp what they issue for the same
reason.

## Checking

```bash
contradish stamp blocks receipt.json.ots --out blocks.json   # the block headers, from a public explorer you choose
contradish verify receipt.json --blocks blocks.json          # the receipt, and its time proof beside it
python time_check.py receipt.json --blocks blocks.json       # the same with Python alone (contradish verify --export)
```

The answer is one of:

| status | what it means |
|---|---|
| ANCHORED | the file existed no later than the block's time; the date written in it is compared with that |
| CLAIMED | the proof names a Bitcoin block whose header you have not supplied yet: look it up, then pass `--blocks` |
| PENDING | the calendars have it, but it is not in a block yet: run `contradish stamp upgrade` later |
| NONE | no proof beside the file: its date is its author's word |

It is rejected when the proof is for another file, when it names a block whose merkle root is not the one you
supplied, or when the file claims a date later than the block that proves it already existed.

The block headers are the one thing you take from outside: one public lookup per block (`contradish stamp blocks`
uses blockstream.info unless you pass `--explorer`; `bitcoin-cli getblockheader` works too). You choose whom to trust
for it, and you can ask several.

## What leaves the machine

Stamping and upgrading are the only contradish commands besides model calls that use the network, and only when you
run them. Stamping sends `sha256(sha256(file) + 16 random bytes)` to each calendar, so a calendar learns nothing about
the file. Upgrading asks only well-known calendars (the OpenTimestamps client's own list) for the proof of that
salted fingerprint. Proofs are the standard OpenTimestamps format: its client reads proofs made here and the reverse.

The public record (docs/RECORD.md) is stamped the same way every day.
