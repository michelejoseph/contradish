"""Exploratory pilot of provenance framework v2: agreement between two blinded coders, and the descriptive
counts fixed in FRAMEWORK.md section 6. Standard library only.

    python3 pilot_analysis.py coderA.json coderB.json   # writes pilot_results.json, prints tables
"""
import json
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
DIMS = ["D1", "D2s", "D2i", "D3", "D4", "D5", "D6c", "D6x", "D7", "D8i", "D8o"]
FIELDS = ["content_origin", "process", "product_type", "basis"]
ALLOWED = {"content_origin": {"H", "S", "J", "Jg", "U", "none"},
           "process": {"exec-H", "exec-S", "manual", "U"},
           "product_type": {"procedure", "object", "criterion", "n/a"},
           "basis": {"documented", "inferred", "none"}}


def stats(x, y):
    n = len(x)
    po = sum(a == b for a, b in zip(x, y)) / n
    cats = sorted(set(x) | set(y))
    cx, cy = Counter(x), Counter(y)
    pe = sum(cx[c] * cy[c] for c in cats) / (n * n)
    kappa = (po - pe) / (1 - pe) if pe < 1 else None
    q = len(cats)
    if q > 1:
        pe_g = sum(((cx[c] + cy[c]) / (2 * n)) * (1 - (cx[c] + cy[c]) / (2 * n)) for c in cats) / (q - 1)
        ac1 = (po - pe_g) / (1 - pe_g)
    else:
        ac1 = None
    return po, kappa, ac1


def get(u, d, f):
    v = u["dims"].get(d, {}).get(f)
    return "MISSING" if v is None else str(v)


def co_primary(u, d, inferred_as_u=False):
    """Content origin under DR4 (Jg treated as U for single-dimension questions); optionally DR6 (inferred -> U)."""
    c = get(u, d, "content_origin")
    if c == "Jg":
        c = "U"
    if inferred_as_u and get(u, d, "basis") == "inferred":
        c = "U"
    return c


def counts(units, inferred_as_u):
    out = {}
    out["D2i_S_with_D2s_H"] = sorted(u["id"] for u in units if co_primary(u, "D2i", inferred_as_u) == "S" and co_primary(u, "D2s", inferred_as_u) == "H")
    out["D2s_S_or_J"] = sorted(u["id"] for u in units if co_primary(u, "D2s", inferred_as_u) in ("S", "J"))
    out["D3_S_procedure"] = sorted(u["id"] for u in units if co_primary(u, "D3", inferred_as_u) == "S" and get(u, "D3", "product_type") == "procedure")
    out["D8i_S"] = sorted(u["id"] for u in units if co_primary(u, "D8i", inferred_as_u) == "S")
    return out


def main(fa, fb):
    A = {u["id"]: u for u in json.load(open(fa))["units"]}
    Bd = json.load(open(fb))
    B = {u["id"]: u for u in Bd["units"]}
    ids = sorted(set(A) & set(B))
    assert len(ids) == len(A) == len(B), (set(A) ^ set(B))
    bad = [(c, i, d, f, get(u, d, f)) for c, X in (("A", A), ("B", B)) for i in ids for d in DIMS for f in FIELDS
           for u in [X[i]] if get(u, d, f) not in ALLOWED[f]]
    out = {"n_units": len(ids), "invalid_values": bad, "agreement": {}}
    print(f"units {len(ids)}; invalid values: {len(bad)}")
    for f in FIELDS:
        for d in DIMS:
            x = [get(A[i], d, f) for i in ids]
            y = [get(B[i], d, f) for i in ids]
            po, k, ac1 = stats(x, y)
            out["agreement"][f"{d}.{f}"] = {"agreement": round(po, 3), "kappa": None if k is None else round(k, 3),
                                            "ac1": None if ac1 is None else round(ac1, 3),
                                            "A": dict(Counter(x)), "B": dict(Counter(y)),
                                            "disagreements": [(i, a, b) for i, a, b in zip(ids, x, y) if a != b]}
    print("\ncontent origin by dimension (raw codes): agreement / kappa / AC1")
    for d in DIMS:
        r = out["agreement"][f"{d}.content_origin"]
        print(f"  {d:4s} {r['agreement']:.2f} / {r['kappa']} / {r['ac1']}   A {r['A']}  B {r['B']}")
    for f in ("process", "product_type", "basis"):
        vals = [out["agreement"][f"{d}.{f}"]["agreement"] for d in DIMS]
        print(f"  mean agreement on {f}: {sum(vals) / len(vals):.2f}")
    # primary content origin (DR4) with and without DR6
    for tag, inf in (("primary", False), ("inferred_as_U", True)):
        rows = {}
        for d in DIMS:
            x = [co_primary(A[i], d, inf) for i in ids]
            y = [co_primary(B[i], d, inf) for i in ids]
            po, k, ac1 = stats(x, y)
            rows[d] = {"agreement": round(po, 3), "kappa": None if k is None else round(k, 3), "ac1": None if ac1 is None else round(ac1, 3)}
        out[f"content_origin_{tag}"] = rows
        out[f"counts_{tag}"] = {"A": counts([A[i] for i in ids], inf), "B": counts([B[i] for i in ids], inf)}
    print("\ncontent origin, primary (Jg as U):", {d: (r['agreement'], r['ac1']) for d, r in out['content_origin_primary'].items()})
    print("content origin, inferred as U:", {d: (r['agreement'], r['ac1']) for d, r in out['content_origin_inferred_as_U'].items()})
    print("\ncounts primary:", json.dumps(out["counts_primary"]))
    print("counts inferred as U:", json.dumps(out["counts_inferred_as_U"]))
    nov_a = {i: A[i].get("novelty") if isinstance(A[i].get("novelty"), str) else (A[i].get("novelty") or {}).get("code") for i in ids}
    nov_b = {i: B[i].get("novelty") if isinstance(B[i].get("novelty"), str) else (B[i].get("novelty") or {}).get("code") for i in ids}
    out["novelty"] = {"A": nov_a, "B": nov_b, "agreement": round(sum(str(nov_a[i]) == str(nov_b[i]) for i in ids) / len(ids), 3)}
    print("novelty agreement:", out["novelty"]["agreement"])
    json.dump(out, open(os.path.join(HERE, "pilot_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
