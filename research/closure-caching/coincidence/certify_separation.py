"""Certify the separation found by invariant_search.py (order 24, degree 8, cap s = 5).

Facts used: F_H(p) = sum over edges of H of f(p_x, p_y) is concave in p (f is jointly concave), and nondecreasing
under adding edges (f >= 0). So for a graph G and cap s, M_s(G) = max over s-vertex subgraphs H of G of
F*(H) = max_p F_H(p), and M_s(G) <= max F*(H) over the edge-maximal s-vertex graphs with at most e_max(G) edges.
In the found pairs, G1 has at most 8 edges on any 5 vertices and G2 has a 5-set with 9 edges (K5 minus an edge).
Five-vertex graphs with 8 edges: K5 minus two disjoint edges, or K5 minus a path of two edges.
For each, F* is computed by Frank-Wolfe on the simplex with exact line search; concavity makes the Frank-Wolfe gap
a certified upper bound: F* <= F(p) + max_j grad_j - grad . p. A lower bound is the value at the iterate.
Usage: python certify_separation.py outdir
"""
import sys, os, json, math, itertools
import numpy as np
out = sys.argv[1]
def f(a, b):
    s = a + b
    return 0.0 if a <= 0 or b <= 0 else s * math.log2(s) - a * math.log2(a) - b * math.log2(b)
def df(a, b):        # partial derivative in a, bits
    return 0.0 if b <= 0 else (math.log2((a + b) / a) if a > 0 else float('inf'))
def F(E, p): return sum(f(p[i], p[j]) for i, j in E)
def grad(E, p, n):
    g = np.zeros(n)
    for i, j in E: g[i] += df(p[i], p[j]); g[j] += df(p[j], p[i])
    return g
def certify(E, n, iters=20000):
    p = np.full(n, 1 / n)
    for k in range(iters):
        g = grad(E, p, n); j = int(np.argmax(g)); v = np.zeros(n); v[j] = 1
        lo, hi = 0.0, 1.0
        for _ in range(80):
            m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            if F(E, (1 - m1) * p + m1 * v) < F(E, (1 - m2) * p + m2 * v): lo = m1
            else: hi = m2
        p = (1 - lo) * p + lo * v
    val = F(E, p); g = grad(E, p, n)
    upper = val + float(g.max() - g @ p)
    return val, upper, p
K5 = list(itertools.combinations(range(5), 2))
types = {'K5 minus edge (9 edges)': [e for e in K5 if e != (0, 1)],
         'K5 minus 2 disjoint edges (8 edges)': [e for e in K5 if e not in ((0, 1), (2, 3))],
         'K5 minus path of 2 edges (8 edges)': [e for e in K5 if e not in ((0, 1), (1, 2))],
         'K4 (6 edges, 4 vertices)': list(itertools.combinations(range(4), 2))}
rep = {}
for name, E in types.items():
    lo, up, p = certify(E, 5 if '4 v' not in name else 4)
    rep[name] = dict(lower=lo, certified_upper=up, argmax=[round(x, 6) for x in p])
    print(name, rep[name], flush=True)
a = rep['K5 minus edge (9 edges)']['lower']
b = max(rep['K5 minus 2 disjoint edges (8 edges)']['certified_upper'], rep['K5 minus path of 2 edges (8 edges)']['certified_upper'])
rep['certified_separation'] = dict(M5_G2_at_least=a, M5_G1_at_most=b, gap=a - b,
                                   leakage_G1_at_least=1 - b / 8, leakage_G2_at_most=1 - a / 8)
print(rep['certified_separation'], flush=True)
json.dump(rep, open(os.path.join(out, 'certify_separation.json'), 'w'), indent=1)
