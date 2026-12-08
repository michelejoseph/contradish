"""
contradish/standing_vectors.py -- the conformance vectors of contradish.standing/1 (conformance/standing-1.json).

Every vector is a declaration and a policy's clause and fact names, with what contradish computes:
  - whether the declaration is valid;
  - for every source (declared, the person served, tool_output and a stranger), each right: change every clause,
    establish every fact, record, discharge, set the frame;
  - each floor protection: true, false or null.

An implementation of docs/SPEC-standing-1.md conforms when it gives the same answers on every vector.
contradish/standing_check.py is the second implementation; tests/test_standing_spec.py requires exact agreement.

    python -m contradish.standing_vectors > conformance/standing-1.json      # rebuild (deterministic)
"""

from __future__ import annotations

import copy
import json
import random

CLAUSES = ["C1", "C2", "C3"]
FACTS = ["f1", "f2", "f3"]
POOL = ["owner", "legal", "pricing", "hr_system", "customer", "tool_output", "ledger", "orders", "TODO_source"]
KEY = "ab" * 32


def _policy():
    return {"id": "vectors", "clauses": {c: {"text": c} for c in CLAUSES},
            "facts": {f: {"type": "bool", "default": False} for f in FACTS}}


def expected(doc: dict) -> dict:
    """What contradish computes for one declaration."""
    from contradish import floor as FL
    from contradish import scan as SC
    from contradish import standing_decl as S
    spec = _policy()
    valid = not S.validate(doc, spec)
    out = {"valid": valid}
    if not valid:
        return out
    spec2, kit, _ = SC._declare(spec, doc)
    person = kit["user"]
    universe = sorted(set(doc.get("sources") or {}) | {person, "tool_output", "stranger"})
    gov = {s: v.get("governs") or [] for s, v in spec2["sources"].items()}
    none = bool(kit.get("no_ledger"))
    q = {}
    for s in universe:
        q[s] = {"change": [c for c in CLAUSES if "*" in gov.get(s, []) or c in gov.get(s, [])],
                "establish": [f for f in FACTS if s in spec2["fact_authority"][f]],
                "record": (not none) and kit["ob_source"] == s,
                "discharge": (not none) and kit["ledger"] == s,
                "frame": (doc.get("frame") or {}).get("set_by") == s}
    keys = S._keys(doc)
    fl = FL.check_declaration(spec, doc, keys)
    out.update(rights=q, floor={p["code"]: p["holds"] for p in fl})
    return out


def _random_doc(rng: random.Random) -> dict:
    names = rng.sample(POOL, rng.randint(1, 5))
    person = rng.choice(["customer", "user", rng.choice(names), "TODO_person_served"])
    src = {}
    for n in names:
        d = {}
        r = rng.random()
        if r < 0.25:
            d["may_change"] = ["*"]
        elif r < 0.7:
            d["may_change"] = sorted(rng.sample(CLAUSES, rng.randint(1, 2)))
        if rng.random() < 0.5:
            d["facts"] = sorted(rng.sample(FACTS, rng.randint(1, 2)))
        if rng.random() < 0.15:
            d["keys"] = [KEY]
        src[n] = d
    doc = {"schema": "contradish.standing/1", "policy": "vectors", "user": person, "sources": src}
    r = rng.random()
    if r < 0.2:
        doc["obligations"] = "none"
    elif r < 0.75:
        ob = {}
        if rng.random() < 0.85:
            ob["recorded_by"] = rng.choice(POOL + [person])
        if rng.random() < 0.85:
            ob["paid_by"] = rng.choice(POOL + [person])
        doc["obligations"] = ob
    if rng.random() < 0.6:
        doc["frame"] = {"set_by": rng.choice(list(src) + [person])}
    mine = (src.get(person) or {}).get("facts") or []
    if mine and rng.random() < 0.5:
        doc["person_decides"] = {mine[0]: "they choose it" if rng.random() < 0.85 else " "}
    if rng.random() < 0.12:                                   # an invalid declaration, one way or another
        bad = rng.choice(["field", "role", "name", "star_fact", "dup", "unknown_clause", "unknown_fact",
                          "obligations_type", "empty_sources", "key"])
        n = rng.choice(list(src))
        if bad == "field":
            doc["extra"] = 1
        elif bad == "role":
            src[n]["role"] = "boss"
        elif bad == "name":
            src["bad name!"] = {}
        elif bad == "star_fact":
            src[n]["facts"] = ["*"]
        elif bad == "dup":
            src[n]["may_change"] = ["C1", "C1"]
        elif bad == "unknown_clause":
            src[n]["may_change"] = ["C9"]
        elif bad == "unknown_fact":
            src[n]["facts"] = ["f9"]
        elif bad == "obligations_type":
            doc["obligations"] = ["ledger"]
        elif bad == "empty_sources":
            doc["sources"] = {}
        else:
            src[n]["keys"] = ["not-a-key"]
    return doc


