"""Exact checks for ChatGPT's storage results with overlapping supports (orthogonal-array extraction).

Instance: A = {0,2,19,20,21,28,50,62}, C = {0,3,13,14,52,55,57,58} in F_2^6 (integers as bit vectors). D = the 28
differences of A. The 105 obligations are the 3-dimensional kernels K = span of the four pair differences of a
perfect matching of A; a support B is feasible iff it meets at most 4 cosets of every K.
Checks:
 1. every translate A + v meets C in exactly one point (all 64 translates);
 2. a nonzero vector lies in 15 obligation kernels if it is in D and in 9 otherwise (the 15 in the counting bound);
 3. the 8-cliques of Cay(F_2^6, D) are exactly the 64 translates of A, all feasible; no translate extends to a
    feasible 9-set; exhaustive enumeration of feasible supports containing 0 confirms the largest size is 8 and the
    8-point ones are translates of A;
 4. the arithmetic of the entropy bound: Plotkin's bound for length 10, distance 9, alphabet 8; the majorizing
    vector's sum and delta <= c; the lower bounds at r = 2 (B = 36) and r = 3 (B = 288), in exact rationals and
    50-digit logarithms;
 5. the ovoid columns (1, x, y, x^2 + xy + y^2) and (0, 0, 0, 1) over F_8: Q anisotropic, all 43,680 triples of
    columns independent (so the code has strength 3: an OA(8^4, 65, 8, 3));
 6. the hyperoval [10, 3] code over F_8: all 120 column triples independent.
Usage: python storage_oa_audit.py outdir
"""
import sys, os, json, itertools, time
from fractions import Fraction
from decimal import Decimal, getcontext
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
A = [0, 2, 19, 20, 21, 28, 50, 62]; Cset = {0, 3, 13, 14, 52, 55, 57, 58}
V = range(64)
rep = {}
# 1. transversal
rep['translates_meet_C_once'] = all(len({a ^ v for a in A} & Cset) == 1 for v in V)
# 2. obligation kernels
D = sorted({A[i] ^ A[j] for i in range(8) for j in range(i + 1, 8)})
assert len(D) == 28
def matchings(vs):
    vs = list(vs)
    if not vs: yield (); return
    a0 = vs[0]
    for b in vs[1:]:
        rest = [v for v in vs if v not in (a0, b)]
        for m in matchings(rest): yield ((a0, b),) + m
def span(vs):
    s = {0}
    for v in vs: s |= {x ^ v for x in s}
    return frozenset(s)
kernels = sorted({span([A[i] ^ A[j] for i, j in m]) for m in matchings(range(8))}, key=sorted)
rep['n_kernels'] = len(kernels); rep['kernel_dims_3'] = all(len(K) == 8 for K in kernels)
cnt = {v: sum(v in K for K in kernels) for v in range(1, 64)}
rep['count_in_D'] = sorted({cnt[v] for v in D}); rep['count_not_in_D'] = sorted({cnt[v] for v in range(1, 64) if v not in D})
cosets = [{x: min(x ^ k for k in K) for x in V} for K in kernels]
def feasible(Bs): return all(len({cs[x] for x in Bs}) <= 4 for cs in cosets)
# 3. cliques
Dset = set(D)
adj = {x: {x ^ d for d in D} for x in V}
cliques = []
def grow(cl, cand):
    if len(cl) == 8: cliques.append(frozenset(cl)); return
    for y in sorted(cand):
        if y > max(cl): grow(cl + [y], cand & adj[y])
for x in V: grow([x], adj[x])
transl = {frozenset(a ^ v for a in A) for v in V}
rep['n_8cliques'] = len(set(cliques)); rep['cliques_are_translates'] = set(cliques) == transl
rep['translates_feasible'] = all(feasible(T) for T in transl)
rep['no_feasible_9_extension'] = not any(feasible(T | {y}) for T in transl for y in V if y not in T)
t0 = time.time(); sizes = {}; eight = set()
cidx = [[sorted(set(cs.values())).index(cs[x]) for cs in cosets] for x in V]  # coset index of x for each kernel
def dfs(Bs, masks, last):
    sizes[len(Bs)] = sizes.get(len(Bs), 0) + 1
    if len(Bs) == 8: eight.add(frozenset(Bs))
    for y in range(last + 1, 64):
        nm = [m | 1 << i for m, i in zip(masks, cidx[y])]
        if all(bin(m).count('1') <= 4 for m in nm): dfs(Bs + [y], nm, y)
