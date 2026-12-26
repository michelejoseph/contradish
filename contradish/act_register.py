"""
contradish/act_register.py -- the register of acts: the record that cannot be recomputed (docs/CORE.md).

The non-derivability theorem says whether an utterance counted as an act is decided by facts outside its text: who
the channel attests sent it, when, the rule's owners and procedure. Those facts exist only where they were recorded.
The register records them: an append-only file, each entry chained to the one before (sha256) and signed by the
operator (ed25519), whose integration observed the envelope. A sender with a key in the constitution may sign their
own change instead, and then their signature attests it, whatever the channel.

An agent never writes to the register. It reads the state the acts make (`state`, `brief`, `contradish.act_guard`).

    init(dir, constitution, key)         the first entry: the constitution and the operator's public key
    submit(dir, key, utterance)          record an utterance and its envelope; returns how it reads today
    amend(dir, key, constitution)        a new constitution, recorded (it governs from then on; who may amend it is
                                         outside this module: docs/FOUNDATION.md)
    verify(dir)                          the chain, every signature, one operator throughout
    certify(dir, today)                  contradish.act's certificate over everything recorded, with the head

contradish/act_register_check.py checks a register with the standard library and no contradish code.
"""
from __future__ import annotations

import contextlib
import copy
import datetime
import json
import os

try:
    import fcntl
except ImportError:                                           # pragma: no cover (Windows)
    fcntl = None
try:
    import msvcrt
except ImportError:
    msvcrt = None

from contradish import act as A
from contradish import ed25519
from contradish import kernel as K

SCHEMA = "contradish.act_register/1"
FILE = "register.jsonl"


def keygen(path: str) -> str:
    """A new operator (or sender) key: the 32-byte seed in hex, readable only by its owner. Returns the public key."""
    if os.path.exists(path):
        raise FileExistsError(f"{path} exists; a key is never overwritten")
    seed = ed25519.generate_seed()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(seed.hex() + "\n")
    return ed25519.public_key(seed).hex()


def _seed(key_path: str) -> bytes:
    with open(key_path, encoding="utf-8") as f:
        return bytes.fromhex(f.read().strip())


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def entry_hash(e: dict) -> str:
    return K.digest(e)


def _signed(body: dict, seed: bytes) -> dict:
    body = dict(body)
    body["sig"] = ed25519.sign(seed, K.canon(body).encode("utf-8")).hex()
    return body


