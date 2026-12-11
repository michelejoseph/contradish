"""
contradish/ots.py -- read and check OpenTimestamps proofs, offline, with the standard library only.

A contradish log signs its checkpoints, but the time in a checkpoint is the operator's claim. An operator who
holds the key could build a log today and date it last year. An OpenTimestamps proof closes that gap: it is a
chain of hash operations from a file's SHA-256 digest to the merkle root of a Bitcoin block. If the chain is
valid and the block really has that merkle root, the file existed no later than the block. No one, the operator
included, can produce such a proof after the fact, because it would mean changing a block already mined.

This module parses the proof format (written from the reference implementation, python-opentimestamps 0.5.0,
and checked against its reading of real proofs and against the real merkle roots of the blocks they name),
computes every commitment, and checks Bitcoin attestations against block headers the caller supplies. It never
touches the network: getting a block's merkle root is one public lookup, done separately (any block explorer,
or `bitcoin-cli getblockheader`), so the person checking decides whom to trust for it.

    parse(data)              -> {"hash_op", "digest", "attestations": [...]}
    verify(parsed, blocks)   -> {"status": ANCHORED | MISMATCH | CLAIMED | PENDING | NONE, ...}

`blocks` maps a block height to {"merkle_root": hex as explorers show it, "time": unix seconds}.

Standard library only; imports nothing from contradish. log_check.py loads it by path.
"""
import hashlib

MAGIC = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94"
MAX_MSG = 4096
MAX_DEPTH = 256
MAX_PAYLOAD = 8192
MAX_URI = 1000
MAX_VARUINT_BYTES = 9

TAG_BITCOIN = bytes.fromhex("0588960d73d71901")
TAG_LITECOIN = bytes.fromhex("06869a0d73d71b45")
TAG_ETHEREUM = bytes.fromhex("30fe8087b5c7ead7")
TAG_PENDING = bytes.fromhex("83dfe30d2ef90c8e")

STATUSES = ("ANCHORED", "MISMATCH", "CLAIMED", "PENDING", "NONE")


class ProofError(ValueError):
    pass


# ─────────────────────────────────────────────────────────────────────────────
# Hashes. hashlib has sha1 and sha256 everywhere; ripemd160 only where OpenSSL provides it, and keccak256
# (the original Keccak, not SHA3-256) never. Both are written out here.
# ─────────────────────────────────────────────────────────────────────────────

def _rol32(x, n):
    return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF


_RL = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 7, 4, 13, 1, 10, 6, 15, 3, 12, 0, 9, 5, 2, 14, 11, 8,
       3, 10, 14, 4, 9, 15, 8, 1, 2, 7, 0, 6, 13, 11, 5, 12, 1, 9, 11, 10, 0, 8, 12, 4, 13, 3, 7, 15, 14, 5, 6, 2,
       4, 0, 5, 9, 7, 12, 2, 10, 14, 1, 3, 8, 11, 6, 15, 13]
_RR = [5, 14, 7, 0, 9, 2, 11, 4, 13, 6, 15, 8, 1, 10, 3, 12, 6, 11, 3, 7, 0, 13, 5, 10, 14, 15, 8, 12, 4, 9, 1, 2,
       15, 5, 1, 3, 7, 14, 6, 9, 11, 8, 12, 2, 10, 0, 4, 13, 8, 6, 4, 1, 3, 11, 15, 0, 5, 12, 2, 13, 9, 7, 10, 14,
       12, 15, 10, 4, 1, 5, 8, 7, 6, 2, 13, 14, 0, 3, 9, 11]
_SL = [11, 14, 15, 12, 5, 8, 7, 9, 11, 13, 14, 15, 6, 7, 9, 8, 7, 6, 8, 13, 11, 9, 7, 15, 7, 12, 15, 9, 11, 7, 13, 12,
       11, 13, 6, 7, 14, 9, 13, 15, 14, 8, 13, 6, 5, 12, 7, 5, 11, 12, 14, 15, 14, 15, 9, 8, 9, 14, 5, 6, 8, 6, 5, 12,
       9, 15, 5, 11, 6, 8, 13, 12, 5, 12, 13, 14, 11, 8, 5, 6]
