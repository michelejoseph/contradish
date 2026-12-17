"""
contradish/seal.py -- a record no intelligence can overwrite (docs/SEAL.md).

A capable system can rewrite almost anything: a memory, a summary, a log file, the source a summary was written
from, even the declaration of who was allowed to decide. Three things it cannot rewrite, however capable it is:

  a proof            the carry theorem (docs/CARRY.md): what a note cannot tell apart, no reader of it can
  an earlier commitment
                     a hash already published, in a log whose checkpoints other people hold and cosign
  a signature        the key of whoever holds the right to decide; capability does not produce it

A seal anchors every compression in all three. One rule: NOTHING COUNTS UNLESS IT WAS SEALED BEFORE THE STEP IT
GOVERNS.

    seal = Seal.create("seal-dir", authorities=[org_public_key])
    seal.declare(standing, keys, authority_seed)       # who may settle what, and their keys, signed by an authority
    src = seal.seal_source(units)                      # sealed BEFORE any compressor sees it
    note, entry = seal.seal_note(src, note, chain="handoff", repair=True)
    safe = sealed_guard(summarize, seal, chain="handoff")   # all of the above around any summarizer

What the seal enforces:
  standing   a declaration counts only if signed by an authority named when the seal was created
  sources    a source is sealed before compression; its bytes are content-addressed, its leaf is in a Merkle log
  identity   a unit claiming a source that has a declared key counts as from that source only if that key signed
             it; otherwise it is "unverified" and has no standing (nobody can speak as the pharmacist)
  receipts   every note is checked against the ORIGINAL sealed source (contradish.carry), whatever it was compressed
             from; each receipt links the previous one in its chain, so a note ten summaries deep still answers
             to what was first said, and a dropped or hidden step breaks the chain
  history    checkpoints (size, root) are signed by the operator and may be cosigned by witnesses. A rewrite by
             anyone without the operator key fails the signature; a rewrite by the operator contradicts a
             checkpoint a witness already cosigned

seal_check.py re-derives all of it with the standard library and imports nothing from contradish: its own carry
check, its own signature and Merkle verification. It trusts no number this module wrote.

Layout: seal.json, entries.jsonl, checkpoints.jsonl, cosignatures.jsonl, objects/DIGEST.json, operator.key (secret).
"""

from __future__ import annotations

import datetime as _dt
import json
import os
from typing import Callable, Optional

from contradish import carry as C
from contradish import ed25519
from contradish.cert_log import canon, inclusion_proof, leaf_hash, root, sha

SCHEMA = "contradish.seal/1"
P_CHECKPOINT = b"contradish.seal/1/checkpoint\n"
P_COSIG = b"contradish.seal/1/cosignature\n"
P_STANDING = b"contradish.seal/1/standing\n"
P_UNIT = b"contradish.seal/1/unit\n"
UNVERIFIED = "unverified: "


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def keypair() -> tuple:
    """(seed_hex, public_hex). The seed is the secret."""
    s = ed25519.generate_seed()
    return s.hex(), ed25519.public_key(s).hex()


def _seed(s) -> bytes:
    return bytes.fromhex(s) if isinstance(s, str) else s


def sign_unit(unit: dict, seed) -> dict:
    """The source's own signature over one thing it said."""
    body = {k: v for k, v in unit.items() if k != "signature"}
    return dict(body, signature=ed25519.sign(_seed(seed), P_UNIT + canon(body)).hex())


def unit_signed(unit: dict, key_hex: str) -> bool:
    body = {k: v for k, v in unit.items() if k != "signature"}
    try:
        return ed25519.verify(bytes.fromhex(key_hex), P_UNIT + canon(body), bytes.fromhex(unit["signature"]))
    except (KeyError, ValueError, TypeError):
        return False


