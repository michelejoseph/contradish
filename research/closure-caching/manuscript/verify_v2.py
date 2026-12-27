"""Verification for MANUSCRIPT.md (confidential, 2026-12-24). Offline; standard library, numpy and pandas.
Run from this folder: python3 verify_v2.py [outdir]. Needs ../modular/dps.py.

1. Theorem 6.3 (nonnegativity of the long-run hedge): checks, in exact rationals on the 339 configurations
   of MODULAR.md, the identity  h_c - h_b = u_b w^h_b(k - e_c) - u_c w^h_c(k - e_b)  and the invariant
   h_c - h_b <= u_b, with u_b = 1 / beta_b(k_b).
2. Example 7.1: exact values for PG(2,2) + point.
3. Conjecture 8.1: a floating-point search for violations of long-run monotonicity in extreme
   configurations (ranks up to 26, q up to 1000, up to 5 blocks). Evidence only, not a proof.
"""
import os, sys, itertools, functools, random, time
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'results')
os.makedirs(OUT, exist_ok=True)
exec(open(os.path.join(HERE, '..', 'modular', 'dps.py')).read())
import numpy as np, pandas as pd

# 1. exact identity and invariant
types = [pt, L(3), L(4), L(5), L(6), L(8), PG(2, 2), PG(2, 3), PG(2, 4), PG(3, 2), PG(4, 2), PG(3, 3)]
rng = random.Random(1); configs = set()
for t in types: configs.add((t,))
for a, b in itertools.combinations_with_replacement(types, 2): configs.add((a, b))
for _ in range(400):
    nb = rng.randint(3, 6); configs.add(tuple(sorted(rng.choice(types) for _ in range(nb))))
configs = sorted(c for c in configs if 2 <= sum(b[0] for b in c) <= 14)
rows = []; t0 = time.time()
for c in configs:
    bl = list(c); k = tuple(b[0] for b in bl); nb = len(bl)
    if nb < 2 or sum(k) < 3: continue
    R, h, r, T = long_run_exact(bl); W = make_W(bl, h, True)
    u = [1 / beta(k[b], bl[b][1]) for b in range(nb)]
    err = Fr(0); slack = None; minhedge = None
    for b in range(nb):
        for cc in range(nb):
            if b == cc: continue
            xc = list(k); xc[cc] -= 1; xb = list(k); xb[b] -= 1
            wc = hedge(W, bl, tuple(xc)); wb = hedge(W, bl, tuple(xb))
            err = max(err, abs((h[cc] - h[b]) - (u[b] * wc.get(b, Fr(0)) - u[cc] * wb.get(cc, Fr(0)))))
            s = u[b] - (h[cc] - h[b]); slack = s if slack is None or s < slack else slack
    for x in itertools.product(*[range(kk + 1) for kk in k]):
        if sum(x) < 2: continue
        mw = min(hedge(W, bl, x).values()); minhedge = mw if minhedge is None or mw < minhedge else minhedge
    rows.append(dict(config='+'.join(f'PG({kk-1},{q})' if kk > 2 else (f'L{q+1}' if kk == 2 else 'pt') for kk, q in bl),
                     identity_error=str(err), invariant_slack=float(slack), min_hedge=float(minhedge)))
E = pd.DataFrame(rows); E.to_csv(f'{OUT}/theorem63_exact.csv', index=False)
print('Theorem 6.3: configs', len(E), '| max identity error', max(Fr(e) for e in E.identity_error),
      '| min invariant slack', round(E.invariant_slack.min(), 6), '| min hedge', round(E.min_hedge.min(), 6), '|', round(time.time() - t0, 1), 's')

# 2. Example 7.1
bl = [PG(2, 2), pt]; R, h, r, T = long_run_exact(bl)
print('Example 7.1: r =', [str(v) for v in r], '| P(A,B) =', T[0][1], '| R = 1 + g =', R, '| proved upper bound =', vhedge_upper_bound(bl),
      '| single-segment value =', single_segment_ratio(bl))

# 3. floating-point search
def fl_tools(bl):
    nb = len(bl); k = tuple(b[0] for b in bl)
    bet = lambda r, q: sum(q ** -i for i in range(r)) if r >= 1 else 0.0
    @functools.lru_cache(None)
    def V(x):
        if sum(x) == 1: return 0.0
        B = sum(bet(x[i], bl[i][1]) for i in range(nb))
        return (1 + sum(bet(x[i], bl[i][1]) * V(x[:i] + (x[i]-1,) + x[i+1:]) for i in range(nb) if x[i] >= 1)) / B
    @functools.lru_cache(None)
    def P(x):
        if sum(x) == 1: return np.array([1.0 if v == 1 else 0.0 for v in x])
        B = sum(bet(x[i], bl[i][1]) for i in range(nb)); acc = np.zeros(nb)
        for i in range(nb):
            if x[i] >= 1: acc += bet(x[i], bl[i][1]) / B * P(x[:i] + (x[i]-1,) + x[i+1:])
        return acc
    r = np.zeros(nb); T = np.zeros((nb, nb))
    for j in range(nb):
        x = list(k); x[j] -= 1; x = tuple(x); r[j] = V(x); T[j] = P(x)
    A = np.zeros((nb, nb)); A[:, 0] = 1
    for j in range(nb):
        for c in range(1, nb): A[j, c] = (1.0 if j == c else 0.0) - T[j, c]
    sol = np.linalg.solve(A, r); g = sol[0]; hh = np.concatenate([[0.0], sol[1:]])
    def Wh(x): return V(x) + float(P(x) @ hh) if sum(x) >= 2 else float(hh[[i for i, v in enumerate(x) if v == 1][0]])
    def wh(x): return {i: bet(x[i], bl[i][1]) * (Wh(x) - Wh(x[:i] + (x[i]-1,) + x[i+1:])) for i in range(nb) if x[i] >= 1}
    return k, g, hh, wh
