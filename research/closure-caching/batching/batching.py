"""Acquisition against rewriting for a rank-k subspace cache protected by storing every projective point.

Move W -> W' with dim(W ^ W') = k - s:
  acquisition  s
  rewrites     R(s) = [k]_q - [k-s]_q = (q^k - q^(k-s)) / (q - 1)   (points of W' not already stored)
Both are metrics on the rank-k subspaces (triangle inequality), so direct moves suffice for any nonnegative
combination of them, and every schedule can be made lazy (move only at misses, one direct move per miss).
Vectors over GF(q) are encoded as integers in base q.
"""
import itertools
import numpy as np


def vec_add(a, b, q, n):
    if q == 2:
        return a ^ b
    out = 0; p = 1
    for _ in range(n):
        out += ((a % q + b % q) % q) * p; a //= q; b //= q; p *= q
    return out


def vec_scale(a, c, q, n):
    out = 0; p = 1
    for _ in range(n):
        out += ((a % q) * c % q) * p; a //= q; p *= q
    return out


def span(vs, q, n):
    s = {0}
    for v in vs:
        new = set(s)
        for c in range(1, q):
            cv = vec_scale(v, c, q, n)
            for x in s:
                new.add(vec_add(x, cv, q, n))
        s = new
    return frozenset(s)


def subspaces(q, n, k):
    seen = set(); out = []
    for g in itertools.combinations(range(1, q ** n), k):
        S = span(g, q, n)
        if len(S) == q ** k and S not in seen:
            seen.add(S); out.append(S)
    return sorted(out, key=sorted)


def gauss(m, q):
    return (q ** m - 1) // (q - 1)


class Layer:
    def __init__(self, q, n, k):
        self.q, self.n, self.k = q, n, k
        self.S = subspaces(q, n, k); m = len(self.S)
        self.idx = {S: i for i, S in enumerate(self.S)}
        inter = np.array([[len(a & b) for b in self.S] for a in self.S])
        dim = np.rint(np.log(inter) / np.log(q)).astype(int)
        self.acq = (k - dim).astype(np.int64)
        self.rew = np.array([[gauss(k, q) - gauss(int(d), q) for d in row] for row in dim], dtype=np.int64)
        self.smax = int(self.acq.max())

    def member(self, x):
        return np.array([x in S for S in self.S], bool)

    def dp(self, start, seq, M):
        INF = 10 ** 15
        V = np.full(len(self.S), INF, dtype=np.int64); V[self.idx[start]] = 0
        for x in seq:
            V = (V[:, None] + M).min(0); V[~self.member(x)] = INF
        return int(V.min())

    def pareto(self, start, seq):
        fr = {self.idx[start]: [(0, 0)]}
        for x in seq:
            ok = np.where(self.member(x))[0]; new = {}
            for u, pts in fr.items():
                for v in ok:
                    a, r = int(self.acq[u, v]), int(self.rew[u, v])
                    for p0, p1 in pts:
                        new.setdefault(v, []).append((p0 + a, p1 + r))
            fr = {v: _pareto(p) for v, p in new.items()}
        return _pareto([p for pts in fr.values() for p in pts])


def _pareto(points):
    pts = sorted(set(points)); out = []
    for a, b in pts:
        if not out or b < out[-1][1]:
            out.append((a, b))
    return out


def rho(q, s):
    """lazy-to-batched rewriting ratio for moves of size up to s: s q^(k-1) / R(s) = s (1 - 1/q) / (1 - q^-s)"""
    return s * (1 - 1 / q) / (1 - q ** (-s))
