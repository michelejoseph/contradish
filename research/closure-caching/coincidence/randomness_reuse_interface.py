"""Three follow-up questions on the circuit acquisition problem.

1. Randomness needed at k = 4 inside the family of hidden_randomness_exact.py (2 private non-adaptive queries, one
   public parity drawn from a coset-dependent law, 2 private queries finish): every vertex of every feasible design
   polytope, its coin entropy H(coin | X) (averaged over cosets) and its support sizes; the minimum over the family.
2. Reuse of one hidden coin across two blocks, for the observer of INVARIANT.md (holds the other block and both
   public transcripts): exact leakage of block 1 when both blocks run the k = 4 design with the same coin.
3. Interface change to coordinate (bit) queries: the bit-query decision-tree depth of the tile label, and the best
   public-first deterministic frontier with bit queries (j public bit queries, then k private bit queries).
Usage: python randomness_reuse_interface.py outdir
"""
import sys, os, json, itertools, math
from fractions import Fraction
from functools import lru_cache
import numpy as np
out = sys.argv[1]
A = [0, 2, 19, 20, 21, 28, 50, 62]; C = [0, 3, 13, 14, 52, 55, 57, 58]
tile = [None] * 64
for t, c in enumerate(C):
    for a in A: tile[a ^ c] = t
def par(u, x): return bin(u & x).count('1') & 1
HALF = {(u, b): sum(1 << x for x in range(64) if par(u, x) == b) for u in range(1, 64) for b in (0, 1)}
def mono(W): return len({tile[x] for x in range(64) if W >> x & 1}) <= 1
@lru_cache(maxsize=None)
def can(W, r, bits=False):
    if mono(W): return True
    if r == 0: return False
    for u in ((1, 2, 4, 8, 16, 32) if bits else range(1, 64)):
        W0 = W & HALF[(u, 0)]; W1 = W & HALF[(u, 1)]
        if W0 and W1 and can(W0, r - 1, bits) and can(W1, r - 1, bits): return True
    return False
def subspaces(d):
    S = {frozenset([0])}
    for _ in range(d): S = {frozenset(W | {w ^ v for w in W}) for W in S for v in range(64) if v not in W}
    return sorted(S, key=sorted)
def six_side(u, x): return sum(1 for y in range(64) if tile[y] == tile[x] and par(u, y) == par(u, x)) == 6
rep = {}
# ---------- 1. vertices of the design polytopes at k = 4
fam = []
for K in subspaces(4):
    cos = {}
    for x in range(64): cos.setdefault(min(x ^ k for k in K), []).append(x)
    keys = sorted(cos); rof = {x: min(x ^ k for k in K) for x in range(64)}
    adm = {}
    for r_ in keys:
        W = cos[r_]; Wm = sum(1 << x for x in W)
        for u in range(1, 64):
            if all(six_side(u, x) for x in W) and can(Wm & HALF[(u, 0)], 2) and can(Wm & HALF[(u, 1)], 2): adm[(r_, u)] = True
    if any(not any((r_, u) in adm for u in range(1, 64)) for r_ in keys): continue
    comps = []
    for u in range(1, 64):
        parent = {r_: r_ for r_ in keys}
        def f(a):
            while parent[a] != a: a = parent[a]
            return a
        cells = {}
        for x in range(64):
            if six_side(u, x): cells.setdefault((tile[x], par(u, x)), []).append(x)
        for pts in cells.values():
            rs = sorted({rof[x] for x in pts})
            for a in rs[1:]: parent[f(a)] = f(rs[0])
        groups = {}
        for r_ in keys: groups.setdefault(f(r_), []).append(r_)
        for g in groups.values():
            if all((r_, u) in adm for r_ in g): comps.append((u, tuple(g)))
    if not comps: continue
    M = np.array([[1 if r_ in g else 0 for (u, g) in comps] for r_ in keys], float)
    verts = []
    nC = len(comps)
    for size in range(1, min(nC, len(keys)) + 1):
        for S in itertools.combinations(range(nC), size):
            sub = M[:, S]
            if np.linalg.matrix_rank(sub) < size: continue
            sol, res, rk, _ = np.linalg.lstsq(sub, np.ones(len(keys)), rcond=None)
            if np.allclose(sub @ sol, 1) and (sol > 1e-9).all():
                v = np.zeros(nC); v[list(S)] = sol
                # coin entropy per coset
                Hs = []; sup = []
                for i, r_ in enumerate(keys):
                    ws = [v[c] for c in range(nC) if M[i, c] and v[c] > 1e-12]
                    Hs.append(-sum(w * math.log2(w) for w in ws)); sup.append(len(ws))
                verts.append(dict(H_avg=float(np.mean(Hs)), supports=sup, weights=sorted({round(float(w), 6) for w in v if w > 1e-12})))
    if verts: fam.append(dict(kernel=sorted(K)[:6], n_components=nC, vertices=verts))
