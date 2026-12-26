"""
contradish stamp -- prove when a file existed, in Bitcoin time, so no one can backdate it later (docs/STAMP.md).

  contradish stamp FILE...                  send each file's fingerprint to public OpenTimestamps calendars and
                                            write FILE.ots beside it. Only a salted hash leaves your machine.
  contradish stamp upgrade FILE.ots...      a few hours later: fetch the finished proof, now tied to a Bitcoin block
  contradish stamp blocks FILE.ots [--explorer URL] [--out BLOCKS.json]
                                            look up the blocks the proof names, from a public explorer you choose
  contradish stamp check FILE [--blocks BLOCKS.json]
                                            when it existed, and whether the date written in it holds (time_check.py)

The date inside a receipt or certificate is its author's word. A signature proves who wrote it, not when: whoever
holds the key can sign any date today. A stamp is the one thing about a file that its author cannot make up after
the fact, however capable or powerful: the proof leads into a Bitcoin block mined at a known time, and an earlier
block cannot be changed. The person a decision is about can stamp the receipt they were given, without asking the
operator, and the operator can stamp what they issue.

The proof format is OpenTimestamps (opentimestamps.org); proofs made here are read by its client and the reverse.
Network use is only in this command, only when you run it, and only to the calendars and explorer named here.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import sys
import urllib.error
import urllib.request

from contradish import ots

CALENDARS = ("https://a.pool.opentimestamps.org", "https://b.pool.opentimestamps.org",
             "https://a.pool.eternitywall.com", "https://ots.btc.catallaxy.com")
# A pending attestation names the calendar to ask later. That name comes from the file, so only well-known
# calendars are contacted (the same rule as the OpenTimestamps client's default whitelist).
TRUSTED = re.compile(r"^https://([a-z0-9-]+\.)*(calendar\.opentimestamps\.org|pool\.opentimestamps\.org|"
                     r"calendar\.eternitywall\.com|pool\.eternitywall\.com|calendar\.catallaxy\.com|"
                     r"btc\.catallaxy\.com)$")
EXPLORER = "https://blockstream.info/api"
ACCEPT = {"Accept": "application/vnd.opentimestamps.v1", "User-Agent": "contradish-stamp"}
TIMEOUT = 20


# ─────────────────────────────────────────────────────────────────────────────
# The proof as a tree, so it can be extended (ots.py only reads it)
# ─────────────────────────────────────────────────────────────────────────────

class Node:
    """A timestamp at one message: its attestations [(tag, payload)] and operations [(op bytes, Node)]."""

    def __init__(self, msg: bytes):
        self.msg, self.atts, self.ops = msg, [], []

    def merge(self, other: "Node") -> None:
        for a in other.atts:
            if a not in self.atts:
                self.atts.append(a)
        for op, child in other.ops:
            mine = next((c for o, c in self.ops if o == op), None)
            if mine is None:
                self.ops.append((op, child))
            else:
                mine.merge(child)

    def walk(self):
        yield self
        for _, child in self.ops:
            yield from child.walk()


def _varuint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def _varbytes(b: bytes) -> bytes:
    return _varuint(len(b)) + b


def _apply(op: bytes, msg: bytes) -> bytes:
    tag = op[0]
    if tag in (0xF0, 0xF1):                     # op is the tag, then the argument as varbytes
        arg = _op_arg(op)
        return msg + arg if tag == 0xF0 else arg + msg
    if tag == 0xF2:
        return msg[::-1]
    if tag == 0xF3:
        return msg.hex().encode()
    if tag == 0x08:
        return hashlib.sha256(msg).digest()
    if tag == 0x02:
        return hashlib.sha1(msg).digest()
    if tag == 0x03:
        return ots.ripemd160(msg)
    if tag == 0x67:
        return ots.keccak256(msg)
    raise ots.ProofError(f"unknown operation 0x{tag:02x}")


def _op_arg(op: bytes) -> bytes:
    r = ots._Reader(op[1:])
    return r.varbytes(ots.MAX_MSG, 1)


def _read(r, msg: bytes, depth: int = ots.MAX_DEPTH) -> Node:
    if depth <= 0:
        raise ots.ProofError("the proof nests too deeply")
    node = Node(msg)

    def one(tag):
        if tag == 0x00:
            atag = r.take(8)
            node.atts.append((atag, r.varbytes(ots.MAX_PAYLOAD)))
            return
        if tag in (0xF0, 0xF1):
            op = bytes([tag]) + _varbytes(r.varbytes(ots.MAX_MSG, 1))
        elif tag in (0xF2, 0xF3, 0x08, 0x02, 0x03, 0x67):
            op = bytes([tag])
        else:
            raise ots.ProofError(f"unknown operation 0x{tag:02x}")
        res = _apply(op, msg)
        if not res or len(res) > ots.MAX_MSG:
            raise ots.ProofError("an operation's result is empty or too long")
        node.ops.append((op, _read(r, res, depth - 1)))

    tag = r.byte()
    while tag == 0xFF:
        one(r.byte())
        tag = r.byte()
    one(tag)
    return node


def _write(node: Node) -> bytes:
    items = [b"\x00" + t + _varbytes(p) for t, p in sorted(node.atts)]
    items += [op + _write(child) for op, child in sorted(node.ops, key=lambda x: x[0])]
    if not items:
        raise ots.ProofError("an empty timestamp cannot be written")
    return b"".join(b"\xff" + it for it in items[:-1]) + items[-1]


def read_file(data: bytes):
    """A detached proof: (digest, root Node). Only SHA-256 file hashes, which is what this command writes."""
    r = ots._Reader(bytes(data))
    if r.take(len(ots.MAGIC)) != ots.MAGIC or r.byte() != 1:
        raise ots.ProofError("not an OpenTimestamps proof (version 1)")
    if r.byte() != 0x08:
        raise ots.ProofError("only SHA-256 proofs can be upgraded here")
    digest = r.take(32)
    root = _read(r, digest)
    if not r.done():
        raise ots.ProofError("trailing bytes after the proof")
    return digest, root


def write_file(digest: bytes, root: Node) -> bytes:
    return ots.MAGIC + b"\x01" + b"\x08" + digest + _write(root)


def read_timestamp(data: bytes, msg: bytes) -> Node:
    """A calendar's answer: a bare timestamp for msg."""
    r = ots._Reader(bytes(data))
    node = _read(r, msg)
    if not r.done():
        raise ots.ProofError("trailing bytes in the calendar's answer")
    return node