def load(d: str) -> list:
    p = os.path.join(d, FILE)
    if not os.path.exists(p):
        raise FileNotFoundError(f"no register at {d} (contradish act register init)")
    with open(p, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


@contextlib.contextmanager
def _locked(d: str):
    """An exclusive lock on the register for one read-check-append. Without it, two writers (two webhook deliveries
    to `contradish act serve`, two CI jobs) read the same head and both append entry n: the chain forks and verify()
    rejects the register. POSIX flock, or msvcrt on Windows; the lock file holds nothing."""
    fd = os.open(os.path.join(d, FILE + ".lock"), os.O_RDWR | os.O_CREAT, 0o600)
    try:
        if fcntl is not None:
            fcntl.flock(fd, fcntl.LOCK_EX)
        elif msvcrt is not None:                              # pragma: no cover (Windows)
            msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
        yield
    finally:
        try:
            if fcntl is not None:
                fcntl.flock(fd, fcntl.LOCK_UN)
            elif msvcrt is not None:                          # pragma: no cover (Windows)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        finally:
            os.close(fd)


def _append(d: str, body: dict, seed: bytes, check=None) -> dict:
    """Append one signed entry under the lock. CHECK(entries), if given, runs inside the lock and may refuse."""
    with _locked(d):
        es = load(d)
        if check is not None:
            check(es)
        body = dict(body, schema=SCHEMA, seq=len(es), prev=entry_hash(es[-1]))
        if ed25519.public_key(seed).hex() != es[0]["operator"]:
            raise PermissionError("this key is not the register's operator")
        e = _signed(body, seed)
        with open(os.path.join(d, FILE), "a", encoding="utf-8") as f:
            f.write(json.dumps(e, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        return e


def _strip(con: dict) -> dict:
    c = copy.deepcopy(con)
    c.pop("today", None)
    return c


def init(d: str, constitution: dict, key_path: str, recorded_at: str = None) -> dict:
    con = dict(_strip(constitution), today="2000-01-01")
    errs = A.validate(con)
    if errs:
        raise ValueError("; ".join(errs))
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, FILE)
    if os.path.exists(p):
        raise FileExistsError(f"{p} exists")
    seed = _seed(key_path)
    e = _signed({"schema": SCHEMA, "seq": 0, "prev": None, "kind": "constitution",
                 "constitution": _strip(constitution), "operator": ed25519.public_key(seed).hex(),
                 "recorded_at": recorded_at or _now()}, seed)
    with open(p, "w", encoding="utf-8") as f:
        f.write(json.dumps(e, sort_keys=True) + "\n")
    return e


def constitution(d: str, entries: list = None) -> dict:
    es = entries if entries is not None else load(d)
    return [e for e in es if e["kind"] == "constitution"][-1]["constitution"]


def utterances(d: str, entries: list = None) -> list:
    es = entries if entries is not None else load(d)
    return [e["utterance"] for e in es if e["kind"] == "utterance"]


def submit(d: str, key_path: str, utterance: dict, recorded_at: str = None, today: str = None) -> dict:
    if not utterance.get("id"):
        raise ValueError("an utterance needs an id")

    def fresh(es):
        if any(e["kind"] == "utterance" and e["utterance"]["id"] == utterance["id"] for e in es):
            raise ValueError(f"an utterance with id {utterance['id']!r} is already recorded")
    e = _append(d, {"kind": "utterance", "utterance": utterance, "recorded_at": recorded_at or _now()},
                _seed(key_path), check=fresh)
    es = load(d)
    es = es[:e["seq"] + 1]
    con = dict(constitution(d, es), today=today or e["recorded_at"][:10])
    return {"entry": e["seq"], "reading": A.govern(con, utterances(d, es))["readings"][utterance["id"]]}


def amend(d: str, key_path: str, new: dict, recorded_at: str = None) -> dict:
    errs = A.validate(dict(_strip(new), today="2000-01-01"))
    if errs:
        raise ValueError("; ".join(errs))
    return _append(d, {"kind": "constitution", "constitution": _strip(new), "recorded_at": recorded_at or _now()},
                   _seed(key_path))


def verify(d: str) -> list:
    es = load(d)
    problems = []
    if not es or es[0].get("kind") != "constitution" or es[0].get("prev") is not None:
        return ["the first entry must be the constitution, with no predecessor"]
    op = es[0].get("operator", "")
    for i, e in enumerate(es):
        body = {k: v for k, v in e.items() if k != "sig"}
        try:
            ok = ed25519.verify(bytes.fromhex(op), K.canon(body).encode("utf-8"), bytes.fromhex(e.get("sig", "")))
        except ValueError:
            ok = False
        if not ok:
            problems.append(f"entry {i}: the operator's signature does not verify")
        if e.get("seq") != i:
            problems.append(f"entry {i}: says it is entry {e.get('seq')}")
        if i and e.get("prev") != entry_hash(es[i - 1]):
            problems.append(f"entry {i}: not chained to entry {i - 1} (an entry was changed, removed or inserted)")
        if i and "operator" in e:
            problems.append(f"entry {i}: only the first entry names the operator")
    return problems


def certify(d: str, today: str = None) -> dict:
    es = load(d)
    con = dict(constitution(d, es), today=today or _now()[:10])
    g = A.govern(con, utterances(d, es))
    g["register"] = {"entries": len(es), "head": entry_hash(es[-1]), "operator": es[0]["operator"]}
    g["digest"] = K.digest({k: v for k, v in g.items() if k != "digest"})
    return g


def law(d: str) -> dict:
    """The kernel law the register's constitution declares (contradish.state/1)."""
    return A.law(constitution(d))


def events(d: str, today: str = None) -> list:
    """The acts that took effect, as kernel events, for the approval gate and every kernel module (ask, stale,
    foreclose, compose). Each carries known_at: when the register recorded it, so stale.py can tell what an agent
    could have known when it decided."""
    es = load(d)
    recorded = {e["utterance"]["id"]: e["recorded_at"] for e in es if e["kind"] == "utterance"}
    g = certify(d, today)
    out = []
    for ev in g["events"]:
        ev = dict(ev)
        ev["known_at"] = max(recorded.get(i, "") for i in ev["id"].split("+"))
        out.append(ev)
    return out


def brief(d: str, today: str = None) -> str:
    return A.brief(certify(d, today))
