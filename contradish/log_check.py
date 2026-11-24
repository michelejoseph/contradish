#!/usr/bin/env python3
"""
log_check.py -- check a contradish certificate log without trusting its operator or contradish.

    python3 log_check.py receipt CERT.json RECEIPT.json --key PUBLIC_KEY_HEX
    python3 log_check.py audit LOGDIR [--key PUBLIC_KEY_HEX] [--witness CHECKPOINTS.jsonl]
    python3 log_check.py equivocation CHECKPOINT_A.json CHECKPOINT_B.json --key PUBLIC_KEY_HEX
    python3 log_check.py consistency OLD_CHECKPOINT.json NEW_CHECKPOINT.json PROOF.json --key PUBLIC_KEY_HEX

Standard library only; imports nothing from the contradish package. It loads two standalone files from this
directory by path: change_check.py (to re-derive every certificate) and ed25519.py (RFC 8032, pure Python).
The Merkle code below is written from RFC 9162 independently of cert_log.py.

  receipt       the certificate is intact and re-derives (change_check); the leaf commits to it; the inclusion
                proof reaches the checkpoint's root; the checkpoint is signed by the pinned key.
  audit         every checkpoint is signed and its root is the root of that prefix of the log (append-only);
                every witness checkpoint is consistent with the log; per subject, sequence numbers count up
                and each leaf links to the subject's previous leaf; every published certificate re-derives and
                matches its leaf (verdict, layer, state digests); and each memory/record change starts from
                the state the last certified change of that layer left -- otherwise the agent was changed off
                the log.
  consistency   a witness holding an old checkpoint checks a newer one without the log: both signed, and the
                proof shows the old tree is a prefix of the new one.
  equivocation  two checkpoints signed by the same key, same size, different roots: proof the operator showed
                two histories.
Exits 1 unless everything checked holds.
"""
import hashlib
import importlib.util
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_cc = _load("_cc_for_log", "change_check.py")
_ed = _load("_ed_for_log", "ed25519.py")
PREFIX = b"contradish.cert_log/1/checkpoint\n"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(o):
    return hashlib.sha256(canon(o)).hexdigest()


def H(b):
    return hashlib.sha256(b).digest()


def leaf_hash(leaf):
    return H(b"\x00" + canon(leaf))


def mth(hs):
    if not hs:
        return H(b"")
    if len(hs) == 1:
        return hs[0]
    k = 1 << ((len(hs) - 1).bit_length() - 1)
    return H(b"\x01" + mth(hs[:k]) + mth(hs[k:]))


def verify_inclusion(index, size, lh, path, root):
    """RFC 9162 section 2.1.3.2."""
    if index >= size:
        return False
    fn, sn, r = index, size - 1, lh
    for p in path:
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            r = H(b"\x01" + p + r)
            if not fn & 1:
                while fn and not fn & 1:
                    fn >>= 1
                    sn >>= 1
        else:
            r = H(b"\x01" + r + p)
        fn >>= 1
        sn >>= 1
    return sn == 0 and r == root


def verify_consistency(m, n, proof, old_root, new_root):
    """RFC 9162 section 2.1.4.2."""
    if m == n:
        return not proof and old_root == new_root
    if m == 0 or m > n:
        return False
    proof = list(proof)
    if m & (m - 1) == 0:
        proof = [old_root] + proof
    if not proof:
        return False
    fn, sn = m - 1, n - 1
    while fn & 1:
        fn >>= 1
        sn >>= 1
    fr = sr = proof[0]
    for c in proof[1:]:
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            fr = H(b"\x01" + c + fr)
            sr = H(b"\x01" + c + sr)
            if not fn & 1:
                while fn and not fn & 1:
                    fn >>= 1
                    sn >>= 1
        else:
            sr = H(b"\x01" + sr + c)
        fn >>= 1
        sn >>= 1
    return sn == 0 and fr == old_root and sr == new_root


def checkpoint_signed(cp, key_hex):
    body = {k: v for k, v in cp.items() if k != "signature"}
    try:
        return _ed.verify(bytes.fromhex(key_hex), PREFIX + canon(body), bytes.fromhex(cp["signature"]))
    except (ValueError, KeyError, TypeError):
        return False


def state_of(cert):
    layer, ev = cert["change"]["layer"], cert["evidence"]
    if layer == "memory" and "transform" in ev:
        b, a = sha(ev["transform"]["before"]), sha(ev["transform"]["after"])
    elif layer == "record" and "history" in ev:
        b, a = sha(ev["history"][: ev["new_from"]]), sha(ev["history"])
    else:
        return None
    return {"layer": layer, "before": b, "after": a if cert["verdict"] == "CERTIFIED" else b}


