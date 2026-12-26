"""Robust exclusion balls around six-atom reference laws (ENTROPY_RIGIDITY_AUDIT.md, section 7).

Lemma (generalizing ChatGPT's two forbidden neighbourhoods). Let q be a law on six colours with masses in (1/D)Z,
D even. If TV(p, q) < 1/(2D) for a feasible law p (any tail), then every triangle holding a tracked colour projects onto
a pattern admissible at q: three disjoint nonempty sets of equal q-mass whose common mass w_q satisfies
w_q + q_i <= 1/2 for every participating colour i. The tracked part of every corner is a corner of its pattern, and the
tracked colours are partitioned at every vertex by those parts. So the integer-incidence system of q, built from the
admissible patterns only, has a solution with sum b = N. If it has none, no feasible law at N lies within TV 1/(2D)
of q.

All N = 2^d at once: the integer solutions form the integer points of a rational cone C. Let V be its linear span (the
variables that can be positive, with the equations). C has nonempty interior in V, so its integer points generate the
lattice V cap Z^n, and the values of sum b on them form a semigroup whose group is G Z, G = gcd of sum b over an
integer basis of that lattice. If C = {0} or G has an odd prime factor, no N = 2^d is attained.

Usage: python robust_balls.py OUT.json [q1,...,q6 ...]   (integer masses, any denominator)
"""
import sys, json, itertools, math
from fractions import Fraction as Fr
from math import gcd
from functools import reduce
import z3

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from seven_atom_search import TRI, corners_of, triples
TRI[5] = triples(5); TRI[4] = triples(4)


def system_parts(q):
    n = len(q); full = (1 << n) - 1; M = sum(q)
    s = [0] * (full + 1)
    for m in range(1, full + 1):
        low = m & -m; s[m] = s[m ^ low] + q[low.bit_length() - 1]
    def ok(t):
        if not (s[t[0]] == s[t[1]] == s[t[2]]): return False
        pmax = max(q[i] for i in range(n) if (t[0] | t[1] | t[2]) >> i & 1)
        return 2 * (s[t[0]] + pmax) <= M          # w_q + q_max <= 1/2
    types = [t for t in TRI[n] if ok(t)]
    byBit = {}
    for c in sorted(set(c for t in types for c in corners_of(t))):
        for i in range(n):
            if c >> i & 1: byBit.setdefault(1 << i, []).append(c)
    vs = []
    def rec(used, parts):
        if used == full: vs.append(tuple(sorted(parts))); return
        free = full & ~used; low = free & -free
        for c in byBit.get(low, []):
            if c & used == 0: rec(used | c, parts + [c])
    rec(0, [])
    verts = sorted(set(vs))
    masks = sorted(set(c for v in verts for c in v) | set(c for t in types for c in corners_of(t)))
    # rows: for each mask W, corners(W) - slots(W) = 0; columns: types then vertex types
    rows = []
    for W in masks:
        rows.append([sum(1 for c in corners_of(t) if c == W) for t in types] + [-sum(1 for c in v if c == W) for v in verts])
    sumb = [0] * len(types) + [1] * len(verts)
    return types, verts, rows, sumb


def positive_support(rows, ncol):
    """columns that are positive in some nonnegative solution (exact, z3 over the rationals)"""
    xs = [z3.Real(f'x{j}') for j in range(ncol)]
    base = [x >= 0 for x in xs] + [z3.Sum([r[j] * xs[j] for j in range(ncol) if r[j]] + [z3.RealVal(0)]) == 0 for r in rows]
    sup = []
    for j in range(ncol):
        S = z3.Solver(); S.add(base + [xs[j] >= 1])
        if S.check() == z3.sat: sup.append(j)
    return sup


def integer_kernel(A):
    """basis of {x in Z^n : A x = 0} by unimodular column operations (A integer, m x n)"""
    m, n = len(A), len(A[0]) if A else 0
    A = [row[:] for row in A]
    U = [[int(i == j) for j in range(n)] for i in range(n)]   # columns of U track the operations
    col = 0
    for r in range(m):
        if col >= n: break
        while True:
            nz = [j for j in range(col, n) if A[r][j] != 0]
            if not nz: break
            p = min(nz, key=lambda j: abs(A[r][j]))
            for M_ in (A, U):
                for row in M_: row[col], row[p] = row[p], row[col]
            done = True
            for j in range(col + 1, n):
                if A[r][j]:
                    f = A[r][j] // A[r][col]
                    for M_ in (A, U):
                        for row in M_: row[j] -= f * row[col]
                    if A[r][j]: done = False
            if done: break
        if any(A[r][j] for j in range(col, n)): col += 1
    return [[U[i][j] for i in range(n)] for j in range(col, n)]


def check_ball(q):
    q = [x for x in q if x > 0]; M = sum(q); g = reduce(gcd, q); q = [x // g for x in q]; M //= g
    D = M if M % 2 == 0 else 2 * M
    types, verts, rows, sumb = system_parts(q)
    out = dict(q=q, D=D, radius=str(Fr(1, 2 * D)), patterns=len(types), vertex_types=len(verts))
    if not types or not verts: out.update(all_powers_of_two_excluded=True, why='no pattern or vertex type'); return out
    ncol = len(types) + len(verts)
    sup = positive_support(rows, ncol)
    if not any(j >= len(types) for j in sup):
        out.update(all_powers_of_two_excluded=True, why='cone is {0} (no rational solution)'); return out
    A = [[r[j] for j in sup] for r in rows]
    K = integer_kernel(A)
    Gs = [sum(sumb[sup[i]] * k[i] for i in range(len(sup))) for k in K]
    G = abs(reduce(gcd, Gs, 0))
    odd = G
    while odd % 2 == 0 and odd: odd //= 2
    out.update(support=len(sup), kernel_rank=len(K), G=G,
               all_powers_of_two_excluded=(G == 0 or odd > 1), why=f'gcd of sum b over the solution lattice is {G}')
    # cross-check with direct integer feasibility at small N
    out['int_feasible'] = {}
    for N in (8, 16, 32, 64):
        a = [z3.Int(f'a{j}') for j in range(ncol)]
        S = z3.Solver(); S.add([x >= 0 for x in a]); S.add(z3.Sum([a[j] for j in range(ncol) if sumb[j]]) == N)
        for r in rows: S.add(z3.Sum([r[j] * a[j] for j in range(ncol) if r[j]] + [z3.IntVal(0)]) == 0)
        out['int_feasible'][N] = str(S.check())
    return out


if __name__ == '__main__':
    qs = [list(map(int, a.split(','))) for a in sys.argv[2:]] or [[4, 4, 3, 2, 2, 1], [3, 3, 2, 2, 1, 1], [1] * 6]
    res = [check_ball(q) for q in qs]
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
    for r in res: print(r)