_SR = [8, 9, 9, 11, 13, 15, 15, 5, 7, 7, 8, 11, 14, 14, 12, 6, 9, 13, 15, 7, 12, 8, 9, 11, 7, 7, 12, 7, 6, 15, 13, 11,
       9, 7, 15, 11, 8, 6, 6, 14, 12, 13, 5, 14, 13, 13, 7, 5, 15, 5, 8, 11, 14, 14, 6, 14, 6, 9, 12, 9, 12, 5, 15, 8,
       8, 5, 12, 9, 12, 5, 14, 6, 8, 13, 6, 5, 15, 13, 11, 11]
_KL = [0x00000000, 0x5A827999, 0x6ED9EBA1, 0x8F1BBCDC, 0xA953FD4E]
_KR = [0x50A28BE6, 0x5C4DD124, 0x6D703EF3, 0x7A6D76E9, 0x00000000]


def _f(j, x, y, z):
    if j < 16:
        return x ^ y ^ z
    if j < 32:
        return (x & y) | (~x & z)
    if j < 48:
        return (x | (~y & 0xFFFFFFFF)) ^ z
    if j < 64:
        return (x & z) | (y & ~z)
    return x ^ (y | (~z & 0xFFFFFFFF))


def ripemd160(data: bytes) -> bytes:
    """RIPEMD-160 (Dobbertin, Bosselaers, Preneel, 1996). hashlib's when available."""
    try:
        return hashlib.new("ripemd160", data).digest()
    except (ValueError, TypeError):
        pass
    h = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]
    msg = data + b"\x80" + b"\x00" * ((55 - len(data)) % 64) + (8 * len(data)).to_bytes(8, "little")
    for off in range(0, len(msg), 64):
        x = [int.from_bytes(msg[off + 4 * i: off + 4 * i + 4], "little") for i in range(16)]
        al, bl, cl, dl, el = h
        ar, br, cr, dr, er = h
        for j in range(80):
            t = (_rol32((al + _f(j, bl, cl, dl) + x[_RL[j]] + _KL[j // 16]) & 0xFFFFFFFF, _SL[j]) + el) & 0xFFFFFFFF
            al, el, dl, cl, bl = el, dl, _rol32(cl, 10), bl, t
            t = (_rol32((ar + _f(79 - j, br, cr, dr) + x[_RR[j]] + _KR[j // 16]) & 0xFFFFFFFF, _SR[j]) + er) \
                & 0xFFFFFFFF
            ar, er, dr, cr, br = er, dr, _rol32(cr, 10), br, t
        t = (h[1] + cl + dr) & 0xFFFFFFFF
        h[1] = (h[2] + dl + er) & 0xFFFFFFFF
        h[2] = (h[3] + el + ar) & 0xFFFFFFFF
        h[3] = (h[4] + al + br) & 0xFFFFFFFF
        h[4] = (h[0] + bl + cr) & 0xFFFFFFFF
        h[0] = t
    return b"".join(v.to_bytes(4, "little") for v in h)


_KRC = [0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000, 0x000000000000808B,
        0x0000000080000001, 0x8000000080008081, 0x8000000000008009, 0x000000000000008A, 0x0000000000000088,
        0x0000000080008009, 0x000000008000000A, 0x000000008000808B, 0x800000000000008B, 0x8000000000008089,
        0x8000000000008003, 0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
        0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008]
_KROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61], [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]]
_M64 = 0xFFFFFFFFFFFFFFFF


def _rol64(x, n):
    return ((x << n) | (x >> (64 - n))) & _M64 if n else x


def _keccak_f(a):
    for rc in _KRC:
        c = [a[x][0] ^ a[x][1] ^ a[x][2] ^ a[x][3] ^ a[x][4] for x in range(5)]
        d = [c[(x - 1) % 5] ^ _rol64(c[(x + 1) % 5], 1) for x in range(5)]
        a = [[a[x][y] ^ d[x] for y in range(5)] for x in range(5)]
        b = [[0] * 5 for _ in range(5)]
        for x in range(5):
            for y in range(5):
                b[y][(2 * x + 3 * y) % 5] = _rol64(a[x][y], _KROT[x][y])
        a = [[b[x][y] ^ ((~b[(x + 1) % 5][y]) & b[(x + 2) % 5][y]) for y in range(5)] for x in range(5)]
        a[0][0] ^= rc
    return a


def keccak256(data: bytes) -> bytes:
    """Keccak-256 as Ethereum uses it (padding 0x01), which differs from SHA3-256."""
    rate = 136
    msg = bytearray(data) + b"\x01" + b"\x00" * ((rate - (len(data) + 1) % rate) % rate)
    msg[-1] |= 0x80
    a = [[0] * 5 for _ in range(5)]
    for off in range(0, len(msg), rate):
        for i in range(rate // 8):
            x, y = i % 5, i // 5
            a[x][y] ^= int.from_bytes(msg[off + 8 * i: off + 8 * i + 8], "little")
        a = _keccak_f(a)
    return b"".join(a[i % 5][i // 5].to_bytes(8, "little") for i in range(4))


_CRYPT = {0x08: ("sha256", 32, lambda m: hashlib.sha256(m).digest()),
          0x02: ("sha1", 20, lambda m: hashlib.sha1(m).digest()),
          0x03: ("ripemd160", 20, ripemd160),
          0x67: ("keccak256", 32, keccak256)}


# ─────────────────────────────────────────────────────────────────────────────
# Parsing
# ─────────────────────────────────────────────────────────────────────────────

class _Reader:
    def __init__(self, data: bytes):
        self.d, self.i = data, 0

    def take(self, n: int) -> bytes:
        if n < 0 or self.i + n > len(self.d):
            raise ProofError("the proof ends early")
        b = self.d[self.i: self.i + n]
        self.i += n
        return b

    def byte(self) -> int:
        return self.take(1)[0]

    def varuint(self) -> int:
        v, shift = 0, 0
        for _ in range(MAX_VARUINT_BYTES):
            b = self.byte()
            v |= (b & 0x7F) << shift
            if not b & 0x80:
                return v
            shift += 7
        raise ProofError("a number in the proof is too long")

    def varbytes(self, max_len: int, min_len: int = 0) -> bytes:
        n = self.varuint()
        if n > max_len or n < min_len:
            raise ProofError(f"a field has length {n}, outside {min_len}..{max_len}")
        return self.take(n)

    def done(self) -> bool:
        return self.i == len(self.d)


def _apply(tag: int, r: _Reader, msg: bytes):
    """Read the operation for `tag` (and its argument) and apply it. Returns (op key, result)."""
    if tag in (0xF0, 0xF1):
        arg = r.varbytes(MAX_MSG, 1)
        out = msg + arg if tag == 0xF0 else arg + msg
        key = (tag, arg)
    elif tag == 0xF2:
        out, key = msg[::-1], (tag,)
    elif tag == 0xF3:
        if len(msg) > MAX_MSG // 2:
            raise ProofError("message too long to hexlify")
        out, key = msg.hex().encode(), (tag,)
    elif tag in _CRYPT:
        out, key = _CRYPT[tag][2](msg), (tag,)
    else:
        raise ProofError(f"unknown operation 0x{tag:02x}")
    if not out or len(out) > MAX_MSG:
        raise ProofError("an operation's result is empty or too long")
    return key, out


def _attestation(tag: bytes, payload: bytes, msg: bytes) -> dict:
    p = _Reader(payload)
    if tag in (TAG_BITCOIN, TAG_LITECOIN):
        height = p.varuint()
        if height > 2 ** 32 - 1 or not p.done():
            raise ProofError("malformed block attestation")
        a = {"kind": "bitcoin" if tag == TAG_BITCOIN else "litecoin", "height": height, "commitment": msg.hex()}
        if len(msg) == 32:
            a["merkle_root"] = msg[::-1].hex()          # explorers show the merkle root byte-reversed
        return a
    if tag == TAG_PENDING:
        uri = p.varbytes(MAX_URI)
        if not p.done() or any(c not in b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-._/:"
                               for c in uri):
            raise ProofError("malformed pending attestation")
        return {"kind": "pending", "uri": uri.decode(), "commitment": msg.hex()}
    if tag == TAG_ETHEREUM:
        height = p.varuint()
        if not p.done():
            raise ProofError("malformed block attestation")
        return {"kind": "ethereum", "height": height, "commitment": msg.hex()}
    return {"kind": "unknown", "tag": tag.hex(), "commitment": msg.hex()}


def _timestamp(r: _Reader, msg: bytes, out: list, depth: int) -> None:
    if depth <= 0:
        raise ProofError("the proof nests too deeply")
    seen = set()

    def one(tag):
        if tag == 0x00:
            atag = r.take(8)
            out.append(_attestation(atag, r.varbytes(MAX_PAYLOAD), msg))
            return
        key, res = _apply(tag, r, msg)
        if key in seen:
            raise ProofError("an operation is repeated at the same point")
        seen.add(key)
        _timestamp(r, res, out, depth - 1)

    tag = r.byte()
    while tag == 0xFF:
        one(r.byte())
        tag = r.byte()
    one(tag)


def parse(data: bytes) -> dict:
    """Parse a detached OpenTimestamps proof (.ots). Raises ProofError if it is malformed."""
    r = _Reader(bytes(data))
    if r.take(len(MAGIC)) != MAGIC:
        raise ProofError("not an OpenTimestamps proof")
    if r.byte() != 1:
        raise ProofError("unsupported OpenTimestamps version")
    tag = r.byte()
    if tag not in _CRYPT:
        raise ProofError(f"unknown file hash 0x{tag:02x}")
    name, size, _ = _CRYPT[tag]
    digest = r.take(size)
    atts = []
    _timestamp(r, digest, atts, MAX_DEPTH)
    if not r.done():
        raise ProofError("trailing bytes after the proof")
    return {"hash_op": name, "digest": digest.hex(), "attestations": atts}


# ─────────────────────────────────────────────────────────────────────────────
# Checking
# ─────────────────────────────────────────────────────────────────────────────

def verify(parsed: dict, blocks=None) -> dict:
    """Check the Bitcoin attestations of a parsed proof against block headers you trust.

    ANCHORED   at least one attestation matches a supplied block, and none contradicts one. `time` is the
               earliest matching block's time: the file existed no later than that.
    MISMATCH   an attestation names a block whose supplied merkle root differs: the proof is false.
    CLAIMED    Bitcoin attestations, none of whose blocks were supplied: look them up (`claims`).
    PENDING    only calendar attestations: the proof is not in a block yet; upgrade it later.
    NONE       nothing this module can check.
    """
    blocks = {int(k): v for k, v in (blocks or {}).items()}
    claims, confirmed, wrong = [], [], []
    for a in parsed["attestations"]:
        if a["kind"] != "bitcoin":
            continue
        root = a.get("merkle_root")
        claims.append({"height": a["height"], "merkle_root": root})
        b = blocks.get(a["height"])
        if b is None:
            continue
        if root is not None and root == str(b.get("merkle_root", "")).lower():
            confirmed.append({"height": a["height"], "merkle_root": root, "time": b.get("time")})
        else:
            wrong.append({"height": a["height"], "claimed": root, "block": b.get("merkle_root")})
    if wrong:
        status = "MISMATCH"
    elif confirmed:
        status = "ANCHORED"
    elif claims:
        status = "CLAIMED"
    elif any(a["kind"] == "pending" for a in parsed["attestations"]):
        status = "PENDING"
    else:
        status = "NONE"
    first = min(confirmed, key=lambda c: (c["time"] is None, c["time"] or 0, c["height"])) if confirmed else None
    return {"status": status, "claims": claims, "confirmed": confirmed, "mismatched": wrong,
            "height": first["height"] if first else None, "time": first["time"] if first else None,
            "pending": [a["uri"] for a in parsed["attestations"] if a["kind"] == "pending"]}