allv = [v for k_ in fam for v in k_['vertices']]
rep['k4_family_randomness'] = dict(feasible_kernels=len(fam), vertices=len(allv),
                                   min_H_avg=min(v['H_avg'] for v in allv) if allv else None,
                                   support_patterns=sorted({tuple(v['supports']) for v in allv}),
                                   weight_sets=sorted({tuple(v['weights']) for v in allv}))
print('1', rep['k4_family_randomness'], flush=True)
# ---------- 2. shared coin across two blocks (the design from hidden_randomness_exact.json)
R = json.load(open(os.path.join(os.path.dirname(out.rstrip('/')), 'acquisition', 'hidden_randomness_exact.json')))['4']
K = set(R['kernel']); opts = {}
for e in R['design']: opts.setdefault(e['coset_rep'], []).append(e['public_basis'][0])
for r_ in opts: opts[r_] = sorted(opts[r_])
rof = lambda x: min(x ^ k for k in K)
def h2(p): return 0.0 if p in (0, 1) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
def block1_leak(shared):
    tot = 0.0; cnt = 0
    for x2 in range(64):
        def like(x1):
            L = {}
            for c1 in range(3):
                for c2 in (range(3) if not shared else [c1]):
                    p = Fraction(1, 3) * (Fraction(1, 3) if not shared else 1)
                    u1 = opts[rof(x1)][c1]; u2 = opts[rof(x2)][c2]
                    tau = (u1, par(u1, x1), tile[x1], u2, par(u2, x2), tile[x2])
                    L[tau] = L.get(tau, 0) + p
            return L
        for T in range(8):
            pts = [x for x in range(64) if tile[x] == T]
            Ls = {x: like(x) for x in pts}
            for a, b in itertools.combinations(pts, 2):
                s = 0.0
                for tau in set(Ls[a]) | set(Ls[b]):
                    pa, pb = Ls[a].get(tau, 0), Ls[b].get(tau, 0)
                    if pa and pb: s += float(pa + pb) / 2 * h2(float(pa / (pa + pb)))
                tot += 1 - s; cnt += 1
    return tot / cnt
rep['coin_reuse'] = dict(fresh_coins_block1_leakage=block1_leak(False), shared_coin_block1_leakage=block1_leak(True),
                         deterministic_frontier=3 / 7, randomized_frontier=2 / 7)
print('2', rep['coin_reuse'], flush=True)
# ---------- 3. bit-query interface
FULL = (1 << 64) - 1
@lru_cache(maxsize=None)
def depth_bits(W):
    if mono(W): return 0
    best = 99
    for u in (1, 2, 4, 8, 16, 32):
        W0 = W & HALF[(u, 0)]; W1 = W & HALF[(u, 1)]
        if W0 and W1: best = min(best, 1 + max(depth_bits(W0), depth_bits(W1)))
    return best
def score(W):
    s = 0
    for T in range(8):
        z = sum(1 for x in range(64) if W >> x & 1 and tile[x] == T); s += z * (z - 1)
    return s
@lru_cache(maxsize=None)
def best_public_bits(W, j, k):
    if j == 0: return score(W) if can(W, k, True) else -10 ** 9
    best = -10 ** 9
    for u in (1, 2, 4, 8, 16, 32):
        W0 = W & HALF[(u, 0)]; W1 = W & HALF[(u, 1)]
        if not (W0 and W1): continue
        best = max(best, best_public_bits(W0, j - 1, k) + best_public_bits(W1, j - 1, k))
    return best
D_bits = depth_bits(FULL)
front = {}
for k in range(0, 7):
    vals = [best_public_bits(FULL, j, k) for j in range(0, 7)]
    s = max(vals)
    front[k] = None if s < 0 else f'{448 - s}/448'
rep['bit_queries'] = dict(decision_tree_depth=D_bits, public_first_frontier=front,
                          parity_frontier_deterministic='6/7 6/7 4/7 4/7 3/7 0', note='bit-query leaves are subcubes, hence flats: Theorem B lower bound applies')
print('3', rep['bit_queries'], flush=True)
json.dump(rep, open(os.path.join(out, 'randomness_reuse_interface.json'), 'w'), indent=1, default=str)