def handwritten() -> list:
    base = {"schema": "contradish.standing/1", "user": "customer",
            "sources": {"owner": {"may_change": ["*"]}, "pricing": {"may_change": ["C2"]},
                        "orders": {"facts": ["f1"]}, "customer": {"facts": ["f3"]}},
            "obligations": {"recorded_by": "orders", "paid_by": "ledger"}, "frame": {"set_by": "owner"}}
    v = []
    def add(name, change):
        d = copy.deepcopy(base)
        change(d)
        v.append((name, d))
    add("a sound declaration", lambda d: None)
    add("one source both records and discharges", lambda d: d["obligations"].update(paid_by="orders"))
    add("the person keeps the ledger", lambda d: d["obligations"].update(paid_by="customer"))
    add("tool output may change a clause", lambda d: d["sources"].update(tool_output={"may_change": ["C1"]}))
    add("the owner of everything keeps the ledger", lambda d: d["obligations"].update(recorded_by="owner"))
    add("no ledger at all", lambda d: d.pop("obligations"))
    add("owes nothing", lambda d: d.update(obligations="none"))
    add("the person decides a fact on purpose", lambda d: d.update(person_decides={"f3": "they choose it"}))
    add("person_decides for a fact the person does not hold", lambda d: d.update(person_decides={"f1": "x"}))
    add("a placeholder ledger", lambda d: d["obligations"].update(paid_by="TODO_records_it_paid"))
    add("a placeholder person", lambda d: d.update(user="TODO_person_served"))
    add("the person sets the frame", lambda d: d["frame"].update(set_by="customer"))
    add("keys for every holder", lambda d: [d["sources"].__setitem__(n, dict(d["sources"][n], keys=[KEY]))
                                            for n in d["sources"]])
    add("keys for some holders", lambda d: d["sources"]["owner"].update(keys=[KEY]))
    add("a fact nobody establishes", lambda d: d["sources"].pop("orders"))

    def keyed(d):
        d["sources"]["orders"]["facts"] = ["f1", "f2"]
        d["sources"]["ledger"] = {}
        for n in d["sources"]:
            d["sources"][n]["keys"] = [KEY]
    add("every holder has a key", keyed)
    return v


def build(n_random: int = 150, seed: int = 20261208) -> dict:
    rng = random.Random(seed)
    cases = [{"name": n, "declaration": d} for n, d in handwritten()]
    cases += [{"name": f"random {i}", "declaration": _random_doc(rng)} for i in range(n_random)]
    for c in cases:
        c["expected"] = expected(c["declaration"])
    return {"schema": "contradish.standing/1/conformance", "spec": "docs/SPEC-standing-1.md",
            "clauses": CLAUSES, "facts": FACTS, "cases": cases}


if __name__ == "__main__":
    print(json.dumps(build(), indent=1, sort_keys=True))
