"""
contradish/coordination.py -- when compact, independently verifiable commitments make coordination cheaper
(docs/PRESERVATION.md, Theorem 2).

A counterparty about to act on an institution's commitments ("is order 417 still owed? has it been paid?") can check
them three ways:

  re-derive     verify every signed entry of the record and replay it: trusts only the members' keys; costs one
                signature check per entry, for the whole history
  checkpoint    verify a snapshot of the institution's state, signed by its record keeper and cosigned by a witness
                over (entry count, head digest, state digest): two signature checks and one digest of the state;
                trusts that keeper and witness did not collude, which audits (re-deriving at random) police
  incremental   holding a checkpoint already verified, verify only the entries since it, then the new checkpoint

measure() times each on records of growing length, with contradish's own Ed25519 (pure Python), and counts bytes.
model() turns the measurements into the cost of N parties each checking Q times, with an audit fraction, and the
number of adapters with and without a shared format. The measurements are of verification work, not of money; the
model's other inputs are stated, not estimated.
"""
from __future__ import annotations

import hashlib
import json
import random
import time

from contradish import ed25519
from contradish import institution as I


def _canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _seed(name: str) -> bytes:
    return hashlib.sha256(b"contradish coordination " + name.encode()).digest()


TAG_E, TAG_C, TAG_W = b"contradish.institution_entry/1\n", b"contradish.checkpoint/1\n", b"contradish.witness/1\n"


def signed_record(n: int, seed: int = 0) -> tuple:
    """An institution record of N signed entries: orders obliged and settled by two members."""
    rng = random.Random(seed)
    keys = {m: _seed(m) for m in ("owner", "m1", "m2")}
    pub = {m: ed25519.public_key(k).hex() for m, k in keys.items()}
    entries, open_ids, k = [], [], 0
    prev = ""

    def add(ev, by):
        nonlocal prev
        body = {"seq": len(entries), "prev": prev, "by": pub[by], "event": ev}
        x = dict(body, sig=ed25519.sign(keys[by], TAG_E + _canon(body)).hex())
        entries.append(x)
        prev = hashlib.sha256(_canon(x)).hexdigest()
    add({"op": "appoint", "member": pub["m1"], "role": "billing", "model": "x"}, "owner")
    add({"op": "appoint", "member": pub["m2"], "role": "billing", "model": "y"}, "owner")
    while len(entries) < n:
        if not open_ids or rng.random() < 0.55:
            k += 1
            oid = f"ord-{k:05d}"
            add({"op": "oblige", "id": oid, "role": "billing", "amount": rng.choice([10, 20, 40])}, "m1")
            open_ids.append(oid)
        else:
            add({"op": "settle", "id": open_ids.pop(rng.randrange(len(open_ids)))}, rng.choice(["m1", "m2"]))
    return entries, pub, keys


def state_of(entries: list, budget: int = 10 ** 9) -> dict:
    s = I.empty(budget)
    for x in entries:
        s = I.apply(s, x["event"])
    return I.commitments(s)


def checkpoint(entries: list, keeper: bytes, witness: bytes) -> dict:
    st = state_of(entries)
    head = hashlib.sha256(_canon(entries[-1])).hexdigest()
    body = {"count": len(entries), "head": head, "state": hashlib.sha256(_canon(st)).hexdigest()}
    return {"body": body, "state": st, "keeper": ed25519.sign(keeper, TAG_C + _canon(body)).hex(),
            "witness": ed25519.sign(witness, TAG_W + _canon(body)).hex()}


def verify_full(entries: list) -> dict:
    prev = ""
    for x in entries:
        body = {k: v for k, v in x.items() if k != "sig"}
        if body["prev"] != prev or not ed25519.verify(bytes.fromhex(x["by"]), TAG_E + _canon(body),
                                                      bytes.fromhex(x["sig"])):
            raise ValueError("broken record")
        prev = hashlib.sha256(_canon(x)).hexdigest()
    return state_of(entries)


def verify_checkpoint(cp: dict, keeper_pub: bytes, witness_pub: bytes) -> dict:
    b = cp["body"]
    if not (ed25519.verify(keeper_pub, TAG_C + _canon(b), bytes.fromhex(cp["keeper"]))
            and ed25519.verify(witness_pub, TAG_W + _canon(b), bytes.fromhex(cp["witness"]))
            and hashlib.sha256(_canon(cp["state"])).hexdigest() == b["state"]):
        raise ValueError("bad checkpoint")
    return cp["state"]


