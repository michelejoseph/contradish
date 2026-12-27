"""Independent numerical test of the complete-graph list-entropy inequality (ChatGPT track, cai_sharp_tensorization):
    F_C(p) <= s - 1 + C(N, s) R_s(p),   C(N, s) = max_{0<=l<s} [ l + (N - s) / log2((N - l)/(s - l)) ],
written from the statement only (no code shared with the archive). For many (N, s), maximize
    F_C(p) - (s - 1) - C(N, s) R_s(p)
by multistart local search and report the largest value; also the best slope found, sup (F_C - (s-1)) / R_s, against
C(N, s) and the uniform slope (N - s)/log2(N/s). Checks the 3-point witness p = (22, 9, 9)/40 for N=3, s=2.
Usage: python list_entropy_check.py outdir
"""
import sys, os, json, math
import numpy as np
from scipy.optimize import minimize
out = sys.argv[1]
def g(x): return np.where(x > 0, x * np.log2(np.where(x > 0, x, 1)), 0.0)
def FC(p):
    a = p[:, None]; b = p[None, :]
    M = g(a + b) - g(a) - g(b)
    return float((M.sum() - np.trace(M)) / 2)
def Rs(p, s):
    ps = np.sort(p[p > 0])[::-1]
    if len(ps) <= s: return 0.0
    suf = np.cumsum(ps[::-1])[::-1]
    for l in range(s):
        c = suf[l] / (s - l)
        if ps[l] <= c + 1e-15 and (l == 0 or ps[l - 1] >= c - 1e-15):
            return float(np.sum(ps[l:] * np.log2(c / ps[l:])))
    raise RuntimeError
def Ccoef(N, s): return max(l + (N - s) / math.log2((N - l) / (s - l)) for l in range(s))
rng = np.random.default_rng(3)
rows = []
for N, s in [(3, 1), (3, 2), (4, 2), (5, 2), (6, 3), (8, 2), (8, 4), (10, 3), (12, 4), (16, 4), (16, 8), (24, 6), (32, 8), (64, 8)]:
    C = Ccoef(N, s); best = -1e9; best_slope = 0.0
    def obj(z):
        w = np.exp(z - z.max()); p = w / w.sum()
        return -(FC(p) - (s - 1) - C * Rs(p, s))
    def slope(z):
        w = np.exp(z - z.max()); p = w / w.sum(); r = Rs(p, s)
        return -((FC(p) - (s - 1)) / r) if r > 1e-9 else 0.0
    for t in range(150 if N <= 16 else 60):
        n = int(rng.integers(2, N + 1))
        z0 = np.full(N, -40.0); z0[:n] = rng.normal(0, rng.uniform(0.05, 3), n)
        r1 = minimize(obj, z0, method='L-BFGS-B'); best = max(best, -r1.fun)
        r2 = minimize(slope, z0, method='Nelder-Mead' if N <= 6 else 'L-BFGS-B', options={'maxiter': 4000})
        best_slope = max(best_slope, -r2.fun)
    rows.append(dict(N=N, s=s, C=round(C, 6), uniform_slope=round((N - s) / math.log2(N / s), 6),
                     max_violation_found=best, best_slope_found=round(best_slope, 6)))
    print(rows[-1], flush=True)
p = np.array([22, 9, 9]) / 40
wit = dict(F_C=FC(p), R2=Rs(p, 2), ratio=(FC(p) - 1) / Rs(p, 2), uniform_slope=1 / math.log2(1.5), C32=Ccoef(3, 2))
print('witness', wit, flush=True)
json.dump(dict(rows=rows, witness=wit), open(os.path.join(out, 'list_entropy_check.json'), 'w'), indent=1)
