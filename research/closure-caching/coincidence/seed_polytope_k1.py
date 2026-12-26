"""The k = 1 seed polytope on one tile (N = 8), and the largest mass any single tile behaviour can carry.

At the randomized optimum with k = 1, a seed restricted to one tile is a labelled perfect matching: a perfect
matching of the 8 points in which each pair {a, b} is labelled by the third point c of its transcript's 3-point
posterior. Necessary condition: for every 3-set T = {a, b, c}, the total probability of seeds that have pair ab
labelled c equals that for ac labelled b and for bc labelled a.
So the law lambda of the tile behaviour (a function of the seed) lies in the polytope
  P = { lambda >= 0 on labelled matchings, sum lambda = 1, the triangle equalities }.
Since the tile behaviour is a function of the seed, H(seed) >= H(lambda) >= -log2 max_m lambda_m.
This script computes max lambda_m over P exactly (LP, HiGHS) for one representative m of every orbit of labelled
matchings under S_8, then checks the optimum with exact rational arithmetic on the support of the LP solution.
Usage: python seed_polytope_k1.py outdir
"""
import sys, os, json, itertools, time
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
V = range(8)
def matchings(vs):
    vs = list(vs)
    if not vs: yield (); return
    a = vs[0]
    for b in vs[1:]:
        rest = [v for v in vs if v not in (a, b)]
        for m in matchings(rest): yield ((a, b),) + m
M = list(matchings(V))
assert len(M) == 105
LM = []  # labelled matchings: tuple of (a, b, c)
for m in M:
    choices = [[(a, b, c) for c in V if c not in (a, b)] for (a, b) in m]
    for lab in itertools.product(*choices): LM.append(tuple(sorted(lab)))
idx = {x: i for i, x in enumerate(LM)}
nv = len(LM); print('labelled matchings', nv, flush=True)
tri = list(itertools.combinations(V, 3))
def key(a, b, c): return (min(a, b), max(a, b), c)
rows = []
for (a, b, c) in tri:
    e1, e2, e3 = key(a, b, c), key(a, c, b), key(b, c, a)
    rows.append((e1, e2)); rows.append((e1, e3))
A = lil_matrix((len(rows) + 1, nv))
inc = {}
for i, lm in enumerate(LM):
    for t in lm: inc.setdefault(t, []).append(i)
for r, (e, f) in enumerate(rows):
    for i in inc[e]: A[r, i] += 1
    for i in inc[f]: A[r, i] -= 1
A[len(rows), :] = 1
A = A.tocsr(); b = np.zeros(len(rows) + 1); b[-1] = 1
# orbits of labelled matchings under S_8 (canonical form by brute force over permutations would be 40320 x 136080;
# instead canonicalize: relabel so that the structure 'pair -> labelled point' is canonical via sorting over perms of
# the 8 points restricted to those mapping the matching to {01,23,45,67})
base = ((0, 1), (2, 3), (4, 5), (6, 7))
stab = []
for pp in itertools.permutations(range(4)):
    for flips in itertools.product((0, 1), repeat=4):
        g = [0] * 8
        for i, j in enumerate(pp):
            a, b2 = base[i]; c, d = base[j]
            if flips[i]: c, d = d, c
            g[a], g[b2] = c, d
        stab.append(g)
reps = {}
for lab in itertools.product(*[[c for c in V if c not in e] for e in base]):
    lm = tuple(sorted((a, b2, c) for (a, b2), c in zip(base, lab)))
    can = min(tuple(sorted((min(g[a], g[b2]), max(g[a], g[b2]), g[c]) for (a, b2, c) in lm)) for g in stab)
    reps.setdefault(can, lm)
print('orbits of labelled matchings', len(reps), flush=True)
res = []
for can, lm in sorted(reps.items()):
    c = np.zeros(nv); c[idx[lm]] = -1
    t0 = time.time()
    lp = linprog(c, A_eq=A, b_eq=b, bounds=(0, None), method='highs')
    val = -lp.fun if lp.status == 0 else None
    # exact certificates in rationals: a primal point (lower bound) and a dual point (upper bound)
    exact = None
    if lp.status == 0:
        fr = lambda v: Fraction(v).limit_denominator(10 ** 6)
        x = {i: fr(lp.x[i]) for i in range(nv) if lp.x[i] > 1e-9}
        Acoo = A.tocoo(); rowsum = [Fraction(0)] * A.shape[0]
        for r_, i_, v_ in zip(Acoo.row, Acoo.col, Acoo.data):
            if i_ in x: rowsum[r_] += int(v_) * x[i_]
        primal_ok = all(rowsum[r_] == int(b[r_]) for r_ in range(A.shape[0])) and all(v >= 0 for v in x.values())
        y = [fr(v) for v in lp.eqlin.marginals]
        red = [Fraction(int(c[i])) for i in range(nv)]
        for r_, i_, v_ in zip(Acoo.row, Acoo.col, Acoo.data): red[i_] -= int(v_) * y[r_]
        dual_ok = all(v >= 0 for v in red)
        dual_val = -sum(y[r_] * int(b[r_]) for r_ in range(A.shape[0]))
        exact = dict(primal_value=str(x.get(idx[lm], Fraction(0))), primal_ok=bool(primal_ok),
                     dual_bound=str(dual_val), dual_ok=bool(dual_ok), support=len(x))
    res.append(dict(rep=lm, lp_max=val, exact=exact, seconds=round(time.time() - t0, 1)))
    print(res[-1], flush=True)
    json.dump(dict(n_labelled=nv, orbits=len(reps), results=res), open(os.path.join(out, 'seed_polytope_k1.json'), 'w'), indent=1)
best = max(r['lp_max'] for r in res if r['lp_max'] is not None)
print('max over orbits of max lambda_m:', best, ' so H(seed) >= -log2 of it =', -np.log2(best))
