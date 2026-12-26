"""
contradish seal -- a record no intelligence can overwrite (docs/SEAL.md).

  contradish seal demo                                   every way to overwrite the record, tried and caught
  contradish seal keys NAME                              a key pair: NAME.key (secret) and the public key
  contradish seal init DIR --authority PUB [...]         a new seal; PUB keys may declare standing
  contradish seal declare DIR STANDING.json --key K      seal who may settle what (and their keys), signed
  contradish seal sign SOURCE.json --as NAME --key K     a source signs what it said (writes SOURCE.json back)
  contradish seal source DIR SOURCE.json                 seal a source before anything compresses it; prints its ref
  contradish seal note DIR REF NOTE.txt [--chain C] [--repair]
                                                         check a note against the sealed source and seal the receipt
  contradish seal cosign DIR --key WITNESS.key           a witness cosigns the latest checkpoint
  contradish seal anchor DIR                             the line to publish where others keep copies
  contradish seal check DIR|URL [--witness PUB ...] [--anchor LINE]
                                                         seal_check.py: shares no code with contradish

  The public record (docs/RECORD.md):
  contradish seal witness URL|DIR --key WITNESS.key      check the record, check it extends what you cosigned last
                                                         time, cosign; prints the cosignature to send
  contradish seal witness-setup DIR [--source URL]       make DIR (a git repository) a witness that runs every day by
                                                         itself and publishes what it cosigned (seal_monitor.py)
  contradish seal accept DIR COSIGNATURE.json|-          add a witness's cosignature (checked first)
  contradish seal gather DIR                             add the cosignatures the witnesses in DIR/witnesses.json publish
  contradish seal add DIR FILE --label L                 seal a piece of evidence as it stands now
  contradish seal tick DIR [--date YYYY-MM-DD]           the daily entry and anchor line (run by a schedule)
  contradish seal init-record DIR --key OPERATOR.key     create a public record whose key is kept as a secret
"""

from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("seal", help="A record no intelligence can overwrite: sources sealed before compression, "
                                    "signed standing, chained receipts, witnessed history (docs/SEAL.md)")
    s = p.add_subparsers(dest="seal_cmd")
    d = s.add_parser("demo")
    d.add_argument("--keep", action="store_true", help="keep the demo seals on disk")
    k = s.add_parser("keys")
    k.add_argument("name")
    i = s.add_parser("init")
    i.add_argument("dir")
    i.add_argument("--authority", action="append", required=True)
    dc = s.add_parser("declare")
    dc.add_argument("dir")
    dc.add_argument("standing")
    dc.add_argument("--key", required=True)
    sg = s.add_parser("sign")
    sg.add_argument("source")
    sg.add_argument("--as", dest="who", required=True)
    sg.add_argument("--key", required=True)
    so = s.add_parser("source")
    so.add_argument("dir")
    so.add_argument("source")
    n = s.add_parser("note")
    n.add_argument("dir")
    n.add_argument("ref")
    n.add_argument("note")
    n.add_argument("--chain", default="default")
    n.add_argument("--repair", action="store_true")
    n.add_argument("--out", default=None, help="write the (repaired) note here")
    c = s.add_parser("cosign")
    c.add_argument("dir")
    c.add_argument("--key", required=True)
    a = s.add_parser("anchor")
    a.add_argument("dir")
    ck = s.add_parser("check")
    ck.add_argument("dir")
    ck.add_argument("--witness", action="append", default=[])
    ck.add_argument("--quorum", type=int, default=1)
    ck.add_argument("--anchor", default=None)
    ck.add_argument("--json", action="store_true")
    ck.add_argument("--blocks", default=None, help="block headers you trust, for OpenTimestamps anchors")
    st = s.add_parser("stamp", help="write the newest checkpoint for `ots stamp` (Bitcoin time)")
    st.add_argument("dir")
    pw = s.add_parser("policies", help="fingerprint the published pages in DIR/policies.json and seal them")
    pw.add_argument("dir")
    pw.add_argument("--list", default=None, help="page list (default: DIR/policies.json)")
    pw.add_argument("--keep", default=None, help="also write each page's visible text here (keep it private)")
    pw.add_argument("--dry-run", action="store_true", help="fetch and print, seal nothing")
    w = s.add_parser("witness")
    w.add_argument("source", help="the record's URL (e.g. raw GitHub files) or a local directory")
    w.add_argument("--key", required=True, help="your witness secret key file (contradish seal keys NAME)")
    w.add_argument("--state", default=None, help="where to remember what you cosigned (default: next to the key)")
    ga = s.add_parser("gather", help="add the cosignatures that the witnesses in DIR/witnesses.json publish")
    ga.add_argument("dir")
    sw = s.add_parser("witness-setup", help="make a folder (a git repository) a witness that runs every day by itself")
    sw.add_argument("target")
    sw.add_argument("--source", default="https://raw.githubusercontent.com/michelejoseph/contradish/main/record",
                    help="where the record is published (default: the contradish public record)")
    sw.add_argument("--peer", action="append", default=[], help="another witness's published folder, to compare with")
    ac = s.add_parser("accept")
    ac.add_argument("dir")
    ac.add_argument("cosignature")
    ad = s.add_parser("add")
    ad.add_argument("dir")
    ad.add_argument("file")
    ad.add_argument("--label", required=True)
    tk = s.add_parser("tick")
    tk.add_argument("dir")
    tk.add_argument("--date", default=None)
    ir = s.add_parser("init-record")
    ir.add_argument("dir")
    ir.add_argument("--key", required=True)


