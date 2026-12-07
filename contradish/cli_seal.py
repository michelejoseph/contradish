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
  contradish seal check DIR [--witness PUB ...] [--anchor LINE]
                                                         seal_check.py: shares no code with contradish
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


def _key(path: str) -> str:
    return open(path, encoding="utf-8").read().strip()


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "seal":
        return False
    from contradish import seal as S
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
    if cmd == "check":
        from contradish import seal_check as K
        r = K.audit(K.load_dir(args.dir), witnesses=args.witness, quorum=args.quorum, anchor=args.anchor)
        print(json.dumps(r, indent=1) if args.json else K.render(r))
        sys.exit(0 if r["verdict"] == "INTACT" else 1)
    return True
