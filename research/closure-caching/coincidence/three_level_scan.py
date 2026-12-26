"""Exhaustive scan of the size-only inequality (*) S(p) <= 16 + (112/3) R8(p) over three-level distributions.

Reduction (proved in CONFIDENTIALITY_AUDIT.md, section 3): at a maximizer of Phi = S - (112/3) R8 - 16 on the
simplex, restricted to its support face, every uncapped coordinate solves Psi(u) = mu with Psi decreasing then
increasing, and every capped coordinate solves G(u) = mu with G strictly decreasing. So a maximizer takes at most
three distinct positive values. Distribution: m1 points at a1 >= m2 points at a2 >= m3 points at a3 > 0,
m1 + m2 + m3 <= 64. For each multiplicity triple, Phi is scanned on a grid of the 2-simplex of masses
(w1, w2, w3) = (m1 a1, m2 a2, m3 a3), keeping the value order, then the best cells are refined by Nelder-Mead.
Usage: python three_level_scan.py outdir
"""
import sys, os, json, math, itertools
import numpy as np
from scipy.optimize import minimize
out = sys.argv[1]
C = 112 / 3
def f(a, b):
    s = a + b
    return s * np.log2(s) - a * np.log2(a) - b * np.log2(b)
def phi_levels(m, a):
    """m: multiplicities (k,), a: values (k, G) arrays; returns Phi (G,)."""
    k = len(m)
    S = np.zeros(a.shape[1])
    for i in range(k):
        for j in range(k):
            S += m[i] * m[j] * f(a[i], a[j])
    # water filling with levels: cap the top t levels (t = 0..k), q = c a on the rest, sum q = 8
    R = np.full(a.shape[1], np.nan)
    N = sum(m)
    if N <= 8: return S - 16
    for t in range(k + 1):
        capped = sum(m[:t])
        if capped >= 8: break
        rest = sum(m[i] * a[i] for i in range(t, k))
        c = (8 - capped) / rest
        ok = np.ones(a.shape[1], bool)
        if t < k: ok &= a[t] * c <= 1 + 1e-12
        if t > 0: ok &= a[t - 1] * c >= 1 - 1e-12
        val = -sum(m[i] * a[i] * np.log2(np.minimum(1, a[i] * c)) for i in range(t, k))
        R = np.where(np.isnan(R) & ok, val, R)
    return S - C * R - 16
G = 48
u = np.linspace(0, 1, G + 1)[1:-1]
W1, W2 = np.meshgrid(u, u, indexing='ij'); W1 = W1.ravel(); W2 = W2.ravel()
mask = W1 + W2 < 1; W1 = W1[mask]; W2 = W2[mask]; W3 = 1 - W1 - W2
best = []
count = 0
for k in (1, 2, 3):
    for m in itertools.product(range(1, 65), repeat=k):
        if sum(m) > 64: continue
        count += 1
        if k == 1:
            a = np.array([[1 / m[0]]]); v = phi_levels(list(m), a)
            best.append((float(v[0]), m, (1 / m[0],))); continue
        if k == 2:
            w = np.linspace(0, 1, 2001)[1:-1]; a = np.vstack([w / m[0], (1 - w) / m[1]])
        else:
            a = np.vstack([W1 / m[0], W2 / m[1], W3 / m[2]])
        keep = np.all(a[:-1] >= a[1:], axis=0)
        if not keep.any(): continue
        a = a[:, keep]
        v = phi_levels(list(m), a)
        j = int(np.nanargmax(v))
        best.append((float(v[j]), m, tuple(float(x) for x in a[:, j])))
best.sort(key=lambda t: -t[0])
# refine the top 60 by Nelder-Mead on the masses
refined = []
for val, m, a0 in best[:60]:
    k = len(m)
    if k == 1: refined.append((val, m, a0)); continue
    w0 = np.array([m[i] * a0[i] for i in range(k)])
    def neg(z):
        w = np.exp(z); w = w / w.sum(); a = (w / np.array(m))[:, None]
        if np.any(a[:-1, 0] < a[1:, 0]): return 1e9
        return -float(phi_levels(list(m), a)[0])
    r = minimize(neg, np.log(w0), method='Nelder-Mead', options={'xatol': 1e-12, 'fatol': 1e-14, 'maxiter': 20000})
    w = np.exp(r.x); w /= w.sum()
    refined.append((-r.fun, m, tuple(float(x) for x in w / np.array(m))))
refined.sort(key=lambda t: -t[0])
rep = dict(triples_scanned=count, top_grid=[(round(v, 9), m, [round(x, 6) for x in a]) for v, m, a in best[:10]],
           top_refined=[(round(v, 12), m, [round(x, 8) for x in a]) for v, m, a in refined[:10]],
           max_refined=refined[0][0])
for k, v in rep.items(): print(k, ':', v, flush=True)
json.dump(rep, open(os.path.join(out, 'three_level_scan.json'), 'w'), indent=1, default=str)
