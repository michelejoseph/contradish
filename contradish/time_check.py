"""
contradish/time_check.py -- when did this file exist? Checked against Bitcoin, offline, with Python alone.

The date written inside a proof (a receipt's issued_at, a certificate's at) is whoever wrote it saying so. Anyone
who holds the signing key can write any date, and no amount of skill or computing power on the reader's side can
tell an honest date from a backdated one by looking at the file. An OpenTimestamps proof beside the file
(FILE.ots, made by `contradish stamp FILE`) is different: it is a chain of hashes from the file's SHA-256 digest
into a Bitcoin block. If the chain holds and the block really has that merkle root, the file existed no later than
the block was mined. Nobody can make such a proof for an earlier block after the fact, the file's author included,
because that would mean changing a block that is already buried under every block since.

    python time_check.py FILE [FILE.ots] [--blocks BLOCKS.json] [--json]

BLOCKS.json maps a block height to its header facts: {"358391": {"merkle_root": HEX, "time": UNIX}}. Getting them
is one public lookup per block, done by you, so you decide whom to trust for it (any block explorer, or
`bitcoin-cli getblockheader`; `contradish stamp blocks FILE.ots` fetches them from a public explorer).

It reports one of:
  ANCHORED   the file existed no later than the block's time; the date the file claims is compared with it
  CLAIMED    the proof names Bitcoin blocks you have not confirmed yet: look them up, then pass --blocks
  PENDING    the proof is still with the calendars, waiting for a block: run `contradish stamp upgrade` later
  NONE       no time proof beside the file
and rejects a proof that is for another file, names a block whose merkle root differs, or a file that claims a
date later than the block that proves it already existed.

Standard library only; imports nothing from contradish. It loads ots.py from beside itself.
Exit 0 when nothing is wrong (whatever the status), 1 when the proof or the claimed date is false, 2 on bad usage.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import importlib.util
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
DAY = 86400


def _load_ots():
    spec = importlib.util.spec_from_file_location("_ots_for_time_check", os.path.join(_here, "ots.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _date_to_unix(s):
    """A claimed date (YYYY-MM-DD or an ISO date-time) as unix seconds, or None. A bare date is read as the first
    moment that date begins anywhere on Earth (UTC+14), so an honest date is never read as later than it is."""
    if not isinstance(s, str) or len(s) < 10:
        return None
    try:
        if len(s) == 10:
            d = _dt.datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=_dt.timezone.utc)
            return int(d.timestamp()) - 14 * 3600
        t = _dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=_dt.timezone.utc)
        return int(t.timestamp())
    except ValueError:
        return None


def claimed_date(data: bytes):
    """The date the file says it was made, if it is JSON that says one: (field, value) or None."""
    try:
        obj = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    for o in (obj, obj.get("receipt") if isinstance(obj, dict) else None):
        if isinstance(o, dict):
            for k in ("issued_at", "at", "created_at", "date"):
                if isinstance(o.get(k), str) and _date_to_unix(o[k]) is not None:
                    return k, o[k]
    return None


def check(path: str, ots_path: str = "", blocks=None) -> dict:
    """The time proof for one file. See the module docstring for the statuses."""
    ots_path = ots_path or path + ".ots"
    with open(path, "rb") as f:
        data = f.read()
    digest = hashlib.sha256(data).hexdigest()
    claim = claimed_date(data)
    out = {"file": path, "proof": ots_path, "sha256": digest, "claimed": claim, "status": "NONE",
           "problems": [], "notes": [], "height": None, "time": None, "claims": [], "pending": []}
    if not os.path.exists(ots_path):
        out["notes"].append("no time proof beside it: the date in it is its author's word (contradish stamp FILE)")
        return out
    ots = _load_ots()
    try:
        with open(ots_path, "rb") as f:
            p = ots.parse(f.read())
    except (OSError, ots.ProofError) as e:
        out["status"] = "REJECTED"
        out["problems"].append(f"{os.path.basename(ots_path)} is not a readable OpenTimestamps proof: {e}")
        return out
    if p["hash_op"] != "sha256" or p["digest"] != digest:
        out["status"] = "REJECTED"
        out["problems"].append(f"{os.path.basename(ots_path)} is a proof for another file "
                               f"({p['hash_op']} {p['digest'][:16]}..., this file is sha256 {digest[:16]}...)")
        return out
    v = ots.verify(p, blocks)
    out.update(status=v["status"], height=v["height"], time=v["time"], claims=v["claims"], pending=v["pending"])
    if v["status"] == "MISMATCH":
        out["status"] = "REJECTED"
        for w in v["mismatched"]:
            out["problems"].append(f"the proof says block {w['height']} has merkle root {w['claimed']}, "
                                   f"but the block you supplied has {w['block']}: the proof is false")
        return out
    if v["status"] == "ANCHORED":
        when = _dt.datetime.fromtimestamp(v["time"], _dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC") \
            if v["time"] is not None else "an unknown time (no time given for the block)"
        out["notes"].append(f"existed no later than Bitcoin block {v['height']}, mined {when}")
        if claim and v["time"] is not None:
            said = _date_to_unix(claim[1])
            # A block's own time may run up to two hours ahead of true time (Bitcoin's rule), so allow that.
            if said is not None and said > v["time"] + 2 * 3600:
                out["status"] = "REJECTED"
                out["problems"].append(f"it says {claim[0]} {claim[1]}, but it already existed when block "
                                       f"{v['height']} was mined ({when}): the date in it is false")
            elif said is not None:
                gap = max(0, v["time"] - said) // DAY
                out["notes"].append(f"it says {claim[0]} {claim[1]}; the proof confirms it was not written more "
                                    f"than {gap} day{'s' * (gap != 1)} after that" if gap else
                                    f"it says {claim[0]} {claim[1]}, and the proof confirms that date")
    elif v["status"] == "CLAIMED":
        hs = ", ".join(str(c["height"]) for c in v["claims"])
        out["notes"].append(f"the proof names Bitcoin block {hs}; confirm its merkle root with any explorer "
                            f"(contradish stamp blocks {os.path.basename(ots_path)}), then pass --blocks")
    elif v["status"] == "PENDING":
        out["notes"].append("submitted, not in a Bitcoin block yet (a few hours after stamping): "
                            f"contradish stamp upgrade {os.path.basename(ots_path)}")
    else:
        out["notes"].append("the proof has no attestation this checker can use")
    return out


def main(argv) -> int:
    a = list(argv)
    if not a or a[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if a else 2
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    blocks = None
    if "--blocks" in a:
        i = a.index("--blocks")
        if i + 1 >= len(a):
            print("--blocks needs a file")
            return 2
        with open(a[i + 1], encoding="utf-8") as f:
            blocks = json.load(f)
        del a[i:i + 2]
    if not a or len(a) > 2:
        print("usage: python time_check.py FILE [FILE.ots] [--blocks BLOCKS.json] [--json]")
        return 2
    r = check(a[0], a[1] if len(a) > 1 else "", blocks)
    if as_json:
        print(json.dumps(r, indent=2))
    else:
        print(f"{r['status']}: {r['file']}")
        for n in r["notes"]:
            print("  " + n)
        for p in r["problems"]:
            print("  - " + p)
    return 1 if r["problems"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
