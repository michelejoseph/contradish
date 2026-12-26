"""contradish receipt log: publish a receipt to the public log and check that it is there. (docs/PROOF.md)

The log at https://www.contradish.com/api/log is append-only and a Merkle tree (RFC 6962 hashing): anyone can get a
proof that a receipt is in it, and the tree head is sealed every day in contradish's public record and anchored in
Bitcoin, so the log cannot be rewritten without that showing.

    contradish proof publish receipt.json [--log URL]      log it; prints its index and the tree head
    contradish proof logged receipt.json [--log URL]       is it in the log? checks the inclusion proof here
    contradish proof head [--log URL]                       the current tree head

Leaf = SHA-256(0x00 || receipt digest, UTF-8); node = SHA-256(0x01 || left || right). Standard library only.
"""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Optional

LOG = "https://www.contradish.com/api/log"


def leaf_hash(digest: str) -> bytes:
    return hashlib.sha256(b"\x00" + digest.encode("utf-8")).digest()


def node_hash(l: bytes, r: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + l + r).digest()


def _split(n: int) -> int:
    k = 1
    while k * 2 < n:
        k *= 2
    return k


def root(leaves: list) -> bytes:
    if not leaves:
        return hashlib.sha256(b"").digest()
    if len(leaves) == 1:
        return leaves[0]
    k = _split(len(leaves))
    return node_hash(root(leaves[:k]), root(leaves[k:]))


def path(m: int, leaves: list) -> list:
    if len(leaves) <= 1:
        return []
    k = _split(len(leaves))
    return path(m, leaves[:k]) + [root(leaves[k:])] if m < k else path(m - k, leaves[k:]) + [root(leaves[:k])]


def verify_inclusion(leaf: bytes, index: int, size: int, proof: list, expected_root: bytes) -> bool:
    """RFC 9162, section 2.1.3.2."""
    if index >= size:
        return False
    fn, sn, r = index, size - 1, leaf
    for p in proof:
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            r = node_hash(p, r)
            if not fn & 1:
                while not fn & 1 and fn != 0:
                    fn >>= 1
                    sn >>= 1
        else:
            r = node_hash(r, p)
        fn >>= 1
        sn >>= 1
    return sn == 0 and r == expected_root


def _call(url: str, body: Optional[bytes] = None) -> dict:
    req = urllib.request.Request(url, data=body, method="POST" if body else "GET",
                                 headers={"Content-Type": "application/json", "User-Agent": "contradish"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return dict(json.loads(e.read() or b"{}"), status=e.code)
        except ValueError:
            return {"status": e.code, "error": str(e)}
    except (urllib.error.URLError, OSError, ValueError) as e:
        return {"error": f"could not reach the log ({e.__class__.__name__})"}


def publish(rc: dict, log: str = LOG) -> dict:
    return _call(log, json.dumps(rc).encode("utf-8"))


def logged(rc: dict, log: str = LOG) -> dict:
    """The log's inclusion proof for this receipt, checked here: never trust the log's own word."""
    got = _call(log + "?" + urllib.parse.urlencode({"op": "proof", "digest": rc["digest"]}))
    if "path" not in got:
        return {"logged": False, "reason": got.get("error", "no proof"), "status": got.get("status")}
    leaf = leaf_hash(rc["digest"])
    ok = (got.get("leaf") == leaf.hex() and
          verify_inclusion(leaf, got["index"], got["tree_size"], [bytes.fromhex(h) for h in got["path"]],
                           bytes.fromhex(got["root"])))
    return {"logged": ok, "index": got["index"], "tree_size": got["tree_size"], "root": got["root"],
            "logged_at": got.get("logged_at"), "reason": None if ok else "the proof does not check out"}


def head(log: str = LOG) -> dict:
    return _call(log + "?op=sth")


def main(argv: list) -> int:
    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default
    log = opt("--log", LOG)
    cmd = argv[0] if argv else ""
    if cmd == "head":
        print(json.dumps(head(log), indent=2))
        return 0
    if cmd in ("publish", "logged") and len(argv) > 1:
        rc = json.load(open(argv[1]))
        if cmd == "publish":
            got = publish(rc, log)
            if "index" not in got:
                print(f"not logged: {got.get('error')} {got.get('problems') or ''}".strip(), file=sys.stderr)
                return 1
            print(f"logged at index {got['index']}" + (" (already there)" if got.get("already") else "")
                  + (f"; tree size {got['tree_size']}, root {got['root'][:16]}..." if "root" in got else ""))
            return 0
        got = logged(rc, log)
        print(f"LOGGED at index {got['index']} of {got['tree_size']}, {got['logged_at']}; proof checked here"
              if got["logged"] else f"NOT LOGGED: {got['reason']}")
        return 0 if got["logged"] else 1
    print(__doc__.strip())
    return 2