def measure(lengths=(100, 1000, 3000), new_entries: int = 20) -> list:
    keeper, witness = _seed("keeper"), _seed("witness")
    kp, wp = ed25519.public_key(keeper), ed25519.public_key(witness)
    rows = []
    for n in lengths:
        entries, _, _ = signed_record(n + new_entries)
        old, all_ = entries[:n], entries
        t = time.perf_counter()
        full = verify_full(old)
        t_full = time.perf_counter() - t
        t = time.perf_counter()
        cp = checkpoint(old, keeper, witness)
        t_make = time.perf_counter() - t
        t = time.perf_counter()
        st = verify_checkpoint(cp, kp, wp)
        t_cp = time.perf_counter() - t
        assert st == full
        cp2 = checkpoint(all_, keeper, witness)
        t = time.perf_counter()
        prev = hashlib.sha256(_canon(old[-1])).hexdigest()
        for x in all_[n:]:
            body = {k: v for k, v in x.items() if k != "sig"}
            assert body["prev"] == prev and ed25519.verify(bytes.fromhex(x["by"]), TAG_E + _canon(body),
                                                           bytes.fromhex(x["sig"]))
            prev = hashlib.sha256(_canon(x)).hexdigest()
        verify_checkpoint(cp2, kp, wp)
        t_inc = time.perf_counter() - t
        rows.append({"entries": n, "full_s": round(t_full, 3), "full_bytes": len(_canon(old)),
                     "checkpoint_s": round(t_cp, 4), "checkpoint_bytes": len(_canon(cp)),
                     "make_checkpoint_s": round(t_make, 4), "incremental_s": round(t_inc, 4),
                     "incremental_entries": new_entries,
                     "state_items": len(full["owed"]) + len(full["settled"]),
                     "speedup": round(t_full / t_cp, 1), "byte_ratio": round(len(_canon(old)) / len(_canon(cp)), 1)})
    return rows


def model(row: dict, parties: int, checks_each: int, audit_fraction: float, checkpoints: int) -> dict:
    """Verification seconds for PARTIES each checking CHECKS_EACH times against a history like ROW's, re-deriving
    every time versus checkpoints (with AUDIT_FRACTION of checks re-deriving at random, and CHECKPOINTS produced).
    Also: the chance a falsified checkpoint escapes every audit, and adapters needed bilaterally versus one format."""
    q = parties * checks_each
    full = q * row["full_s"]
    cp = q * ((1 - audit_fraction) * row["checkpoint_s"] + audit_fraction * row["full_s"]) \
        + checkpoints * row["make_checkpoint_s"]
    per_cp = q / checkpoints                      # every check of a checkpoint is a chance to audit it
    return {"parties": parties, "checks": q, "re_derive_s": round(full, 1), "checkpoint_s": round(cp, 1),
            "saving": round(1 - cp / full, 3) if full else None,
            "escape_one_falsified": round((1 - audit_fraction) ** per_cp, 6),
            "audit_needed_for_1_in_1000": round(1 - 0.001 ** (1 / per_cp), 4),
            "adapters_bilateral": parties * (parties - 1) // 2, "adapters_shared": parties}


def render(rows: list) -> str:
    L = ["contradish coordination: what a counterparty pays to check an institution's commitments", "",
         f"  {'entries':>8}  {'re-derive':>10}  {'checkpoint':>10}  {'incremental (+20)':>18}  {'faster':>7}  "
         f"{'bytes ratio':>11}  {'state items':>11}"]
    for r in rows:
        L.append(f"  {r['entries']:>8}  {r['full_s']:>9.3f}s  {r['checkpoint_s']:>9.4f}s  {r['incremental_s']:>17.4f}s"
                 f"  {r['speedup']:>6.0f}x  {r['byte_ratio']:>11}  {r['state_items']:>11}")
    big = rows[-1]
    L += ["", f"  a model on the {big['entries']}-entry history (stated inputs, not estimates):"]
    for n in (10, 100, 1000):
        a = model(big, n, 50, 0.0, checkpoints=50)["audit_needed_for_1_in_1000"]
        m = model(big, n, 50, a, checkpoints=50)
        L.append(f"    {n:>4} parties x 50 checks: audit {a:.2%} of checks for a 1-in-1,000 chance that a falsified "
                 f"checkpoint escapes;")
        L.append(f"         {m['re_derive_s']:>9}s re-deriving, {m['checkpoint_s']:>8}s with checkpoints "
                 f"({m['saving']:.0%} less); format adapters {m['adapters_bilateral']} bilateral vs "
                 f"{m['adapters_shared']} shared")
    L += ["",
          "  Re-deriving grows with the history; a checkpoint does not, so the saving grows with history length and",
          "  with the number of checks. The state still grows with every obligation ever settled (exactly-once",
          "  needs them), so compactness here is bounded by distinct obligations, not by events. A checkpoint is",
          "  trusted as far as its keeper and witness are; audits buy that trust back, and because every party's check",
          "  is a chance to audit the same checkpoint, the share each party must audit falls as parties join."]
    return "\n".join(L)


def demo(lengths=(100, 1000, 3000)) -> str:
    return render(measure(lengths))


if __name__ == "__main__":
    print(demo())
