"""
contradish registry -- a commitment registry with an open verification protocol (docs/REGISTRY.md).

  contradish registry demo [--out DIR]                     one commitment, its history, six cheats (seconds, offline)

Operating a registry:
  contradish registry init DATA [--name NAME]              a new registry (DATA/log/operator.key: keep secret)
  contradish registry add-witness DATA NAME KEY [--quorum N]
  contradish registry serve DATA [--port 8080] [--host 127.0.0.1] [--site DIR] [--registration-token T]
  contradish registry publish DATA SITE                    static files for any web host, without secrets

Organizations and sources (TARGET is a registry URL or a DATA directory):
  contradish registry keygen KEYFILE                       an Ed25519 key; prints its public half
  contradish registry register TARGET POLICY --id ID --key OWNER.key --as SOURCE
                              --bind SOURCE=PUBKEY[,PUBKEY] ... [--organization O] [--agent A] [--affects TEXT]
  contradish registry change TARGET ID UPDATE.json --key SIGNER.key

Witnesses and anyone affected:
  contradish registry witness-keygen STATE
  contradish registry witness SOURCE --state STATE [--post URL]   check everything, cosign, send the cosignature
  contradish registry verify SOURCE ID [--as-of DATE] [--claimed DIGEST] [--witness KEY ...] [--quorum N]
                             [--cosignatures WITNESS_FILE_OR_URL ...] [--json]     exit 0 / 1 REJECTED / 3 UNWITNESSED
  contradish registry digest POLICY                         the version digest of a policy (what an agent reports)

Exit codes for register and change: 0 certified, 2 logged as REFUSED (no standing), 1 refused at the door.
Verifying needs no contradish: every published registry carries check/registry_check.py (standard library only).
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request


def register(sub) -> None:
    p = sub.add_parser("registry", help="A hosted commitment registry: organizations register what an AI agent "
                                        "owes, changes are certified and logged, witnesses attest, anyone affected "
                                        "verifies (docs/REGISTRY.md)")
    s = p.add_subparsers(dest="registry_cmd")
    d = s.add_parser("demo")
    d.add_argument("--out", default="contradish-registry-demo")
    i = s.add_parser("init")
    i.add_argument("data")
    i.add_argument("--name", default="contradish commitment registry")
    w = s.add_parser("add-witness")
    w.add_argument("data")
    w.add_argument("name")
    w.add_argument("key")
    w.add_argument("--quorum", type=int, default=None)
    sv = s.add_parser("serve")
    sv.add_argument("data")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8080)
    sv.add_argument("--site", default=None)
    sv.add_argument("--registration-token", default=os.environ.get("CONTRADISH_REGISTRATION_TOKEN"))
    pb = s.add_parser("publish")
    pb.add_argument("data")
    pb.add_argument("site")
    k = s.add_parser("keygen")
    k.add_argument("keyfile")
    r = s.add_parser("register")
    r.add_argument("target")
    r.add_argument("policy")
    r.add_argument("--id", required=True)
    r.add_argument("--key", required=True)
    r.add_argument("--as", dest="source", required=True, help="the source of the policy registering it")
    r.add_argument("--bind", action="append", default=[], help="SOURCE=PUBKEY[,PUBKEY]")
    r.add_argument("--organization", default="")
    r.add_argument("--agent", default="")
    r.add_argument("--title", default="")
    r.add_argument("--affects", default="")
    r.add_argument("--token", default=os.environ.get("CONTRADISH_REGISTRATION_TOKEN"))
    c = s.add_parser("change")
    c.add_argument("target")
    c.add_argument("id")
    c.add_argument("update")
    c.add_argument("--key", required=True)
    wk = s.add_parser("witness-keygen")
    wk.add_argument("state")
    wt = s.add_parser("witness")
    wt.add_argument("source")
    wt.add_argument("--state", required=True)
    wt.add_argument("--post", default=None, help="the registry URL to send the cosignature to")
    v = s.add_parser("verify")
    v.add_argument("source")
    v.add_argument("id")
    v.add_argument("--as-of", default=None)
    v.add_argument("--claimed", default=None)
    v.add_argument("--witness", action="append", default=[])
    v.add_argument("--quorum", type=int, default=None)
    v.add_argument("--org-key", default=None)
    v.add_argument("--as-known-at", default=None, help="only changes logged by this date (transaction time)")
    v.add_argument("--cosignatures", action="append", default=[],
                   help="a witness's own cosignatures.jsonl (file or URL), read alongside the registry's")
    v.add_argument("--json", action="store_true")
    dg = s.add_parser("digest")
    dg.add_argument("policy")


def _remote(target: str) -> bool:
    return target.startswith(("http://", "https://"))


def _post(url: str, obj: dict, token: str = None) -> tuple:
    req = urllib.request.Request(url, data=json.dumps(obj).encode("utf-8"), method="POST",
                                 headers=dict({"Content-Type": "application/json"},
                                              **({"Authorization": f"Bearer {token}"} if token else {})))
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        try:
            return err.code, json.loads(err.read().decode("utf-8"))
        except ValueError:
            return err.code, {"error": str(err)}


def _get_json(target: str, path: str):
    url = target.rstrip("/") + "/" + path
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        sys.exit(f"{url}: {err.code} {'not found' if err.code == 404 else err.reason}")
    except urllib.error.URLError as err:
        sys.exit(f"{url}: cannot reach the registry ({err.reason})")


def _report(status: int, out: dict) -> None:
    if "error" in out:
        print(f"refused ({status}): {out['error']}")
        sys.exit(1)
    cert = out.get("certificate")
    findings = cert.get("findings", []) if isinstance(cert, dict) else []
    print(f"{out['verdict']}" + (": " + "; ".join(f["code"] for f in findings) if findings else ""))
    print(f"  version {out['version']}")
    rc = out.get("receipt") or {}
    if rc:
        print(f"  logged at index {rc['leaf']['index']}, log size {rc['checkpoint']['size']}")
    if out["verdict"] != "CERTIFIED":
        sys.exit(2)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "registry":
        return False
    from contradish import registry as R
    cmd = getattr(args, "registry_cmd", None)
    if cmd == "demo":
        from contradish import registry_demo
        r = registry_demo.run(args.out)
        print(registry_demo.render(r))
        sys.exit(0 if r["all_as_expected"] else 1)
    if cmd == "init":
        reg = R.Registry.create(args.data, name=args.name)
        print(f"registry {args.name!r} in {args.data}/\n  log key {reg.meta['log_key']}\n"
              f"  signing key {args.data}/log/operator.key (keep it secret; everything else is public)")
        return True
    if cmd == "add-witness":
        reg = R.Registry(args.data)
        reg.add_witness(args.name, args.key)
        if args.quorum is not None:
            reg.meta["quorum"] = args.quorum
            with open(os.path.join(args.data, "registry.json"), "w", encoding="utf-8") as f:
                json.dump(reg.meta, f, indent=1)
        print(f"witnesses: {', '.join(w['name'] for w in reg.meta['witnesses'])}; quorum {reg.meta['quorum']}")
        return True
    if cmd == "serve":
        from contradish.registry_server import serve
        httpd = serve(args.data, args.host, args.port, args.site, args.registration_token)
        print(f"contradish registry on http://{args.host}:{args.port}/  (site {httpd.service.site_dir})"
              + ("; registration needs the token" if args.registration_token else "; registration is open"))
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
        return True
    if cmd == "publish":
        files = R.Registry(args.data).publish(args.site)
        print(f"{len(files)} files -> {args.site}/ (no signing key). Serve it from any web host.")
        return True
    if cmd == "keygen":
        if os.path.exists(args.keyfile):
            sys.exit(f"{args.keyfile} exists; not overwriting a key")
        k = R.Keys()
        k.save(args.keyfile)
        print(k.public)
        return True
    if cmd == "register":
        with open(args.policy, encoding="utf-8") as f:
            policy = json.load(f)
        owner = R.Keys.load(args.key)
        keys = {}
        for b in args.bind:
            src, _, pubs = b.partition("=")
            keys.setdefault(src, []).extend(x for x in pubs.split(",") if x)
        keys.setdefault(args.source, [])
        if owner.public not in keys[args.source]:
            keys[args.source].append(owner.public)
        doc = R.registration(args.id, policy, keys, args.source, owner, organization=args.organization,
                             agent=args.agent, title=args.title, affects=args.affects)
        if _remote(args.target):
            status, out = _post(args.target.rstrip("/") + "/api/commitments", doc, args.token)
        else:
            try:
                status, out = 201, R.Registry(args.target).register(doc)
            except R.RegistryError as err:
                status, out = err.status, {"error": str(err)}
        _report(status, out)
        return True
    if cmd == "change":
        with open(args.update, encoding="utf-8") as f:
            update = json.load(f)
        reg = _get_json(args.target, f"commitments/{args.id}.json") if _remote(args.target) else \
            R.Registry(args.target).registration(args.id)
        sub = R.change(reg, update, R.Keys.load(args.key))
        if _remote(args.target):
            status, out = _post(args.target.rstrip("/") + f"/api/commitments/{args.id}/changes", sub)
        else:
            try:
                status, out = 200, R.Registry(args.target).submit(sub)
            except R.RegistryError as err:
                status, out = err.status, {"error": str(err)}
        _report(status, out)
        return True
    if cmd == "witness-keygen":
        from contradish import log_monitor
        sys.exit(log_monitor.main(["keygen", args.state]))
    if cmd == "witness":
        from contradish import log_monitor
        from contradish import registry_check as RC
        try:
            b = RC.load(args.source)
        except (urllib.error.URLError, FileNotFoundError) as err:
            sys.exit(f"cannot read the registry at {args.source}: {err}")
        # UNWITNESSED is what a witness is here to fix; only a history that does not check out stops it cosigning
        bad = [r for r in (RC.check(b, c) for c in sorted(b["registrations"])) if r["verdict"] == "REJECTED"]
        for r in bad:
            print(RC.render(r))
        logsrc = args.source.rstrip("/") + "/log" if _remote(args.source) else os.path.join(args.source, "log")
        m = log_monitor.check(logsrc, args.state, do_cosign=not bad)
        for p in m.get("problems", []):
            print(f"PROBLEM: {p}")
        ok = not bad and not m.get("problems")
        print(f"{len(b['registrations'])} commitment(s) checked; log size {m.get('size')}; "
              f"{'all verified' if ok else 'NOT verified: nothing cosigned'}")
        if ok:
            with open(os.path.join(args.state, "latest-cosignature.json"), encoding="utf-8") as f:
                cos = json.load(f)
            # the witness's own copy, to publish where the registry does not control it (readers pass it with
            # registry_check.py --cosignatures), so a registry cannot hide a cosignature by withholding it
            mine = os.path.join(args.state, "cosignatures.jsonl")
            have = open(mine, encoding="utf-8").read() if os.path.exists(mine) else ""
            line = json.dumps(cos, sort_keys=True)
            if line not in have.splitlines():
                with open(mine, "a", encoding="utf-8") as f:
                    f.write(line + "\n")
            print(f"cosignature recorded in {mine} (publish it yourself; readers pass it with --cosignatures)")
        if ok and args.post:
            status, out = _post(args.post.rstrip("/") + "/api/cosignatures", cos)
            print(f"cosignature sent: {status} {out}")
            ok = status == 200
        sys.exit(0 if ok else 1)
    if cmd == "verify":
        from contradish import registry_check as RC
        argv = [args.source, args.id] + (["--as-of", args.as_of] if args.as_of else []) + \
               (["--claimed", args.claimed] if args.claimed else []) + \
               sum((["--witness", w] for w in args.witness), []) + \
               sum((["--cosignatures", c] for c in args.cosignatures), []) + \
               (["--quorum", str(args.quorum)] if args.quorum is not None else []) + \
               (["--org-key", args.org_key] if args.org_key else []) + \
               (["--as-known-at", args.as_known_at] if args.as_known_at else []) + (["--json"] if args.json else [])
        try:
            sys.exit(RC.main(argv))
        except (urllib.error.URLError, FileNotFoundError) as err:
            sys.exit(f"cannot read {args.id!r} from {args.source}: {err}")
    if cmd == "digest":
        with open(args.policy, encoding="utf-8") as f:
            print(R.version_digest(R.canonical_policy(json.load(f))))
        return True
    print(__doc__)
    return True
