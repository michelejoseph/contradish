"""
contradish/cert_log.py -- a public, append-only log of change certificates.

A change certificate proves that one change was warranted. It cannot prove that the operator showed you every
change, or that the agent runs the state the certificates describe. A log can, the way Certificate
Transparency does for TLS certificates:

  append-only    leaves are hashed into a Merkle tree (RFC 9162). The operator signs CHECKPOINTS (size, root,
                 time) with an Ed25519 key. Anyone holding an earlier checkpoint can demand a consistency proof:
                 a log that removed or rewrote a leaf cannot produce one.
  one history    the log signs what it shows. Two signed checkpoints of the same size with different roots are
                 a self-contained proof that the operator showed two histories (equivocation).
  receipts       every appended certificate gets a receipt: its leaf, an inclusion proof and a signed
                 checkpoint. A customer, auditor or the agent itself checks a receipt offline.
  continuity     each leaf names its SUBJECT (the agent), its sequence number for that subject and the hash of the
                 subject's previous leaf, so per-agent histories cannot fork inside one log. For memory and record
                 changes the leaf also commits to digests of the state before and after. A certified change
                 advances the state; a refused one does not. An agent whose next logged change starts from a
                 state no certified change produced was changed OFF the log -- even when every certificate,
                 checked alone, is valid. That is the property a certificate cannot give and a log can.
  admission      `admit(cert, receipt, public_key)` is the rule an agent runtime enforces: commit a change only
                 if it is CERTIFIED and its receipt verifies.

Leaves commit to the certificate's digest, so an operator can keep certificate contents private and reveal them
to an auditor, who checks that they match. log_check.py (standard library only, no contradish imports) verifies
receipts, consistency proofs, equivocation and whole logs.

Layout of a log directory:
    log.json           {schema, log_id, public_key}
    entries.jsonl      one leaf per line
    checkpoints.jsonl  signed checkpoints, oldest first
    certs/DIGEST.json  the certificates (optional; an auditor needs them to re-derive verdicts and states)
    operator.key       the signing seed (hex). Keep it secret: it is the only thing that is not public.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
from typing import Optional

from contradish import ed25519

SCHEMA = "contradish.cert_log/1"
CHECKPOINT_PREFIX = b"contradish.cert_log/1/checkpoint\n"


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(o) -> str:
    return hashlib.sha256(canon(o)).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# Merkle tree (RFC 9162 section 2.1)
# ─────────────────────────────────────────────────────────────────────────────

def leaf_hash(leaf: dict) -> bytes:
    return hashlib.sha256(b"\x00" + canon(leaf)).digest()


def _node(l: bytes, r: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + l + r).digest()


def _k(n: int) -> int:
    k = 1
    while k * 2 < n:
        k *= 2
    return k


def root(hashes: list) -> bytes:
    n = len(hashes)
    if n == 0:
        return hashlib.sha256(b"").digest()
    if n == 1:
        return hashes[0]
    k = _k(n)
    return _node(root(hashes[:k]), root(hashes[k:]))


def inclusion_proof(m: int, hashes: list) -> list:
    n = len(hashes)
    if n <= 1:
        return []
    k = _k(n)
    if m < k:
        return inclusion_proof(m, hashes[:k]) + [root(hashes[k:])]
    return inclusion_proof(m - k, hashes[k:]) + [root(hashes[:k])]


def consistency_proof(m: int, hashes: list) -> list:
    def sub(m, d, b):
        n = len(d)
        if m == n:
            return [] if b else [root(d)]
        k = _k(n)
        if m <= k:
            return sub(m, d[:k], b) + [root(d[k:])]
        return sub(m - k, d[k:], False) + [root(d[:k])]
    if m == 0 or m > len(hashes):
        return []
    return sub(m, hashes, True)


# ─────────────────────────────────────────────────────────────────────────────
# State digests: what a change starts from and leaves behind
# ─────────────────────────────────────────────────────────────────────────────

def state_of(cert: dict) -> Optional[dict]:
    """{"layer", "before", "after"} digests for memory and record changes; None for policy changes (their
    continuity is the policy's own version chain). A REFUSED change leaves the state as it was."""
    layer, ev = cert["change"]["layer"], cert["evidence"]
    if layer == "memory" and "transform" in ev:
        before, after = sha(ev["transform"]["before"]), sha(ev["transform"]["after"])
    elif layer == "record" and "history" in ev:
        before, after = sha(ev["history"][: ev["new_from"]]), sha(ev["history"])
    else:
        return None
    return {"layer": layer, "before": before, "after": after if cert["verdict"] == "CERTIFIED" else before}


# ─────────────────────────────────────────────────────────────────────────────
# The log
# ─────────────────────────────────────────────────────────────────────────────

def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


class CertLog:
    def __init__(self, path: str, clock=None):
        self.path = path
        self.clock = clock or _now          # the time written into leaves and checkpoints (injectable for tests)
        with open(os.path.join(path, "log.json"), encoding="utf-8") as f:
            self.meta = json.load(f)
        self.entries = _read_jsonl(os.path.join(path, "entries.jsonl"))
        self.checkpoints = _read_jsonl(os.path.join(path, "checkpoints.jsonl"))
        self._hashes = [leaf_hash(e) for e in self.entries]

    # -- creation --------------------------------------------------------------
    @staticmethod
    def create(path: str, seed: Optional[bytes] = None, clock=None) -> "CertLog":
        os.makedirs(os.path.join(path, "certs"), exist_ok=True)
        seed = seed or ed25519.generate_seed()
        pub = ed25519.public_key(seed).hex()
        meta = {"schema": SCHEMA, "log_id": hashlib.sha256(bytes.fromhex(pub)).hexdigest(), "public_key": pub}
        with open(os.path.join(path, "log.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=1)
        key = os.path.join(path, "operator.key")
        with open(key, "w", encoding="utf-8") as f:
            f.write(seed.hex())
        try:
            os.chmod(key, 0o600)
        except OSError:
            pass
        for name in ("entries.jsonl", "checkpoints.jsonl"):
            open(os.path.join(path, name), "a").close()
        log = CertLog(path, clock)
        log.checkpoint()
        return log

    def _seed(self) -> bytes:
        with open(os.path.join(self.path, "operator.key"), encoding="utf-8") as f:
            return bytes.fromhex(f.read().strip())

    # -- reading ---------------------------------------------------------------
    @property
    def size(self) -> int:
        return len(self.entries)

    def head(self, subject: str) -> Optional[dict]:
        for e in reversed(self.entries):
            if e["subject"] == subject:
                return e
        return None

    def index_of(self, cert_digest: str) -> int:
        for i, e in enumerate(self.entries):
            if e["cert_digest"] == cert_digest:
                return i
        raise KeyError(cert_digest)

    def certificate(self, cert_digest: str) -> Optional[dict]:
        p = os.path.join(self.path, "certs", cert_digest + ".json")
        if not os.path.exists(p):
            return None
        with open(p, encoding="utf-8") as f:
            return json.load(f)

    # -- writing ---------------------------------------------------------------
    def append(self, cert: dict, subject: Optional[str] = None, publish: bool = True) -> dict:
        """Log one certificate and return its receipt. A change certificate must be intact (its digest
        matches), and its subject, if it names an agent, must be the subject it is logged under. Any other
        contradish certificate (KINDS) is logged as an attestation: the leaf commits to the SHA-256 of the
        whole certificate, and an audit re-derives it with that kind's own standalone checker."""
        if cert.get("schema") in KINDS:
            return self._append_attestation(cert, subject, publish)
        from contradish import change_check
        body = {k: v for k, v in cert.items() if k != "digest"}
        if cert.get("digest") != change_check.sha(body):
            raise ValueError("certificate digest does not match its content")
        named = (cert.get("subject") or {}).get("agent")
        subject = subject or named
        if not subject:
            raise ValueError("a subject (the agent) is required")
        if named and named != subject:
            raise ValueError(f"certificate is for {named!r}, not {subject!r}")
        prev = self.head(subject)
        leaf = {"schema": SCHEMA + "/leaf", "index": self.size, "subject": subject,
                "seq": (prev["seq"] + 1) if prev else 0,
                "prev": leaf_hash(prev).hex() if prev else None,
                "cert_digest": cert["digest"], "verdict": cert["verdict"], "layer": cert["change"]["layer"],
                "state": state_of(cert), "logged_at": self.clock()}
        with open(os.path.join(self.path, "entries.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(leaf, sort_keys=True) + "\n")
        if publish:
            with open(os.path.join(self.path, "certs", cert["digest"] + ".json"), "w", encoding="utf-8") as f:
                json.dump(cert, f)
        self.entries.append(leaf)
        self._hashes.append(leaf_hash(leaf))
        cp = self.checkpoint()
        return self.receipt(leaf["index"], cp)

    def _append_attestation(self, cert: dict, subject: Optional[str], publish: bool) -> dict:
        kind = KINDS[cert["schema"]]
        problems = _kind_problems(kind, cert)
        if problems:
            raise ValueError(f"the {kind} certificate does not re-derive: {'; '.join(problems[:2])}")
        if not subject:
            raise ValueError("a subject (the agent or the system the certificate is about) is required")
        digest = sha(cert)
        prev = self.head(subject)
        leaf = {"schema": SCHEMA + "/leaf", "index": self.size, "subject": subject,
                "seq": (prev["seq"] + 1) if prev else 0,
                "prev": leaf_hash(prev).hex() if prev else None,
                "kind": kind, "cert_digest": digest, "verdict": None, "layer": None, "state": None,
                "logged_at": self.clock()}
        with open(os.path.join(self.path, "entries.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(leaf, sort_keys=True) + "\n")
        if publish:
            with open(os.path.join(self.path, "certs", digest + ".json"), "w", encoding="utf-8") as f:
                json.dump(cert, f)
        self.entries.append(leaf)
        self._hashes.append(leaf_hash(leaf))
        return self.receipt(leaf["index"], self.checkpoint())

    # -- trusted time ------------------------------------------------------------
    def anchor_target(self, size: Optional[int] = None) -> str:
        """Write the exact bytes of a signed checkpoint (the newest, or the newest of `size`) to
        anchors/SIZE-DIGEST.checkpoint and return the path. Timestamp that file with OpenTimestamps
        (`ots stamp FILE`); once the proof is in a Bitcoin block (`ots upgrade FILE.ots`), attach it."""
        cps = [c for c in self.checkpoints if size is None or c["size"] == size]
        if not cps:
            raise ValueError(f"no checkpoint of size {size}" if size is not None else "the log has no checkpoint")
        cp = cps[-1]
        data = canon(cp)
        d = hashlib.sha256(data).hexdigest()
        os.makedirs(os.path.join(self.path, "anchors"), exist_ok=True)
        p = os.path.join(self.path, "anchors", f"{cp['size']}-{d[:16]}.checkpoint")
        with open(p, "wb") as f:
            f.write(data)
        return p

    def attach_anchor(self, proof: bytes) -> dict:
        """Store an OpenTimestamps proof of one of this log's checkpoints. Returns {size, digest, path, status}."""
        from contradish import ots
        parsed = ots.parse(proof)
        if parsed["hash_op"] != "sha256":
            raise ValueError("the proof must timestamp a SHA-256 digest")
        for cp in self.checkpoints:
            if hashlib.sha256(canon(cp)).hexdigest() == parsed["digest"]:
                os.makedirs(os.path.join(self.path, "anchors"), exist_ok=True)
                p = os.path.join(self.path, "anchors", f"{cp['size']}-{parsed['digest'][:16]}.ots")
                with open(p, "wb") as f:
                    f.write(proof)
                return {"size": cp["size"], "digest": parsed["digest"], "path": p,
                        "status": ots.verify(parsed)["status"]}
        raise ValueError("the proof is not for any checkpoint of this log")

    def anchors(self) -> dict:
        """{file name: proof bytes as hex} for every attached proof."""
        d = os.path.join(self.path, "anchors")
        out = {}
        for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if name.endswith(".ots") and not name.endswith(".checkpoint.ots"):   # not `ots stamp`'s working copy
                with open(os.path.join(d, name), "rb") as f:
                    out[name] = f.read().hex()
        return out

    def checkpoint(self) -> dict:
        body = {"schema": SCHEMA + "/checkpoint", "log_id": self.meta["log_id"], "size": self.size,
                "root": root(self._hashes).hex(), "timestamp": self.clock()}
        cp = dict(body, signature=ed25519.sign(self._seed(), CHECKPOINT_PREFIX + canon(body)).hex())
        with open(os.path.join(self.path, "checkpoints.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(cp, sort_keys=True) + "\n")
        self.checkpoints.append(cp)
        return cp

    # -- proofs ----------------------------------------------------------------
    def receipt(self, index: int, checkpoint: Optional[dict] = None) -> dict:
        cp = checkpoint or self.checkpoints[-1]
        hashes = self._hashes[: cp["size"]]
        return {"schema": SCHEMA + "/receipt", "public_key": self.meta["public_key"], "leaf": self.entries[index],
                "inclusion": [h.hex() for h in inclusion_proof(index, hashes)], "checkpoint": cp}

    def consistency(self, old_size: int, new: Optional[dict] = None) -> dict:
        new = new or self.checkpoints[-1]
        return {"schema": SCHEMA + "/consistency", "old_size": old_size, "new_size": new["size"],
                "proof": [h.hex() for h in consistency_proof(old_size, self._hashes[: new["size"]])]}

    def bundle(self) -> dict:
        """Everything an auditor needs, as one object (log_check.audit takes it)."""
        certs = {}
        for e in self.entries:
            c = self.certificate(e["cert_digest"])
            if c is not None:
                certs[e["cert_digest"]] = c
        return {"log": self.meta, "entries": self.entries, "checkpoints": self.checkpoints, "certs": certs,
                "anchors": self.anchors()}


# Certificates other than change certificates, by schema, logged as attestations. Each kind's standalone
# checker (KIND_check.py, standard library only) re-derives it: at append, and again in every audit.
KINDS = {"contradish.responsibility_cert/1": "responsibility",
         "contradish.intent_cert/1": "intent",
         "contradish.foreclose_cert/1": "foreclose",
         "contradish.compose_cert/1": "compose",
         "contradish.recheck_cert/1": "stale",
         "contradish.canary_cert/1": "canary",
         "contradish.act_cert/1": "act", "contradish.act_cert/2": "act"}


def _kind_problems(kind: str, cert: dict) -> list:
    import importlib
    return list(importlib.import_module(f"contradish.{kind}_check").check(cert))


def _read_jsonl(path: str) -> list:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def admit(cert: dict, receipt: dict, public_key: str, witnesses: Optional[list] = None,
          cosignatures: Optional[list] = None, quorum: int = 0) -> dict:
    """The runtime rule: commit a change only if its certificate is CERTIFIED and logged. Checks the
    certificate independently (change_check), the receipt's leaf against it, the inclusion proof and the
    checkpoint signature against the log key you pinned. With `quorum` > 0, the receipt's checkpoint must also
    be cosigned by at least that many of the `witnesses` you trust (their public keys): an operator cannot then
    show this runtime a history those witnesses did not check."""
    from contradish import log_check
    r = log_check.check_receipt(cert, receipt, public_key)
    problems = list(r["problems"])
    w = log_check.witnessed(receipt["checkpoint"], cosignatures or [], witnesses or [], quorum)
    if not w["met"]:
        problems.append(f"checkpoint cosigned by {w['count']} trusted witness(es); {quorum} required")
    ok = r["verdict"] == "VERIFIED" and cert.get("verdict") == "CERTIFIED" and w["met"]
    return {"admit": ok, "receipt": r["verdict"], "certificate": cert.get("verdict"), "witnessed": w,
            "problems": problems}


def publish(log_dir: str, out: str) -> list:
    """Copy a log to `out` for static hosting (any web host: GitHub Pages, S3, a plain server), WITHOUT the
    signing key, with a small index.html. Returns the files written."""
    import html as _html
    import shutil
    esc = lambda x: _html.escape(str(x))
    log = CertLog(log_dir)
    os.makedirs(os.path.join(out, "certs"), exist_ok=True)
    written = []
    for name in ("log.json", "entries.jsonl", "checkpoints.jsonl"):
        shutil.copy(os.path.join(log_dir, name), os.path.join(out, name))
        written.append(name)
    for e in log.entries:
        src = os.path.join(log_dir, "certs", e["cert_digest"] + ".json")
        if os.path.exists(src):
            shutil.copy(src, os.path.join(out, "certs", e["cert_digest"] + ".json"))
            written.append("certs/" + e["cert_digest"] + ".json")
    for name in log.anchors():
        os.makedirs(os.path.join(out, "anchors"), exist_ok=True)
        for f in (name, name[:-4] + ".checkpoint"):
            if os.path.exists(os.path.join(log_dir, "anchors", f)):
                shutil.copy(os.path.join(log_dir, "anchors", f), os.path.join(out, "anchors", f))
                written.append("anchors/" + f)
    cp = log.checkpoints[-1]
    rows = "".join(f"<tr><td>{esc(e['index'])}</td><td>{esc(e['subject'])}</td><td>{esc(e['seq'])}</td>"
                   f"<td>{esc(e.get('kind') or e['layer'])}</td><td>{esc(e['verdict'] or '')}</td><td>{esc(e['logged_at'])}</td></tr>"
                   for e in log.entries[::-1][:200])
    html = f"""<!doctype html><meta charset="utf-8"><title>contradish certificate log</title>
<style>body{{font:14px system-ui,sans-serif;max-width:900px;margin:2em auto;padding:0 1em}}td,th{{padding:2px 10px;text-align:left}}code{{word-break:break-all}}</style>
<h1>Certificate log</h1>
<p>An append-only, signed log of change certificates for AI agents. Check it yourself, without trusting the operator:
run a monitor, <code>python3 log_monitor.py check URL --state DIR</code>, or download the files and run
<code>python3 log_check.py audit DIR</code>. Both are standard-library files in the contradish package.</p>
<p>Log key <code>{esc(log.meta['public_key'])}</code><br>Size {esc(cp['size'])}, root <code>{esc(cp['root'])}</code>, signed {esc(cp['timestamp'])}</p>
<table><tr><th>#</th><th>agent</th><th>seq</th><th>layer</th><th>verdict</th><th>logged</th></tr>{rows}</table>
<p>Files: <a href="log.json">log.json</a> · <a href="entries.jsonl">entries.jsonl</a> · <a href="checkpoints.jsonl">checkpoints.jsonl</a> · certs/DIGEST.json</p>"""
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    written.append("index.html")
    if os.path.exists(os.path.join(out, "operator.key")):
        raise RuntimeError("operator.key found in the publish directory; remove it")
    return written