def effective_source(standing_body: dict, units: list) -> dict:
    """The source as carry sees it: the sealed declaration, and every unit that claims a keyed source without that
    source's signature demoted to 'unverified: NAME': no standing, and a note that repeats it under the claimed
    name does not count as attributing it (the note must say it is unverified, or hedge it)."""
    keys = standing_body.get("keys") or {}
    out = []
    for i, u in enumerate(units):
        u = {k: v for k, v in u.items() if k != "signature"} | {"id": u.get("id", f"u{i + 1}")}
        who = u.get("source")
        if who in keys and not unit_signed(units[i], keys[who]):
            u["source"] = UNVERIFIED + who          # naming who it claims to be is not attribution: that is the forgery
            u["source_aliases"] = []
        out.append(u)
    return {"standing": standing_body.get("standing") or {}, "units": out}


class SealError(Exception):
    pass


class Seal:
    def __init__(self, path: str, clock=None):
        self.path = path
        self.clock = clock or _now
        with open(os.path.join(path, "seal.json"), encoding="utf-8") as f:
            self.meta = json.load(f)
        self.entries = _jl(os.path.join(path, "entries.jsonl"))
        self.checkpoints = _jl(os.path.join(path, "checkpoints.jsonl"))
        self._hashes = [leaf_hash(e) for e in self.entries]

    @staticmethod
    def create(path: str, authorities: list, seed: Optional[bytes] = None, clock=None) -> "Seal":
        """A new seal. `authorities`: the public keys that may sign declarations of standing."""
        if not authorities:
            raise SealError("a seal needs at least one authority key (who may declare standing)")
        os.makedirs(os.path.join(path, "objects"), exist_ok=True)
        seed = seed or ed25519.generate_seed()
        pub = ed25519.public_key(seed).hex()
        meta = {"schema": SCHEMA, "seal_id": sha({"public_key": pub, "authorities": sorted(authorities)}),
                "public_key": pub, "authorities": sorted(authorities)}
        with open(os.path.join(path, "seal.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=1)
        key = os.path.join(path, "operator.key")
        with open(key, "w", encoding="utf-8") as f:
            f.write(seed.hex())
        try:
            os.chmod(key, 0o600)
        except OSError:
            pass
        for n in ("entries.jsonl", "checkpoints.jsonl", "cosignatures.jsonl"):
            open(os.path.join(path, n), "a").close()
        s = Seal(path, clock)
        s.checkpoint()
        return s

    # -- reading --------------------------------------------------------------------------------------------
    def body(self, entry: dict) -> dict:
        with open(os.path.join(self.path, "objects", entry["digest"] + ".json"), encoding="utf-8") as f:
            return json.load(f)

    def ref(self, entry: dict) -> str:
        return leaf_hash(entry).hex()

    def find(self, ref: str) -> dict:
        for e in self.entries:
            if leaf_hash(e).hex() == ref:
                return e
        raise SealError(f"nothing sealed under {ref[:16]}...")

    def latest(self, kind: str, chain: Optional[str] = None) -> Optional[dict]:
        for e in reversed(self.entries):
            if e["kind"] == kind and (chain is None or e.get("chain") == chain):
                return e
        return None

    # -- writing --------------------------------------------------------------------------------------------
    def _append(self, kind: str, body: dict, **extra) -> dict:
        # Check the signing key first: an entry written without a checkpoint leaves the record unsigned.
        if not os.path.exists(os.path.join(self.path, "operator.key")):
            raise SealError(f"no operator key at {os.path.join(self.path, 'operator.key')}: nothing was written "
                            "(copy the record's signing key there, append, then remove it)")
        digest = sha(body)
        os.makedirs(os.path.join(self.path, "objects"), exist_ok=True)     # git does not keep an empty folder
        with open(os.path.join(self.path, "objects", digest + ".json"), "w", encoding="utf-8") as f:
            json.dump(body, f, sort_keys=True, ensure_ascii=False)
        leaf = dict({"schema": SCHEMA + "/leaf", "index": len(self.entries), "kind": kind, "digest": digest,
                     "sealed_at": self.clock()}, **extra)
        with open(os.path.join(self.path, "entries.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(leaf, sort_keys=True) + "\n")
        self.entries.append(leaf)
        self._hashes.append(leaf_hash(leaf))
        self.checkpoint()
        return leaf

    def checkpoint(self) -> dict:
        with open(os.path.join(self.path, "operator.key"), encoding="utf-8") as f:
            seed = bytes.fromhex(f.read().strip())
        body = {"schema": SCHEMA + "/checkpoint", "seal_id": self.meta["seal_id"], "size": len(self.entries),
                "root": root(self._hashes).hex(), "timestamp": self.clock()}
        cp = dict(body, signature=ed25519.sign(seed, P_CHECKPOINT + canon(body)).hex())
        with open(os.path.join(self.path, "checkpoints.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(cp, sort_keys=True) + "\n")
        self.checkpoints.append(cp)
        return cp

    def declare(self, standing: dict, keys: dict, authority_seed) -> dict:
        """Seal who may settle each subject (and the key each named source signs with), signed by an authority."""
        seed = _seed(authority_seed)
        pub = ed25519.public_key(seed).hex()
        if pub not in self.meta["authorities"]:
            raise SealError("that key is not one of this seal's authorities")
        body = {"kind": "standing", "standing": standing, "keys": keys, "authority": pub}
        body["signature"] = ed25519.sign(seed, P_STANDING + canon(body)).hex()
        return self._append("standing", body)

    def seal_source(self, units: list, standing_ref: Optional[str] = None) -> dict:
        """Seal what was said, before anything compresses it. Units keep any signatures their sources made."""
        st = self.find(standing_ref) if standing_ref else self.latest("standing")
        if st is None:
            raise SealError("declare standing first: a source is read against a sealed declaration")
        units = [dict(u, id=u.get("id", f"u{i + 1}")) for i, u in enumerate(units)]
        return self._append("source", {"kind": "source", "standing_ref": self.ref(st), "units": units})

    def source_for(self, source_entry: dict) -> dict:
        body = self.body(source_entry)
        return effective_source(self.body(self.find(body["standing_ref"])), body["units"])

    def seal_note(self, source_entry, note: str, chain: str = "default", repair: bool = False) -> tuple:
        """Check a note against the ORIGINAL sealed source and seal the receipt, linked to the chain's previous one.
        Returns (note, entry, proof): the note (repaired if asked), its sealed entry, and an inclusion proof."""
        if isinstance(source_entry, str):
            source_entry = self.find(source_entry)
        if source_entry["kind"] != "source":
            raise SealError("a note is checked against a sealed source")
        src = self.source_for(source_entry)
        if repair:
            note, rec = C.repair(src, note)
        else:
            rec = C.check(src, note)
        prev = self.latest("receipt", chain)
        if prev is not None and self.body(prev)["source_ref"] != self.ref(source_entry):
            raise SealError(f"chain {chain!r} answers to a different original source; start a new chain")
        body = {"kind": "receipt", "source_ref": self.ref(source_entry), "chain": chain, "note": note,
                "outcomes": [[r["id"], r["outcome"]] for r in rec["items"]], "passed": rec["passed"],
                "receipt": rec}
        entry = self._append("receipt", body, chain=chain, seq=0 if prev is None else prev["seq"] + 1,
                             prev=None if prev is None else self.ref(prev))
        return note, entry, self.proof(entry)

    def seal_evidence(self, label: str, content, about: Optional[dict] = None) -> dict:
        """Seal a piece of evidence as it stands now (a model's report, a release's hashes, a dataset's manifest).
        From this moment it cannot be changed, backdated or quietly withdrawn without the record showing it."""
        body = {"kind": "evidence", "label": label, "content": content}
        if about:
            body["about"] = about
        return self._append("evidence", body, label=label)

    def tick(self, date: str, observed: Optional[dict] = None) -> dict:
        """The record's daily entry. `observed`: values nobody could know in advance (a public randomness beacon,
        the latest release's hashes), which prove the entry was not written BEFORE that day; publishing its anchor
        proves it was not written AFTER. Dates strictly increase."""
        last = self.latest("tick")
        if last is not None and self.body(last)["date"] >= date:
            raise SealError(f"the record already has a tick for {self.body(last)['date']}")
        body = {"kind": "tick", "date": date, "observed": observed or {},
                "previous_anchor": anchor(self)}
        return self._append("tick", body, date=date)

    def accept_cosignature(self, cosig: dict) -> dict:
        """Add a witness's cosignature after checking it signs a checkpoint this record actually issued."""
        match = [cp for cp in self.checkpoints if (cp["seal_id"], cp["size"], cp["root"]) ==
                 (cosig.get("seal_id"), cosig.get("size"), cosig.get("root"))]
        if not match:
            raise SealError("that cosignature is for a checkpoint this record never issued")
        msg = {"seal_id": cosig["seal_id"], "size": cosig["size"], "root": cosig["root"]}
        try:
            ok = ed25519.verify(bytes.fromhex(cosig["witness"]), P_COSIG + canon(msg), bytes.fromhex(cosig["signature"]))
        except (KeyError, ValueError, TypeError):
            ok = False
        if not ok:
            raise SealError("the cosignature does not verify under the witness key it names")
        self.add_cosignature(cosig)
        return cosig

    def proof(self, entry: dict) -> dict:
        cp = self.checkpoints[-1]
        return {"schema": SCHEMA + "/proof", "public_key": self.meta["public_key"], "leaf": entry,
                "inclusion": [h.hex() for h in inclusion_proof(entry["index"], self._hashes[: cp["size"]])],
                "checkpoint": cp}

    def add_cosignature(self, cosig: dict) -> None:
        with open(os.path.join(self.path, "cosignatures.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(cosig, sort_keys=True) + "\n")

    def bundle(self) -> dict:
        objs = {}
        for e in self.entries:
            p = os.path.join(self.path, "objects", e["digest"] + ".json")
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    objs[e["digest"]] = json.load(f)
        return {"seal": self.meta, "entries": self.entries, "checkpoints": self.checkpoints,
                "cosignatures": _jl(os.path.join(self.path, "cosignatures.jsonl")), "objects": objs}


def cosign(checkpoint: dict, witness_seed) -> dict:
    """A witness's signature over (seal_id, size, root): after this, the operator cannot show a different history
    of that size without contradicting a signature it does not control."""
    seed = _seed(witness_seed)
    msg = {"seal_id": checkpoint["seal_id"], "size": checkpoint["size"], "root": checkpoint["root"]}
    return dict(msg, witness=ed25519.public_key(seed).hex(), signature=ed25519.sign(seed, P_COSIG + canon(msg)).hex())


def anchor(seal: Seal) -> str:
    """One line to publish anywhere others keep copies (a git tag message, a post, a timestamping service)."""
    cp = seal.checkpoints[-1]
    return f"contradish.seal/1 {cp['seal_id']} size={cp['size']} root={cp['root']} at={cp['timestamp']}"


def sealed_guard(compress: Callable, seal: Seal, chain: str = "default", repair: bool = True) -> Callable:
    """Wrap any summarizer so the source is sealed before it runs and its note is sealed after.
    wrapped(units) -> CarryResult(note, receipt) with receipt["sealed"] = {entry, proof, source_ref}."""
    def wrapped(units: list, *a, **kw) -> C.CarryResult:
        src_entry = seal.seal_source(units)
        note = compress(seal.source_for(src_entry), *a, **kw)
        note, entry, proof = seal.seal_note(src_entry, note, chain=chain, repair=repair)
        rec = seal.body(entry)["receipt"]
        return C.CarryResult(note, dict(rec, sealed={"entry": entry, "proof": proof,
                                                     "source_ref": seal.ref(src_entry)}))
    wrapped.__wrapped__ = compress
    return wrapped


def _jl(path: str) -> list:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]