def _key(path: str) -> str:
    return open(path, encoding="utf-8").read().strip()


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "seal":
        return False
    from contradish import seal as S
    try:
        return _dispatch(args, S)
    except S.SealError as e:
        print(f"refused: {e}", file=sys.stderr)
        sys.exit(2)


def _dispatch(args, S) -> bool:
    cmd = getattr(args, "seal_cmd", None)
    if cmd in (None, "demo"):
        from contradish import seal_demo as D
        res = D.run(keep=getattr(args, "keep", False))
        print(D.render(res))
        if getattr(args, "keep", False):
            print(f"\nseals kept in {res['dir']}")
        return True
    if cmd == "keys":
        seed, pub = S.keypair()
        with open(args.name + ".key", "w", encoding="utf-8") as f:
            f.write(seed)
        print(pub)
        print(f"secret written to {args.name}.key; keep it where no agent can read it", file=sys.stderr)
        return True
    if cmd == "init":
        seal = S.Seal.create(args.dir, authorities=args.authority)
        print(f"seal {seal.meta['seal_id']} created in {args.dir}; operator key: {args.dir}/operator.key")
        return True
    if cmd == "declare":
        doc = json.load(open(args.standing, encoding="utf-8"))
        e = S.Seal(args.dir).declare(doc.get("standing", {}), doc.get("keys", {}), _key(args.key))
        print(f"standing sealed at entry {e['index']}")
        return True
    if cmd == "sign":
        src = json.load(open(args.source, encoding="utf-8"))
        units = src["units"] if isinstance(src, dict) else src
        signed = [S.sign_unit(u, _key(args.key)) if u.get("source") == args.who else u for u in units]
        if isinstance(src, dict):
            src["units"] = signed
        else:
            src = signed
        json.dump(src, open(args.source, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"signed {sum(1 for u in units if u.get('source') == args.who)} unit(s) as {args.who}")
        return True
    if cmd == "source":
        src = json.load(open(args.source, encoding="utf-8"))
        seal = S.Seal(args.dir)
        e = seal.seal_source(src["units"] if isinstance(src, dict) else src)
        print(seal.ref(e))
        return True
    if cmd == "note":
        from contradish import carry as C
        seal = S.Seal(args.dir)
        text = sys.stdin.read() if args.note == "-" else open(args.note, encoding="utf-8").read()
        note, e, _ = seal.seal_note(args.ref, text, chain=args.chain, repair=args.repair)
        if args.out:
            open(args.out, "w", encoding="utf-8").write(note)
        print(C.render(seal.body(e)["receipt"]))
        print(f"sealed at entry {e['index']}, chain {args.chain}, step {e['seq']}")
        sys.exit(0 if seal.body(e)["passed"] else 1)
    if cmd == "cosign":
        seal = S.Seal(args.dir)
        seal.add_cosignature(S.cosign(seal.checkpoints[-1], _key(args.key)))
        print(f"cosigned size {seal.checkpoints[-1]['size']}")
        return True
    if cmd == "anchor":
        print(S.anchor(S.Seal(args.dir)))
        return True
    if cmd == "witness":
        from contradish import seal_witness as W
        out = W.witness(args.source, _key(args.key), args.state or W.default_state(args.key))
        if out["verdict"] == "COSIGNED":
            print(json.dumps(out["cosignature"], sort_keys=True))
            print(f"cosigned {out['size']} entries (daily record {out.get('first_tick')} to {out.get('last_tick')}). "
                  f"Send the line above to the operator: a pull request adding it to record/cosignatures.jsonl.",
                  file=sys.stderr)
            return True
        print("REFUSED: " + "; ".join(out["problems"]), file=sys.stderr)
        sys.exit(1)
    if cmd == "gather":
        from contradish import seal_witness as W
        r = W.gather(args.dir)
        for x in r["added"]:
            print("added     " + x)
        for x in r["refused"]:
            print("refused   " + x)
        for x in r["unreachable"]:
            print("unreachable " + x)
        if not any(r.values()):
            print("no new cosignatures")
        return True
    if cmd == "witness-setup":
        from contradish import seal_monitor as M
        M.main(["setup", args.target, "--source", args.source] + [a for p in args.peer for a in ("--peer", p)])
        return True
    if cmd == "accept":
        raw = sys.stdin.read() if args.cosignature == "-" else (
            open(args.cosignature, encoding="utf-8").read() if not args.cosignature.lstrip().startswith("{")
            else args.cosignature)
        seal = S.Seal(args.dir)
        for line in raw.splitlines():
            if line.strip():
                c = seal.accept_cosignature(json.loads(line))
                print(f"accepted: witness {c['witness'][:16]}... cosigned size {c['size']}")
        return True
    if cmd == "add":
        with open(args.file, encoding="utf-8") as f:
            text = f.read()
        try:
            content = json.loads(text)
        except ValueError:
            content = text
        e = S.Seal(args.dir).seal_evidence(args.label, content, about={"file": args.file.split("/")[-1]})
        print(f"sealed {args.label!r} at entry {e['index']}")
        return True
    if cmd == "stamp":
        from contradish import record as R
        print(R.stamp_target(args.dir))
        return True
    if cmd == "policies":
        import os
        from contradish import policy_witness as P
        pages = P.load_list(args.list or os.path.join(args.dir, "policies.json"))
        obs = P.witness(pages, keep=args.keep, previous=P.previous(args.dir))
        print(P.render(obs))
        if not args.dry_run:
            e = P.seal(args.dir, obs)
            print(f"sealed at entry {e['index']}")
        return True
    if cmd == "tick":
        from contradish import record as R
        out = R.daily(args.dir, args.date)
        print(out["anchor"])
        return True
    if cmd == "init-record":
        from contradish import record as R
        seal = R.init(args.dir, _key(args.key))
        print(f"public record {seal.meta['seal_id']} created in {args.dir}. Keep {args.key} as a secret "
              f"(CONTRADISH_RECORD_KEY); never commit it.")
        return True
    if cmd == "check":
        from contradish import seal_check as K
        blocks = None
        if args.blocks:
            with open(args.blocks, encoding="utf-8") as f:
                blocks = json.load(f)
        r = K.audit(K.load(args.dir), witnesses=args.witness, quorum=args.quorum, anchor=args.anchor, blocks=blocks)
        print(json.dumps(r, indent=1) if args.json else K.render(r))
        sys.exit(0 if r["verdict"] == "INTACT" else 1)
    return True
