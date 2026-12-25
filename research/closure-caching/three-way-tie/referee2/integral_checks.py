
"""Exact (rational) check of Prop 8.2, Prop 8.6(3) and every inequality step of Theorem X.
Phase-type densities have distinct rates within a block, so every function is a finite
sum c*exp(-a t) with rational a, c, and every integral over [0, inf) is exact."""
import sys
sys.path.insert(0, '/mnt/user-data/outputs/referee2')
from fractions import Fraction as Fr
from cc_exact import Config, beta
from math import prod as mprod

def mul(p, r):
    out = {}
    for a, c in p.items():
        for b, d in r.items():
            out[a + b] = out.get(a + b, 0) + c * d
    return {a: c for a, c in out.items() if c != 0}
def add(p, r, s=1):
    out = dict(p)
    for a, c in r.items(): out[a] = out.get(a, 0) + s * c
    return {a: c for a, c in out.items() if c != 0}
def scal(p, s): return {a: s * c for a, c in p.items()} if s != 0 else {}
def deriv(p): return {a: -a * c for a, c in p.items() if a != 0}
def integ(p):
    assert p.get(Fr(0), 0) == 0, 'non-integrable constant term'
    return sum((c / a for a, c in p.items()), Fr(0))
ONE = {Fr(0): Fr(1)}
_cache = {}
def dist(q, r):
    """(survival s, density f, distribution G) of the block finishing time at residual r."""
    key = (q, r)
    if key in _cache: return _cache[key]
    if r == 0:
        res = ({}, {}, ONE)
    else:
        lam = [beta(q, i) for i in range(1, r + 1)]
        c = []
        for i, li in enumerate(lam):
            v = Fr(1)
            for jj, lj in enumerate(lam):
                if jj != i: v *= lj / (lj - li)
            c.append(v)
        s = {li: ci for li, ci in zip(lam, c)}
        f = {li: ci * li for li, ci in zip(lam, c)}
        G = add(ONE, s, -1)
        res = (s, f, G)
    _cache[key] = res
    return res

def check_config(bl, max_states=None):
    C = Config(bl); n = C.n; h = C.h
    stats = dict(states=0, prop82=0, prop81=0, cross=0, step_ok=0, fails=[], min_ratio=None, two_block=0)
    for x in C.states:
        if sum(x) < 2: continue
        D = [dist(C.q[d], x[d]) for d in range(n)]
        act = [d for d in range(n) if x[d] >= 1]
        stats['states'] += 1
        # Prop 8.2(1): V = E max F - 1 = int (1 - prod G) - 1
        PG = ONE
        for d in act: PG = mul(PG, D[d][2])
        assert integ(add(ONE, PG, -1)) - 1 == C.V[x]; stats['prop81'] += 1
        # Prop 8.2(2) for every active j
        for j in act:
            others = [c for c in act if c != j]
            if not others: continue
            tot = Fr(0)
            for c in others:
                rest = ONE
                for d in others:
                    if d != c: rest = mul(rest, D[d][2])
                Hc = add(D[j][0], scal(D[j][1], h[j] - h[c]))
                tot += integ(mul(mul(Hc, D[c][1]), rest))
            assert tot == C.wh[x][j], (x, j); stats['prop82'] += 1
        if sum(x) < 3: continue
        for j in act:
            for b in act:
                if b == j: continue
                third = [c for c in act if c not in (j, b)]
                y = list(x); y[b] -= 1; y = tuple(y)
                direct = beta(C.q[b], x[b]) * (C.wh[y][j] - C.wh[x][j])
                if not third:
                    stats['two_block'] += 1; continue
                Q = ONE
                for d in third: Q = mul(Q, D[d][2])
                fj, fb = D[j][1], D[b][1]; fjp = deriv(fj)
                delta = h[j] - h[b]
                A = integ(mul(mul(fb, add(fj, scal(fjp, delta), -1)), Q))
                T = {}
                for c in third:
                    rest = ONE
                    for d in third:
                        if d != c: rest = mul(rest, D[d][2])
                    T[c] = integ(mul(mul(mul(fj, fb), D[c][1]), rest))
                tie = sum((h[b] - h[c]) * T[c] for c in third)
                if direct != A + tie: stats['fails'].append(('identity', x, j, b))
                stats['cross'] += 1
                Mv = max([Fr(0)] + [h[c] - h[b] for c in third])
                sumT = sum(T.values())
                ok = True
                # step 1
                ok &= tie >= -Mv * sumT
                # step 2: int fj fb Q' == -int (fj' fb + fj fb') Q  and  <= int fb (fj - fj') Q
                Qp = deriv(Q)
                ok &= integ(mul(mul(fj, fb), Qp)) == sumT
                ok &= sumT == -integ(mul(add(mul(fjp, fb), mul(fj, deriv(fb))), Q))
                ok &= sumT <= integ(mul(mul(fb, add(fj, fjp, -1)), Q))
                # step 3 lower bound
                L = integ(mul(mul(fb, Q), add(scal(fj, 1 - Mv), scal(fjp, Mv - delta))))
                ok &= A + tie >= L
                if Mv >= delta:
                    ok &= L >= (1 + delta - 2 * Mv) * integ(mul(mul(fb, fj), Q))
                    ok &= 1 + delta - 2 * Mv >= 0
                else:
                    dd = (delta - Mv) / (1 - Mv)
                    ok &= 0 < dd <= 1
                    ok &= L == (1 - Mv) * integ(mul(mul(fb, Q), add(fj, scal(fjp, dd), -1)))
                ok &= L >= 0
                if ok: stats['step_ok'] += 1
                else: stats['fails'].append(('step', x, j, b))
                if A > 0:
                    rr = -tie / A
                    if stats['min_ratio'] is None or rr > stats['min_ratio']: stats['min_ratio'] = rr
    return stats

P = (1, 1)
configs = [
 [(3,2),P,P], [(2,2),(2,3),P], [(4,2),P,P], [(3,3),(2,2),P], [(2,7),(2,2),P,P],
 [(3,7),P,P], [(4,13),P,P], [(5,2),P,P], [(3,9),(2,13),P], [(2,11),(2,2),(3,2)],
 [(3,13),(3,2),P], [(2,13),(2,13),(2,2),P], [(4,7),(2,2),P], [(2,8),(2,3),P,P,P],
 [(3,2),(3,2),(2,9),P], [(6,13),P,P], [(5,9),P,P,P], [(2,2),(2,5),(2,13),(1,1),(1,1)],
 [(3,11),(2,2),P,P], [(7,7),P,P],
]
import time
grand = dict(configs=0, states=0, cross=0, step_ok=0, prop82=0, fails=0, two_block=0)
maxratio = (None, None)
for bl in configs:
    t = time.time(); s = check_config(bl)
    grand['configs'] += 1
    for k in ('states', 'cross', 'step_ok', 'prop82', 'two_block'): grand[k] += s[k]
    grand['fails'] += len(s['fails'])
    if s['min_ratio'] is not None and (maxratio[0] is None or s['min_ratio'] > maxratio[0]): maxratio = (s['min_ratio'], bl)
    print(bl, s['states'], s['cross'], s['step_ok'], len(s['fails']), None if s['min_ratio'] is None else round(float(s['min_ratio']), 4), round(time.time() - t, 1), flush=True)
print(grand)
print('max (-tie/A)', float(maxratio[0]), maxratio[1])
