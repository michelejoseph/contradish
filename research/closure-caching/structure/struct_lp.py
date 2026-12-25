"""Exact randomized ratio of closure caching on modular direct sums (ambient rank m+1), by a linear program over the full
history tree, compared with the dynamic packing value V, the uniform-hedge upper bound and chain sums of 1/kappa*.
Requires numpy, scipy (HiGHS). Offline. Blocks: PG(k-1,q) for prime q (k=1 is a point, k=2 a line with q+1 points)."""
import numpy as np, itertools, pandas as pd
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

def proj_points(k, q):
    return [v for v in itertools.product(range(q), repeat=k) if any(v) and next(x for x in v if x) == 1]
def span(vecs, q, k):
    S = {tuple([0] * k)}
    for v in vecs:
        if v in S: continue
        S = {tuple((a + c * b) % q for a, b in zip(s, v)) for s in S for c in range(q)}
    return S

class Block:
    def __init__(s, k, q):
        s.k, s.q = k, q
        s.pts = proj_points(k, q) if k > 1 else [(1,)]
    def cl(s, ids):
        if not ids: return frozenset()
        S = span([s.pts[i] for i in ids], s.q, s.k)
        return frozenset(i for i, p in enumerate(s.pts) if p in S)
    def rank(s, F):
        if not F: return 0
        if s.k == 1: return 1
        S = span([s.pts[i] for i in F], s.q, s.k); return int(round(np.log(len(S)) / np.log(s.q)))
    def hyperplanes(s):
        if s.k == 1: return [frozenset()]
        H = set()
        for comb in itertools.combinations(range(len(s.pts)), s.k - 1):
            F = s.cl(list(comb))
            if s.rank(F) == s.k - 1: H.add(F)
        return list(H)

class DirectSum:
    def __init__(s, blocks):
        s.B = blocks; s.E = [(b, i) for b, bl in enumerate(blocks) for i in range(len(bl.pts))]
        s.rk = sum(bl.k for bl in blocks); s.m = s.rk - 1
        s.H = [(j, h) for j, bl in enumerate(blocks) for h in bl.hyperplanes()]
    def cl(s, U):
        per = [[] for _ in s.B]
        for (b, i) in U: per[b].append(i)
        return frozenset((b, i) for b, bl in enumerate(s.B) for i in bl.cl(per[b]))
    def rank(s, U):
        per = [set() for _ in s.B]
        for (b, i) in U: per[b].add(i)
        return sum(bl.rank(frozenset(per[b])) for b, bl in enumerate(s.B))
    def inH(s, e, H): return e[0] != H[0] or e[1] in H[1]
    def hyp_of(s, U): return [t for t, H in enumerate(s.H) if all(s.inH(e, H) for e in U)]

def exact_value(N, e0):
    """min over history-dependent online distributions of max over adversary paths of expected cost per segment,
    excluding the boundary miss (uniform metric on hyperplanes, TV transport costs)."""
    nodes = []
    def build(U):
        idx = len(nodes); nodes.append(dict(U=U, hyp=N.hyp_of(U), children=[]))
        if N.rank(U) == N.m: return idx
        for e in N.E:
            if e in U: continue
            nodes[idx]['children'].append(build(N.cl(U | {e})))
        return idx
    root = build(N.cl({e0}))
    var = {}
    def V(key):
        if key not in var: var[key] = len(var)
        return var[key]
    for i, nd in enumerate(nodes):
        if nd['children']:
            for t in nd['hyp']: V(('p', i, t))
        V(('phi', i))
    z = V(('z',)); rows, rhs, eqs, beq = [], [], [], []
    for i, nd in enumerate(nodes):
        if not nd['children']: continue
        eqs.append({V(('p', i, t)): 1.0 for t in nd['hyp']}); beq.append(1.0)
        for c in nd['children']:
            ch = nodes[c]; row = {V(('phi', c)): 1.0, V(('phi', i)): -1.0}
            for t in nd['hyp']:
                sv = V(('s', i, c, t)); r2 = {sv: -1.0, V(('p', i, t)): 1.0}
                if ch['children'] and t in ch['hyp']: r2[V(('p', c, t))] = -1.0
                rows.append(r2); rhs.append(1.0 if (not ch['children'] and t in ch['hyp']) else 0.0)
                row[sv] = row.get(sv, 0) + 1.0
            rows.append(row); rhs.append(0.0)
    for i, nd in enumerate(nodes):
        if not nd['children']: eqs.append({V(('phi', i)): 1.0}); beq.append(0.0)
    rows.append({V(('phi', root)): 1.0, z: -1.0}); rhs.append(0.0)
    nv = len(var); A = lil_matrix((len(rows), nv)); Ae = lil_matrix((len(eqs), nv))
    for r, row in enumerate(rows):
        for j, v in row.items(): A[r, j] = v
    for r, row in enumerate(eqs):
        for j, v in row.items(): Ae[r, j] = v
    c = np.zeros(nv); c[z] = 1.0
    res = linprog(c, A_ub=A.tocsr(), b_ub=rhs, A_eq=Ae.tocsr(), b_eq=beq, bounds=[(0, None)] * nv, method='highs')
    return res.fun

