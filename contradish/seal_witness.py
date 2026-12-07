"""
contradish/seal_witness.py -- witness a record in one command (docs/RECORD.md).

A witness is anyone who keeps a copy of what a record looked like and signs it. After that, the operator cannot show
anyone a different past without contradicting a signature it does not hold. The more independent witnesses, the less
anyone -- the operator included -- can rewrite the record.

    contradish seal witness https://raw.githubusercontent.com/michelejoseph/contradish/main/record --key witness.key

Each run:
  1. fetches the record (a URL or a local directory) and checks all of it with seal_check.py, which shares no code
     with contradish;
  2. checks that it EXTENDS what this witness cosigned last time: the first N entries still hash to the root this
     witness signed for size N. A record that rewrote or cut anything this witness saw is refused, and the run says so;
  3. cosigns the latest checkpoint and prints the cosignature as one JSON line, to send to the operator (a pull
     request adding it to record/cosignatures.jsonl, or `contradish seal accept`);
  4. remembers (size, root) in a small state file, so the next run can check step 2.

The witness never needs the operator's trust or permission to detect a rewrite: steps 1 and 2 run on its own copy.
"""

from __future__ import annotations

import json
import os
from typing import Optional

from contradish import seal as S
from contradish import seal_check as K


def default_state(key_path: str) -> str:
    return os.path.splitext(key_path)[0] + ".witness-state.json"


def witness(source: str, key_hex: str, state_path: Optional[str] = None) -> dict:
    b = K.load(source)
    r = K.audit(b)
    out = {"source": source, "verdict": r["verdict"], "problems": list(r["problems"])}
    state = {}
    if state_path and os.path.exists(state_path):
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    seen = state.get(b["seal"]["seal_id"])
    if seen:
        n = seen["size"]
        hashes = [K.leaf_hash(e) for e in b["entries"]]
        if n > len(hashes):
            out["problems"].append(f"this witness cosigned {n} entries; the record now shows {len(hashes)} (cut)")
        elif K.mth(hashes[:n]).hex() != seen["root"]:
            out["problems"].append(f"the first {n} entries no longer match what this witness cosigned (rewritten)")
    if out["problems"]:
        out["verdict"] = "REFUSED"
        return out
    cp = b["checkpoints"][-1]
    cos = S.cosign(cp, key_hex)
    out.update(verdict="COSIGNED", cosignature=cos, size=cp["size"], root=cp["root"],
               first_tick=r.get("first_tick"), last_tick=r.get("last_tick"))
    if state_path:
        state[b["seal"]["seal_id"]] = {"size": cp["size"], "root": cp["root"], "at": cp["timestamp"]}
        with open(state_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=1)
    return out
