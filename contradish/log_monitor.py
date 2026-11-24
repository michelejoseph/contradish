#!/usr/bin/env python3
"""
log_monitor.py -- an independent monitor and witness for a contradish certificate log.

    python3 log_monitor.py keygen STATE                      a witness key (STATE/witness.key; STATE/witness.pub)
    python3 log_monitor.py check SOURCE --state STATE [--cosign] [--peer PEER ...]

SOURCE is where the log is published: a URL (https://example.org/agent-log) or a directory. A log is static
files (log.json, entries.jsonl, checkpoints.jsonl, certs/DIGEST.json), so any web host serves one. A PEER is
another monitor's published STATE (a URL or a directory).

Standard library only; imports nothing from contradish. It loads log_check.py from this directory by path.
Each run:
  1. pins the log's key on first sight, and from then on refuses a log whose key changed;
  2. audits the whole log with log_check (signatures, append-only, chaining, every certificate re-derived,
     no changes off the log), and checks it against the last checkpoint this monitor verified -- so a log
     that rewrote history since the last run is caught;
  3. gossips: reads each peer's latest verified checkpoint. Same log, same size, different root is a proof
     of equivocation; a smaller one must be a prefix of this log;
  4. if everything holds, records the newest checkpoint as verified and, with --cosign, signs every verified
     checkpoint it has not signed yet (STATE/cosignatures/SIZE.json). A runtime that requires cosignatures
     from witnesses it trusts cannot be shown a history those witnesses did not check.
Writes STATE/report.json and exits 1 on any problem: run it on a schedule and alert on the exit code.
"""
import datetime as _dt
import hashlib
import importlib.util
import json
import os
import sys
import urllib.error
import urllib.request

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_log_check_for_monitor", os.path.join(_here, "log_check.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
COSIG_PREFIX = b"contradish.cert_log/1/cosignature\n"


def fetch(source, name, required=True):
    if source.startswith(("http://", "https://")):
        try:
            with urllib.request.urlopen(source.rstrip("/") + "/" + name, timeout=30) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code == 404 and not required:
                return None
            raise
    p = os.path.join(source, name)
    if not os.path.exists(p):
        if required:
            raise FileNotFoundError(p)
        return None
    with open(p, encoding="utf-8") as f:
        return f.read()


def jl(text):
    return [json.loads(x) for x in (text or "").splitlines() if x.strip()]


def load(source):
    meta = json.loads(fetch(source, "log.json"))
    entries = jl(fetch(source, "entries.jsonl"))
    cps = jl(fetch(source, "checkpoints.jsonl"))
    certs = {}
    for e in entries:
        t = fetch(source, "certs/" + e["cert_digest"] + ".json", required=False)
        if t:
            certs[e["cert_digest"]] = json.loads(t)
    return {"log": meta, "entries": entries, "checkpoints": cps, "certs": certs}


def cosign_message(cp):
    return COSIG_PREFIX + C.canon({"log_id": cp["log_id"], "size": cp["size"], "root": cp["root"]})


def cosign(seed, cp):
    pub = C._ed.public_key(seed).hex()
    return {"schema": "contradish.cert_log/1/cosignature", "witness": pub, "log_id": cp["log_id"],
            "size": cp["size"], "root": cp["root"], "signature": C._ed.sign(seed, cosign_message(cp)).hex()}