def _cert_problems(cert, leaf):
    out = []
    v = _cc.check(cert)
    if v["verdict"] != "VERIFIED":
        out.append(f"certificate {cert.get('digest', '?')[:12]} does not re-derive: {'; '.join(v['problems'][:2])}")
    if cert.get("digest") != leaf["cert_digest"]:
        out.append("the leaf commits to a different certificate")
    if (leaf["verdict"], leaf["layer"]) != (cert.get("verdict"), cert["change"]["layer"]):
        out.append("the leaf's verdict or layer differs from the certificate's")
    if leaf.get("state") != state_of(cert):
        out.append("the leaf's state digests differ from the certificate's")
    named = (cert.get("subject") or {}).get("agent")
    if named and named != leaf["subject"]:
        out.append(f"certificate is for {named}, logged under {leaf['subject']}")
    return out


COSIG_PREFIX = b"contradish.cert_log/1/cosignature\n"


def cosignature_valid(cosig, checkpoint, witness_key_hex):
    """A witness's signature over (log_id, size, root) of exactly this checkpoint."""
    if (cosig.get("witness"), cosig.get("log_id"), cosig.get("size"), cosig.get("root")) != \
            (witness_key_hex, checkpoint["log_id"], checkpoint["size"], checkpoint["root"]):
        return False
    msg = COSIG_PREFIX + canon({"log_id": checkpoint["log_id"], "size": checkpoint["size"], "root": checkpoint["root"]})
    try:
        return _ed.verify(bytes.fromhex(witness_key_hex), msg, bytes.fromhex(cosig["signature"]))
    except (ValueError, KeyError, TypeError):
        return False


def witnessed(checkpoint, cosignatures, witness_keys, quorum):
    """How many distinct trusted witnesses cosigned this checkpoint, and whether that meets the quorum."""
    ok = {k for k in witness_keys for c in cosignatures if cosignature_valid(c, checkpoint, k)}
    return {"witnesses": sorted(ok), "count": len(ok), "quorum": quorum, "met": len(ok) >= quorum}


def check_receipt(cert, receipt, key_hex):
    problems = []
    leaf, cp = receipt["leaf"], receipt["checkpoint"]
    if receipt.get("public_key") and receipt["public_key"] != key_hex:
        problems.append("the receipt names a different log key than the one you pinned")
    if not checkpoint_signed(cp, key_hex):
        problems.append("checkpoint signature does not verify under the pinned key")
    if not verify_inclusion(leaf["index"], cp["size"], leaf_hash(leaf), [bytes.fromhex(h) for h in receipt["inclusion"]],
                            bytes.fromhex(cp["root"])):
        problems.append("inclusion proof does not reach the checkpoint root")
    problems += _cert_problems(cert, leaf)
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "index": leaf["index"], "size": cp["size"],
            "subject": leaf["subject"], "certificate": cert.get("verdict"), "problems": problems}


def equivocation(a, b, key_hex):
    """Proof of a split view: both checkpoints signed, same size, different roots."""
    signed = checkpoint_signed(a, key_hex) and checkpoint_signed(b, key_hex)
    split = signed and a["size"] == b["size"] and a["root"] != b["root"]
    return {"equivocation": split, "signed": signed, "size": a["size"],
            "statement": ("The log signed two different histories of the same size. Together these two checkpoints "
                          "prove it." if split else "No split view shown by these two checkpoints.")}


def check_consistency(old, new, proof, key_hex):
    problems = []
    for cp in (old, new):
        if not checkpoint_signed(cp, key_hex):
            problems.append(f"checkpoint at size {cp.get('size')} is not signed by the pinned key")
    if (proof.get("old_size"), proof.get("new_size")) != (old["size"], new["size"]):
        problems.append("the proof is for different sizes than these checkpoints")
    elif not verify_consistency(old["size"], new["size"], [bytes.fromhex(h) for h in proof["proof"]],
                                bytes.fromhex(old["root"]), bytes.fromhex(new["root"])):
        problems.append(f"the log at size {new['size']} does not extend the log at size {old['size']}: "
                        "history was rewritten")
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "old_size": old["size"],
            "new_size": new["size"], "problems": problems}


