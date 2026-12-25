"""Floating-point checks for THREE_WAY_TIE.md, independent of ../modular/dps.py.

Blocks are (q, k): a point is (2, 1); PG(k-1, q) is (q, k).
Run: python tie_checks.py   (needs numpy and scipy). Writes results/*.csv.
"""
import csv, itertools, os
import numpy as np
from scipy.linalg import expm

os.makedirs('results', exist_ok=True)
Tmax, N = 70.0, 28001
t = np.linspace(0, Tmax, N); dt = t[1] - t[0]


def simpson(y):
    return dt / 3 * (y[0] + y[-1] + 4 * y[1:-1:2].sum() + 2 * y[2:-1:2].sum())


def beta(q, s):
    return 1.0 if s == 1 else (q**s - 1) / ((q - 1) * q**(s - 1))


def stage_matrix(q, r):
    """Generator of the stage chain at residual r: start in stage r, exit from stage 1 (rate 1)."""
    b = [beta(q, s) for s in range(1, r + 1)]
    S = np.zeros((r, r))
    for s in range(r):
        S[s, s] = -b[s]
        if s > 0:
            S[s, s - 1] = b[s]
    return S, b


_cache = {}


def curves(q, r):
    """(density f, derivative f', distribution function G) of a block's finishing time."""
    if (q, r) in _cache:
        return _cache[(q, r)]
    if r == 0:
        out = (np.zeros(N), np.zeros(N), np.ones(N))
    else:
        S, _ = stage_matrix(q, r)
        E = expm(S * dt); p = np.zeros((N, r)); p[0, r - 1] = 1.0
        for i in range(1, N):
            p[i] = p[i - 1] @ E
        out = (p[:, 0].copy(), (p @ S)[:, 0], 1 - p.sum(1))
    _cache[(q, r)] = out
    return out


def analyse(blocks):
    """Relative values h and, for every transition, A_jb, the tie term and the direct cross statement."""
    n = len(blocks); k = [kk for _, kk in blocks]
    F = lambda x: [curves(blocks[d][0], x[d]) for d in range(n)]

    def prodG(c, skip):
        out = np.ones(N)
        for d in range(n):
            if d not in skip:
                out = out * c[d][2]
        return out

    def V(x):
        return simpson(1 - prodG(F(x), ())) - 1

    def Pvec(x):
        c = F(x)
        return np.array([simpson(c[b][0] * prodG(c, (b,))) for b in range(n)])

    r = np.zeros(n); P = np.zeros((n, n))
    for j in range(n):
        x = list(k); x[j] -= 1; r[j] = V(x); P[j] = Pvec(x)
    w, vl = np.linalg.eig(P.T)
    pi = np.real(vl[:, np.argmin(abs(w - 1))]); pi /= pi.sum(); g = pi @ r
    h = np.linalg.lstsq(np.vstack([np.eye(n) - P, np.eye(n)[0]]), np.append(r - g, 0), rcond=None)[0]
    u = np.array([1 / beta(q, kk) for q, kk in blocks])

    def wh(x, jj):
        c = F(x); s = simpson(c[jj][0] * prodG(c, (jj,)))
        for cc in range(n):
            if cc != jj:
                s += simpson(c[jj][0] * c[cc][0] * prodG(c, (jj, cc))) * (h[jj] - h[cc])
        return s

    rows = []
    for x in itertools.product(*[range(kk + 1) for kk in k]):
        x = list(x)
        if x == k or sum(x) < 2:
            continue
        c = F(x)
        for j in range(n):
            if x[j] < 1:
                continue
            for b in range(n):
                if b == j or x[b] < 1:
                    continue
                others = [d for d in range(n) if d not in (j, b) and x[d] >= 1]
                if not others:
                    continue
                H = prodG(c, (j, b)); dl = h[j] - h[b]
                A = simpson(c[b][0] * (c[j][0] - dl * c[j][1]) * H)
                tie = sum((h[b] - h[cc]) * simpson(c[j][0] * c[b][0] * c[cc][0] * prodG(c, (j, b, cc))) for cc in others)
                M = max(0.0, max(h[cc] - h[b] for cc in others))
                LB = simpson(c[b][0] * H * ((1 - M) * c[j][0] + (M - dl) * c[j][1]))
                scale = simpson(c[b][0] * c[j][0] * H)
                xb = list(x); xb[b] -= 1
                rows.append(dict(x=tuple(x), j=j, b=b, A=A, tie=tie, LB=LB, scale=scale, cross=wh(xb, j) - wh(x, j)))
    return dict(h=h, u=u, g=g, rows=rows)


CONFIGS = [((2,1),(2,1),(2,3)), ((2,1),(2,2),(2,3)), ((2,1),(3,2),(2,3)), ((2,1),(2,1),(3,3)),
           ((2,1),(2,2),(3,3)), ((2,2),(3,2),(2,3)), ((2,1),(2,1),(2,4)), ((2,1),(3,2),(4,2)),
           ((2,1),(2,1),(2,1),(2,3)), ((2,1),(2,1),(2,2),(2,3)), ((2,1),(5,2),(2,3)), ((2,1),(2,2),(2,4)),
           ((2,1),(2,1),(2,5)), ((2,1),(3,1),(5,4)), ((2,2),(2,2),(3,3)), ((2,1),(2,2),(3,2),(2,3)),
           ((2,2),(2,3),(3,3)), ((2,1),(7,3),(2,4)), ((3,2),(5,2),(7,2)), ((2,1),(2,1),(2,1),(2,1),(2,3)),
           ((2,1),(4,2),(2,2),(3,3)), ((2,1),(2,1),(7,5))]

if __name__ == '__main__':
    out = []
    for cfg in CONFIGS:
        res = analyse(cfg); h = res['h']; n = len(cfg); R = res['rows']
        tri = max(2 * h[c] - h[j] - h[b] for j in range(n) for b in range(n) for c in range(n) if len({j, b, c}) == 3)
        lb = min(r['LB'] / r['scale'] for r in R); gap = min((r['A'] + r['tie'] - r['LB']) / r['scale'] for r in R)
        agree = all(np.sign(round(r['cross'], 12)) == np.sign(round(r['A'] + r['tie'], 12)) for r in R)
        out.append((str(cfg), len(R), tri, lb, gap, agree))
        print(cfg, len(R), 'triple %.4f  LB %.4f  gap %.1e  signs agree %s' % (tri, lb, gap, agree))
    with open('results/proof_step_checks_rerun.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['config', 'transitions', 'max_triple', 'min_normalized_lower_bound', 'min_gap', 'signs_agree']); w.writerows(out)