def scan(bl):
    k, g, hh, wh = fl_tools(bl); nb = len(bl); worst = (np.inf, None); minw = np.inf
    qi = lambda r, q: sum(q ** i for i in range(r))
    for x in itertools.product(*[range(kk + 1) for kk in k]):
        if sum(x) < 2: continue
        w = wh(x); minw = min(minw, min(w.values()))
        for i in range(nb):
            if x[i] < 1: continue
            y = x[:i] + (x[i]-1,) + x[i+1:]
            if sum(y) < 2 or sum(1 for v in y if v > 0) < 2: continue   # skip transitions to a sole surviving block
            w2 = wh(y)
            for j in w:
                if j == i:
                    if x[i] < 2: continue
                    a, b = w2[i] / qi(x[i]-1, bl[i][1]), w[i] / qi(x[i], bl[i][1])
                else: a, b = w2[j], w[j]
                if b > 1e-9 and (a - b) / b < worst[0]: worst = ((a - b) / b, (x, i, j))
    return 1 + g, float(hh.max() - hh.min()), minw, worst
fams = []
for q in [2, 3, 5, 10, 50, 1000]:
    for kA in [2, 3, 5, 8, 12, 18, 25]:
        fams += [[(kA, q), (1, 1)], [(kA, q), (2, 2)], [(kA, q), (2, 999)]]
        for q2 in [2, 7, 1000]:
            for kB in [3, 6]: fams.append([(kA, q), (kB, q2)])
for kA in [2, 4, 8]:
    for q in [2, 999]:
        for extra in [[(1, 1)] * 3, [(1, 1), (2, 999), (6, 2)], [(2, 2), (2, 999), (1, 1), (1, 1)], [(5, 2), (1, 1), (1, 1)], [(3, 3), (2, 999), (2, 2)]]:
            fams.append([(kA, q)] + extra)
for q in [2, 3, 1000]:
    for kA in [3, 6, 10, 16]:
        for extra in [[(1, 1), (1, 1)], [(2, 999), (1, 1)], [(2, 2), (1, 1)], [(3, 1000), (2, 2)], [(4, 2), (1, 1)], [(2, 999), (2, 999), (1, 1)],
                      [(1, 1)] * 4, [(3, 2), (3, 1000), (1, 1)], [(6, 2), (2, 999)]]:
            fams.append([(kA, q)] + extra)
rows = []
for bl in fams:
    if np.prod([b[0] + 1 for b in bl]) > 60000: continue
    R, spread, minw, worst = scan(bl); rows.append(dict(blocks=str(bl), nblocks=len(bl), R=R, h_spread=spread, min_hedge=minw, min_rel_margin=worst[0], where=str(worst[1])))
D = pd.DataFrame(rows); D.to_csv(f'{OUT}/conjecture81_float_search.csv', index=False)
print('Conjecture 8.1 search: configs', len(D), '| min hedge', D.min_hedge.min(), '| min relative monotone margin', D.min_rel_margin.min(),
      '| max h spread', round(D.h_spread.max(), 6), '| violations', int((D.min_rel_margin < -1e-9).sum()))

# 4. Proposition 8.6(3): the cross-condition decomposition against direct computation (needs scipy)
from scipy.integrate import quad
def fl_hedge(bl):
    nb = len(bl); k = tuple(b[0] for b in bl)
    bet = lambda r, q: sum(q ** -i for i in range(r)) if r >= 1 else 0.0
    kk, g, hh, wh = fl_tools(bl)
    return hh, wh, bet
def hypo(rates):
    co = [np.prod([l / (l - lj) for l in rates if l != lj]) for lj in rates]
    f = lambda t: sum(c * lj * np.exp(-lj * t) for c, lj in zip(co, rates))
    df = lambda t: sum(-c * lj * lj * np.exp(-lj * t) for c, lj in zip(co, rates))
    G = lambda t: 1 - sum(c * np.exp(-lj * t) for c, lj in zip(co, rates))
    return f, df, G
for bl, x, j, b in [([(3, 2), (2, 3), (2, 999)], (3, 2, 2), 0, 1), ([(3, 2), (2, 3), (2, 999)], (2, 2, 1), 1, 0),
                    ([(4, 2), (1, 1), (3, 5), (2, 2)], (3, 1, 2, 2), 2, 3), ([(2, 7), (3, 2), (1, 1)], (2, 3, 1), 0, 1)]:
    hh, wh, bet = fl_hedge(bl); nb = len(bl)
    y = list(x); y[b] -= 1; y = tuple(y)
    direct = wh(y)[j] - wh(x)[j]
    D = {c: hypo([bet(r, bl[c][1]) for r in range(1, x[c] + 1)]) for c in range(nb) if x[c] >= 1}
    others = [d for d in D if d not in (j, b)]
    fj, dfj, _ = D[j]; fb = D[b][0]; dl = hh[j] - hh[b]
    A = quad(lambda t: fb(t) * (fj(t) - dl * dfj(t)) * np.prod([D[d][2](t) for d in others]), 0, np.inf, limit=400)[0]
    Tt = sum((hh[b] - hh[c]) * quad(lambda t, c=c: fj(t) * fb(t) * D[c][0](t) * np.prod([D[d][2](t) for d in others if d != c]), 0, np.inf, limit=400)[0] for c in others)
    print('Proposition 8.6:', bl, x, 'j', j, 'b', b, '| direct', round(direct, 10), '| formula', round((A + Tt) / bet(x[b], bl[b][1]), 10),
          '| A', round(A, 6), '| three-way tie term', round(Tt, 6))
