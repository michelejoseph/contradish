"""Exact offline solver for hierarchical (nested) closure caching, and for its single layers.

Model (exact ranks): an L-level cache is a chain W_1 <= ... <= W_L of flats with rank(W_i) = k_i.
A request x must lie in W_1 after it is served. Changing W_i to W_i' costs c_i * (k_i - r(W_i ^ W_i')),
the number of newly acquired independent dimensions. Proactive restructuring between requests is allowed
and charged in full (all-pairs shortest paths over the state graph). The initial chain is acquired from
nothing at cost sum_i c_i k_i. A single layer is the same problem with L = 1.

Geometries: GF(p)^n (modular) and cycle matroids of complete graphs (graphic, not modular).
"""
import itertools, random
import numpy as np


def gf_flats(p, n, K):
    N = p ** n
    digits = [[(v // p**i) % p for i in range(n)] for v in range(N)]
    enc = lambda d: sum(x * p**i for i, x in enumerate(d))
    add = [[enc([(a + b) % p for a, b in zip(digits[u], digits[v])]) for v in range(N)] for u in range(N)]
    mul = [[enc([(s * a) % p for a in digits[v]]) for v in range(N)] for s in range(p)]
    seen = {frozenset([0]): 0}; frontier = [frozenset([0])]
    for r in range(1, K + 1):
        nxt = []
        for S in frontier:
            for v in range(1, N):
                if v not in S:
                    T = frozenset(add[s][mul[c][v]] for s in S for c in range(p))
                    if T not in seen:
                        seen[T] = r; nxt.append(T)
        frontier = nxt
    # elements: one representative per projective point (requests are points)
    reps = sorted({min(mul[c][v] for c in range(1, p)) for v in range(1, N)})
    return [(sum(1 << v for v in S), r) for S, r in seen.items()], reps


def graphic_flats(nv, K):
    edges = list(itertools.combinations(range(nv), 2))

    def partitions(s):
        if not s:
            yield []; return
        first, rest = s[0], s[1:]
        for p in partitions(rest):
            for i in range(len(p)):
                yield p[:i] + [[first] + p[i]] + p[i + 1:]
            yield [[first]] + p
    flats = []
    for P in partitions(list(range(nv))):
        r = nv - len(P)
        if r > K:
            continue
        blk = {v: i for i, b in enumerate(P) for v in b}
        flats.append((sum(1 << ei for ei, (a, b) in enumerate(edges) if blk[a] == blk[b]), r))
    return flats, list(range(len(edges)))


class Geometry:
    def __init__(self, flats, elems):
        self.mask = [m for m, r in flats]; self.rank = np.array([r for m, r in flats]); self.elems = elems
        idx = {m: i for i, m in enumerate(self.mask)}
        n = len(flats)
        self.inter = np.array([[flats[idx[self.mask[i] & self.mask[j]]][1] for j in range(n)] for i in range(n)])


def layer_dist(geo, k, closure=True):
    idx = np.where(geo.rank == k)[0]
    D = (geo.rank[idx][None, :] - geo.inter[np.ix_(idx, idx)]).astype(np.float64)
    if closure:
        for m in range(len(idx)):
            D = np.minimum(D, D[:, m:m + 1] + D[m:m + 1, :])
    return idx, D


def setup(geo, ks, cs, closure=True, chain_closure_max=1500):
    layers = [layer_dist(geo, k, closure) for k in ks]
    chains = []

    def ext(prefix, level):
        if level == len(ks):
            chains.append(tuple(prefix)); return
        for g in layers[level][0]:
            if not prefix or (geo.mask[prefix[-1]] & ~geo.mask[g]) == 0:
                ext(prefix + [g], level + 1)
    ext([], 0)
    C = np.zeros((len(chains), len(chains)))
    for L, ((idx, D), c) in enumerate(zip(layers, cs)):
        pos = {g: a for a, g in enumerate(idx)}
        a = np.array([pos[ch[L]] for ch in chains]); C += c * D[np.ix_(a, a)]
    if closure and len(chains) <= chain_closure_max:
        for m in range(len(chains)):
            C = np.minimum(C, C[:, m:m + 1] + C[m:m + 1, :])
    E = max(geo.elems) + 1
    ok = np.array([[(geo.mask[ch[0]] >> e) & 1 for e in range(E)] for ch in chains], dtype=bool)
    lok = [np.array([[(geo.mask[g] >> e) & 1 for e in range(E)] for g in idx], dtype=bool) for idx, D in layers]
    return dict(chains=chains, C=C, ok=ok, layers=layers, lok=lok, ks=ks, cs=cs)


def dp(C, ok, seq, init):
    V = np.full(C.shape[0], float(init)); V[~ok[:, seq[0]]] = np.inf
    for e in seq[1:]:
        V = (V[:, None] + C).min(0); V[~ok[:, e]] = np.inf
    return V.min()


def costs(S, seq):
    nest = dp(S['C'], S['ok'], seq, sum(c * k for k, c in zip(S['ks'], S['cs'])))
    single = [dp(D, ok, seq, k) for (idx, D), ok, k in zip(S['layers'], S['lok'], S['ks'])]
    return nest, single, nest - sum(c * s for c, s in zip(S['cs'], single))


def hill(geo, S, length, restarts, steps, seed):
    rng = random.Random(seed); best = (-1.0, None)
    for _ in range(restarts):
        seq = [rng.choice(geo.elems) for _ in range(length)]; g = costs(S, seq)[2]
        for _ in range(steps):
            s2 = list(seq); s2[rng.randrange(length)] = rng.choice(geo.elems)
            g2 = costs(S, s2)[2]
            if g2 >= g:
                seq, g = s2, g2
        if g > best[0]:
            best = (g, seq)
    return best
