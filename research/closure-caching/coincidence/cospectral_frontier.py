"""Falsification test: do spectral data determine the recovery-confidentiality frontier?

Two strongly regular graphs with identical parameters (16, 6, 2, 2) and identical spectra {6, 2^6, (-2)^9}:
the 4x4 rook graph (Cayley graph of Z4 x Z4 with connection set {(a,0),(0,b): a, b != 0}) and the Shrikhande graph
(Cayley graph of Z4 x Z4 with {+-(1,0), +-(0,1), +-(1,1)}). Same N = 16, degree 6, nonconstant eigenvalue 2, and the
same support cap s = 4 (feasible supports: all sets of at most 4 points).
With all memory public (h = 0), every posterior has support <= 4, so the memory-only leakage over the uniform prior
satisfies ell >= 1 - max_{|supp p| <= 4} F_G(p) / Delta, and a tiling of the vertex set by 4-cliques attains this.
The spectral bound F_G <= lambda + (Delta - lambda)(1 + F_C)/N with F_C <= 3 gives the same intercept for both.
Computed here: max F_G over all 1,820 four-point supports (concave maximization on each), for both graphs.
Usage: python cospectral_frontier.py outdir
"""
import sys, os, json, itertools
import numpy as np
from scipy.optimize import minimize
out = sys.argv[1]
pts = [(i, j) for i in range(4) for j in range(4)]
idx = {p: k for k, p in enumerate(pts)}
def cayley(conn):
    Adj = np.zeros((16, 16), int)
    for (a, b) in pts:
        for (c, d) in conn:
            Adj[idx[(a, b)], idx[((a + c) % 4, (b + d) % 4)]] = 1
    return Adj
rook = cayley([(a, 0) for a in (1, 2, 3)] + [(0, b) for b in (1, 2, 3)])
shri = cayley([(1, 0), (3, 0), (0, 1), (0, 3), (1, 1), (3, 3)])
def f(a, b):
    s = a + b
    return 0.0 if a <= 0 or b <= 0 else s * np.log2(s) - a * np.log2(a) - b * np.log2(b)
def best_on(Adj, U):
    E = [(i, j) for i, j in itertools.combinations(U, 2) if Adj[i, j]]
    if not E: return 0.0
    k = len(U)
    def neg(z):
        w = np.exp(z - z.max()); p = dict(zip(U, w / w.sum()))
        return -sum(f(p[i], p[j]) for i, j in E)
    best = 0.0
    for z0 in [np.zeros(k)] + [np.random.default_rng(s).normal(0, 1, k) for s in range(4)]:
        r = minimize(neg, z0, method='Nelder-Mead', options={'xatol': 1e-10, 'fatol': 1e-12, 'maxiter': 4000})
        best = max(best, -r.fun)
    return best
rep = {}
for name, Adj in (('rook 4x4', rook), ('Shrikhande', shri)):
    ev = np.round(np.linalg.eigvalsh(Adj)).astype(int)
    lam = {int(sum(Adj[i] * Adj[j])) for i in range(16) for j in range(16) if i != j and Adj[i, j]}
    mu = {int(sum(Adj[i] * Adj[j])) for i in range(16) for j in range(16) if i != j and not Adj[i, j]}
    clique4 = sum(1 for U in itertools.combinations(range(16), 4) if all(Adj[i, j] for i, j in itertools.combinations(U, 2)))
    best = max(best_on(Adj, list(U)) for U in itertools.combinations(range(16), 4))
    rep[name] = dict(spectrum=sorted(collections.Counter(ev).items()) if False else sorted({int(e): int((ev == e).sum()) for e in set(ev)}.items()),
                     srg_lambda=sorted(lam), srg_mu=sorted(mu), four_cliques=clique4,
                     max_FG_support4=round(best, 6), h0_leakage_lower_bound=round(1 - best / 6, 6))
    print(name, rep[name], flush=True)
json.dump(rep, open(os.path.join(out, 'cospectral_frontier.json'), 'w'), indent=1)
