"""
contradish/record.py -- the public record: a seal that grows every day (docs/RECORD.md).

Code can be copied. History cannot: a record started today holds entries nobody can backdate, and every day it runs it
holds a day more than any copy started later. The public record is a contradish seal (docs/SEAL.md) kept in the
repository under record/, ticked once a day by a scheduled workflow, cosigned by independent witnesses
(`contradish seal witness`), with one anchor line per day published in record/ANCHORS.txt.

Each daily tick seals what nobody could know in advance -- the NIST randomness beacon's latest pulse, the current PyPI
release and its file hashes, the repository commit -- so the entry cannot have been written BEFORE that day; the
published anchor shows it was not written AFTER. Evidence sealed into the record (a model's report, a release, a
dataset manifest) is fixed from that moment: it cannot be changed, backdated or quietly withdrawn.
"""

from __future__ import annotations

import datetime as _dt
import json
import os
import urllib.request
from typing import Optional

from contradish import seal as S

BEACON = "https://beacon.nist.gov/beacon/2.0/pulse/last"
PYPI = "https://pypi.org/pypi/contradish/json"
RECEIPT_LOG = "https://www.contradish.com/api/log?op=sth"


def _fetch(url: str) -> Optional[dict]:
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def observe() -> dict:
    """What can be observed today and could not have been known before it. Each part is optional: a source that
    cannot be reached is recorded as unavailable, never guessed."""
    out = {}
    b = _fetch(BEACON)
    pulse = (b or {}).get("pulse") or {}
    out["nist_beacon"] = ({"pulseIndex": pulse.get("pulseIndex"), "timeStamp": pulse.get("timeStamp"),
                           "outputValue": pulse.get("outputValue")} if pulse.get("outputValue") else "unavailable")
    p = _fetch(PYPI)
    if p:
        out["pypi"] = {"version": p["info"]["version"],
                       "files": {f["filename"]: f["digests"]["sha256"] for f in p.get("urls", [])}}
    else:
        out["pypi"] = "unavailable"
    h = _fetch(RECEIPT_LOG)
    out["receipt_log"] = ({"tree_size": h["tree_size"], "root": h["root"]}
                          if h and isinstance(h.get("tree_size"), int) and h.get("root") else "unavailable")
    if os.environ.get("GITHUB_SHA"):
        out["commit"] = os.environ["GITHUB_SHA"]
    return out


def daily(path: str, date: Optional[str] = None, observed: Optional[dict] = None) -> dict:
    """Tick the record for `date` (default: today, UTC) and append that day's anchor line to ANCHORS.txt."""
    seal = S.Seal(path)
    date = date or _dt.datetime.now(_dt.timezone.utc).date().isoformat()
    entry = seal.tick(date, observe() if observed is None else observed)
    line = S.anchor(seal)
    with open(os.path.join(path, "ANCHORS.txt"), "a", encoding="utf-8") as f:
        f.write(f"{date} {line}\n")
    return {"entry": entry, "anchor": line}


def init(path: str, seed_hex: str) -> S.Seal:
    """Create the public record. The operator key is also its only authority: the record seals evidence and ticks,
    not declarations of standing over anyone else."""
    seed = bytes.fromhex(seed_hex)
    from contradish import ed25519
    pub = ed25519.public_key(seed).hex()
    seal = S.Seal.create(path, authorities=[pub], seed=seed)
    os.remove(os.path.join(path, "operator.key"))          # the key lives in a secret store, never in the repo
    return seal


def stamp_target(path: str) -> str:
    """Write the record's newest signed checkpoint, byte for byte, to anchors/SIZE-DIGEST.checkpoint and return its
    path, for `ots stamp` (OpenTimestamps). Once the proof is in a Bitcoin block, `python seal_check.py RECORD
    --blocks BLOCKS.json` shows that every entry up to that checkpoint existed no later than the block."""
    import hashlib
    seal = S.Seal(path)
    if not seal.checkpoints:
        raise ValueError("the record has no checkpoint yet")
    cp = seal.checkpoints[-1]
    data = json.dumps(cp, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    d = hashlib.sha256(data).hexdigest()
    os.makedirs(os.path.join(path, "anchors"), exist_ok=True)
    out = os.path.join(path, "anchors", f"{cp['size']}-{d[:16]}.checkpoint")
    if not os.path.exists(out):
        with open(out, "wb") as f:
            f.write(data)
    return out