def _read(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


def keygen(state):
    os.makedirs(state, exist_ok=True)
    seed = C._ed.generate_seed() if hasattr(C._ed, "generate_seed") else os.urandom(32)
    with open(os.path.join(state, "witness.key"), "w", encoding="utf-8") as f:
        f.write(seed.hex())
    try:
        os.chmod(os.path.join(state, "witness.key"), 0o600)
    except OSError:
        pass
    pub = C._ed.public_key(seed).hex()
    with open(os.path.join(state, "witness.pub"), "w", encoding="utf-8") as f:
        f.write(pub + "\n")
    return pub


def check(source, state, do_cosign=False, peers=()):
    os.makedirs(state, exist_ok=True)
    problems, notes = [], []
    b = load(source)
    pinned = _read(os.path.join(state, "pinned.json"))
    if pinned is None:
        pinned = {"log_id": b["log"]["log_id"], "public_key": b["log"]["public_key"], "source": source,
                  "pinned_at": _now()}
        _write(os.path.join(state, "pinned.json"), pinned)
        notes.append(f"first run: pinned log key {pinned['public_key'][:16]}... (trust on first use; compare it "
                     "with the key the operator publishes elsewhere)")
    key = pinned["public_key"]
    if b["log"]["public_key"] != key:
        problems.append("the log's key changed since this monitor pinned it")
    last = _read(os.path.join(state, "latest.json"))
    a = C.audit(b, key, [last] if last else None)
    problems += a["problems"]
    newest = b["checkpoints"][-1] if b["checkpoints"] else None
    if newest is None:
        problems.append("the log has no checkpoint")
    elif last and newest["size"] < last["size"]:
        problems.append(f"the log shrank: newest checkpoint {newest['size']}, previously verified {last['size']}")
    hs = [C.leaf_hash(e) for e in b["entries"]]
    for peer in peers:
        try:
            pl = json.loads(fetch(peer, "latest.json"))
        except Exception as e:                      # an unreachable peer is a note, not a failure of the log
            notes.append(f"peer {peer}: unreachable ({type(e).__name__})")
            continue
        if pl.get("log_id") != pinned["log_id"]:
            notes.append(f"peer {peer}: watches a different log")
            continue
        if not C.checkpoint_signed(pl, key):
            notes.append(f"peer {peer}: its checkpoint is not signed by this log; ignored")
            continue
        if newest and pl["size"] == newest["size"] and pl["root"] != newest["root"]:
            eq = C.equivocation(pl, newest, key)
            problems.append(f"peer {peer}: EQUIVOCATION. {eq['statement']} (size {pl['size']})")
            _write(os.path.join(state, "equivocation-proof.json"), {"a": pl, "b": newest, "verdict": eq})
        elif pl["size"] <= len(hs):
            if C.mth(hs[: pl["size"]]).hex() != pl["root"]:
                problems.append(f"peer {peer}: was shown a different history at size {pl['size']} (split view)")
                _write(os.path.join(state, "equivocation-proof.json"), {"a": pl, "b": newest})
        else:
            notes.append(f"peer {peer}: has seen size {pl['size']}, this log shows {len(hs)}: it may be ahead "
                         "of what this source serves; if it persists, the operator is hiding entries from us")
    seen = (last or {}).get("size", 0)
    new = [{"index": e["index"], "subject": e["subject"], "seq": e["seq"], "verdict": e["verdict"],
            "layer": e["layer"]} for e in b["entries"][seen:]]
    signed = []
    if not problems and newest:
        _write(os.path.join(state, "latest.json"), newest)
        if do_cosign:
            kp = os.path.join(state, "witness.key")
            if not os.path.exists(kp):
                problems.append("--cosign needs a witness key: run `log_monitor.py keygen STATE` first")
            else:
                with open(kp, encoding="utf-8") as f:
                    seed = bytes.fromhex(f.read().strip())
                for cp in b["checkpoints"]:
                    p = os.path.join(state, "cosignatures", f"{cp['size']}-{cp['root'][:16]}.json")
                    if not os.path.exists(p):
                        _write(p, cosign(seed, cp))
                        signed.append(cp["size"])
                _write(os.path.join(state, "latest-cosignature.json"), cosign(seed, newest))
    rep = {"schema": "contradish.cert_log/1/monitor-report", "checked_at": _now(), "source": source,
           "log_id": pinned["log_id"], "verdict": "OK" if not problems else "ALERT",
           "size": len(b["entries"]), "previously_verified": seen, "new_entries": new,
           "refused_new": sum(1 for e in new if e["verdict"] == "REFUSED"), "cosigned": signed,
           "problems": problems, "notes": notes + a["warnings"]}
    _write(os.path.join(state, "report.json"), rep)
    return rep


def _now():
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in ("keygen", "check"):
        print(__doc__)
        return 2
    cmd = argv.pop(0)
    if cmd == "keygen":
        print("witness public key:", keygen(argv[0]))
        return 0
    state, peers, do_cosign, rest = None, [], False, []
    while argv:
        a = argv.pop(0)
        if a == "--state":
            state = argv.pop(0)
        elif a == "--peer":
            peers.append(argv.pop(0))
        elif a == "--cosign":
            do_cosign = True
        else:
            rest.append(a)
    if not rest or not state:
        print(__doc__)
        return 2
    r = check(rest[0], state, do_cosign, peers)
    print(f"{r['verdict']}  {r['source']}: {r['size']} entries ({len(r['new_entries'])} new since last verified, "
          f"{r['refused_new']} refused); cosigned {len(r['cosigned'])} checkpoint(s)")
    for p in r["problems"]:
        print("  ALERT " + p)
    for n in r["notes"]:
        print("  note  " + n)
    return 0 if r["verdict"] == "OK" else 1


if __name__ == "__main__":
    sys.exit(main())
