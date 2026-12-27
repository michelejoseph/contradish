
"""Referee 2: independent exact-rational attack on Conjecture 8.1 / Theorem X.
Written from scratch from the manuscript definitions only (no project code used).
Blocks are (k, q): PG(k-1, q) for k >= 2 (q >= 2), point = (1, 1)."""
from fractions import Fraction as Fr
from itertools import product, permutations, combinations

def beta(q, r):
    if r == 0: return Fr(0)
    if q == 1:
        assert r == 1
        return Fr(1)
    return sum((Fr(1, q**i) for i in range(r)), Fr(0))

def qint(q, r):
    if q == 1: return r
    return sum(q**i for i in range(r))

def solve(A, bvec):
    n = len(A); M = [row[:] + [bvec[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = next(i for i in range(c, n) if M[i][c] != 0)
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        M[c] = [v / piv for v in M[c]]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c]; M[i] = [a - f * b for a, b in zip(M[i], M[c])]
    return [M[i][n] for i in range(n)]

class Config:
    def __init__(self, blocks):
        self.blocks = list(blocks); self.n = n = len(blocks)
        self.k = tuple(b[0] for b in blocks); self.q = tuple(b[1] for b in blocks)
        self.m = sum(self.k) - 1
        self.B = {}
        states = [x for x in product(*[range(kk + 1) for kk in self.k]) if sum(x) >= 1]
        states.sort(key=sum); self.states = states
        self.beta = lambda b, r: beta(self.q[b], r)
        V, P = {}, {}
        for x in states:
            s = sum(x)
            if s == 1:
                V[x] = Fr(0); P[x] = tuple(Fr(int(x[b] == 1)) for b in range(n)); continue
            Bx = sum(self.beta(b, x[b]) for b in range(n))
            acc = Fr(1); pv = [Fr(0)] * n
            for i in range(n):
                if x[i] >= 1:
                    y = list(x); y[i] -= 1; y = tuple(y)
                    bi = self.beta(i, x[i]); acc += bi * V[y]
                    for c in range(n): pv[c] += bi * P[y][c]
            V[x] = acc / Bx; P[x] = tuple(v / Bx for v in pv)
        self.V, self.P = V, P
        self.u = [1 / self.beta(b, self.k[b]) for b in range(n)]
        K = self.k
        def kme(j):
            y = list(K); y[j] -= 1; return tuple(y)
        self.kme = kme
        if n == 1:
            self.g = V[kme(0)]; self.h = [Fr(0)]; self.pi = [Fr(1)]
            self.r = [V[kme(0)]]; self.Pm = [[Fr(1)]]
        else:
            r = [V[kme(j)] for j in range(n)]
            Pm = [[P[kme(j)][b] for b in range(n)] for j in range(n)]
            # stationary pi
            A = [[(Fr(int(i == j)) - Pm[i][j]) for i in range(n)] for j in range(n)]
            A[-1] = [Fr(1)] * n
            pi = solve(A, [Fr(0)] * (n - 1) + [Fr(1)])
            g = sum(p * rr for p, rr in zip(pi, r))
            # Poisson: h_j - sum_b P(j,b) h_b = r_j - g, h_0 = 0
            A2 = [[Fr(int(j == b)) - Pm[j][b] for b in range(n)] for j in range(n)]
            rhs = [r[j] - g for j in range(n)]
            A2[0] = [Fr(1)] + [Fr(0)] * (n - 1); rhs[0] = Fr(0)
            h = solve(A2, rhs)
            for j in range(n):
                assert g + h[j] == r[j] + sum(Pm[j][b] * h[b] for b in range(n))
            self.g, self.h, self.pi, self.r, self.Pm = g, h, pi, r, Pm
        # W_h two ways
        h = self.h; W = {}
        for x in states:
            if sum(x) == 1:
                W[x] = h[x.index(1)]; continue
            Bx = sum(self.beta(b, x[b]) for b in range(n)); acc = Fr(1)
            for i in range(n):
                if x[i] >= 1:
                    y = list(x); y[i] -= 1; acc += self.beta(i, x[i]) * W[tuple(y)]
            W[x] = acc / Bx
            assert W[x] == V[x] + sum(P[x][b] * h[b] for b in range(n))
        self.W = W
        wh = {}
        for x in states:
            if sum(x) < 2: continue
            w = []
            for b in range(n):
                if x[b] == 0: w.append(Fr(0)); continue
                y = list(x); y[b] -= 1
                w.append(self.beta(b, x[b]) * (W[x] - W[tuple(y)]))
            assert sum(w) == 1
            wh[x] = w
        self.wh = wh

    def check(self):
        """All checks; returns dict of counts and worst slacks."""
        n, k, q, h, u, wh = self.n, self.k, self.q, self.h, self.u, self.wh
        out = dict(states=len(self.states), trans=0, S_checks=0, O_checks=0,
                   min_w=None, min_S=None, min_Srel=None, min_O=None, min_Orel=None,
                   viol=[], T_checks=0, min_T=None, max_Tratio=None, pair_err=0, inH=True)
        def upd(key, v):
            if out[key] is None or v < out[key]: out[key] = v
        for x, w in wh.items():
            upd('min_w', min(w[b] for b in range(n) if x[b] >= 1))
            if min(w) < 0: out['viol'].append(('neg', x, w))
            for j in range(n):
                if x[j] == 0: continue
                y = list(x); y[j] -= 1; y = tuple(y)
                out['trans'] += 1
                if sum(y) < 2:
                    continue   # terminal: single surviving hyperplane gets mass 1, trivially monotone
                wy = wh[y]
                if x[j] >= 2:
                    lhs = wy[j] / qint(q[j], x[j] - 1); rhs = w[j] / qint(q[j], x[j])
                    out['S_checks'] += 1; upd('min_S', lhs - rhs)
                    if rhs > 0: upd('min_Srel', (lhs - rhs) / rhs)
                    if lhs < rhs: out['viol'].append(('S', x, j))
                for b in range(n):
                    if b == j or x[b] == 0: continue
                    out['O_checks'] += 1; d = wy[b] - w[b]; upd('min_O', d)
                    if w[b] > 0: upd('min_Orel', d / w[b])
                    if d < 0: out['viol'].append(('O', x, j, b))
        # pair identity, invariant, Lemma T
        if n >= 2:
            for b in range(n):
                for c in range(n):
                    if b == c: continue
                    lhs = h[c] - h[b]
                    rhs = u[b] * wh[self.kme(c)][b] - u[c] * wh[self.kme(b)][c]
                    if lhs != rhs: out['pair_err'] += 1
                    if lhs > u[b]: out['inH'] = False
        if n >= 3:
            for j, b, c in permutations(range(n), 3):
                if j > b: continue
                val = 2 * h[c] - h[j] - h[b]; bound = max(u[j], u[b])
                out['T_checks'] += 1; upd('min_T', bound - val)
                rat = val / bound
                if out['max_Tratio'] is None or rat > out['max_Tratio']: out['max_Tratio'] = rat
                if val > bound: out['viol'].append(('T', j, b, c))
        return out
