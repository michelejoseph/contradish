"""Global optimum of hidden-randomness leakage at k = 3 and k = 1 within the private-first family.

Family: j non-adaptive private queries (kernel K, coset W), then a (5-k)-dimensional public subspace P drawn with
hidden coins from pi_W over the P whose cells of W can each be finished by k-j private queries, then completion.
Leakage = mean over the 224 within-tile pairs {a,b} of I_ab = 1 - sum_{P: a,b in one cell} f(pa, pb)/2 with
pa = pi_{W(a)}(P), f(a,b) = (a+b) log2(a+b) - a log2 a - b log2 b. The channel x -> transcript is linear in pi and
mutual information is convex in the channel, so this is a convex program: a local optimum is global within the
kernel. Optimized with exact gradients (softmax parametrization, L-BFGS-B).
Kernels: all for j <= 2; for k = 3, j = 3 a fixed random sample of 150 (seed 0), reported as a sample.
Usage: python hidden_randomness_convex.py outdir
"""
import sys, os, json, random
import numpy as np
from functools import lru_cache
from scipy.optimize import minimize
out = sys.argv[1]
A = [0, 2, 19, 20, 21, 28, 50, 62]; C = [0, 3, 13, 14, 52, 55, 57, 58]
tile = [None] * 64
for t, c in enumerate(C):
    for a in A: tile[a ^ c] = t
def par(u, x): return bin(u & x).count('1') & 1
HALF = {(u, b): sum(1 << x for x in range(64) if par(u, x) == b) for u in range(1, 64) for b in (0, 1)}
def mono(W): return len({tile[x] for x in range(64) if W >> x & 1}) <= 1
@lru_cache(maxsize=None)
def can(W, r):
    if mono(W): return True
    if r == 0: return False
    for u in range(1, 64):
        W0 = W & HALF[(u, 0)]; W1 = W & HALF[(u, 1)]
        if W0 and W1 and can(W0, r - 1) and can(W1, r - 1): return True
    return False
def subspaces(d):
    S = {frozenset([0])}
    for _ in range(d): S = {frozenset(W | {w ^ v for w in W}) for W in S for v in range(64) if v not in W}
    return sorted(S, key=sorted)
def basis(S):
    B = []; span = {0}
    for v in sorted(S):
        if v not in span: B.append(v); span |= {s ^ v for s in span}
    return tuple(B)
pairs = [(a, b) for a in range(64) for b in range(a + 1, 64) if tile[a] == tile[b]]
assert len(pairs) == 224
def solve(k, K, PB):
    j = 6 - len(basis(K)) if len(K) > 1 else 6
    cos_of = [min(x ^ kk for kk in K) for x in range(64)]
    keys = sorted(set(cos_of)); ci = {r: i for i, r in enumerate(keys)}
    # admissible (coset, P)
    adm = np.zeros((len(keys), len(PB)), bool)
    for r in keys:
        W = [x for x in range(64) if cos_of[x] == r]
        for pi_, B in enumerate(PB):
            cells = {}
            for x in W: c = tuple(par(u, x) for u in B); cells[c] = cells.get(c, 0) | (1 << x)
            adm[ci[r], pi_] = all(can(m, k - j) for m in cells.values())
    if not adm.any(axis=1).all(): return None
    cols = np.where(adm.any(axis=0))[0]; adm = adm[:, cols]; PBc = [PB[c] for c in cols]
    same = np.array([[all(par(u, a) == par(u, b) for u in B) for B in PBc] for a, b in pairs])  # (224, nP)
    ra = np.array([ci[cos_of[a]] for a, b in pairs]); rb = np.array([ci[cos_of[b]] for a, b in pairs])
    def unpack(z):
        Z = np.full(adm.shape, -np.inf); Z[adm] = z
        Z = Z - Z.max(axis=1, keepdims=True); E = np.exp(Z); return E / E.sum(axis=1, keepdims=True)
    def obj(z):
        Pm = unpack(z); pa = Pm[ra]; pb = Pm[rb]; s = pa + pb
        with np.errstate(divide='ignore', invalid='ignore'):
            fa = np.where(pa > 0, pa * np.log2(np.where(pa > 0, pa, 1)), 0); fb = np.where(pb > 0, pb * np.log2(np.where(pb > 0, pb, 1)), 0)
            fs = np.where(s > 0, s * np.log2(np.where(s > 0, s, 1)), 0)
            f = (fs - fa - fb) * same
            da = np.where((pa > 0) & same, np.log2(np.where(pa > 0, s / np.where(pa > 0, pa, 1), 1)), 0)
            db = np.where((pb > 0) & same, np.log2(np.where(pb > 0, s / np.where(pb > 0, pb, 1), 1)), 0)
        L = 1 - f.sum() / 2 / 224
        G = np.zeros(adm.shape)
        np.add.at(G, ra, -da / 2 / 224); np.add.at(G, rb, -db / 2 / 224)
        # softmax chain rule per row
        gz = Pm * (G - (G * Pm).sum(axis=1, keepdims=True))
        return L, gz[adm]
    best = None
    for seed in range(2):
        z0 = np.random.default_rng(seed).normal(0, 0.1, adm.sum())
        r_ = minimize(obj, z0, jac=True, method='L-BFGS-B', options={'maxiter': 2000})
        if best is None or r_.fun < best: best = r_.fun
    return best
rep = {}
for k in (3, 1):
    p = 5 - k; PB = [basis(S) for S in subspaces(p)]
    det = {0: 6/7, 1: 6/7, 2: 4/7, 3: 4/7, 4: 3/7}[k]; lb = 1 - (k + 1) / 7
    byj = []
    for j in range(0, k + 1):
        Ks = subspaces(6 - j)
        sampled = False
        if len(Ks) > 700: Ks = random.Random(0).sample(Ks, 150); sampled = True
        best = (9, None); n = 0
        for K in Ks:
            v = solve(k, K, PB)
            if v is None: continue
            n += 1
            if v < best[0]: best = (v, sorted(K)[:6])
        byj.append(dict(j=j, kernels=len(Ks), sampled=sampled, valid=n, best=best[0], kernel_prefix=best[1]))
        print(k, byj[-1], flush=True)
    rep[str(k)] = dict(by_j=byj, deterministic=det, lower_bound=lb, best=min(b['best'] for b in byj))
    print(rep[str(k)], flush=True)
json.dump(rep, open(os.path.join(out, 'hidden_randomness_convex.json'), 'w'), indent=1, default=str)
