
"""Concrete-matroid check of the bookkeeping of Theorem 6.4(2): build the actual direct sum
of PG(k-1,p) (p prime) and points, hold the clock-race hedge spread uniformly over the
actual hyperplanes through the span, and verify on random request sequences that
(i) the miss mass of every request equals W_h(x) - W_h(x - e_i) whatever element is requested,
(ii) the optimal transport (total variation) to the next hedge equals the miss mass,
(iii) hits cost nothing, (iv) every segment after the first costs exactly 1 + g + h_J - h_L,
(v) the next segment starts in the block L that the previous one left deficient."""
import sys, random
sys.path.insert(0, '/mnt/user-data/outputs/referee2')
from fractions import Fraction as Fr
from itertools import product
from cc_exact import Config, qint

def normvecs(k, p):
    out = []
    for v in product(range(p), repeat=k):
        nz = [c for c in v if c]
        if nz and nz[0] == 1: out.append(v)
    return out
def rank_gf(vecs, p):
    rows = [list(v) for v in vecs]; r = 0
    if not rows: return 0
    k = len(rows[0])
    for c in range(k):
        piv = next((i for i in range(r, len(rows)) if rows[i][c] % p), None)
        if piv is None: continue
        rows[r], rows[piv] = rows[piv], rows[r]
        inv = pow(rows[r][c], p - 2, p)
        rows[r] = [(x * inv) % p for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] % p:
                f = rows[i][c]; rows[i] = [(a - f * b) % p for a, b in zip(rows[i], rows[r])]
        r += 1
    return r

class Concrete:
    def __init__(self, blocks):
        self.C = Config(blocks); self.blocks = blocks
        self.pts = []      # (block, vector)
        self.hyps = {}     # block -> list of dual vectors (or ['pt'])
        for b, (k, q) in enumerate(blocks):
            if k == 1:
                self.pts.append((b, (1,))); self.hyps[b] = ['pt']
            else:
                vs = normvecs(k, q); self.hyps[b] = vs
                self.pts += [(b, v) for v in vs]
    def contains(self, b, a, e):
        eb, v = e
        if eb != b: return True
        if a == 'pt': return False
        p = self.blocks[b][1]
        return sum(x * y for x, y in zip(a, v)) % p == 0
    def through(self, R):
        """hyperplanes (b, a) containing every requested element"""
        return [(b, a) for b in self.hyps for a in self.hyps[b] if all(self.contains(b, a, e) for e in R)]
    def state(self, R):
        x = []
        for b, (k, q) in enumerate(self.blocks):
            vs = [v for (bb, v) in R if bb == b]
            x.append(k - (len(vs) > 0 if k == 1 else rank_gf(vs, q)))
        return tuple(x)
    def marginal(self, R):
        x = self.state(R); hs = self.through(R)
        cnt = {}
        for b, a in hs: cnt[b] = cnt.get(b, 0) + 1
        for b in range(len(self.blocks)):
            if x[b] >= 1: assert cnt.get(b, 0) == qint(self.blocks[b][1], x[b]), (x, b, cnt)
        if sum(x) == 1:
            assert len(hs) == 1; return x, {hs[0]: Fr(1)}
        w = self.C.wh[x]
        return x, {(b, a): w[b] / cnt[b] for (b, a) in hs}

def run(blocks, nreq, seed):
    K = Concrete(blocks); C = K.C; g, h = C.g, C.h
    rng = random.Random(seed)
    stats = dict(requests=0, hits=0, news=0, boundaries=0, seg_checked=0, bad=0)
    R = []; y = None; x = None; segcost = None; J = None; first = True
    for _ in range(nreq):
        e = rng.choice(K.pts); stats['requests'] += 1
        if y is None:   # very first request: acquire (cost <= m), start first segment
            R = [e]; x, y = K.marginal(R); J = e[0]; first = True; segcost = Fr(0); continue
        miss = sum(m for (b, a), m in y.items() if not K.contains(b, a, e))
        inU = all(K.contains(b, a, e) for (b, a) in K.through(R))
        if inU:
            stats['hits'] += 1
            if miss != 0: stats['bad'] += 1
            continue
        if sum(x) == 1:   # segment boundary
            stats['boundaries'] += 1
            L = x.index(1)
            if e[0] != L or miss != 1: stats['bad'] += 1
            if not first:
                stats['seg_checked'] += 1
                if segcost != 1 + g + h[J] - h[L]: stats['bad'] += 1
            first = False
            R = [e]; x, y = K.marginal(R); J = e[0]; segcost = Fr(1); continue
        stats['news'] += 1
        R2 = R + [e]; x2, y2 = K.marginal(R2)
        i = e[0]; assert x2 == tuple(x[b] - (b == i) for b in range(len(x)))
        tv = sum(max(m - y2.get(H, 0), 0) for H, m in y.items())
        if not (tv == miss == C.W[x] - C.W[x2]): stats['bad'] += 1
        segcost += tv
        R, x, y = R2, x2, y2
    return stats, 1 + g

for blocks in [[(3,2),(1,1)], [(3,2),(1,1),(1,1)], [(2,3),(2,2),(1,1)], [(3,3),(1,1),(1,1)], [(2,5),(3,2),(1,1)], [(4,2),(1,1),(1,1),(1,1)], [(2,2),(2,3),(2,5),(1,1)]]:
    st, R = run(blocks, 6000, 7)
    print(blocks, 'R =', R, st, flush=True)
