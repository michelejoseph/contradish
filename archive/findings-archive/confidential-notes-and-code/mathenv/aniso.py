"""Raster codes into an anisotropic target: horizontal pairs must satisfy Bh, vertical pairs Bv. Used for the
vertically flipped target (Bh = G, Bv = G transposed), i.e. reading the target from its bottom-left corner.
Source law F is isotropic. Reuses meta's patch enumerator; constraints are split by edge direction."""
import itertools, collections
import numpy as np
import meta

PERMS = meta.PERMS


def constraints(Q, F, K):
    q = Q.q
    up, left, right = meta.extent(K)
    H, V = set(), set()
    for horiz in (True, False):
        for a in range(up + 1):
            for b in range(left + 1):
                for c in range(right + 1 + (1 if horiz else 0)):
                    if horiz and c == 0:
                        continue
                    W = meta._window(Q, F, (a + 1 + (0 if horiz else 1), b + 1 + c))
                    p = (a, b); p2 = (a, b + 1) if horiz else (a + 1, b)
                    k1 = meta._ctx_codes(q, W, p, K, None); k2 = meta._ctx_codes(q, W, p2, K, None)
                    x1 = W[:, p[0], p[1]].astype(np.int64); x2 = W[:, p2[0], p2[1]].astype(np.int64)
                    (H if horiz else V).update(zip(k1.tolist(), x1.tolist(), k2.tolist(), x2.tolist()))
    return H, V


def solve_z3(Q, F, Bh, Bv, K, timeout_ms=120000):
    import z3
    H, V = constraints(Q, F, K)
    keys = sorted({t[0] for t in H | V} | {t[2] for t in H | V})
    s = z3.Solver(); s.set("timeout", timeout_ms)
    v = {(k, x): z3.Int(f"v{k}_{x}") for k in keys for x in range(4)}
    for k in keys:
        s.add(z3.Distinct([v[(k, x)] for x in range(4)]))
        for x in range(4):
            s.add(v[(k, x)] >= 0, v[(k, x)] < 4)
    for cons, B in ((H, Bh), (V, Bv)):
        bad = [(a, b) for a in range(4) for b in range(4) if not B[a, b]]
        for (k1, x1, k2, x2) in cons:
            for a, b in bad:
                s.add(z3.Not(z3.And(v[(k1, x1)] == a, v[(k2, x2)] == b)))
    r = s.check()
    if r != z3.sat:
        return str(r), None, len(H) + len(V)
    mdl = s.model()
    return "sat", {k: tuple(mdl[v[(k, x)]].as_long() for x in range(4)) for k in keys}, len(H) + len(V)
