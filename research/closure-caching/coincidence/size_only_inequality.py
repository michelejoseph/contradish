"""Spectral reduction of the sharp conjecture, and a search on the size-only inequality it reduces to.

Cay(F_2^6, D) has spectrum {28^1, 4^28, (-4)^35} (sharp_inequality_probe.py). With
f(a,b) = (1/ln 2) int_0^inf phi_t(a) phi_t(b) dt, phi_t(a) = (1 - e^{-ta})/t, and Parseval,
    F_G(p) = (1/(2 ln 2)) int phi^T Adj phi dt <= (1/(2 ln 2)) int [4 |phi|^2 + (24/64)(sum phi)^2] dt
           = 4 + (3/16) S(p),   S(p) = sum over ordered pairs (x, y), x = y included, of f(p_x, p_y).
(Uses f(a, a) = 2a and sum p = 1.) Hence F_G <= 7 + 7 R8 follows from
    (*)  S(p) <= 16 + (112/3) R8(p)     for every probability vector p on 64 points,
which depends only on the multiset of values. Both endpoints are tight: p uniform on 8 points (S = 16, R8 = 0) and
p uniform on 64 points (S = 128, R8 = 3).
This script: (1) checks the spectral bound F_G <= 4 + (3/16) S on random p; (2) maximizes
S(p) - (112/3) R8(p) - 16 by multistart local search and records the best value found.
Usage: python size_only_inequality.py outdir
"""
import sys, os, json, math, itertools
import numpy as np
from scipy.optimize import minimize
out = sys.argv[1]
A = [0, 2, 19, 20, 21, 28, 50, 62]
D = sorted({a ^ b for a, b in itertools.combinations(A, 2)})
LN2 = math.log(2)

def f_mat(p):
    a = p[:, None]; b = p[None, :]; s = a + b
    with np.errstate(divide='ignore', invalid='ignore'):
        v = s * np.log2(np.where(s > 0, s, 1)) - a * np.log2(np.where(a > 0, a, 1)) - b * np.log2(np.where(b > 0, b, 1))
    return v
def S(p): return float(f_mat(p).sum())
X = np.arange(64)
def FG(p):
    M = f_mat(p)
    return float(sum(M[X, X ^ d].sum() for d in D) / 2)
def R8(p):
    ps = np.sort(p[p > 0])[::-1]
    n = len(ps)
    if n <= 8: return 0.0
    suffix = np.cumsum(ps[::-1])[::-1]
    for k in range(0, 8):
        c = (8 - k) / suffix[k]
        if ps[k] * c <= 1 + 1e-15:
            q = np.concatenate([np.ones(k), ps[k:] * c])
            return float(-np.sum(ps * np.log2(np.minimum(q, 1))))
    return 0.0
rng = np.random.default_rng(7)
rep = {}
# (1) spectral bound check
worst = -1e9
for _ in range(300):
    k = rng.integers(2, 65)
    p = np.zeros(64); idx = rng.choice(64, k, replace=False); p[idx] = rng.dirichlet(np.ones(k) * rng.uniform(0.1, 3))
    worst = max(worst, FG(p) - (4 + 3 * S(p) / 16))
rep['max_FG_minus_spectral_bound_random'] = worst
# (2) maximize Phi = S - 112/3 R8 - 16
def phi_of_logits(z, n):
    p = np.zeros(64); w = np.exp(z - z.max()); p[:n] = w / w.sum()
    return S(p) - 112 / 3 * R8(p) - 16, p
best = (-1e9, None)
for trial in range(600):
    n = int(rng.integers(2, 65))
    z0 = rng.normal(0, rng.uniform(0.1, 3), n)
    obj = lambda z: -phi_of_logits(z, n)[0]
    r = minimize(obj, z0, method='Nelder-Mead' if n <= 12 else 'L-BFGS-B', options={'maxiter': 4000})
    val, p = phi_of_logits(r.x, n)
    if val > best[0]: best = (val, np.sort(p)[::-1])
rep['max_Phi_found'] = best[0]
bp = best[1]
rep['argmax_support'] = int((bp > 1e-9).sum())
rep['argmax_top_values'] = [round(float(v), 6) for v in bp[:12]]
# structured families: two-level distributions (m points at value a, rest of a k-support uniform)
fam_best = (-1e9, None)
for k in range(2, 65):
    for m in range(1, k):
        for a in np.linspace(0, 1 / m, 201)[1:-1]:
            rest = (1 - m * a) / (k - m)
            if rest < 0: continue
            p = np.zeros(64); p[:m] = a; p[m:k] = rest
            v = S(p) - 112 / 3 * R8(p) - 16
            if v > fam_best[0]: fam_best = (v, (k, m, float(a)))
rep['two_level_family_max_Phi'] = fam_best[0]
rep['two_level_family_argmax_k_m_a'] = fam_best[1]
for k, v in rep.items(): print(k, ':', v, flush=True)
json.dump(rep, open(os.path.join(out, 'size_only_inequality.json'), 'w'), indent=1, default=float)