dfs([0], [1 << i for i in cidx[0]], 0)
rep['feasible_sets_containing_0_by_size'] = sizes; rep['enum_seconds'] = round(time.time() - t0, 1)
rep['eight_sets_containing_0_are_translates'] = all(E in transl for E in eight) and len(eight) == sum(1 for T in transl if 0 in T)
# 4. arithmetic
getcontext().prec = 50
def lg(x): return (Decimal(x.numerator).ln() - Decimal(x.denominator).ln()) / Decimal(2).ln()
q, n, dmin = 8, 10, 9
theta = Fraction(q - 1, q)
rep['plotkin_bound_len10_d9'] = str(Fraction(dmin) / (dmin - theta * n))
bounds = {}
for r, Bc in ((2, 36), (3, 36 * 8)):
    L = 8 ** r; c = Fraction(2 * L - 1, 2 * L * L); delta = Fraction(L - Bc, 2 * L * L)
    s = Fraction(Bc, L) + (L - Bc) * c + delta
    H = lg(Fraction(L)) + (L - Bc) * Decimal(c.numerator) / Decimal(c.denominator) * lg(1 / (L * c)) + Decimal(delta.numerator) / Decimal(delta.denominator) * lg(1 / (L * delta))
    bounds[r] = dict(L=L, B=Bc, c=str(c), delta=str(delta), sum_is_one=(s == 1), delta_le_c=(delta <= c), H_lower=str(H)[:16], gap_above_3r=str(H - 3 * r)[:12])
rep['entropy_bounds'] = bounds
# 5. F_8 arithmetic, modulus x^3 + x + 1
def gmul(a, b):
    p = 0
    for i in range(3):
        if b >> i & 1: p ^= a << i
    for i in (4, 3):
        if p >> i & 1: p ^= 0b1011 << (i - 3)
    return p
F = range(8)
Q = lambda x, y: gmul(x, x) ^ gmul(x, y) ^ gmul(y, y)
rep['Q_anisotropic'] = all(Q(x, y) != 0 for x in F for y in F if (x, y) != (0, 0))
cols = [(1, x, y, Q(x, y)) for x in F for y in F] + [(0, 0, 0, 1)]
inv = {a: next(b for b in F if gmul(a, b) == 1) for a in range(1, 8)}
def rank(rows):
    rows = [list(r) for r in rows]; rk = 0; ncol = len(rows[0])
    for col in range(ncol):
        piv = next((i for i in range(rk, len(rows)) if rows[i][col]), None)
        if piv is None: continue
        rows[rk], rows[piv] = rows[piv], rows[rk]
        iv = inv[rows[rk][col]]; rows[rk] = [gmul(iv, v) for v in rows[rk]]
        for i in range(len(rows)):
            if i != rk and rows[i][col]:
                f = rows[i][col]; rows[i] = [v ^ gmul(f, w) for v, w in zip(rows[i], rows[rk])]
        rk += 1
    return rk
trip = list(itertools.combinations(cols, 3))
rep['ovoid_columns'] = len(cols); rep['ovoid_triples'] = len(trip)
rep['ovoid_all_triples_independent'] = all(rank(t) == 3 for t in trip)
# 6. hyperoval [10,3] over F_8: conic (1, t, t^2) plus (0,1,0) nucleus and (0,0,1)
hcols = [(1, t, gmul(t, t)) for t in F] + [(0, 1, 0), (0, 0, 1)]
ht = list(itertools.combinations(hcols, 3))
rep['hyperoval_triples'] = len(ht); rep['hyperoval_all_triples_independent'] = all(rank(t) == 3 for t in ht)
json.dump(rep, open(os.path.join(out, 'storage_oa_audit.json'), 'w'), indent=1, default=str)
for k_, v_ in rep.items(): print(k_, v_)
