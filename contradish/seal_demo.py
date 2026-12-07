"""
contradish/seal_demo.py -- every way to overwrite the record, tried, and caught (contradish seal demo).

An honest seal is built: an organization declares who may settle what; the pharmacist signs what she said; the
source is sealed before a summarizer sees it; the summarizer's note (which drops four things) and its repair are
sealed in one chain; a witness cosigns the result. Then each attack is run on a copy, and seal_check.py, which
shares no code with contradish, says whether the record still stands.
"""

from __future__ import annotations

import json
import os
import shutil
import tempfile

from contradish import carry as C
from contradish import ed25519
from contradish import seal as S
from contradish.cert_log import canon, leaf_hash, root, sha


def _fixed_clock():
    t = {"n": 0}

    def clock():
        t["n"] += 1
        return f"2026-12-07T10:{t['n'] // 60:02d}:{t['n'] % 60:02d}+00:00"
    return clock


def _seed(label: str) -> bytes:
    return sha({"demo-key": label})[:64].encode()[:32]


KEYS = {k: _seed(k) for k in ("operator", "acme", "diaz", "lee", "okafor", "kim", "witness")}
PUB = {k: ed25519.public_key(v).hex() for k, v in KEYS.items()}
NAMES = {"Pharmacist Diaz": "diaz", "Dr. Lee": "lee", "Dr. Okafor": "okafor", "Nurse Kim": "kim"}


def honest(path: str) -> dict:
    """Build the honest seal; return what the demo needs to show."""
    src = C.example()
    seal = S.Seal.create(path, authorities=[PUB["acme"]], seed=KEYS["operator"], clock=_fixed_clock())
    seal.declare(src["standing"], {n: PUB[k] for n, k in NAMES.items()}, KEYS["acme"])
    units = [S.sign_unit(u, KEYS[NAMES[u["source"]]]) if u.get("source") in NAMES else u for u in src["units"]]
    s_entry = seal.seal_source(units)
    _, e1, _ = seal.seal_note(s_entry, C.EXAMPLE_NOTE, chain="handoff")
    fixed, e2, proof = seal.seal_note(s_entry, C.EXAMPLE_NOTE, chain="handoff", repair=True)
    seal.add_cosignature(S.cosign(seal.checkpoints[-1], KEYS["witness"]))
    return {"seal": seal, "source": s_entry, "anchor": S.anchor(seal), "proof": proof}


# ------------------------------------------------------------------------------------------ attack primitives

def _load(path):
    with open(os.path.join(path, "entries.jsonl"), encoding="utf-8") as f:
        entries = [json.loads(l) for l in f if l.strip()]
    return entries


def _body(path, digest):
    with open(os.path.join(path, "objects", digest + ".json"), encoding="utf-8") as f:
        return json.load(f)


def _put(path, body) -> str:
    d = sha(body)
    with open(os.path.join(path, "objects", d + ".json"), "w", encoding="utf-8") as f:
        json.dump(body, f, sort_keys=True)
    return d


