"""Rigorous-in-floats upper bound on g_U(1/2) for K4 with size-2 recovery lists.
For any a, b with F(p) <= a + b R(p) for all p, g_U(h) <= a + b h (take expectations). Here a, b are fitted on a grid,
then a small margin is added and the inequality is checked on 200,000 random points and the grid.
Usage: python operational_certificate.py outdir"""
import sys, os, json, itertools, math
import numpy as np
sys.argv[0]
out = sys.argv[1]
def f(a, b):
    s = a + b
    if s == 0: return 0.0
    return s*math.log2(s) - (a*math.log2(a) if a > 0 else 0) - (b*math.log2(b) if b > 0 else 0)
def F(p): return sum(f(p[i], p[j]) for i, j in itertools.combinations(range(4), 2))
def R(p):
    p = np.asarray(p, float)
    if (p > 0).sum() <= 2: return 0.0
    lo, hi = 0.0, 1e9
    for _ in range(200):
        lam = (lo+hi)/2
        if np.minimum(1, lam*p).sum() > 2: hi = lam
        else: lo = lam
    a = np.minimum(1, lo*p); return float(-sum(pi*math.log2(ai) for pi, ai in zip(p, a) if pi > 0))
K = 40
grid = [np.array(c)/K for c in itertools.product(range(K+1), repeat=4) if sum(c) == K]
pts = [(F(p), R(p)) for p in grid]
best = None
for b in np.linspace(1.0, 3.0, 401):
    a = max(Fv - b*Rv for Fv, Rv in pts)
    if best is None or a + b/2 < best[0]: best = (a + b/2, a, b)
_, a, b = best; a += 0.01
rng = np.random.default_rng(7); worst = -9
for _ in range(200000):
    p = rng.dirichlet(np.ones(4)*rng.choice([0.05, 0.3, 1, 4, 20])); worst = max(worst, F(p) - a - b*R(p))
gw = max(Fv - a - b*Rv for Fv, Rv in pts)
rep = dict(a=a, b=b, bound_at_half=a + b/2, max_violation_random=worst, max_violation_grid=gw)
print(rep); json.dump(rep, open(os.path.join(out, 'operational_certificate.json'), 'w'), indent=1)
