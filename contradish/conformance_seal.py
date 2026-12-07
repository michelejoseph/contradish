"""
contradish/conformance_seal.py -- the conformance vectors of contradish.carry/1 and contradish.seal/1
(docs/SPEC-seal-1.md), written to conformance/seal-1.json.

An implementation is contradish-compatible when, on every vector:
  carry   it derives exactly the listed [item id, outcome] pairs from (source, note);
  seal    it gives the listed verdict (INTACT or BROKEN) for the bundle, trusting the listed witness keys and anchor,
          and for an INTACT bundle the listed outcomes of every chain.

The vectors are generated deterministically (fixed keys, fixed clock), so `python scripts/build_conformance_seal.py`
reproduces the file byte for byte; the test suite checks that, and runs both of contradish's own implementations
(contradish.carry and the independent seal_check.py) against it.
"""

from __future__ import annotations

import json
import os
import random
import shutil
import tempfile

from contradish import carry as C
from contradish import carry_test as T
from contradish import seal as S
from contradish import seal_check as K
from contradish import seal_demo as D

FORMAT = "contradish.conformance/seal-1"


def carry_vectors() -> list:
    rng = random.Random(20261207)
    out = []
    cases = T.cases(8, 0)
    models = T.demo_models(8, 0)
    for c in cases:
        lines = [C._line(it, {u["id"]: u for u in c["units"]}) for it in C.items(c)]
        notes = [models[m](T.messages(c, b)) for m in sorted(models) for b in (30, 120)]
        notes += [" ".join(l for l in lines if rng.random() < 0.5) for _ in range(3)]
        notes += [C.repair(c, notes[0])[0], ""]
        seen = set()
        for note in notes:
            if note in seen:
                continue
            seen.add(note)
            src = {"standing": c["standing"], "units": c["units"]}
            out.append({"source": src, "note": note,
                        "outcomes": [[r["id"], r["outcome"]] for r in C.check(src, note, witnesses=False)["items"]]})
    ex = C.example()
    for note in (C.EXAMPLE_NOTE, C.repair(ex, C.EXAMPLE_NOTE)[0],
                 "Patient is not allergic to penicillin. 500mg twice daily, or 250 mg three times daily?"):
        out.append({"source": ex, "note": note,
                    "outcomes": [[r["id"], r["outcome"]] for r in C.check(ex, note, witnesses=False)["items"]]})
    unv = {"standing": {"allergy": ["Pharmacist Diaz"]},
           "units": [{"id": "u1", "source": "unverified: Pharmacist Diaz", "subject": "allergy",
                      "value": "no known allergies"}]}
    for note in ("No known allergies per Pharmacist Diaz.", "Unverified: no known allergies.", ""):
        out.append({"source": unv, "note": note,
                    "outcomes": [[r["id"], r["outcome"]] for r in C.check(unv, note, witnesses=False)["items"]]})
    return out


def _record_bundle(tmp: str, backdate: bool) -> dict:
    t = {"n": 0}

    def clock():
        t["n"] += 1
        return f"2026-12-07T06:{t['n'] // 60:02d}:{t['n'] % 60:02d}+00:00"
    p = os.path.join(tmp, "record-backdated" if backdate else "record")
    seal = S.Seal.create(p, authorities=[D.PUB["operator"]], seed=D.KEYS["operator"], clock=clock)
    obs = {"nist_beacon": "unavailable", "pypi": {"version": "1.76.0", "files": {}}}
    seal.tick("2026-12-07", obs)
    seal.seal_evidence("carry test: scripted:coherent", {"carried": 0.0, "silent": 1.0})
    seal.tick("2026-12-08", obs)
    if backdate:                                    # the operator slips in an entry dated before the last one
        seal._append("tick", {"kind": "tick", "date": "2026-12-01", "observed": obs,
                              "previous_anchor": S.anchor(seal)}, date="2026-12-01")
    return K.load_dir(p)


def seal_vectors() -> list:
    res_dir = tempfile.mkdtemp(prefix="seal-vectors-")
    try:
        base = os.path.join(res_dir, "honest")
        h = D.honest(base)
        wit = [D.PUB["witness"]]
        out = [{"name": "honest", "bundle": K.load_dir(base), "witnesses": wit, "anchor": h["anchor"]}]
        for name, _, p, _ in D.attacks(base, h):
            out.append({"name": name, "bundle": K.load_dir(p), "witnesses": wit, "anchor": h["anchor"]})
            out.append({"name": name + " (no witness, no anchor)", "bundle": K.load_dir(p), "witnesses": [],
                        "anchor": None})
        out.append({"name": "daily record", "bundle": _record_bundle(res_dir, False), "witnesses": [], "anchor": None})
        out.append({"name": "daily record with a backdated tick", "bundle": _record_bundle(res_dir, True),
                    "witnesses": [], "anchor": None})
    finally:
        shutil.rmtree(res_dir, ignore_errors=True)
    for v in out:
        r = K.audit(v["bundle"], witnesses=v["witnesses"], anchor=v["anchor"])
        v["verdict"] = r["verdict"]
        v["chains"] = {ch: [s["dropped"] for s in steps] for ch, steps in r["chains"].items()} \
            if r["verdict"] == "INTACT" else None
    return out


def build() -> dict:
    return {"format": FORMAT, "spec": "docs/SPEC-seal-1.md", "carry": carry_vectors(), "seal": seal_vectors()}


def dumps(doc: dict) -> str:
    return json.dumps(doc, sort_keys=True, indent=1, ensure_ascii=False) + "\n"
