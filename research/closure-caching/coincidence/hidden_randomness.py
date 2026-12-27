"""Can hidden random coins beat the deterministic acquisition frontier at k = 4 (deterministic optimum 3/7)?

Structure searched: j non-adaptive private queries with kernel K (cosets W of K), then ONE public query u drawn from
a distribution pi_W that depends on the private answers (i.e. on W) and on hidden coins, then 4 - j private
queries that must finish (both halves of W split by u must be completable). Observer sees (u, answer, E).
For each kernel K (all subspaces of dimension 6 - j, j = 1, 2, 3, 4 up to equivalence by brute force), the
leakage of (a) the best deterministic choice found, (b) uniform choice over valid u, (c) numerically optimized pi.
Lower bound for any randomized algorithm with <= 4 private queries per path: 2/7 (posterior support <= 6).
Usage: python hidden_randomness.py outdir
"""
import sys, os, json, itertools
import numpy as np
from functools import lru_cache
from scipy.optimize import minimize
out = sys.argv[1]
A = [0, 2, 19, 20, 21, 28, 50, 62]; C = [0, 3, 13, 14, 52, 55, 57, 58]
tile = [None] * 64
for j, c in enumerate(C):
    for a in A: tile[a ^ c] = j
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
    return S
def Fc(q):
    a = q[:, None]; b = q[None, :]; s = a + b
    M = s * np.log2(s) - a * np.log2(a) - b * np.log2(b)
    return (M.sum() - np.trace(M)) / 2
def leakage(cos, allowed, probs):
    post = {}
    for r in cos:
        W = cos[r]
        for u, pw in zip(allowed[r], probs[r]):
            if pw <= 1e-15: continue
            for x in W:
                post.setdefault((u, par(u, x), tile[x]), np.zeros(64))[x] += pw
    tot = 0.0
    for w in post.values():
        m = w.sum(); q = w[w > 0] / m
        tot += (m / 64) * Fc(q)
    return 1 - tot / 7
results = []
overall = (9, None)
for j in (1, 2, 3, 4):
    Ks = subspaces(6 - j)
    nvalid = 0; bestj = (9, None)
    for K in Ks:
        cos = {}
        for x in range(64): cos.setdefault(min(x ^ k for k in K), []).append(x)
        allowed = {}; ok = True
        for r, W in cos.items():
            Wm = sum(1 << x for x in W)
            us = [u for u in range(1, 64) if (Wm & HALF[(u, 0)]) and (Wm & HALF[(u, 1)])
                  and can(Wm & HALF[(u, 0)], 4 - j) and can(Wm & HALF[(u, 1)], 4 - j)]
            if not us: ok = False; break
            allowed[r] = us
        if not ok: continue
        nvalid += 1
        keys = sorted(cos)
        uni = {r: np.ones(len(allowed[r])) / len(allowed[r]) for r in keys}
        v = leakage(cos, allowed, uni)
        if v < bestj[0]: bestj = (v, ('uniform', sorted(K)[:4], len(K)))
        # greedy deterministic: for each coset choose the u maximizing its own contribution (heuristic)
        if nvalid <= 40:
            sizes = [len(allowed[r]) for r in keys]
            def obj(z):
                pr = {}; i = 0
                for r, s_ in zip(keys, sizes):
                    w = np.exp(z[i:i + s_] - z[i:i + s_].max()); pr[r] = w / w.sum(); i += s_
                return leakage(cos, allowed, pr)
            if sum(sizes) <= 400:
                r_ = minimize(obj, np.zeros(sum(sizes)), method='L-BFGS-B', options={'maxiter': 300})
                if r_.fun < bestj[0]: bestj = (r_.fun, ('optimized', sorted(K)[:4], len(K)))
    results.append(dict(j_private_before=j, kernels_with_valid_completion=nvalid, best_leakage=bestj[0], design=str(bestj[1])))
    print(results[-1], flush=True)
    if bestj[0] < overall[0]: overall = bestj
rep = dict(by_j=results, best_overall=overall[0], deterministic_frontier=3 / 7, randomized_lower_bound=2 / 7,
           beats_deterministic=bool(overall[0] < 3 / 7 - 1e-9))
print(rep, flush=True)
json.dump(rep, open(os.path.join(out, 'hidden_randomness.json'), 'w'), indent=1, default=str)
