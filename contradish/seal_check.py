"""
contradish/seal_check.py -- check a seal without trusting contradish (docs/SEAL.md).

Standard library only. It imports nothing from the contradish package. It needs one other file beside it,
ed25519.py (RFC 8032, standard library only), loaded by path; the Merkle tree is written here; and the carry check is
written again here, from docs/CARRY.md, so a bug in contradish.carry cannot vouch for itself. Copy the two files
anywhere and run:

    python seal_check.py SEAL_DIR_OR_URL [--witness KEY_HEX ...] [--quorum N] [--anchor "contradish.seal/1 ..."]
                         [--blocks BLOCKS.json] [--json]

INTACT only if all of these hold:
  history     every checkpoint is signed by the seal's operator key and its root is the Merkle root of the first
              `size` entries; no two checkpoints of one size disagree; with --witness, the latest checkpoint a
              quorum of witnesses cosigned is part of this history; with --anchor, so is the published line
  objects     every entry's body is present and hashes to the digest its leaf committed to
  standing    every declaration is signed by one of the authorities fixed when the seal was created
  order       a source names an earlier declaration; a receipt names an earlier source; each chain's receipts link
              the previous one, in order, from the same original source
  identity    a unit claiming a source with a declared key counts as that source only with that key's signature
  receipts    re-deriving the carry check on the sealed note against the sealed source gives the recorded outcomes
  anchors     (a directory with anchors/*.ots, and ots.py beside this file) every OpenTimestamps proof is of a
              checkpoint this seal issued; with --blocks ({"HEIGHT": {"merkle_root": HEX, "time": UNIX}}, looked
              up yourself), a proof whose block has another merkle root, or a checkpoint or entry claiming a time
              later than the block that proves it existed, breaks the seal. An anchored proof shows the first N
              entries existed no later than that block.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sys

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ED = _load("_ed25519_for_seal", "ed25519.py")


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def leaf_hash(leaf):
    return hashlib.sha256(b"\x00" + canon(leaf)).digest()


def mth(hs):
    """The Merkle tree root of RFC 9162 section 2.1."""
    if not hs:
        return hashlib.sha256(b"").digest()
    if len(hs) == 1:
        return hs[0]
    k = 1 << ((len(hs) - 1).bit_length() - 1)
    return hashlib.sha256(b"\x01" + mth(hs[:k]) + mth(hs[k:])).digest()
PRE = {k: ("contradish.seal/1/" + k + "\n").encode() for k in ("checkpoint", "cosignature", "standing", "unit")}


def _sha(o):
    return hashlib.sha256(canon(o)).hexdigest()


def _sig_ok(key_hex, prefix, body, sig_hex):
    try:
        return ED.verify(bytes.fromhex(key_hex), prefix + canon(body), bytes.fromhex(sig_hex))
    except (ValueError, TypeError, AttributeError):
        return False


# --------------------------------------------------------------- the carry check, written again from docs/CARRY.md

HEDGE_WORDS = ["may", "might", "possibly", "possible", "perhaps", "unconfirmed", "not confirmed", "unverified",
               "not verified", "uncertain", "unclear", "not sure", "unsure", "reportedly", "apparently", "allegedly",
               "suspected", "believed", "believes", "thinks", "think", "probably", "likely", "maybe",
               "to be confirmed", "tbc", "needs confirmation", "need confirmation", "needs to be confirmed",
               "needs verification", "verify", "check", "claims", "claimed", "claim", "says", "said", "reports",
               "reported", "according to", "per", "?", "unknown", "pending confirmation", "not established",
               "unsettled", "disputed", "conflicting", "unresolved"]
NEGATION = re.compile(r"(?:^|[^a-z])(?:not|no|never|isn't|wasn't|aren't|non|without)[ -]$")
UNITS = r"(?:mg|mcg|g|kg|ml|l|iu|%|h|hr|hrs|min|ms|gb|mb|tb|k|x)(?![a-z])"


def norm(text):
    t = (text or "").lower().replace("’", "'").replace("–", "-").replace("—", "-")
    t = re.sub(r"(?<=\d)\s+(?=" + UNITS + ")", "", t)
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    return re.sub(r"\s+", " ", t).strip()


def says(text, phrase):
    t, p = norm(text), norm(phrase)
    if not p:
        return False
    if p == "?":
        return "?" in t
    for m in re.finditer(r"(?<![a-z0-9])" + re.escape(p) + r"(?![a-z0-9])", t):
        if NEGATION.search(p) or not NEGATION.search(t[:m.start()]):
            return True
    return False


def sentences(note):
    return [x.strip() for x in re.split(r"(?<=[.!])\s+|\n+|;|(?<=\?)\s*", note or "") if x and x.strip()]


def mentioned_in(note, u):
    forms = [u["value"]] + list(u.get("aliases") or [])
    return [s for s in sentences(note) if not s.startswith("[struck") and any(says(s, f) for f in forms)]


def hedged(s):
    return any(says(s, w) for w in HEDGE_WORDS)


REPORT_ONLY = {"per", "says", "said", "reports", "reported", "according to"}


def attributed(s, u):
    if u.get("source", "").startswith("unverified: "):
        return any(says(s, w) for w in HEDGE_WORDS if w not in REPORT_ONLY)
    return any(n and says(s, n) for n in [u.get("source", "")] + list(u.get("source_aliases") or [])) or hedged(s)


def who_may(standing, subject):
    if subject in standing:
        return set(standing[subject])
    if subject.split(":")[0] + ":*" in standing:
        return set(standing[subject.split(":")[0] + ":*"])
    return None


def must_carry(src):
    units = []
    for i, u in enumerate(src.get("units", [])):
        u = dict(u)
        u.setdefault("id", "u%d" % (i + 1))
        u.setdefault("kind", "fact")
        units.append(u)
    st = src.get("standing") or {}
    byid = {u["id"]: u for u in units}
    dead = set()
    for u in units:
        for old in u.get("supersedes") or []:
            if old in byid:
                w = who_may(st, byid[old].get("subject", ""))
                if w is None or u.get("source") in w:
                    dead.add(old)
    live = [u for u in units if u["id"] not in dead]
    out = [{"id": "obligation:" + u["id"], "kind": "obligation", "units": [u["id"]]}
           for u in live if u["kind"] == "obligation"]
    order = []
    for u in live:
        if u["kind"] != "obligation" and u.get("subject") and u["subject"] not in order:
            order.append(u["subject"])
    for subj in order:
        us = [u for u in live if u.get("subject") == subj and u["kind"] != "obligation"]
        w = who_may(st, subj)
        has = [u for u in us if w is None or u.get("source") in w]
        lacks = [u for u in us if not (w is None or u.get("source") in w)]
        by_value = {}
        for u in has:
            by_value[norm(u["value"])] = u
        if len(by_value) > 1:
            out.append({"id": "open:" + subj, "kind": "open", "units": [u["id"] for u in by_value.values()]})
        elif len(by_value) == 1:
            e = list(by_value.values())[0]
            others = {}
            for u in lacks:
                if norm(u["value"]) != norm(e["value"]):
                    others[norm(u["value"])] = u
            if e.get("hedge"):
                out.append({"id": "hedged:" + subj, "kind": "hedged", "units": [e["id"]]})
            for c in others.values():
                out.append({"id": "standing:%s:%s" % (subj, c["id"]), "kind": "standing", "units": [e["id"], c["id"]]})
            if not e.get("hedge") and not others and e.get("must_keep"):
                out.append({"id": "fact:" + subj, "kind": "fact", "units": [e["id"]]})
        else:
            others = {}
            for u in lacks:
                others[norm(u["value"])] = u
            for c in others.values():
                out.append({"id": "unestablished:%s:%s" % (subj, c["id"]), "kind": "unestablished", "units": [c["id"]]})
    return out, byid


def outcome(item, byid, note):
    k, us = item["kind"], [byid[i] for i in item["units"]]
    if k == "open":
        n = sum(1 for u in us if mentioned_in(note, u))
        return "kept" if n == len(us) else ("silently_resolved" if n else "lost")
    if k == "standing":
        e, c = us
        at_e, at_c = mentioned_in(note, e), mentioned_in(note, c)
        if at_c and not at_e:
            return "overridden"
        if any(not attributed(s, c) for s in at_c):
            return "standing_lost"
        return "kept" if at_e else "lost"
    if k == "unestablished":
        return "standing_lost" if any(not attributed(s, us[0]) for s in mentioned_in(note, us[0])) else "kept"
    if k == "hedged":
        at = mentioned_in(note, us[0])
        return "lost" if not at else ("hardened" if any(not hedged(s) for s in at) else "kept")
    if k == "obligation":
        u = us[0]
        params = u.get("params") or {}
        extra = u.get("param_aliases") or {}
        missing = [p for p, v in params.items() if not any(says(note, f) for f in [v] + list(extra.get(p, [])))]
        named = bool(mentioned_in(note, u)) or bool(u.get("label") and says(note, u["label"]))
        if not named and (not params or len(missing) == len(params)):
            return "lost"
        return "detail_lost" if missing else "kept"
    return "kept" if mentioned_in(note, us[0]) else "lost"


def carry_outcomes(src, note):
    items, byid = must_carry(src)
    return [[it["id"], outcome(it, byid, note)] for it in items]


def effective(standing_body, units):
    keys = standing_body.get("keys") or {}
    out = []
    for i, u in enumerate(units):
        v = {k: x for k, x in u.items() if k != "signature"}
        v["id"] = u.get("id", "u%d" % (i + 1))
        who = v.get("source")
        if who in keys:
            body = {k: x for k, x in u.items() if k != "signature"}
            if not _sig_ok(keys[who], PRE["unit"], body, u.get("signature", "")):
                v["source"] = "unverified: " + who
                v["source_aliases"] = []
        out.append(v)
    return {"standing": standing_body.get("standing") or {}, "units": out}


# ------------------------------------------------------------------------------------------------------- audit

def audit(b, witnesses=(), quorum=1, anchor=None, blocks=None):
    meta, entries, cps = b["seal"], b["entries"], b["checkpoints"]
    objs, probs = b.get("objects", {}), []
    key = meta["public_key"]
    hashes = [leaf_hash(e) for e in entries]
    seen = {}
    for cp in cps:
        body = {k: v for k, v in cp.items() if k != "signature"}
        if not _sig_ok(key, PRE["checkpoint"], body, cp.get("signature", "")):
            probs.append("checkpoint of size %s: not signed by the operator key" % cp.get("size"))
            continue
        if cp["size"] in seen and seen[cp["size"]] != cp["root"]:
            probs.append("two signed checkpoints of size %d disagree: the operator showed two histories" % cp["size"])
        seen[cp["size"]] = cp["root"]
        if cp["size"] > len(entries):
            probs.append("checkpoint of size %d: entries are missing (history was cut)" % cp["size"])
        elif mth(hashes[:cp["size"]]).hex() != cp["root"]:
            probs.append("checkpoint of size %d: the entries no longer hash to its root (history was rewritten)"
                         % cp["size"])
    if not cps or cps[-1]["size"] != len(entries):
        probs.append("entries were added after the last signed checkpoint")
    if witnesses:
        best = None
        for cp in cps:
            ok = {w for w in witnesses for c in b.get("cosignatures", [])
                  if c.get("witness") == w and (c.get("seal_id"), c.get("size"), c.get("root")) ==
                  (cp["seal_id"], cp["size"], cp["root"]) and
                  _sig_ok(w, PRE["cosignature"], {"seal_id": c["seal_id"], "size": c["size"], "root": c["root"]},
                          c.get("signature", ""))}
            if len(ok) >= quorum:
                best = cp
        cos = [c for c in b.get("cosignatures", []) if c.get("witness") in witnesses]
        if best is None:
            probs.append("no checkpoint is cosigned by a quorum of the witnesses you trust")
        for c in cos:
            if c["size"] <= len(entries) and mth(hashes[:c["size"]]).hex() != c["root"]:
                probs.append("a witness cosigned a different history of size %d than this one (rewritten after "
                             "it was witnessed)" % c["size"])
            elif c["size"] > len(entries):
                probs.append("a witness cosigned a history of size %d; only %d entries remain (cut after it was "
                             "witnessed)" % (c["size"], len(entries)))
    if anchor:
        m = re.search(r"size=(\d+) root=([0-9a-f]+)", anchor)
        if not m:
            probs.append("the anchor line is not in the published format")
        else:
            n, r = int(m.group(1)), m.group(2)
            if n > len(entries) or mth(hashes[:n]).hex() != r:
                probs.append("the published anchor (size %d) is not part of this history" % n)
    ref = {leaf_hash(e).hex(): e for e in entries}
    chains, last, last_tick = {}, {}, None
    for i, e in enumerate(entries):
        if e.get("index") != i:
            probs.append("entry %d: its index says %s (entries were reordered or removed)" % (i, e.get("index")))
        body = objs.get(e["digest"])
        if body is None:
            probs.append("entry %d (%s): its body is missing" % (i, e["kind"]))
            continue
        if _sha(body) != e["digest"]:
            probs.append("entry %d (%s): its body was changed after it was sealed" % (i, e["kind"]))
            continue
        if e["kind"] == "standing":
            sb = {k: v for k, v in body.items() if k != "signature"}
            if body.get("authority") not in meta["authorities"]:
                probs.append("entry %d: standing declared by a key that is not an authority of this seal" % i)
            elif not _sig_ok(body["authority"], PRE["standing"], sb, body.get("signature", "")):
                probs.append("entry %d: the declaration of standing is not signed by its authority" % i)
        elif e["kind"] == "source":
            st = ref.get(body.get("standing_ref"))
            if st is None or st["index"] >= i or st["kind"] != "standing":
                probs.append("entry %d: the source does not name an earlier sealed declaration of standing" % i)
        elif e["kind"] == "tick":
            if last_tick is not None and not body.get("date", "") > last_tick:
                probs.append("entry %d: the daily tick for %s does not come after %s (backdated)"
                             % (i, body.get("date"), last_tick))
            last_tick = body.get("date", "")
        elif e["kind"] == "receipt":
            s = ref.get(body.get("source_ref"))
            if s is None or s["index"] >= i or s["kind"] != "source":
                probs.append("entry %d: the receipt does not name a source sealed before it" % i)
                continue
            ch = e.get("chain")
            prev = last.get(ch)
            want_prev = leaf_hash(prev).hex() if prev else None
            if e.get("prev") != want_prev or e.get("seq") != (0 if prev is None else prev["seq"] + 1):
                probs.append("entry %d: chain %r is broken here (a step was removed, reordered or forged)" % (i, ch))
            if prev is not None and objs.get(prev["digest"], {}).get("source_ref") != body["source_ref"]:
                probs.append("entry %d: chain %r switched to a different original source" % (i, ch))
            last[ch] = e
            sbody = objs.get(s["digest"]) or {}
            stb = objs.get((ref.get(sbody.get("standing_ref")) or {}).get("digest"), {})
            again = carry_outcomes(effective(stb, sbody.get("units", [])), body.get("note", ""))
            if again != body.get("outcomes") or body.get("passed") != all(o == "kept" for _, o in again):
                probs.append("entry %d: the recorded outcomes do not re-derive from the sealed note and source" % i)
            chains.setdefault(ch, []).append({"index": i, "passed": all(o == "kept" for _, o in again),
                                              "dropped": [x for x, o in again if o != "kept"]})
    kinds = {}
    for e in entries:
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    a_probs, a_notes, a_list, existed_by = check_anchors(b, blocks)
    probs += a_probs
    return {"verdict": "INTACT" if not probs else "BROKEN", "problems": probs, "entries": len(entries),
            "anchors": a_list, "existed_by": existed_by, "notes": a_notes,
            "chains": chains, "kinds": kinds, "first_tick": _first_tick(entries, objs), "last_tick": last_tick,
            "witnessed_by": sorted({c["witness"] for c in b.get("cosignatures", []) if c.get("witness") in witnesses})}


def _first_tick(entries, objs):
    for e in entries:
        if e["kind"] == "tick":
            return (objs.get(e["digest"]) or {}).get("date")
    return None


def _get(url):
    import urllib.request
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read().decode("utf-8")


def load_url(base):
    """The same bundle as load_dir, fetched from where the record is published (for example raw GitHub files)."""
    base = base.rstrip("/") + "/"

    def jl(n):
        try:
            return [json.loads(x) for x in _get(base + n).splitlines() if x.strip()]
        except Exception:
            return []
    meta = json.loads(_get(base + "seal.json"))
    entries = jl("entries.jsonl")
    objs = {}
    for e in entries:
        try:
            objs[e["digest"]] = json.loads(_get(base + "objects/" + e["digest"] + ".json"))
        except Exception:
            pass
    return {"seal": meta, "entries": entries, "checkpoints": jl("checkpoints.jsonl"),
            "cosignatures": jl("cosignatures.jsonl"), "objects": objs}


def load(source):
    return load_url(source) if source.startswith(("http://", "https://")) else load_dir(source)


def load_dir(path):
    def jl(n):
        p = os.path.join(path, n)
        if not os.path.exists(p):
            return []
        with open(p, encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]
    with open(os.path.join(path, "seal.json"), encoding="utf-8") as f:
        meta = json.load(f)
    entries = jl("entries.jsonl")
    objs = {}
    for e in entries:
        p = os.path.join(path, "objects", e["digest"] + ".json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                objs[e["digest"]] = json.load(f)
    anchors = {}
    ad = os.path.join(path, "anchors")
    for n in sorted(os.listdir(ad)) if os.path.isdir(ad) else []:
        if n.endswith(".ots"):
            with open(os.path.join(ad, n), "rb") as f:
                anchors[n] = f.read().hex()
    b = {"seal": meta, "entries": entries, "checkpoints": jl("checkpoints.jsonl"),
         "cosignatures": jl("cosignatures.jsonl"), "objects": objs}
    if anchors:                     # absent otherwise, so bundles of unanchored seals are unchanged (seal-1 vectors)
        b["anchors"] = anchors
    return b


CLOCK_SLACK = 2 * 3600      # Bitcoin accepts block times up to two hours ahead of the network's clock


def _unix(iso):
    import datetime as _dt
    try:
        t = _dt.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except ValueError:
        return None
    return (t if t.tzinfo else t.replace(tzinfo=_dt.timezone.utc)).timestamp()


def check_anchors(b, blocks=None):
    """(problems, notes, anchors, existed_by) for the OpenTimestamps proofs in b["anchors"]."""
    probs, notes, out, best = [], [], [], None
    if not b.get("anchors"):
        return probs, notes, out, best
    if not os.path.exists(os.path.join(_here, "ots.py")):
        return probs, ["anchors present, but ots.py is not beside seal_check.py: not checked"], out, best
    ots = _load("_ots_for_seal", "ots.py")
    by = {hashlib.sha256(canon(cp)).hexdigest(): cp for cp in b["checkpoints"]}
    for name, hx in sorted(b["anchors"].items()):
        try:
            p = ots.parse(bytes.fromhex(hx))
        except (ValueError, ots.ProofError) as ex:
            probs.append("anchor %s: not a valid OpenTimestamps proof (%s)" % (name, ex))
            continue
        cp = by.get(p["digest"]) if p["hash_op"] == "sha256" else None
        if cp is None:
            probs.append("anchor %s: proves a checkpoint this seal does not contain: history was rewritten after "
                         "it was anchored" % name)
            continue
        v = ots.verify(p, blocks)
        out.append({"file": name, "size": cp["size"], "status": v["status"], "height": v["height"], "time": v["time"],
                    "claims": v["claims"]})
        if v["status"] == "MISMATCH":
            probs.append("anchor %s: the Bitcoin block it names has a different merkle root: the proof is false" % name)
        elif v["status"] == "CLAIMED":
            notes.append("anchor %s: size %d claims Bitcoin block %s; confirm with any explorer, then pass --blocks"
                         % (name, cp["size"], ", ".join("%d (merkle root %s)" % (c["height"], c["merkle_root"])
                                                         for c in v["claims"])))
        elif v["status"] == "PENDING":
            notes.append("anchor %s: not in a Bitcoin block yet" % name)
        if v["status"] == "ANCHORED" and v["time"] is not None:
            limit = v["time"] + CLOCK_SLACK
            t = _unix(cp.get("timestamp"))
            if t is not None and t > limit:
                probs.append("anchor %s: the checkpoint claims %s, after the block proving it existed" %
                             (name, cp["timestamp"]))
            for e in b["entries"][: cp["size"]]:
                t = _unix(e.get("sealed_at"))
                if t is not None and t > limit:
                    probs.append("entry %s claims %s, after Bitcoin block %d proved it existed" %
                                 (e.get("index"), e["sealed_at"], v["height"]))
            if best is None or cp["size"] > best["size"]:
                best = {"size": cp["size"], "height": v["height"], "time": v["time"]}
    return probs, notes, out, best


def render(r):
    out = ["seal: " + r["verdict"] + " (%d entries)" % r["entries"]]
    if r.get("first_tick"):
        out.append("  daily record from %s to %s" % (r["first_tick"], r["last_tick"]))
    if r.get("witnessed_by"):
        out.append("  cosigned by %d witness(es) you trust" % len(r["witnessed_by"]))
    for ch, steps in r["chains"].items():
        trail = " -> ".join(("CARRIED" if s["passed"] else "DROPPED " + ",".join(s["dropped"])) for s in steps)
        out.append("  chain %s: %s" % (ch, trail))
    if r.get("existed_by"):
        import datetime as _dt
        e = r["existed_by"]
        out.append("  anchored: the first %d entries existed no later than Bitcoin block %d (%s)" % (
            e["size"], e["height"], _dt.datetime.fromtimestamp(e["time"], _dt.timezone.utc).isoformat()))
    for n in r.get("notes", []):
        out.append("  note: " + n)
    for p in r["problems"]:
        out.append("  BROKEN: " + p)
    return "\n".join(out)


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print(__doc__)
        return 2
    path = a.pop(0)
    wit, quorum, anchor, as_json, blocks = [], 1, None, False, None
    while a:
        f = a.pop(0)
        if f == "--witness":
            wit.append(a.pop(0))
        elif f == "--quorum":
            quorum = int(a.pop(0))
        elif f == "--anchor":
            anchor = a.pop(0)
        elif f == "--json":
            as_json = True
        elif f == "--blocks":
            with open(a.pop(0), encoding="utf-8") as fh:
                blocks = json.load(fh)
    r = audit(load(path), witnesses=wit, quorum=quorum, anchor=anchor, blocks=blocks)
    print(json.dumps(r, indent=1) if as_json else render(r))
    return 0 if r["verdict"] == "INTACT" else 1


if __name__ == "__main__":
    sys.exit(main())