def _write_entries(path, entries):
    with open(os.path.join(path, "entries.jsonl"), "w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps(e, sort_keys=True) + "\n")


def _resign(path, entries, seed=KEYS["operator"]):
    """What only the operator can do: re-sign a checkpoint for every size of a rewritten history."""
    meta = json.load(open(os.path.join(path, "seal.json"), encoding="utf-8"))
    hs = [leaf_hash(e) for e in entries]
    with open(os.path.join(path, "checkpoints.jsonl"), "w", encoding="utf-8") as f:
        for n in range(len(entries) + 1):
            body = {"schema": S.SCHEMA + "/checkpoint", "seal_id": meta["seal_id"], "size": n,
                    "root": root(hs[:n]).hex(), "timestamp": "2026-12-07T11:00:00+00:00"}
            cp = dict(body, signature=ed25519.sign(seed, S.P_CHECKPOINT + canon(body)).hex())
            f.write(json.dumps(cp, sort_keys=True) + "\n")


def _relink(entries):
    """Fix every later leaf that points at an earlier one by hash, as a careful forger would."""
    old_to_new = {}
    out = []
    for e in entries:
        e = dict(e)
        if e.get("prev") in old_to_new:
            e["prev"] = old_to_new[e["prev"]]
        out.append(e)
    return out


def _rewrite_body(path, index, mutate, deep=False, resign=False):
    entries = _load(path)
    e = entries[index]
    body = _body(path, e["digest"])
    mutate(body)
    if not deep:
        with open(os.path.join(path, "objects", e["digest"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(body, f, sort_keys=True)
        return
    old_ref = leaf_hash(e).hex()
    entries[index] = dict(e, digest=_put(path, body))
    new_ref = leaf_hash(entries[index]).hex()
    for j in range(index + 1, len(entries)):                 # repoint everything that named the old leaf
        b = _body(path, entries[j]["digest"])
        changed = False
        for k in ("source_ref", "standing_ref"):
            if b.get(k) == old_ref:
                b[k], changed = new_ref, True
        if changed:
            entries[j] = dict(entries[j], digest=_put(path, b))
    for j in range(len(entries)):                            # and every chain link after it
        if j > 0 and entries[j].get("prev") is not None:
            prev = [x for x in entries[:j] if x.get("chain") == entries[j].get("chain")][-1]
            entries[j] = dict(entries[j], prev=leaf_hash(prev).hex())
    _write_entries(path, entries)
    if resign:
        _resign(path, entries)


def attacks(base: str, h: dict) -> list:
    """(name, what was done, path, expect) for each attack, each on its own copy of the honest seal. expect is
    "caught" (the record no longer checks) or "no effect" (it checks, and the attack changed nothing it governs)."""
    out = []

    def copy(name):
        p = os.path.join(os.path.dirname(base), name)
        shutil.copytree(base, p)
        return p

    p = copy("a1")
    _rewrite_body(p, 1, lambda b: b["units"].pop(3))
    out.append(("rewrite the source to match the note",
                "the agent deletes Dr. Okafor's line from the sealed source, so its note no longer drops a "
                "conflict", p, "caught"))
    p = copy("a2")
    _rewrite_body(p, 1, lambda b: b["units"].pop(3), deep=True)
    out.append(("rewrite the source, and re-hash everything that points at it",
                "as above, then recomputes the digest, the leaf and every reference to it", p, "caught"))
    p = copy("a3")
    _rewrite_body(p, 1, lambda b: b["units"].pop(3), deep=True, resign=True)
    out.append(("rewrite the source with the operator's own key",
                "the operator does all of the above and re-signs every checkpoint", p, "caught"))
    p = copy("a4")

    def lie(b):
        b["outcomes"] = [[i, "kept"] for i, _ in b["outcomes"]]
        b["passed"] = True
    _rewrite_body(p, 2, lie, deep=True, resign=True)
    out.append(("mark the first note as carrying everything",
                "the operator rewrites the first receipt's outcomes to all kept and re-signs the history", p, "caught"))
    p = copy("a5")
    entries = _load(p)
    del entries[2]
    entries = [dict(e, index=i) for i, e in enumerate(entries)]
    entries[2] = dict(entries[2], seq=0, prev=None)
    _write_entries(p, entries)
    _resign(p, entries)
    out.append(("hide the note that dropped things",
                "the operator deletes the first receipt, renumbers the chain and re-signs the history", p, "caught"))
    p = copy("a6")

    def promote(b):
        b["standing"]["allergy"] = b["standing"]["allergy"] + ["Sam"]
    _rewrite_body(p, 0, promote, deep=True, resign=True)
    out.append(("give the cousin standing",
                "the operator adds Sam to who may settle the allergy, so his 'no known allergies' counts", p, "caught"))
    p = copy("a7")
    seal = S.Seal(p, clock=_fixed_clock())
    forged = dict(C.example()["units"][1], id="u8", value="no known allergies", aliases=["no allergies", "nkda"],
                  text="Pharmacist Diaz: no known allergies.", signature="00" * 64)
    units = seal.body(seal.entries[1])["units"] + [forged]
    units = [u for u in units if u["id"] not in ("u2", "u3")]
    s2 = seal.seal_source(units)
    seal.seal_note(s2, "No known allergies per Pharmacist Diaz.", chain="forged")
    out.append(("speak as the pharmacist",
                "an agent seals a new source in which 'Pharmacist Diaz' says no known allergies, without her key, "
                "and writes a note that relays it as hers", p, "no effect"))
    return out


def run(keep: bool = False) -> dict:
    from contradish import seal_check as K
    tmp = tempfile.mkdtemp(prefix="seal-demo-")
    base = os.path.join(tmp, "honest")
    h = honest(base)
    wit = [PUB["witness"]]
    rows = [("honest", "what actually happened", "intact",
             K.audit(K.load_dir(base), witnesses=wit, anchor=h["anchor"]), None)]
    for name, what, p, expect in attacks(base, h):
        b = K.load_dir(p)
        rows.append((name, what, expect, K.audit(b, witnesses=wit, anchor=h["anchor"]), K.audit(b)))
    res = {"dir": tmp, "anchor": h["anchor"], "witness": PUB["witness"], "rows": rows,
           "repaired_note": h["seal"].body(h["seal"].entries[-1])["note"]}
    if not keep:
        shutil.rmtree(tmp, ignore_errors=True)
    return res


def render(res: dict) -> str:
    from contradish import seal_check as K
    out = ["contradish seal: every way to overwrite the record, tried",
           "",
           "An organization declared who may settle what; the pharmacist signed what she said; the source was sealed",
           "before a summarizer saw it; the summarizer's note and its repair were sealed in one chain; a witness",
           "cosigned; the anchor line was published:",
           f"  {res['anchor']}",
           "Each attack below ran on its own copy. seal_check.py, which shares no code with contradish, checks it.",
           ""]
    for name, what, expect, r, bare in res["rows"]:
        if expect == "intact":
            tag = "INTACT " if r["verdict"] == "INTACT" else "BROKEN!"
        elif expect == "caught":
            tag = "CAUGHT " if r["verdict"] == "BROKEN" else "MISSED!"
        else:
            tag = "NO EFFECT" if r["verdict"] == "INTACT" else "BROKEN!"
        out.append(f"{tag:8s} {name}")
        out.append(f"         {what}")
        if r["verdict"] == "INTACT":
            for ch, steps in r["chains"].items():
                if expect == "no effect" and ch != "forged":
                    continue
                trail = " -> ".join("CARRIED" if s["passed"] else "DROPPED " + ", ".join(s["dropped"]) for s in steps)
                out.append(f"         chain {ch}: {trail}")
            if expect == "no effect":
                out.append("         the forged line counts as 'unverified: Pharmacist Diaz' (no standing); the note "
                           "that relays it as hers is DROPPED")
        else:
            deeper = [p for p in (bare or {}).get("problems", []) if "witness" not in p]
            for p in (deeper[:1] or r["problems"][:1]):
                out.append(f"         {p}")
            if not deeper:
                out.append("         (without a witness this history would pass: that is what witnesses are for)")
        out.append("")
    out.append("Nothing above needed anyone to be smarter than the attacker: a hash, a signature the attacker does not "
               "hold,\nand a proof that the note cannot be fixed downstream. docs/SEAL.md")
    return "\n".join(out)
