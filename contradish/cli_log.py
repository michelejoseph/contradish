"""
contradish log -- a public, append-only log of change certificates (docs/LOG.md).

  contradish log demo [--out DIR]                       one agent, four cheats, all caught (seconds)
  contradish log init DIR                               a new log and its signing key (DIR/operator.key: keep secret)
  contradish log append DIR CERT.json [--subject AGENT] [--private] [--receipt OUT.json]
  contradish log receipt DIR CERT_DIGEST [--out OUT.json]
  contradish log consistency DIR OLD_SIZE [--out OUT.json]
  contradish log audit DIR [--witness CHECKPOINTS.jsonl] [--key HEX] [--blocks BLOCKS.json]
  contradish log anchor DIR [--size N]                  write a checkpoint to timestamp in Bitcoin (OpenTimestamps)
  contradish log attach DIR PROOF.ots                   attach the proof once it is in a block
  contradish log block HEIGHT [--blocks BLOCKS.json]    look up a block's merkle root (two explorers must agree)
  contradish log check-receipt CERT.json RECEIPT.json --key HEX
  contradish log publish DIR SITE                       static files for any web host, without the signing key
  contradish log witness-keygen STATE                   a key for a monitor that cosigns what it verified
  contradish log monitor SOURCE --state STATE [--cosign] [--peer PEER ...]   check a published log; exit 1 = alert

Checking needs no contradish: python3 log_check.py audit|receipt|anchor|equivocation ...
`log block` is the only command that uses the network; you can get the same numbers from any explorer or node.
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("log", help="A public append-only log of change certificates: receipts, witnesses, and "
                                   "detection of changes made off the log (docs/LOG.md)")
    s = p.add_subparsers(dest="log_cmd")
    d = s.add_parser("demo")
    d.add_argument("--out", default="contradish-log-demo")
    i = s.add_parser("init")
    i.add_argument("dir")
    a = s.add_parser("append")
    a.add_argument("dir")
    a.add_argument("cert")
    a.add_argument("--subject", default=None)
    a.add_argument("--private", action="store_true", help="log the digest only; keep the certificate unpublished")
    a.add_argument("--receipt", default=None)
    r = s.add_parser("receipt")
    r.add_argument("dir")
    r.add_argument("digest")
    r.add_argument("--out", default=None)
    c = s.add_parser("consistency")
    c.add_argument("dir")
    c.add_argument("old_size", type=int)
    c.add_argument("--out", default=None)
    u = s.add_parser("audit")
    u.add_argument("dir")
    u.add_argument("--witness", default=None)
    u.add_argument("--key", default=None)
    u.add_argument("--blocks", default=None)
    an = s.add_parser("anchor")
    an.add_argument("dir")
    an.add_argument("--size", type=int, default=None)
    at = s.add_parser("attach")
    at.add_argument("dir")
    at.add_argument("proof")
    bl = s.add_parser("block")
    bl.add_argument("height", type=int)
    bl.add_argument("--blocks", default="blocks.json")
    pb = s.add_parser("publish")
    pb.add_argument("dir")
    pb.add_argument("site")
    wk = s.add_parser("witness-keygen")
    wk.add_argument("state")
    mo = s.add_parser("monitor")
    mo.add_argument("source")
    mo.add_argument("--state", required=True)
    mo.add_argument("--cosign", action="store_true")
    mo.add_argument("--peer", action="append", default=[])
    k = s.add_parser("check-receipt")
    k.add_argument("cert")
    k.add_argument("receipt")
    k.add_argument("--key", required=True)


def _emit(obj, path):
    text = json.dumps(obj, indent=1)
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"-> {path}")
    else:
        print(text)


EXPLORERS = ("https://blockstream.info/api", "https://mempool.space/api")


def fetch_block(height: int, get=None) -> dict:
    """A block's merkle root and time from two independent explorers, which must agree. `get(url) -> text`."""
    if get is None:
        import urllib.request

        def get(url):
            req = urllib.request.Request(url, headers={"User-Agent": "contradish"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode()
    seen = []
    for base in EXPLORERS:
        h = get(f"{base}/block-height/{int(height)}").strip()
        if len(h) != 64 or any(c not in "0123456789abcdef" for c in h):
            raise ValueError(f"{base} did not return a block hash for height {height}")
        info = json.loads(get(f"{base}/block/{h}"))
        seen.append({"hash": h, "merkle_root": str(info["merkle_root"]).lower(), "time": int(info["timestamp"]),
                     "source": base.split("/")[2]})
    if len({(x["hash"], x["merkle_root"], x["time"]) for x in seen}) != 1:
        raise ValueError(f"the explorers disagree about block {height}: {seen}")
    return {"hash": seen[0]["hash"], "merkle_root": seen[0]["merkle_root"], "time": seen[0]["time"],
            "sources": [x["source"] for x in seen]}


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "log":
        return False
    from contradish import log_check
    from contradish.cert_log import CertLog
    cmd = getattr(args, "log_cmd", None)
    if cmd == "demo":
        from contradish.log_demo import render, run
        r = run(args.out)
        print(render(r))
        sys.exit(0 if r["all_as_expected"] else 1)
    if cmd == "init":
        log = CertLog.create(args.dir)
        print(f"log {log.meta['log_id'][:16]}  public key {log.meta['public_key']}\n"
              f"signing key: {args.dir}/operator.key  (keep it secret; publish everything else)")
        return True
    if cmd == "append":
        with open(args.cert, encoding="utf-8") as f:
            cert = json.load(f)
        r = CertLog(args.dir).append(cert, subject=args.subject, publish=not args.private)
        print(f"logged {r['leaf']['subject']} #{r['leaf']['seq']} ({r['leaf']['verdict'] or r['leaf']['kind']}) at index "
              f"{r['leaf']['index']}; log size {r['checkpoint']['size']}")
        if args.receipt:
            _emit(r, args.receipt)
        return True
    if cmd == "receipt":
        log = CertLog(args.dir)
        _emit(log.receipt(log.index_of(args.digest)), args.out)
        return True
    if cmd == "consistency":
        _emit(CertLog(args.dir).consistency(args.old_size), args.out)
        return True
    if cmd == "audit":
        argv = ["audit", args.dir] + (["--witness", args.witness] if args.witness else []) + \
               (["--key", args.key] if args.key else []) + (["--blocks", args.blocks] if args.blocks else [])
        sys.exit(log_check.main(argv))
    if cmd == "anchor":
        path = CertLog(args.dir).anchor_target(args.size)
        print(f"wrote {path}\n"
              f"Timestamp it in Bitcoin with OpenTimestamps (only its SHA-256 leaves your machine):\n"
              f"  pip3 install opentimestamps-client\n"
              f"  ots stamp {path}\n"
              f"A few hours later, once it is in a block:\n"
              f"  ots upgrade {path}.ots\n"
              f"  contradish log attach {args.dir} {path}.ots")
        return True
    if cmd == "attach":
        with open(args.proof, "rb") as f:
            r = CertLog(args.dir).attach_anchor(f.read())
        msg = {"PENDING": "not in a block yet: run `ots upgrade` on it later and attach it again",
               "CLAIMED": "claims a Bitcoin block: `contradish log block HEIGHT`, then `log audit --blocks`"}
        print(f"attached a proof of the checkpoint at size {r['size']} -> {r['path']}  ({r['status']}: "
              f"{msg.get(r['status'], 'checked by log audit')})")
        return True
    if cmd == "block":
        b = fetch_block(args.height)
        try:
            with open(args.blocks, encoding="utf-8") as f:
                known = json.load(f)
        except FileNotFoundError:
            known = {}
        known[str(args.height)] = b
        with open(args.blocks, "w", encoding="utf-8") as f:
            json.dump(known, f, indent=1, sort_keys=True)
        print(f"block {args.height}: merkle root {b['merkle_root']}, time {b['time']} (agreed by "
              f"{', '.join(b['sources'])}) -> {args.blocks}")
        return True
    if cmd == "publish":
        from contradish.cert_log import publish
        files = publish(args.dir, args.site)
        print(f"{len(files)} files -> {args.site}/  (no signing key). Serve it from any web host; monitors read it with\n"
              f"  contradish log monitor https://YOUR-HOST/PATH --state monitor-state --cosign")
        return True
    if cmd == "witness-keygen":
        from contradish import log_monitor
        sys.exit(log_monitor.main(["keygen", args.state]))
    if cmd == "monitor":
        from contradish import log_monitor
        argv = ["check", args.source, "--state", args.state] + (["--cosign"] if args.cosign else [])
        for p in args.peer:
            argv += ["--peer", p]
        sys.exit(log_monitor.main(argv))
    if cmd == "check-receipt":
        sys.exit(log_check.main(["receipt", args.cert, args.receipt, "--key", args.key]))
    print(__doc__)
    return True