# ─────────────────────────────────────────────────────────────────────────────
# Stamping and upgrading
# ─────────────────────────────────────────────────────────────────────────────

def _http(url: str, data: bytes = None, fetch=None):
    """(status, body). `fetch` replaces the network in tests."""
    if fetch is not None:
        return fetch(url, data)
    req = urllib.request.Request(url, data=data, headers=ACCEPT, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.status, resp.read(1 << 16)
    except urllib.error.HTTPError as e:
        return e.code, b""


def stamp_digest(digest: bytes, calendars=CALENDARS, fetch=None, nonce: bytes = None):
    """Submit a salted fingerprint of digest to the calendars. Returns (proof bytes, accepted, refused)."""
    nonce = nonce or secrets.token_bytes(16)
    root = Node(digest)
    salted = Node(digest + nonce)
    commitment = hashlib.sha256(digest + nonce).digest()
    tip = Node(commitment)
    salted.ops.append((b"\x08", tip))
    root.ops.append((b"\xf0" + _varbytes(nonce), salted))
    accepted, refused = [], []
    for cal in calendars:
        try:
            status, body = _http(cal.rstrip("/") + "/digest", commitment, fetch)
            if status != 200 or not body:
                raise OSError(f"HTTP {status}")
            tip.merge(read_timestamp(body, commitment))
            accepted.append(cal)
        except (OSError, ots.ProofError) as e:
            refused.append(f"{cal}: {e}")
    if not accepted:
        raise OSError("no calendar accepted the stamp: " + "; ".join(refused))
    return write_file(digest, root), accepted, refused


def stamp(path: str, calendars=CALENDARS, fetch=None) -> dict:
    with open(path, "rb") as f:
        digest = hashlib.sha256(f.read()).digest()
    out = path + ".ots"
    if os.path.exists(out):
        return {"file": path, "proof": out, "status": "exists", "accepted": [], "refused": []}
    data, ok, bad = stamp_digest(digest, calendars, fetch)
    with open(out, "wb") as f:
        f.write(data)
    return {"file": path, "proof": out, "status": "stamped", "accepted": ok, "refused": bad}


def upgrade_bytes(data: bytes, fetch=None):
    """Ask each trusted calendar named in a pending attestation for the finished timestamp. Returns
    (new bytes, changed, notes)."""
    digest, root = read_file(data)
    changed, notes = False, []
    for node in list(root.walk()):
        for tag, payload in list(node.atts):
            if tag != ots.TAG_PENDING:
                continue
            uri = ots._Reader(payload).varbytes(ots.MAX_URI).decode("ascii", "replace")
            if not TRUSTED.match(uri):
                notes.append(f"not asked: {uri} is not a well-known calendar")
                continue
            try:
                status, body = _http(f"{uri}/timestamp/{node.msg.hex()}", None, fetch)
            except OSError as e:
                notes.append(f"{uri}: unreachable ({e})")
                continue
            if status == 404 or not body:
                notes.append(f"{uri}: not in a block yet")
                continue
            if status != 200:
                notes.append(f"{uri}: HTTP {status}")
                continue
            try:
                got = read_timestamp(body, node.msg)
            except ots.ProofError as e:
                notes.append(f"{uri}: unreadable answer ({e})")
                continue
            if any(t == ots.TAG_BITCOIN for n in got.walk() for t, _ in n.atts):
                node.merge(got)
                changed = True
                notes.append(f"{uri}: now in a Bitcoin block")
            else:
                notes.append(f"{uri}: not in a block yet")
    return (write_file(digest, root) if changed else bytes(data)), changed, notes


def upgrade(path: str, fetch=None) -> dict:
    with open(path, "rb") as f:
        data = f.read()
    new, changed, notes = upgrade_bytes(data, fetch)
    if changed:
        ots.parse(new)                       # the reader that checks proofs must accept what is written
        with open(path, "wb") as f:
            f.write(new)
    return {"proof": path, "changed": changed, "notes": notes}


def blocks(path: str, explorer: str = EXPLORER, fetch=None) -> dict:
    """Header facts for every Bitcoin block the proof names, from the explorer: {height: {merkle_root, time}}."""
    with open(path, "rb") as f:
        p = ots.parse(f.read())
    out = {}
    for h in sorted({a["height"] for a in p["attestations"] if a["kind"] == "bitcoin"}):
        status, bhash = _http(f"{explorer.rstrip('/')}/block-height/{h}", None, fetch)
        bhash = bhash.decode("ascii", "replace").strip()
        if status != 200 or not re.fullmatch(r"[0-9a-f]{64}", bhash):
            raise OSError(f"{explorer} did not give block {h}")
        status, body = _http(f"{explorer.rstrip('/')}/block/{bhash}", None, fetch)
        if status != 200:
            raise OSError(f"{explorer} did not give block {bhash}")
        b = json.loads(body.decode("utf-8"))
        if b.get("height") not in (None, h):
            raise OSError(f"{explorer} answered block {b.get('height')} for {h}")
        out[str(h)] = {"merkle_root": str(b["merkle_root"]).lower(), "time": int(b["timestamp"]),
                       "hash": bhash, "source": explorer}
    return out


# ─────────────────────────────────────────────────────────────────────────────
# The command
# ─────────────────────────────────────────────────────────────────────────────

def _flag(a: list, name: str, default=None):
    if name in a:
        i = a.index(name)
        if i + 1 >= len(a):
            raise SystemExit(f"{name} needs a value")
        v = a[i + 1]
        del a[i:i + 2]
        return v
    return default


def main(argv: list, fetch=None) -> int:
    a = list(argv)
    if not a or a[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if a else 2
    if a[0] == "check":
        from contradish import time_check
        return time_check.main(a[1:])
    if a[0] == "upgrade":
        if len(a) < 2:
            print("contradish stamp upgrade FILE.ots...")
            return 2
        done = True
        for p in a[1:]:
            r = upgrade(p, fetch)
            print(f"{'upgraded' if r['changed'] else 'unchanged'}: {p}")
            for n in r["notes"]:
                print("  " + n)
            done = done and r["changed"]
        if not done:
            print("A proof is finished a few hours after stamping, once its Bitcoin transaction is in a block: "
                  "run this again later.")
        return 0
    if a[0] == "blocks":
        explorer = _flag(a, "--explorer", EXPLORER)
        out = _flag(a, "--out")
        if len(a) != 2:
            print("contradish stamp blocks FILE.ots [--explorer URL] [--out BLOCKS.json]")
            return 2
        try:
            b = blocks(a[1], explorer, fetch)
        except (OSError, ValueError, KeyError) as e:
            print(f"could not look up the blocks: {e}")
            return 1
        if not b:
            print(f"{a[1]} names no Bitcoin block yet: contradish stamp upgrade {a[1]}")
            return 1
        text = json.dumps(b, indent=2) + "\n"
        if out:
            with open(out, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"wrote {out}: {len(b)} block{'s' * (len(b) != 1)} as {explorer} reports them. "
                  f"Then: contradish stamp check FILE --blocks {out}")
        else:
            sys.stdout.write(text)
        return 0
    rc = 0
    for p in a:
        try:
            r = stamp(p, fetch=fetch)
        except OSError as e:
            print(f"not stamped: {p}: {e}")
            rc = 1
            continue
        if r["status"] == "exists":
            print(f"already stamped: {r['proof']} (contradish stamp upgrade {r['proof']} finishes it)")
            continue
        print(f"stamped: {p} -> {r['proof']} ({len(r['accepted'])} calendar{'s' * (len(r['accepted']) != 1)})")
        for x in r["refused"]:
            print("  not reached: " + x)
    if rc == 0:
        print("Only a salted hash was sent. In a few hours the proof can be finished and tied to a Bitcoin block: "
              "contradish stamp upgrade FILE.ots")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
