"""ECDSA over P-256 with SHA-256 (ES256), standard library only: enough to verify AP2 mandates and JWTs.

verify(jwk, message, signature) takes a JWK {"kty": "EC", "crv": "P-256", "x": b64url, "y": b64url} and a JOSE
signature (r || s, 64 bytes). sign() exists for tests and demos; it draws k from the operating system.
"""
from __future__ import annotations

import base64
import hashlib
import secrets

P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
A = P - 3
B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,
     0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)


def _b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _unb64u(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _on_curve(pt) -> bool:
    x, y = pt
    return (y * y - (x * x * x + A * x + B)) % P == 0


def _add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    (x1, y1), (x2, y2) = p1, p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p1 == p2:
        lam = (3 * x1 * x1 + A) * pow(2 * y1, -1, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, P) % P
    x3 = (lam * lam - x1 - x2) % P
    return x3, (lam * (x1 - x3) - y1) % P


def _mul(k: int, pt):
    out = None
    while k:
        if k & 1:
            out = _add(out, pt)
        pt = _add(pt, pt)
        k >>= 1
    return out


def jwk_point(jwk: dict):
    if jwk.get("kty") != "EC" or jwk.get("crv") != "P-256":
        raise ValueError("not a P-256 key")
    pt = (int.from_bytes(_unb64u(jwk["x"]), "big"), int.from_bytes(_unb64u(jwk["y"]), "big"))
    if not _on_curve(pt):
        raise ValueError("point not on P-256")
    return pt


def verify(jwk: dict, message: bytes, signature: bytes) -> bool:
    try:
        q = jwk_point(jwk)
    except (ValueError, KeyError, TypeError):
        return False
    if len(signature) != 64:
        return False
    r, s = int.from_bytes(signature[:32], "big"), int.from_bytes(signature[32:], "big")
    if not (0 < r < N and 0 < s < N):
        return False
    e = int.from_bytes(hashlib.sha256(message).digest(), "big")
    w = pow(s, -1, N)
    pt = _add(_mul(e * w % N, G), _mul(r * w % N, q))
    return pt is not None and pt[0] % N == r


def keypair() -> tuple:
    d = secrets.randbelow(N - 1) + 1
    x, y = _mul(d, G)
    return d, {"kty": "EC", "crv": "P-256", "x": _b64u(x.to_bytes(32, "big")), "y": _b64u(y.to_bytes(32, "big"))}


def sign(d: int, message: bytes) -> bytes:
    e = int.from_bytes(hashlib.sha256(message).digest(), "big")
    while True:
        k = secrets.randbelow(N - 1) + 1
        r = _mul(k, G)[0] % N
        s = pow(k, -1, N) * (e + r * d) % N
        if r and s:
            return r.to_bytes(32, "big") + s.to_bytes(32, "big")
