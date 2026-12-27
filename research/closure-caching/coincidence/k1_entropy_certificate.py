"""Exact rational-polytope certificates for the k = 1 seed-entropy lower bound.

Part A reproduces ChatGPT's certificate for H(U) >= 19/8. Variables x = (p1..p5, d), d the tail mass after the five
largest seeds, coalesced into one atom (merging atoms cannot raise entropy). Constraints in every case:
  p1 >= p2 >= p3 >= p4 >= p5 >= 0, d >= 0, sum = 1, p1 <= 1/4, p1+p2+p3+p4 <= 7/8, d <= 1/16,
  p4+p5 <= p1+d, p4+p5 <= 1/3;
and one of A: p3 <= p4+d or C: p3+p5 <= p1+d, with one of D: p4 <= p5+d or E: p3+p4 <= 1/3.
(The branch d >= 1/16 is covered by majorization by q = (1/4,1/4,1/4,1/8,1/16,1/16), H(q) = 19/8.)

Part B is my extension. Variables y = (p1..p6, t), t the tail after six seeds. No branching on d: every
constraint is written as a disjunction that holds for every algorithm (the failure of a lemma's hypotheses):
  base: ordering, nonnegativity, sum = 1, p1 <= 1/4, p1+..+p4 <= 7/8;
  J4: p4 <= d4  or  (p3+p4 <= 1/3 and p3+p4 <= p1+d4),            d4 = p5+p6+t;
  J5: p5 <= d5  or  (p4+p5 <= 1/3 and p4+p5 <= p1+d5),            d5 = p6+t;
  M5 (ChatGPT's merging lemma): p3 <= p4+d5 or p5 <= d5 or p3+p5 <= p1+d5 or d5 >= 1/8;
  M6 (new triple-merging lemma): p3 <= p4+p5+t or p3+p4 <= p1+p6+t or p3+p6 <= p1+t or p6 <= t or p4 <= p6+t
      or t >= 1/8.
Tail: the atoms after the sixth are each at most p6, so they add at least t log2(t/p6) bits beyond the coalesced
atom; Part B splits into regions by the ratio t/p6 and adds the guaranteed bonus k*t (objective still concave).
Part B is run without M6 (a consistency check against 19/8) and with M6.
Vertices: all choices of (dim - 1) active inequalities plus the equality, solved exactly in rationals, kept if
feasible. Entropy comparisons are exact: with a common denominator D (a multiple of target's denominator) and
a_i = D x_i, H(x) >= target iff prod a_i^a_i * 2^(D * target) <= D^D (integers). 60-digit logarithms are reported
for reading only.
Usage: python k1_entropy_certificate.py outdir
"""
import sys, os, json, itertools, time
from fractions import Fraction as Fr
from math import lcm
from decimal import Decimal, getcontext
getcontext().prec = 60
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
def solve(A, b):
    n = len(A[0]); M = [list(r) + [bb] for r, bb in zip(A, b)]; rows = len(M); piv = []
    r = 0
    for c in range(n):
        p = next((i for i in range(r, rows) if M[i][c] != 0), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        iv = 1 / M[r][c]; M[r] = [v * iv for v in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]; M[i] = [v - f * w for v, w in zip(M[i], M[r])]
        piv.append(c); r += 1
    if r < n: return None
    return [M[i][n] for i in range(n)]
def vertices(n, ineqs):
    """ineqs: list of (a, b) meaning a.x <= b; equality sum x = 1."""
    V = set()
    for S in itertools.combinations(range(len(ineqs)), n - 1):
        A = [ineqs[i][0] for i in S] + [[Fr(1)] * n]; b = [ineqs[i][1] for i in S] + [Fr(1)]
        x = solve(A, b)
        if x is None: continue
        if all(sum(a_ * x_ for a_, x_ in zip(a, x)) <= bb for a, bb in ineqs): V.add(tuple(x))
    return V
def H_dec(x):
    return sum(-(Decimal(v.numerator) / Decimal(v.denominator)) * ((Decimal(v.numerator).ln() - Decimal(v.denominator).ln()) / Decimal(2).ln()) for v in x if v > 0)
def H_ge(x, target):
    """Exact test of H(x) >= target for rational target with integer target*D: prod a_i^a_i * 2^(target*D) <= D^D."""
    D = 1
    for v in x:
        if v > 0: D = lcm(D, v.denominator)
    T = target * D
    if T.denominator != 1:
        D *= T.denominator; T = target * D
    lhs = 1
    for v in x:
        if v > 0:
            a = int(v * D); lhs *= a ** a
    return lhs * 2 ** int(T) <= D ** D
def H_cmp(x, target):
    """Exact sign of H(x) - target: +1, 0 or -1."""
    D = 1
    for v in x:
        if v > 0: D = lcm(D, v.denominator)
    D = lcm(D, target.denominator)
    lhs = 2 ** int(target * D)
    for v in x:
        if v > 0:
            a = int(v * D); lhs *= a ** a
    rhs = D ** D
    return (lhs < rhs) - (lhs > rhs)
def lin(n, coeffs, rhs):  # coeffs dict index -> coefficient; returns (a, b) for a.x <= b
    a = [Fr(0)] * n
    for i, c in coeffs.items(): a[i] += Fr(c)
    return (a, Fr(rhs))
rep = {}
# ---------------- Part A ----------------
n = 6; P1, P2, P3, P4, P5, Dd = range(6)
base = [lin(n, {P2: 1, P1: -1}, 0), lin(n, {P3: 1, P2: -1}, 0), lin(n, {P4: 1, P3: -1}, 0), lin(n, {P5: 1, P4: -1}, 0),
        lin(n, {P5: -1}, 0), lin(n, {Dd: -1}, 0), lin(n, {P1: 1}, Fr(1, 4)), lin(n, {P1: 1, P2: 1, P3: 1, P4: 1}, Fr(7, 8)),
        lin(n, {Dd: 1}, Fr(1, 16)), lin(n, {P4: 1, P5: 1, P1: -1, Dd: -1}, 0), lin(n, {P4: 1, P5: 1}, Fr(1, 3))]
A_ = lin(n, {P3: 1, P4: -1, Dd: -1}, 0); C_ = lin(n, {P3: 1, P5: 1, P1: -1, Dd: -1}, 0)
D_ = lin(n, {P4: 1, P5: -1, Dd: -1}, 0); E_ = lin(n, {P3: 1, P4: 1}, Fr(1, 3))
target = Fr(19, 8)
partA = {}
for name, extra in (('AD', [A_, D_]), ('AE', [A_, E_]), ('CD', [C_, D_]), ('CE', [C_, E_])):
    V = vertices(n, base + extra)
    hs = sorted((H_dec(v), v) for v in V)
    partA[name] = dict(vertices=len(V), all_ge_19_8_exact=all(H_ge(v, target) for v in V),
                       min_H=str(hs[0][0])[:14], argmin=[str(c) for c in hs[0][1]])
    print('A', name, partA[name], flush=True)
q = (Fr(1, 4), Fr(1, 4), Fr(1, 4), Fr(1, 8), Fr(1, 16), Fr(1, 16))
partA['H_q_equals_19_8'] = H_cmp(q, target) == 0
rep['partA'] = partA
# ---------------- Part B ----------------
n = 7; p = list(range(6)); T = 6
def L(c, r): return lin(n, c, r)
baseB = [L({p[i + 1]: 1, p[i]: -1}, 0) for i in range(5)] + [L({p[5]: -1}, 0), L({T: -1}, 0), L({p[0]: 1}, Fr(1, 4)),
         L({p[0]: 1, p[1]: 1, p[2]: 1, p[3]: 1}, Fr(7, 8))]
d4 = {p[4]: 1, p[5]: 1, T: 1}; d5 = {p[5]: 1, T: 1}
def sub(c1, c2):
    r = dict(c1)
    for k_, v_ in c2.items(): r[k_] = r.get(k_, 0) - v_
    return r
J4 = [[L(sub({p[3]: 1}, d4), 0)], [L({p[2]: 1, p[3]: 1}, Fr(1, 3)), L(sub({p[2]: 1, p[3]: 1}, {**{p[0]: 1}, **d4}), 0)]]
J5 = [[L(sub({p[4]: 1}, d5), 0)], [L({p[3]: 1, p[4]: 1}, Fr(1, 3)), L(sub({p[3]: 1, p[4]: 1}, {**{p[0]: 1}, **d5}), 0)]]
M5 = [[L(sub({p[2]: 1}, {p[3]: 1, p[5]: 1, T: 1}), 0)], [L(sub({p[4]: 1}, d5), 0)],
      [L(sub({p[2]: 1, p[4]: 1}, {p[0]: 1, p[5]: 1, T: 1}), 0)], [L({p[5]: -1, T: -1}, Fr(-1, 8))]]
M6 = [[L(sub({p[2]: 1}, {p[3]: 1, p[4]: 1, T: 1}), 0)], [L(sub({p[2]: 1, p[3]: 1}, {p[0]: 1, p[5]: 1, T: 1}), 0)],
      [L(sub({p[2]: 1, p[5]: 1}, {p[0]: 1, T: 1}), 0)], [L(sub({p[5]: 1}, {T: 1}), 0)],
      [L(sub({p[3]: 1}, {p[5]: 1, T: 1}), 0)], [L({T: -1}, Fr(-1, 8))]]
K = 5
def tail_regions():
    """Region R_k with bonus k: tail atoms are at most p6, so the tail adds at least t*log2(t/p6) >= k*t bits.
    R_0: t <= 2 p6; R_k: 2^k p6 <= t <= 2^(k+1) p6 (1 <= k < K); R_K: t >= 2^K p6."""
    regs = [(0, [L({T: 1, p[5]: -2}, 0)])]
    for k in range(1, K):
        regs.append((k, [L({p[5]: 2 ** k, T: -1}, 0), L({T: 1, p[5]: -2 ** (k + 1)}, 0)]))
    regs.append((K, [L({p[5]: 2 ** K, T: -1}, 0)]))
    return regs
def run_B(groups, label):
    best = None; nv = 0; cases = 0; t0 = time.time(); seen = {}
    for k, reg in tail_regions():
        for combo in itertools.product(*groups):
            cases += 1
            ineqs = baseB + reg + [c for g in combo for c in g]
            for v in vertices(n, ineqs):
                if (v, k) in seen: continue
                h = H_dec(v) + k * (Decimal(v[T].numerator) / Decimal(v[T].denominator)); seen[(v, k)] = h; nv += 1
                if best is None or h < best[0]: best = (h, v, k)
    # exact check that every vertex objective is >= the reported minimum's rational floor bound
    res = dict(cases=cases, vertex_region_pairs=nv, min_objective=str(best[0])[:16], argmin=[str(c) for c in best[1]],
               argmin_region=best[2], seconds=round(time.time() - t0, 1))
    print('B', label, res, flush=True)
    return res, best, seen
def exact_floor(seen, target):
    """Exact: is H(v) + k t(v) >= target at every vertex?"""
    return all((target - k * v[T] <= 0) or H_cmp(v, target - k * v[T]) >= 0 for (v, k) in seen)
resB0, best0, seen0 = run_B([J4, J5, M5], 'without_M6')
resB0['all_ge_19_8_exact'] = exact_floor(seen0, target)
resB1, best1, seen1 = run_B([J4, J5, M5, M6], 'with_M6')
resB1['all_ge_19_8_exact'] = exact_floor(seen1, target)
for cand in (Fr(239, 100), Fr(24, 10), Fr(241, 100), Fr(242, 100), Fr(243, 100), Fr(245, 100)):
    resB1[f'all_ge_{cand}'] = exact_floor(seen1, cand)
rep['partB_without_M6'] = resB0; rep['partB_with_M6'] = resB1
json.dump(rep, open(os.path.join(out, 'k1_entropy_certificate.json'), 'w'), indent=1)
print(json.dumps(rep, indent=1))
