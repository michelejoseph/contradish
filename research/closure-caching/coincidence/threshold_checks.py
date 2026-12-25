"""Threshold and sanity checks for COINCIDENCE.md. numpy only, offline.

(1) Sanity check of Corollary 2: costs phi(d) with phi(s) >= s*phi(1) (here convex) give no gap.
(2) Mildly sublinear bottom costs on Boolean 6: exhaustive over all request sequences of length <= 6
    from the fixed start {0,1} < {0,1,2}, for phi(2) in a grid, to locate where gaps appear.
"""
import itertools, sys, csv, random
import numpy as np
INF = 1e18

def close(D):
    D = D.copy()
    for k in range(len(D)):
        D = np.minimum(D, D[:, [k]] + D[[k], :])
    return D

def subsets(n, k): return [frozenset(s) for s in itertools.combinations(range(n), k)]

class Inst:
    def __init__(self, S1, S2, c1, c2, reqs, mem):
        self.S1, self.S2 = S1, S2
        self.D1 = close(np.array([[c1(a, b) for b in S1] for a in S1], float))
        self.D2 = close(np.array([[c2(a, b) for b in S2] for a in S2], float))
        self.pairs = [(i, j) for i, a in enumerate(S1) for j, b in enumerate(S2) if a <= b]
        self.P = close(np.array([[self.D1[p[0], q[0]] + self.D2[p[1], q[1]] for q in self.pairs] for p in self.pairs]))
        self.ok1 = {x: np.array([mem(x, a) for a in S1]) for x in reqs}
        self.ok2 = {x: np.array([mem(x, b) for b in S2]) for x in reqs}
        self.okp = {x: np.array([self.ok1[x][p[0]] for p in self.pairs]) for x in reqs}
    @staticmethod
    def dp(D, ok, s0, seq):
        V = np.full(len(D), INF); V[s0] = 0
        for x in seq:
            V = (V[:, None] + D).min(0); V[~ok[x]] = INF
        return V.min()
    def gap(self, seq, p):
        i, j = self.pairs[p]
        return self.dp(self.P, self.okp, p, seq) - self.dp(self.D1, self.ok1, i, seq) - self.dp(self.D2, self.ok2, j, seq)

def phi(s, p2): return 0 if s == 0 else (1 if s == 1 else p2 + (s - 2) * (p2 - 1))
rows = []
rng = random.Random(7)

# (1) convex costs: phi(s) = s^2, on Boolean 6 (both layers) and GF(2)^5 (both layers)
B6_2, B6_3 = subsets(6, 2), subsets(6, 3)
sq = lambda a, b: len(b - a) ** 2
inst = Inst(B6_2, B6_3, sq, sq, range(6), lambda x, a: x in a)
w = max(inst.gap(tuple(rng.randrange(6) for _ in range(10)), rng.randrange(len(inst.pairs))) for _ in range(1500))
rows.append(('Boolean 6, convex phi(s) = s^2 both layers, ranks (2,3)', 'random 1500 x length 10', w))

def span(vs):
    s = {0}
    for v in vs: s |= {x ^ v for x in s}
    return frozenset(s)
def gf2(n, k):
    out = set()
    for g in itertools.combinations(range(1, 2 ** n), k):
        S = span(g)
        if len(S) == 2 ** k: out.add(S)
    return sorted(out, key=sorted)
G2, G3 = gf2(5, 2), gf2(5, 3)
dim = lambda S: len(S).bit_length() - 1
dist = lambda a, b: dim(b) - dim(a & b)
inst = Inst(G2, G3, lambda a, b: dist(a, b) ** 2, lambda a, b: dist(a, b) ** 2, range(1, 32), lambda x, S: x in S)
w = max(inst.gap(tuple(rng.randrange(1, 32) for _ in range(9)), rng.randrange(len(inst.pairs))) for _ in range(600))
rows.append(('GF(2)^5, convex phi(s) = s^2 both layers, ranks (2,3)', 'random 600 x length 9', w))

# (2) threshold for sublinear bottom costs, Boolean 6, ranks (2,3), fixed start, exhaustive length <= 6
start = None
for p2 in (1.5, 1.6, 1.667, 1.7, 1.75, 1.8, 1.9, 2.0):
    inst = Inst(B6_2, B6_3, lambda a, b, p2=p2: phi(len(b - a), p2), lambda a, b: len(b - a), range(6), lambda x, a: x in a)
    p = inst.pairs.index((B6_2.index(frozenset({0, 1})), B6_3.index(frozenset({0, 1, 2}))))
    worst, arg = 0.0, None
    for ln in range(1, 7):
        for seq in itertools.product(range(6), repeat=ln):
            g = inst.gap(seq, p)
            if g > worst + 1e-9: worst, arg = g, seq
    rows.append((f'Boolean 6, bottom phi(2) = {p2}, top linear, ranks (2,3)', 'exhaustive length <= 6, fixed start', worst, arg))
    print(rows[-1], flush=True)

for r in rows: print(r)
if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(['setting', 'search', 'largest gap', 'worst sequence']); wr.writerows(rows)