def analyze(name, blocks):
    """Returns exact ratio, dynamic packing value LB, uniform-hedge UB, max/min chain sums of 1/kappa*."""
    N = DirectSum(blocks); mk, mlb, mub, msx, msn = {}, {}, {}, {}, {}
    out_of = lambda U: [e for e in N.E if e not in U]
    def lp_level(U, L=None):
        out = out_of(U); hyp = N.hyp_of(U); n = len(out)
        c = np.zeros(n + 1); c[n] = -1.0
        if L is not None: c[:n] = -np.array([L[e] for e in out])
        A = []
        for t in hyp:
            row = np.zeros(n + 1); row[n] = 1.0
            for j, e in enumerate(out):
                if not N.inH(e, N.H[t]): row[j] = -1.0
            A.append(row)
        Aeq = np.zeros((1, n + 1)); Aeq[0, :n] = 1
        r = linprog(c, A_ub=np.array(A), b_ub=np.zeros(len(A)), A_eq=Aeq, b_eq=[1.0], bounds=[(0, None)] * n + [(None, None)], method='highs')
        return -r.fun
    def ik(U):
        if U not in mk: mk[U] = lp_level(U)
        return mk[U]
    def LB(U):
        if N.rank(U) == N.m: return 0.0
        if U not in mlb: mlb[U] = lp_level(U, {e: LB(N.cl(U | {e})) for e in out_of(U)})
        return mlb[U]
    def UB(U):
        if N.rank(U) == N.m: return 0.0
        if U not in mub:
            h = len(N.hyp_of(U)); mub[U] = max(1 - len(N.hyp_of(N.cl(U | {e}))) / h + UB(N.cl(U | {e})) for e in out_of(U))
        return mub[U]
    def S(U, f, memo):
        if N.rank(U) == N.m: return 0.0
        if U not in memo: memo[U] = ik(U) + f(S(N.cl(U | {e}), f, memo) for e in out_of(U))
        return memo[U]
    reps = {}
    for e in N.E: reps.setdefault(e[0], e)
    vals = [dict(exact=1 + exact_value(N, e0), LB=1 + LB(N.cl({e0})), UB=1 + UB(N.cl({e0})),
                 Smax=1 + S(N.cl({e0}), max, msx), Smin=1 + S(N.cl({e0}), min, msn)) for e0 in reps.values()]
    out = dict(matroid=name, rank=N.rk, m=N.m, elements=len(N.E))
    for k in ('exact', 'LB', 'UB', 'Smax', 'Smin'): out[k] = max(v[k] for v in vals)
    out['top_inverse_kappa'] = ik(frozenset())
    return out

if __name__ == '__main__':
    print(analyze('two triangles', [Block(2, 2), Block(2, 2)]))
    print(analyze('PG(2,2)+point', [Block(3, 2), Block(1, 2)]))
