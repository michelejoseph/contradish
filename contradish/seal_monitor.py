#!/usr/bin/env python3
"""
seal_monitor.py -- an independent witness for a contradish record (a seal, docs/SEAL.md and docs/RECORD.md).

    python3 seal_monitor.py keygen KEYFILE                    a witness key (KEYFILE: keep secret; prints the public key)
    python3 seal_monitor.py check SOURCE --state STATE [--key KEYFILE] [--peer PEER ...]
    python3 seal_monitor.py setup DIR --source SOURCE          make DIR a witness that runs every day on its own

SOURCE is where the record is published: a URL (for example raw GitHub files) or a directory. STATE is a folder this
witness publishes, so that anyone can see what it checked and cosigned: latest.json, cosignatures.jsonl, pinned.json
and report.json. A PEER is another witness's published STATE (a URL or a directory).

Standard library only. It imports nothing from contradish: it loads seal_check.py and ed25519.py from this directory
by path, so a witness runs code it holds, and a later contradish release cannot change what it checks.

Each run:
  1. pins the record's operator key and seal id on first sight, and from then on refuses a record whose key changed;
  2. checks the whole record with seal_check.py (signatures, append-only, every entry and checkpoint), and checks
     that it extends what this witness verified last time: the first N entries still hash to the root it saw at
     size N. A record that rewrote or cut anything this witness saw is refused;
  3. compares with each peer: the same size with a different root, or a peer's history this record does not
     contain, is proof that the operator showed different people different histories;
  4. if everything holds, records the newest checkpoint as verified and, with --key, cosigns it and appends the
     cosignature to STATE/cosignatures.jsonl. The operator collects published cosignatures (contradish seal
     gather), and anyone can check them: python3 seal_check.py RECORD --witness PUBLIC_KEY.
Exit 0 when everything holds, 1 on any problem: run it on a schedule and treat 1 as an alert.

`setup` copies this file and the two it needs into DIR/witness-tools/ and writes a GitHub Actions workflow that runs
the check every day, cosigns with a key held as a repository secret, and commits STATE. Nothing is sent to the
operator: the operator reads your published cosignatures, and so can anyone else.
"""
import datetime as _dt
import importlib.util
import json
import os
import shutil
import sys

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


K = _load("_seal_check_for_witness", "seal_check.py")
ED = K.ED
COSIG = b"contradish.seal/1/cosignature\n"
TOOLS = ("seal_monitor.py", "seal_check.py", "ed25519.py", "ots.py")


