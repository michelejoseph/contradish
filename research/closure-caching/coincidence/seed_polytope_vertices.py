"""Vertices of the k = 1 seed polytope P (N = 8; definitions in seed_polytope_k1.py) and their entropies.

The least entropy of a law in P is attained at a vertex (entropy is concave). Every real algorithm's tile behaviour
lies in P, so min over P of H is a lower bound for the seed entropy H(U) at k = 1, and a vertex of P with entropy
below log2 6 means this relaxation cannot close the gap by itself (it says nothing about real algorithms).
This script: (1) re-solves the LPs of seed_polytope_k1.py whose optimum was 1/4 and reports the solutions;
and checks them exactly in rationals. (A search over other vertices is in seed_polytope_descent.py.)
Usage: python seed_polytope_vertices.py outdir
"""
import sys, os, json, itertools, time, math
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'seed_polytope_k1.py')).read()
src = src[:src.index('# orbits of labelled matchings')]
argv0 = sys.argv; sys.argv = [argv0[0], argv0[1]]
exec(src)
sys.argv = argv0
def Hx(x):
    x = x[x > 1e-12]; return float(-(x * np.log2(x)).sum())
def exact_check(xv):
    fr = lambda v: Fraction(v).limit_denominator(10 ** 4)
    x = {i: fr(xv[i]) for i in range(nv) if xv[i] > 1e-9}
    Acoo = A.tocoo(); rs = [Fraction(0)] * A.shape[0]
    for r_, i_, v_ in zip(Acoo.row, Acoo.col, Acoo.data):
        if i_ in x: rs[r_] += int(v_) * x[i_]
    ok = all(rs[r_] == int(b[r_]) for r_ in range(A.shape[0])) and all(v > 0 for v in x.values())
    Hq = -sum(float(v) * math.log2(float(v)) for v in x.values())
    return ok, x, Hq
rep = {}
q = [((0, 1, 2), (2, 3, 0), (4, 5, 1), (6, 7, 3)), ((0, 1, 2), (2, 3, 4), (4, 5, 6), (6, 7, 0))]
rep['quarter'] = []
for lm in q:
    c = np.zeros(nv); c[idx[lm]] = -1
    lp = linprog(c, A_eq=A, b_eq=b, bounds=(0, None), method='highs-ds')
    ok, x, Hq = exact_check(lp.x)
    rep['quarter'].append(dict(rep=lm, value=float(-lp.fun), exact_ok=ok, H=Hq,
                               masses=sorted((str(v) for v in x.values()), key=lambda s: -float(Fraction(s)))))
    print(rep['quarter'][-1], flush=True)
json.dump(rep, open(os.path.join(argv0[1], 'seed_polytope_vertices.json'), 'w'), indent=1, default=str)