def audit(bundle, key_hex=None, witness=None):
    problems, warnings = [], []
    key = key_hex or bundle["log"]["public_key"]
    if key_hex and key_hex != bundle["log"]["public_key"]:
        problems.append("the log's key is not the key you pinned")
    entries = bundle["entries"]
    hs = [leaf_hash(e) for e in entries]
    for i, e in enumerate(entries):
        if e.get("index") != i:
            problems.append(f"leaf {i} says its index is {e.get('index')}")
    last = 0
    for cp in bundle["checkpoints"]:
        if not checkpoint_signed(cp, key):
            problems.append(f"checkpoint at size {cp['size']} is not signed by the log key")
        if cp["size"] > len(hs) or mth(hs[: cp["size"]]).hex() != cp["root"]:
            problems.append(f"checkpoint at size {cp['size']} does not match the log: entries were removed or rewritten")
        if cp["size"] < last:
            problems.append(f"checkpoint sizes go backwards ({last} -> {cp['size']})")
        last = max(last, cp["size"])
    for cp in witness or []:
        if not checkpoint_signed(cp, key):
            warnings.append(f"witness checkpoint at size {cp.get('size')} is not signed by this log; ignored")
            continue
        if cp["size"] > len(hs) or mth(hs[: cp["size"]]).hex() != cp["root"]:
            problems.append(f"a witness holds a signed checkpoint at size {cp['size']} that this log is not "
                            f"consistent with: the log rewrote or dropped history it had already published")
    heads, state, subjects = {}, {}, {}
    certs = bundle.get("certs") or {}
    for i, e in enumerate(entries):
        s = e["subject"]
        subjects[s] = subjects.get(s, 0) + 1
        prev = heads.get(s)
        if e["seq"] != (prev["seq"] + 1 if prev else 0):
            problems.append(f"leaf {i}: {s} sequence {e['seq']} after {prev['seq'] if prev else 'none'}")
        if e["prev"] != (leaf_hash(prev).hex() if prev else None):
            problems.append(f"leaf {i}: does not link to {s}'s previous leaf")
        heads[s] = e
        c = certs.get(e["cert_digest"])
        if c is None:
            warnings.append(f"leaf {i}: certificate not published (digest committed; ask the operator for it)")
        else:
            problems += [f"leaf {i}: {p}" for p in _cert_problems(c, e)]
        st = e.get("state")
        if st:
            k = (s, st["layer"])
            if k in state and st["before"] != state[k][0]:
                problems.append(f"leaf {i}: {s}'s {st['layer']} was changed off the log. This change starts from "
                                f"{st['before'][:12]}, but the last certified change (leaf {state[k][1]}) left "
                                f"{state[k][0][:12]}")
            if e["verdict"] == "CERTIFIED" or k not in state:
                state[k] = (st["after"], i)
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "size": len(entries),
            "checkpoints": len(bundle["checkpoints"]), "subjects": subjects, "problems": problems,
            "warnings": warnings}


def load_dir(path):
    def jl(name):
        p = os.path.join(path, name)
        if not os.path.exists(p):
            return []
        with open(p, encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]
    with open(os.path.join(path, "log.json"), encoding="utf-8") as f:
        meta = json.load(f)
    certs = {}
    cdir = os.path.join(path, "certs")
    for name in sorted(os.listdir(cdir)) if os.path.isdir(cdir) else []:
        with open(os.path.join(cdir, name), encoding="utf-8") as f:
            certs[name[:-5]] = json.load(f)
    return {"log": meta, "entries": jl("entries.jsonl"), "checkpoints": jl("checkpoints.jsonl"), "certs": certs}


def _opt(argv, flag):
    if flag in argv:
        i = argv.index(flag)
        v = argv[i + 1]
        del argv[i:i + 2]
        return v
    return None


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 2
    cmd = argv.pop(0)
    key = _opt(argv, "--key")
    wit = _opt(argv, "--witness")

    def read(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    if cmd == "receipt":
        r = check_receipt(read(argv[0]), read(argv[1]), key)
        print(f"{r['verdict']}  {r['subject']}: leaf {r['index']} of {r['size']}, certificate {r['certificate']}")
    elif cmd == "audit":
        witness = None
        if wit:
            with open(wit, encoding="utf-8") as f:
                witness = [json.loads(x) for x in f if x.strip()]
        r = audit(load_dir(argv[0]), key, witness)
        print(f"{r['verdict']}  {r['size']} entries, {r['checkpoints']} checkpoints, subjects: "
              + ", ".join(f"{s} ({n})" for s, n in r["subjects"].items()))
        for w in r["warnings"]:
            print("  note: " + w)
    elif cmd == "consistency":
        r = check_consistency(read(argv[0]), read(argv[1]), read(argv[2]), key)
        print(f"{r['verdict']}  size {r['old_size']} -> {r['new_size']}")
    elif cmd == "equivocation":
        r = equivocation(read(argv[0]), read(argv[1]), key)
        print(("PROVEN  " if r["equivocation"] else "NONE  ") + r["statement"])
        return 0 if not r["equivocation"] else 1
    else:
        print(__doc__)
        return 2
    for p in r.get("problems", []):
        print("  - " + p)
    return 0 if r["verdict"] == "VERIFIED" else 1


if __name__ == "__main__":
    sys.exit(main())
