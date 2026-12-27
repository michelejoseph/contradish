
"""Drivers for P7 (exhaustive DFS), P8 (PG vs graphic i.i.d. lower bounds) and P9 (higher ambient dimension).
Run with prim_experiments.py beside it. Offline, numpy only."""
import numpy as np, itertools, pandas as pd, prim_experiments as pe

def proj_points(n, q):
    return [v for v in pe.all_vectors(n, q) if any(v) and next(x for x in v if x) == 1]

def exhaustive(n, q, m, depth):
    flats = pe.subspaces_upto(n, q, m); FL = pe.Flats(flats, lambda S: pe.dim_set(S, q))
    pts = proj_points(n, q); member = {e: np.array([e in f for f in flats]) for e in pts}
    Rs = float(pe.R_star(m, q)); INF = 10 ** 9
    cost0 = np.full(len(flats), INF, dtype=np.int64); cost0[FL.start] = 0
    stats = dict(sequences=0, violations_opt_lower=0, violations_opt_upper=0, violations_alg_bound=0, opt_minus_segs_plus1={})
    stack = [(cost0, None, 0, 0.0, 0)]
    while stack:
        cost, U, segs, E, d = stack.pop()
        if d > 0:
            stats['sequences'] += 1; o = int(cost.min())
            stats['violations_opt_lower'] += o < segs - 1; stats['violations_opt_upper'] += o > segs - 1 + m
            stats['violations_alg_bound'] += E > Rs * segs + (m - 1) + 1e-9
            k = o - (segs - 1); stats['opt_minus_segs_plus1'][k] = stats['opt_minus_segs_plus1'].get(k, 0) + 1
        if d == depth: continue
        for e in pts:
            c2 = np.where(member[e], (cost[:, None] + FL.move).min(0), INF)
            if U is None: stack.append((c2, pe.span_set([e], q, n), 1, float(m), d + 1)); continue
            if e in U: stack.append((c2, U, segs, E, d + 1)); continue
            i = pe.dim_set(U, q); U2 = pe.span_set(list(U) + [e], q, n)
            if pe.dim_set(U2, q) <= m:
                stack.append((c2, U2, segs, E + (q ** (m + 1 - i) - q ** (m - i)) / (q ** (m + 1 - i) - 1), d + 1))
            else:
                stack.append((c2, pe.span_set([e], q, n), segs + 1, E + 1.0, d + 1))
    return stats

def set_partitions(n):
    def rec(i, labels, k):
        if i == n: yield tuple(labels); return
        for b in range(k + 1): yield from rec(i + 1, labels + [b], max(k, b + 1))
    yield from rec(0, [], 0)

def graphic_iid(n, T=300, seqs=12, seed=0):
    parts = [p for p in set_partitions(n) if len(set(p)) >= 2]; rank = np.array([n - len(set(p)) for p in parts])
    inter = np.array([[n - len(set(zip(a, b))) for b in parts] for a in parts]); move = rank[None, :] - inter
    start = [i for i, p in enumerate(parts) if len(set(p)) == n][0]
    edges = list(itertools.combinations(range(n), 2)); mem = {e: np.array([p[e[0]] == p[e[1]] for p in parts]) for e in edges}
    rng = np.random.default_rng(seed); opts = []
    for s in range(seqs):
        INF = 10 ** 9; cost = np.full(len(parts), INF, dtype=np.int64); cost[start] = 0
        for t in range(T):
            e = edges[int(rng.integers(len(edges)))]; cost = np.where(mem[e], (cost[:, None] + move).min(0), INF)
        opts.append(int(cost.min()))
    return (2 / n) * T / np.mean(opts)

def iid_ambient(N, q, m, T=400, seqs=10, seed=1):
    flats = pe.subspaces_upto(N, q, m); FL = pe.Flats(flats, lambda S: pe.dim_set(S, q))
    pts = [v for v in pe.all_vectors(N, q) if any(v)]; mem = {e: np.array([e in f for f in flats]) for e in pts}
    rng = np.random.default_rng(seed); opts = []
    for s in range(seqs):
        INF = 10 ** 9; cost = np.full(len(flats), INF, dtype=np.int64); cost[FL.start] = 0
        for t in range(T):
            e = pts[int(rng.integers(len(pts)))]; cost = np.where(mem[e], (cost[:, None] + FL.move).min(0), INF)
        opts.append(int(cost.min()))
    return (1 - (q ** m - 1) / (q ** N - 1)) * T / np.mean(opts)

if __name__ == '__main__':
    for args in [(3, 2, 2, 7), (3, 3, 2, 5), (4, 2, 3, 5)]: print(args, exhaustive(*args))
