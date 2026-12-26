"""Test S(p) <= 16 * 2^{R8(p)} (which implies S <= 16 + (112/3) R8 on [0, 3] by convexity), by multistart search
over probability vectors on 64 points, and over n-point supports for n < 64 as the same functions.
Reuses the definitions of size_only_inequality.py (imported by path, its main part guarded).
Usage: python exp_form.py outdir
"""
import sys, os, json, math
import numpy as np
from scipy.optimize import minimize
out = sys.argv[1]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'size_only_inequality.py')).read()
head = src[:src.index('rng = np.random.default_rng(7)')]
g = {'__name__': 'lib'}; exec(compile(head, 'size_only_head', 'exec'), g)
S, R8 = g['S'], g['R8']
rng = np.random.default_rng(11)
def ratio(z, n):
    p = np.zeros(64); w = np.exp(z - z.max()); p[:n] = w / w.sum()
    return S(p) / (16 * 2 ** R8(p)), p
best = (0, None)
for trial in range(800):
    n = int(rng.integers(2, 65))
    z0 = rng.normal(0, rng.uniform(0.05, 4), n)
    if trial % 4 == 0: z0[:rng.integers(1, n)] += rng.uniform(1, 6)    # spiky starts
    r = minimize(lambda z: -ratio(z, n)[0], z0, method='L-BFGS-B', options={'maxiter': 3000})
    v, p = ratio(r.x, n)
    if v > best[0]: best = (v, np.sort(p)[::-1])
rep = dict(max_ratio_found=best[0], argmax_support=int((best[1] > 1e-9).sum()),
           argmax_top=[round(float(x), 6) for x in best[1][:10]])
# grid over two-level and three-level families
fam = 0
for k in range(2, 65):
    for m in range(1, k):
        for a in np.linspace(0, 1 / m, 101)[1:-1]:
            rest = (1 - m * a) / (k - m)
            if rest < 0: continue
            p = np.zeros(64); p[:m] = a; p[m:k] = rest
            fam = max(fam, S(p) / (16 * 2 ** R8(p)))
rep['two_level_max_ratio'] = fam
print(rep, flush=True)
json.dump(rep, open(os.path.join(out, 'exp_form.json'), 'w'), indent=1, default=float)
