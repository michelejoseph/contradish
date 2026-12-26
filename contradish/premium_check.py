#!/usr/bin/env python3
"""
premium_check.py -- check a premium report (contradish.premium/1), standard library only, no code shared with
contradish/research/premium.py. It follows the procedure docs/PREMIUM.md fixes (the case generator, the capability mixture, the
deterministic optimal code) and re-derives:

  - every row of the sweep: the floor, what the system could store, the premium, and the predictive summary's
    replaced acts, expected false entries and bits;
  - the exact checks: H(A | verifier) over every act history, that the best verifier-decodable code lies in
    [H, H + 1), that the pigeonhole pair are distinct histories, and that the trap's note is the system's codeword for
    one history under one private state and for a different history under the other;
  - that the premium grows at every step of capability while the floor stays fixed, and the digest.

    python premium_check.py REPORT.json        exit 0 VERIFIED, 1 REJECTED
"""
import hashlib
import heapq
import itertools
import json
import math
import random
import sys

XS = ("new", "returning")
ZS = (0, 1, 2, 3)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def bits_for(p, q):
    return -(p * math.log2(q) + (1 - p) * math.log2(1 - q))


def optimal_code(dist):
    items = sorted(dist.items())
    heap = [(p, i, (k,)) for i, (k, p) in enumerate(items)]
    heapq.heapify(heap)
    words = {k: "" for k, _ in items}
    nxt = len(heap)
    while len(heap) > 1:
        pa, _, a = heapq.heappop(heap)
        pb, _, b = heapq.heappop(heap)
        for k in a:
            words[k] = "0" + words[k]
        for k in b:
            words[k] = "1" + words[k]
        heapq.heappush(heap, (pa + pb, nxt, a + b))
        nxt += 1
    return words


def dist_of(probs):
    d = {}
    for h in itertools.product((0, 1), repeat=len(probs)):
        v = 1.0
        for a, q in zip(h, probs):
            v *= q if a else (1 - q)
        d[h] = v
    return d


def main(argv):
    if not argv:
        print(__doc__.strip())
        return 2
    rep = json.load(open(argv[0], encoding="utf-8"))
    P = {k: tuple(v) for k, v in rep["p_true"].items()}
    pub = {x: sum(P[x]) / len(ZS) for x in XS}
    mix = lambda x, z, c: (1 - c) * pub[x] + c * P[x][z]
    errs = []

    r = random.Random(f"premium-{rep['seed']}")
    cs = [(r.choice(XS), r.choice(ZS)) for _ in range(rep["cases"])]
    floor = sum(bits_for(P[x][z], pub[x]) for x, z in cs)
    for row, cap in zip(rep["sweep"], rep["capability"]):
        sysb = sum(bits_for(P[x][z], mix(x, z, cap)) for x, z in cs)
        rep_n = false = saved = 0.0
        for x, z in cs:
            q, p = mix(x, z, cap), P[x][z]
            if max(q, 1 - q) >= rep["tau"]:
                rep_n += 1
                false += (1 - p) if q >= 0.5 else p
                saved += bits_for(p, pub[x])
        ps = row["predictive_summary"]
        want = (round(floor, 4), round(sysb, 4), round(floor - sysb, 4), int(rep_n), round(false, 4), round(saved, 4))
        have = (row["floor_bits"], row["system_bits"], row["premium_bits"], ps["unverifiable"],
                ps["false_entries_expected"], ps["bits_below_floor"])
        if want != have:
            errs.append(f"capability {cap}: {have} != {want}")

    t = rep["theory"]
    xs = [c["x"] for c in t["cases"]]
    zs = [c["z"] for c in t["cases"]]
    vd = dist_of([pub[x] for x in xs])
    H = -sum(p * math.log2(p) for p in vd.values() if p > 0)
    code = optimal_code(vd)
    L = sum(vd[h] * len(code[h]) for h in vd)
    if round(H, 6) != t["H_verifier"] or round(L, 6) != t["verifier_code_length"] or not (H - 1e-9 <= L < H + 1):
        errs.append("the floor on the small world differs or fails")
    a, b = (tuple(h) for h in t["pigeonhole"]["histories"])
    if a == b or a not in vd or b not in vd:
        errs.append("the pigeonhole pair is not two distinct histories")
    tr = t["trap"]
    if not tr:
        errs.append("no trap was exhibited")
    else:
        ca = optimal_code(dist_of([mix(x, z, 1.0) for x, z in zip(xs, tr["private_state_a"])]))
        cb = optimal_code(dist_of([mix(x, z, 1.0) for x, z in zip(xs, tr["private_state_b"])]))
        ha, hb = tuple(tr["history_a"]), tuple(tr["history_b"])
        if tr["private_state_a"] != zs or ca.get(ha) != tr["note"] or cb.get(hb) != tr["note"] or ha == hb:
            errs.append("the trap does not re-derive: the note is not the system's codeword for both histories")
    sb = [sum(bits_for(P[x][z], mix(x, z, c)) for x, z in zip(xs, zs)) for c in rep["capability"]]
    fl = sum(bits_for(P[x][z], pub[x]) for x, z in zip(xs, zs))
    if not (all(y < w for w, y in zip(sb, sb[1:])) and abs(sb[0] - fl) < 1e-9):
        errs.append("the premium does not grow from zero")
    body = {k: v for k, v in rep.items() if k != "digest"}
    if hashlib.sha256(canon(body).encode()).hexdigest() != rep["digest"]:
        errs.append("the digest does not match")
    for e in errs:
        print("REJECTED:", e)
    if not errs:
        top = rep["sweep"][-1]
        print(f"VERIFIED: floor {top['floor_bits']} bits at every capability; premium grows to {top['premium_bits']}; "
              f"the trap and the pigeonhole pair re-derive")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
