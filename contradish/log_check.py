#!/usr/bin/env python3
"""
log_check.py -- check a contradish certificate log without trusting its operator or contradish.

    python3 log_check.py receipt CERT.json RECEIPT.json --key PUBLIC_KEY_HEX
    python3 log_check.py audit LOGDIR [--key PUBLIC_KEY_HEX] [--witness CHECKPOINTS.jsonl] [--blocks BLOCKS.json]
    python3 log_check.py anchor PROOF.ots CHECKPOINT.json [--blocks BLOCKS.json]
    python3 log_check.py equivocation CHECKPOINT_A.json CHECKPOINT_B.json --key PUBLIC_KEY_HEX
    python3 log_check.py consistency OLD_CHECKPOINT.json NEW_CHECKPOINT.json PROOF.json --key PUBLIC_KEY_HEX

Standard library only; imports nothing from the contradish package. It loads two standalone files from this
directory by path: change_check.py (to re-derive every change certificate), the standalone checker of each other
certificate kind (responsibility_check.py, intent_check.py, foreclose_check.py, compose_check.py, stale_check.py),
ots.py (OpenTimestamps proofs) and ed25519.py (RFC 8032, pure Python).
The Merkle code below is written from RFC 9162 independently of cert_log.py.

  receipt       the certificate is intact and re-derives (change_check); the leaf commits to it; the inclusion
                proof reaches the checkpoint's root; the checkpoint is signed by the pinned key.
  audit         every checkpoint is signed and its root is the root of that prefix of the log (append-only);
                every witness checkpoint is consistent with the log; per subject, sequence numbers count up
                and each leaf links to the subject's previous leaf; every published certificate re-derives and
                matches its leaf (verdict, layer, state digests); and each memory/record change starts from
                the state the last certified change of that layer left -- otherwise the agent was changed off
                the log.
                Every OpenTimestamps proof attached to a checkpoint is checked: with BLOCKS.json
                ({"HEIGHT": {"merkle_root": HEX, "time": UNIX}}, looked up yourself from any block explorer or
                bitcoin-cli), it shows the log's first N entries existed no later than that block, so the log
                cannot have been written later and backdated.
  anchor        one OpenTimestamps proof against one checkpoint file.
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


# Certificates other than change certificates: re-derived by each kind's own standalone checker, loaded by
# path from this directory (standard library only, sharing no code with contradish).
KIND_CHECKERS = {"responsibility": "responsibility_check.py", "intent": "intent_check.py",
                 "foreclose": "foreclose_check.py", "compose": "compose_check.py", "stale": "stale_check.py",
                 "canary": "canary_check.py", "act": "act_check.py"}
KIND_SCHEMAS = {"responsibility": "contradish.responsibility_cert/1", "intent": "contradish.intent_cert/1",
                "foreclose": "contradish.foreclose_cert/1", "compose": "contradish.compose_cert/1",
                "stale": "contradish.recheck_cert/1", "canary": "contradish.canary_cert/1",
                "act": "contradish.act_cert/1"}
_kind_mods = {}


def _kind_checker(kind):
    if kind not in _kind_mods:
        f = KIND_CHECKERS.get(kind)
        _kind_mods[kind] = _load("_kind_" + kind, f) if f and os.path.exists(os.path.join(_here, f)) else None
    return _kind_mods[kind]


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _attestation_problems(cert, leaf):
    """(problems, warnings) for a logged certificate that is not a change certificate."""
    kind = leaf["kind"]
    out, notes = [], []
    if hashlib.sha256(canon(cert)).hexdigest() != leaf["cert_digest"]:
        out.append("the leaf commits to a different certificate")
    if KIND_SCHEMAS.get(kind) != cert.get("schema"):
        out.append(f"the leaf says {kind}, but the certificate is {cert.get('schema')}")
        return out, notes
    mod = _kind_checker(kind)
    if mod is None:
        notes.append(f"{kind} certificate not re-derived: {KIND_CHECKERS.get(kind, 'its checker')} is not next to "
                     f"log_check.py")
    else:
        probs = mod.check(cert)
        if probs:
            out.append(f"{kind} certificate does not re-derive: {'; '.join(probs[:2])}")
    return out, notes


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


def audit(bundle, key_hex=None, witness=None, blocks=None):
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
        elif e.get("kind"):
            ps, ns = _attestation_problems(c, e)
            problems += [f"leaf {i}: {p}" for p in ps]
            warnings += [f"leaf {i}: {n}" for n in ns]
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
    anchored = check_anchors(bundle, blocks)
    problems += anchored["problems"]
    warnings += anchored["warnings"]
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "size": len(entries),
            "checkpoints": len(bundle["checkpoints"]), "subjects": subjects, "problems": problems,
            "warnings": warnings, "anchors": anchored["anchors"], "existed_by": anchored["existed_by"]}


# ─────────────────────────────────────────────────────────────────────────────
# Trusted time: OpenTimestamps proofs of checkpoints (ots.py, loaded by path)
# ─────────────────────────────────────────────────────────────────────────────

CLOCK_SLACK = 2 * 3600      # Bitcoin accepts block times up to two hours ahead of the network's clock


def _unix(iso):
    import datetime as _dt
    try:
        t = _dt.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=_dt.timezone.utc)
    return t.timestamp()


def check_anchors(bundle, blocks=None):
    """Check every attached OpenTimestamps proof. A proof must timestamp a checkpoint this log contains. With
    `blocks` ({height: {merkle_root, time}}, looked up by whoever checks), an ANCHORED proof shows that the
    checkpoint, and so every entry it covers, existed no later than that block. A proof whose block has a
    different merkle root is false. A checkpoint or leaf that claims a time after the block that proves it
    existed is a lie about time. Without `blocks`, the Bitcoin claims are listed to look up."""
    problems, warnings, out = [], [], []
    if not bundle.get("anchors"):
        return {"problems": problems, "warnings": warnings, "anchors": out, "existed_by": None}
    if not os.path.exists(os.path.join(_here, "ots.py")):
        return {"problems": problems, "anchors": out, "existed_by": None,
                "warnings": ["the log has anchors, but ots.py is not next to log_check.py: anchors not checked"]}
    ots = _load("_ots_for_log", "ots.py")
    by_digest = {hashlib.sha256(canon(cp)).hexdigest(): cp for cp in bundle["checkpoints"]}
    entries = bundle["entries"]
    best = None
    for name, hexdata in sorted((bundle.get("anchors") or {}).items()):
        try:
            parsed = ots.parse(bytes.fromhex(hexdata))
        except (ValueError, ots.ProofError) as ex:
            problems.append(f"anchor {name}: not a valid OpenTimestamps proof ({ex})")
            continue
        cp = by_digest.get(parsed["digest"]) if parsed["hash_op"] == "sha256" else None
        if cp is None:
            problems.append(f"anchor {name}: timestamps a checkpoint this log does not contain "
                            f"(digest {parsed['digest'][:16]}): the log dropped or changed a checkpoint it had "
                            f"anchored")
            continue
        v = ots.verify(parsed, blocks)
        rec = {"file": name, "size": cp["size"], "status": v["status"], "height": v["height"], "time": v["time"],
               "claims": v["claims"], "pending": v["pending"]}
        out.append(rec)
        if v["status"] == "MISMATCH":
            problems.append(f"anchor {name}: names Bitcoin block(s) "
                            f"{', '.join(str(m['height']) for m in v['mismatched'])} whose merkle root is not the "
                            f"one the proof commits to: the proof is false")
        elif v["status"] == "CLAIMED":
            warnings.append(f"anchor {name}: checkpoint at size {cp['size']} claims Bitcoin block "
                            + ", ".join(f"{c['height']} (merkle root {c['merkle_root']})" for c in v["claims"])
                            + "; confirm with any block explorer, then pass --blocks")
        elif v["status"] == "PENDING":
            warnings.append(f"anchor {name}: not in a Bitcoin block yet; run `ots upgrade` on it later")
        elif v["status"] == "NONE":
            warnings.append(f"anchor {name}: has no attestation this checker can verify")
        if v["status"] == "ANCHORED" and v["time"] is not None:
            limit = v["time"] + CLOCK_SLACK
            t = _unix(cp.get("timestamp"))
            if t is not None and t > limit:
                problems.append(f"anchor {name}: the checkpoint says it was made at {cp['timestamp']}, after "
                                f"Bitcoin block {v['height']} proved it already existed: its time is false")
            for e in entries[: cp["size"]]:
                t = _unix(e.get("logged_at"))
                if t is not None and t > limit:
                    problems.append(f"leaf {e.get('index')}: says it was logged at {e['logged_at']}, after "
                                    f"Bitcoin block {v['height']} proved it already existed: its time is false")
            if best is None or cp["size"] > best["size"] or (cp["size"] == best["size"] and v["time"] < best["time"]):
                best = {"size": cp["size"], "height": v["height"], "time": v["time"]}
    return {"problems": problems, "warnings": warnings, "anchors": out, "existed_by": best}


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
    anchors = {}
    adir = os.path.join(path, "anchors")
    for name in sorted(os.listdir(adir)) if os.path.isdir(adir) else []:
        if name.endswith(".ots") and not name.endswith(".checkpoint.ots"):     # not `ots stamp`'s working copy
            with open(os.path.join(adir, name), "rb") as f:
                anchors[name] = f.read().hex()
    return {"log": meta, "entries": jl("entries.jsonl"), "checkpoints": jl("checkpoints.jsonl"), "certs": certs,
            "anchors": anchors}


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
    blk = _opt(argv, "--blocks")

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
        r = audit(load_dir(argv[0]), key, witness, read(blk) if blk else None)
        print(f"{r['verdict']}  {r['size']} entries, {r['checkpoints']} checkpoints, subjects: "
              + ", ".join(f"{s} ({n})" for s, n in r["subjects"].items()))
        if r["existed_by"]:
            import datetime as _dt
            e = r["existed_by"]
            print(f"  anchored: the first {e['size']} entries existed no later than Bitcoin block {e['height']} "
                  f"({_dt.datetime.fromtimestamp(e['time'], _dt.timezone.utc).isoformat()})")
        for w in r["warnings"]:
            print("  note: " + w)
    elif cmd == "anchor":
        ots = _load("_ots_for_log", "ots.py")
        with open(argv[0], "rb") as f:
            proof = f.read()
        cp = read(argv[1])
        bundle = {"checkpoints": [cp], "entries": [], "anchors": {os.path.basename(argv[0]): proof.hex()}}
        a = check_anchors(bundle, read(blk) if blk else None)
        st = a["anchors"][0]["status"] if a["anchors"] else "INVALID"
        r = {"verdict": "VERIFIED" if not a["problems"] and st == "ANCHORED" else
             ("REJECTED" if a["problems"] else "UNCONFIRMED"), "problems": a["problems"]}
        print(f"{r['verdict']}  {st}" + (f": the checkpoint existed no later than Bitcoin block "
                                         f"{a['anchors'][0]['height']}" if st == "ANCHORED" else ""))
        for w in a["warnings"]:
            print("  note: " + w)
        del ots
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
