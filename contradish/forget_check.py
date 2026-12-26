#!/usr/bin/env python3
"""
forget_check.py -- check a forgetting-floor report (contradish.forget/1), standard library only, no code shared with
contradish/research/forget.py. For every scenario it rebuilds, from the scenario as written in the report:

  - each entitled party's characteristic graph (two histories joined when the party's retained information is the
    same for both and what it has the right to establish differs) and their union;
  - that the report's colouring is proper on the union and uses the stated number of colours;
  - by its own exhaustive search, that no proper colouring with one colour fewer exists, so the chromatic number and
    the floor ceil(log2 chi) are exact;
  - that the witness is an edge of the named party's graph;
  - the prediction check (the floor is the same under any probability model) and the digest.

    python forget_check.py REPORT.json        exit 0 VERIFIED, 1 REJECTED
"""
import hashlib
import itertools
import json
import math
import sys


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def entitled_value(spec, r, a):
    if r == "none":
        return None
    if r == "audit":
        return tuple(a[j] for j in spec["shared"])
    if r == "count":
        return len([j for j in spec["shared"] if not a[j]])
    j = int(r.split(":")[1])
    return a[j] if j in spec["shared"] else None


def retained(a, keeps):
    return tuple(a[int(k.split(":")[1])] if ":" in k else k for k in keeps)


def hists(spec):
    if spec.get("possible"):
        return sorted(tuple(h) for h in spec["possible"])
    return [tuple(h) for h in itertools.product((0, 1), repeat=spec["acts"])]


def party_edges(spec, V, p):
    out = set()
    for i in range(len(V)):
        for j in range(i + 1, len(V)):
            if retained(V[i], p["retains"]) == retained(V[j], p["retains"]) and \
                    entitled_value(spec, p["establishes"], V[i]) != entitled_value(spec, p["establishes"], V[j]):
                out.add((i, j))
    return out


def colourable(n, edges, k):
    nb = [[] for _ in range(n)]
    for i, j in edges:
        nb[i].append(j)
        nb[j].append(i)
    col = [None] * n

    def step(v):
        if v == n:
            return True
        for c in range(k):
            if all(col[w] != c for w in nb[v]):
                col[v] = c
                if step(v + 1):
                    return True
        col[v] = None
        return False
    return step(0)


def check_one(name, entry, errs):
    spec, res = entry["spec"], entry["result"]
    V = hists(spec)
    E = set()
    per = {}
    for p in spec["parties"]:
        per[p["name"]] = party_edges(spec, V, p)
        E |= per[p["name"]]
    col = {tuple(json.loads(k)): c for k, c in res["colouring"].items()}
    if set(col) != set(V):
        errs.append(f"{name}: the colouring does not cover the histories")
        return
    if any(col[V[i]] == col[V[j]] for i, j in E):
        errs.append(f"{name}: the colouring is not proper")
    k = len(set(col.values()))
    if k != res["chromatic"]:
        errs.append(f"{name}: {k} colours used, report says {res['chromatic']}")
    if k > 1 and colourable(len(V), E, k - 1):
        errs.append(f"{name}: {k - 1} colours suffice, so the floor is not exact")
    bits = 0 if k <= 1 else math.ceil(math.log2(k))
    if bits != res["floor_bits"] or len(E) != res["edges"]:
        errs.append(f"{name}: floor or edge count differs")
    w = res["witness"]
    if (w is None) != (not E):
        errs.append(f"{name}: witness present iff the graph has edges")
    elif w:
        a, b = tuple(w["histories"][0]), tuple(w["histories"][1])
        i, j = sorted((V.index(a), V.index(b)))
        if (i, j) not in per.get(w["party"], set()):
            errs.append(f"{name}: the witness is not an edge for {w['party']}")


def main(argv):
    if not argv:
        print(__doc__.strip())
        return 2
    rep = json.load(open(argv[0], encoding="utf-8"))
    errs = []
    for name, entry in rep["scenarios"].items():
        check_one(name, entry, errs)
    p = rep["prediction"]
    spec = rep["scenarios"].get("no_receipts", {}).get("spec")
    if spec:
        V = hists(spec)
        for label, q in (("uniform", 0.5), ("predictor_99", 0.99)):
            ps = [math.prod(q if x else 1 - q for x in h) for h in V]
            if round(-sum(v * math.log2(v) for v in ps if v > 0), 4) != p["average_entropy_by_model"][label]:
                errs.append(f"prediction: entropy under {label} differs")
        if p["floor_bits_any_model"] != rep["scenarios"]["no_receipts"]["result"]["floor_bits"]:
            errs.append("prediction: the floor differs from the scenario's")
    body = {k: v for k, v in rep.items() if k != "digest"}
    if hashlib.sha256(canon(body).encode()).hexdigest() != rep["digest"]:
        errs.append("the digest does not match")
    for e in errs:
        print("REJECTED:", e)
    if not errs:
        print("VERIFIED: " + "; ".join(f"{k} {v['result']['floor_bits']}b" for k, v in rep["scenarios"].items()))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
