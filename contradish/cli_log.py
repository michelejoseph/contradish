"""
contradish log -- a public, append-only log of change certificates (docs/LOG.md).

  contradish log demo [--out DIR]                       one agent, four cheats, all caught (seconds)
  contradish log init DIR                               a new log and its signing key (DIR/operator.key: keep secret)
  contradish log append DIR CERT.json [--subject AGENT] [--private] [--receipt OUT.json]
  contradish log receipt DIR CERT_DIGEST [--out OUT.json]
  contradish log consistency DIR OLD_SIZE [--out OUT.json]
  contradish log audit DIR [--witness CHECKPOINTS.jsonl] [--key HEX]
  contradish log check-receipt CERT.json RECEIPT.json --key HEX
  contradish log publish DIR SITE                       static files for any web host, without the signing key
  contradish log witness-keygen STATE                   a key for a monitor that cosigns what it verified
  contradish log monitor SOURCE --state STATE [--cosign] [--peer PEER ...]   check a published log; exit 1 = alert

Checking needs no contradish: python3 log_check.py audit|receipt|equivocation ...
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
        print(f"logged {r['leaf']['subject']} #{r['leaf']['seq']} ({r['leaf']['verdict']}) at index "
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
               (["--key", args.key] if args.key else [])
        sys.exit(log_check.main(argv))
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
