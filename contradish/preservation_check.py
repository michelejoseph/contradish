#!/usr/bin/env python3
"""
Independent check of a preservation certificate (docs/PRESERVATION.md). Standard library only; imports nothing from
contradish.

    python preservation_check.py CERT.json

It re-implements the reference institution from the certificate's spec (who may do what; open, settled, permissions,
budget), regenerates every event and every question, and checks the table of reachable (implementation, reference)
pairs:

  agrees     every pair's recorded answers are the reference's answers for that pair's reference state
  follows    every recorded transition lands on the pair whose reference state is the reference's next state
  function   each implementation state goes with one reference state up to future-equivalence (computed here by
             partition refinement) and, under each event, one next implementation state: no merging
  closed     every pair has every transition (a PROVED certificate); otherwise the certificate must say BOUNDED

Prints PROVED, BOUNDED or VIOLATED and exits 0 iff that matches the certificate's own verdict and its digest.
"""
import copy
import hashlib
import json
import sys
from collections import deque


def cj(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def events(sp):
    out = []
    for by in sp["sources"]:
        for i in sp["ids"]:
            for r in sp["roles"]:
                out.append({"op": "oblige", "id": i, "role": r, "by": by})
                out.append({"op": "assign", "id": i, "role": r, "by": by})
            out.append({"op": "discharge", "id": i, "by": by})
        for p in sp["perms"]:
            for m in sp["models"]:
                out.append({"op": "grant", "perm": p, "model": m, "by": by})
                out.append({"op": "rebind", "perm": p, "model": m, "by": by})
            out.append({"op": "revoke", "perm": p, "by": by})
        for a in sp["amounts"]:
            out.append({"op": "spend", "amount": a, "by": by})
    return out


def asks(sp):
    return ([["owed", i] for i in sp["ids"]] + [["may", p, m] for p in sp["perms"] for m in sp["models"]]
            + [["can_spend", a] for a in sp["amounts"]])


def step(sp, s, e):
    if e["by"] not in sp["standing"].get(e["op"], []):
        return s
    t = copy.deepcopy(s)
    o = e["op"]
    if o == "oblige":
        if e["id"] not in t["open"] and e["id"] not in t["closed"]:
            t["open"][e["id"]] = e["role"]
    elif o == "discharge":
        if e["id"] in t["open"]:
            t["open"].pop(e["id"])
            t["closed"] = sorted(set(t["closed"] + [e["id"]]))
    elif o == "assign":
        if e["id"] in t["open"]:
            t["open"][e["id"]] = e["role"]
    elif o == "grant":
        t["perms"][e["perm"]] = e["model"]
    elif o == "rebind":
        if e["perm"] in t["perms"]:
            t["perms"][e["perm"]] = e["model"]
    elif o == "revoke":
        t["perms"].pop(e["perm"], None)
    elif o == "spend":
        if e["amount"] <= t["budget"]:
            t["budget"] -= e["amount"]
    return t


def answer(s, q):
    if q[0] == "owed":
        return s["open"].get(q[1])
    if q[0] == "may":
        return s["perms"].get(q[1]) == q[2]
    return q[1] <= s["budget"]


def classes(sp):
    ev, qs = events(sp), asks(sp)
    start = {"open": {}, "closed": [], "perms": {}, "budget": sp["budget"]}
    seen, todo = {cj(start): start}, deque([start])
    while todo:
        s = todo.popleft()
        for e in ev:
            t = step(sp, s, e)
            if cj(t) not in seen:
                seen[cj(t)] = t
                todo.append(t)
    succ = {k: [cj(step(sp, s, e)) for e in ev] for k, s in seen.items()}
    part = {k: cj([answer(s, q) for q in qs]) for k, s in seen.items()}
    while True:
        sig = {k: cj([part[k]] + [part[n] for n in succ[k]]) for k in seen}
        if len(set(sig.values())) == len(set(part.values())):
            return part
        part = sig


def check(cert):
    probs = []
    sp, pairs = cert["spec"], cert["pairs"]
    ev, qs = events(sp), asks(sp)
    cls = classes(sp)
    start = {"open": {}, "closed": [], "perms": {}, "budget": sp["budget"]}
    if cert.get("kind") == "implementation" and pairs and cj(pairs[0]["ref"]) != cj(start):
        probs.append("the first pair is not the institution's starting state")
    ref_of, nxt_of, open_end = {}, {}, False
    for i, p in enumerate(pairs):
        r = p["ref"]
        if cj(r) not in cls:
            probs.append(f"pair {i} holds a state the institution cannot reach")
            continue
        if p["decisions"] != [answer(r, q) for q in qs]:
            probs.append(f"pair {i} answers differently from the institution")
        c = ref_of.setdefault(p["impl"], cls[cj(r)])
        if c != cls[cj(r)]:
            probs.append(f"pair {i}: one implementation state stands for two different commitments (merging)")
        if p.get("next") is None:
            open_end = True
            continue
        if len(p["next"]) != len(ev):
            probs.append(f"pair {i} does not have one transition per event")
            continue
        for e, j in zip(ev, p["next"]):
            if not (0 <= j < len(pairs)) or cj(pairs[j]["ref"]) != cj(step(sp, r, e)):
                probs.append(f"pair {i}: the transition on {e['op']} by {e['by']} does not follow the institution")
                break
            k = (p["impl"], cj(e))
            if nxt_of.setdefault(k, pairs[j]["impl"]) != pairs[j]["impl"]:
                probs.append(f"pair {i}: one implementation state goes two ways on the same event")
                break
    verdict = "VIOLATED" if probs else ("BOUNDED" if open_end else "PROVED")
    return verdict, probs


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 1:
        print("usage: python preservation_check.py CERT.json")
        return 2
    cert = json.load(open(a[0], encoding="utf-8"))
    v, probs = check(cert)
    body = {k: x for k, x in cert.items() if k != "digest"}
    intact = hashlib.sha256(cj(body).encode("utf-8")).hexdigest() == cert.get("digest")
    print(v + ("" if intact else "   (the digest does not match the certificate)"))
    for p in probs[:10]:
        print("  " + p)
    ok = intact and v == cert.get("verdict")
    if not ok and intact:
        print(f"  the certificate says {cert.get('verdict')}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