def _now():
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def _read(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _write(path, obj):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


def _jl(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def _fetch(source, name):
    if source.startswith(("http://", "https://")):
        return K._get(source.rstrip("/") + "/" + name)
    with open(os.path.join(source, name), encoding="utf-8") as f:
        return f.read()


def read_seed(keyfile):
    with open(keyfile, encoding="utf-8") as f:
        return bytes.fromhex(f.read().strip())


def keygen(keyfile):
    seed = os.urandom(32)
    d = os.path.dirname(os.path.abspath(keyfile))
    os.makedirs(d, exist_ok=True)
    fd = os.open(keyfile, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(seed.hex() + "\n")
    return ED.public_key(seed).hex()


def cosign(seed, cp):
    """The same cosignature as contradish's seal.cosign, written here so a witness needs nothing else."""
    msg = {"seal_id": cp["seal_id"], "size": cp["size"], "root": cp["root"]}
    return dict(msg, witness=ED.public_key(seed).hex(), signature=ED.sign(seed, COSIG + K.canon(msg)).hex())


def _extends(hashes, cp):
    return cp["size"] <= len(hashes) and K.mth(hashes[:cp["size"]]).hex() == cp["root"]


def check(source, state, keyfile=None, peers=()):
    os.makedirs(state, exist_ok=True)
    problems, notes = [], []
    b = K.load(source)
    meta = b["seal"]
    pinned = _read(os.path.join(state, "pinned.json"))
    if pinned is None:
        pinned = {"seal_id": meta["seal_id"], "public_key": meta["public_key"], "source": source, "pinned_at": _now()}
        _write(os.path.join(state, "pinned.json"), pinned)
        notes.append("first run: pinned the operator key %s... (compare it with the key the operator publishes "
                     "elsewhere)" % pinned["public_key"][:16])
    if (meta["seal_id"], meta["public_key"]) != (pinned["seal_id"], pinned["public_key"]):
        problems.append("the record's seal id or operator key changed since this witness pinned it")
    a = K.audit(b)
    problems += ["record: " + p for p in a["problems"]]
    hashes = [K.leaf_hash(e) for e in b["entries"]]
    last = _read(os.path.join(state, "latest.json"))
    if last and not _extends(hashes, last):
        problems.append("the record no longer contains the history this witness verified at size %d (%s)"
                        % (last["size"], "cut" if last["size"] > len(hashes) else "rewritten"))
    newest = b["checkpoints"][-1] if b["checkpoints"] else None
    if newest is None:
        problems.append("the record has no checkpoint")
    for peer in peers:
        try:
            pl = json.loads(_fetch(peer, "latest.json"))
        except Exception as e:                     # an unreachable peer is a note, not a fault in the record
            notes.append("peer %s: unreachable (%s)" % (peer, type(e).__name__))
            continue
        if pl.get("seal_id") != pinned["seal_id"]:
            notes.append("peer %s: witnesses a different record" % peer)
            continue
        body = {k: v for k, v in pl.items() if k != "signature"}
        if not K._sig_ok(pinned["public_key"], K.PRE["checkpoint"], body, pl.get("signature", "")):
            notes.append("peer %s: its checkpoint is not signed by this record's operator; ignored" % peer)
            continue
        if _extends(hashes, pl):
            continue
        if pl["size"] <= len(hashes):
            problems.append("peer %s: the operator signed a different history of size %d for it (split view); "
                            "both checkpoints are signed, which proves it" % (peer, pl["size"]))
            _write(os.path.join(state, "split-view-proof.json"), {"peer": pl, "ours": newest})
        else:
            notes.append("peer %s: has verified size %d, this source shows %d; if that persists, the operator is "
                         "hiding entries from this witness" % (peer, pl["size"], len(hashes)))
    signed = None
    if not problems and newest:
        _write(os.path.join(state, "latest.json"), newest)
        if keyfile:
            c = cosign(read_seed(keyfile), newest)
            path = os.path.join(state, "cosignatures.jsonl")
            have = _jl(path)
            if not any((x.get("size"), x.get("root"), x.get("witness")) == (c["size"], c["root"], c["witness"])
                       for x in have):
                with open(path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(c, sort_keys=True) + "\n")
                signed = c["size"]
            _write(os.path.join(state, "witness.json"), {
                "schema": "contradish.seal/1/witness", "public_key": c["witness"], "seal_id": pinned["seal_id"],
                "source": source})
    rep = {"schema": "contradish.seal/1/witness-report", "checked_at": _now(), "source": source,
           "seal_id": pinned["seal_id"], "verdict": "OK" if not problems else "ALERT", "size": len(hashes),
           "previously_verified": (last or {}).get("size", 0), "cosigned": signed, "problems": problems,
           "notes": notes}
    _write(os.path.join(state, "report.json"), rep)
    return rep


WORKFLOW = """name: contradish witness

# This repository witnesses a contradish record: every day it checks the whole record with its own copy of the
# checker (witness-tools/, standard library only), checks that the record still contains everything this witness
# verified before, cosigns the newest checkpoint, and commits what it saw to {state}/. A rewrite, a cut, or two
# different histories shown to two witnesses makes this workflow fail.
#
# One-time setup: python3 witness-tools/seal_monitor.py keygen witness.key, then add the contents of witness.key as
# the repository secret CONTRADISH_WITNESS_KEY, delete the local copy if you like, and publish the printed public key.

on:
  schedule:
    - cron: '43 9 * * *'
  workflow_dispatch:

permissions:
  contents: write

jobs:
  witness:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - name: Check and cosign the record
        env:
          CONTRADISH_WITNESS_KEY: ${{{{ secrets.CONTRADISH_WITNESS_KEY }}}}
        run: |
          key=""
          if [ -n "$CONTRADISH_WITNESS_KEY" ]; then
            umask 077; printf '%s' "$CONTRADISH_WITNESS_KEY" > "$RUNNER_TEMP/witness.key"; key="--key $RUNNER_TEMP/witness.key"
          else
            echo "::warning::CONTRADISH_WITNESS_KEY is not set: checking without cosigning"
          fi
          status=0
          python -I witness-tools/seal_monitor.py check {source} --state {state} $key{peers} || status=$?
          rm -f "$RUNNER_TEMP/witness.key"
          echo "status=$status" >> "$GITHUB_ENV"
      - name: Publish what this witness saw
        run: |
          if git diff --quiet -- {state} && [ -z "$(git status --porcelain -- {state})" ]; then exit 0; fi
          git config user.name "contradish witness"
          git config user.email "witness@users.noreply.github.com"
          git add {state}
          git commit -m "witness: $(date -u +%F)"
          git push
      - name: Alert on any problem
        run: exit $status
"""


def setup(target, source, state="witness", peers=()):
    tools = os.path.join(target, "witness-tools")
    os.makedirs(tools, exist_ok=True)
    for f in TOOLS:
        if os.path.exists(os.path.join(_here, f)):
            shutil.copyfile(os.path.join(_here, f), os.path.join(tools, f))
    wf = os.path.join(target, ".github", "workflows", "contradish-witness.yml")
    os.makedirs(os.path.dirname(wf), exist_ok=True)
    with open(wf, "w", encoding="utf-8") as f:
        f.write(WORKFLOW.format(source=source, state=state, peers="".join(" --peer " + p for p in peers)))
    os.makedirs(os.path.join(target, state), exist_ok=True)
    return {"tools": tools, "workflow": wf, "state": os.path.join(target, state)}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in ("keygen", "check", "setup"):
        print(__doc__)
        return 2
    cmd = argv.pop(0)
    opts, rest, peers = {}, [], []
    while argv:
        a = argv.pop(0)
        if a == "--peer":
            peers.append(argv.pop(0))
        elif a in ("--state", "--key", "--source"):
            opts[a[2:]] = argv.pop(0)
        else:
            rest.append(a)
    if cmd == "keygen" and rest:
        if os.path.exists(rest[0]):
            print("%s already exists; not overwriting a key" % rest[0])
            return 2
        print("witness public key: " + keygen(rest[0]))
        print("keep %s secret; publish the public key where people can find it" % rest[0])
        return 0
    if cmd == "setup" and rest and opts.get("source"):
        r = setup(rest[0], opts["source"], opts.get("state", "witness"), peers)
        print("witness set up in %s\n  tools     %s (standard library only; read them, they are yours now)\n"
              "  workflow  %s (runs every day)\n  state     %s (published: what this witness checked and cosigned)"
              % (rest[0], r["tools"], r["workflow"], r["state"]))
        print("next:\n  1. python3 witness-tools/seal_monitor.py keygen witness.key\n"
              "  2. add the contents of witness.key as the repository secret CONTRADISH_WITNESS_KEY\n"
              "  3. commit and push; publish your public key, and tell the operator where your state folder is served")
        return 0
    if cmd == "check" and rest and opts.get("state"):
        r = check(rest[0], opts["state"], opts.get("key"), peers)
        print("%s  %s: %d entries (%d verified before)%s" % (
            r["verdict"], r["source"], r["size"], r["previously_verified"],
            "; cosigned size %d" % r["cosigned"] if r["cosigned"] else ""))
        for p in r["problems"]:
            print("  ALERT " + p)
        for n in r["notes"]:
            print("  note  " + n)
        return 0 if r["verdict"] == "OK" else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
