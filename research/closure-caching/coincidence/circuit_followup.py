"""Follow-ups to circuit_audit.py.
 (1) Which of the 240 tilings by translates of A have a translation complement that is a linear subspace.
 (2) Is the polytope of fractional tilings {w >= 0 : M w = 1} (columns = the 64 maximum supports) the convex hull
     of the 240 tilings? Search for a nonintegral vertex with random objectives (an LP vertex optimum).
 (3) The kernel identity f(a,b) = (a+b) h2(a/(a+b)) = (1/ln 2) int_0^inf (1-e^{-ta})(1-e^{-tb}) / t^2 dt, and
     positive semidefiniteness of [f(a_i, a_j)] on random points.
Usage: python circuit_followup.py outdir   (reads outdir/maximum_supports.txt)
"""
import sys, os, json, math, itertools, random
import numpy as np
from scipy.optimize import linprog
from scipy.integrate import quad
out = sys.argv[1]
supports = [tuple(map(int, l.split())) for l in open(os.path.join(out, 'maximum_supports.txt'))]
M = np.zeros((64, len(supports)))
for j, S in enumerate(supports):
    for x in S: M[x, j] = 1
rep = {}
# (1) tilings: complements C' = {min point of each tile} normalised; tile j is A + v_j for a unique v (translates of A)
A = (0, 2, 19, 20, 21, 28, 50, 62)
vec = {}
for v in range(64):
    vec[tuple(sorted(a ^ v for a in A))] = v
assert all(S in vec for S in supports)
# enumerate tilings again via complements: C' with A + C' = F_2^6, 0 in C'
comps = []
def rec(cs, used):
    if len(cs) == 8: comps.append(tuple(cs)); return
    x = next(i for i in range(64) if not used >> i & 1)
    for a in A:
        v = x ^ a
        m = sum(1 << (b ^ v) for b in A)
        if not used & m and (not cs or v > cs[-1] or True):
            rec(cs + [v], used | m)
rec([], 0)
tilings = {frozenset(c) for c in comps}
rep['tilings'] = len(tilings)
def is_subspace(Cs):
    Cs = set(Cs)
    return all((x ^ y) in Cs for x in Cs for y in Cs)
# a tiling's complement is defined up to translation; it is a coset of a subspace iff c0 + C' is a subspace
rep['tilings_with_subspace_complement'] = sum(1 for T in tilings if is_subspace({c ^ min(T) for c in T}))
# (2) nonintegral vertices
rng = np.random.default_rng(0); nonint = None; tried = 0
for trial in range(4000):
    c = rng.standard_normal(len(supports)); tried += 1
    r = linprog(c, A_eq=M, b_eq=np.ones(64), bounds=(0, None), method='highs-ds')
    w = r.x
    if np.max(np.minimum(np.abs(w), np.abs(1 - w))) > 1e-7:
        nonint = w; break
if nonint is not None:
    support = [(j, round(float(w), 6)) for j, w in enumerate(nonint) if w > 1e-9]
    rep['nonintegral_vertex_found_after'] = tried
    rep['nonintegral_vertex_weights'] = sorted({wt for _, wt in support})
    rep['nonintegral_vertex_support_size'] = len(support)
    # check it is a vertex: columns in its support are linearly independent
    cols = M[:, [j for j, _ in support]]
    rep['nonintegral_vertex_columns_independent'] = int(np.linalg.matrix_rank(cols)) == len(support)
else:
    rep['nonintegral_vertex_found_after'] = None
rep['fractional_tiling_polytope_dimension_bound'] = int(len(supports) - np.linalg.matrix_rank(M))
# (3) kernel identity and PSD
def f_bits(a, b): return ((a + b) * math.log2(a + b) - a * math.log2(a) - b * math.log2(b)) if a > 0 and b > 0 else 0.0
def f_int(a, b):
    g = lambda t: (1 - math.exp(-t * a)) * (1 - math.exp(-t * b)) / t ** 2 if t > 0 else 0.0
    return (quad(g, 0, 1, limit=200)[0] + quad(g, 1, np.inf, limit=200)[0]) / math.log(2)
pairs = [(0.3, 0.7), (1, 1), (0.01, 5), (2.5, 0.125), (10, 3)]
rep['identity_max_abs_error'] = max(abs(f_bits(a, b) - f_int(a, b)) for a, b in pairs)
rr = random.Random(1); mins = []
for _ in range(200):
    pts = [rr.uniform(0.001, 3) for _ in range(rr.randint(3, 25))]
    K = np.array([[f_bits(a, b) for b in pts] for a in pts])
    mins.append(float(np.linalg.eigvalsh(K).min()))
rep['psd_min_eigenvalue_over_200_random_Gram_matrices'] = min(mins)
for k, v in rep.items(): print(k, ':', v, flush=True)
json.dump(rep, open(os.path.join(out, 'circuit_followup.json'), 'w'), indent=1)
