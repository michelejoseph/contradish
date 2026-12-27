"""Exact checks for SCHUBERT_AF.md (proof of the Schubert-cell query law via Alon-Furedi, and its consequences).
numpy only, offline. Uses the lattice definitions of hidden_checks.py (same folder; definitions only).

A  The grid representation: for every cell tried, every W in the fiber and every query vector v,
   "v in W" holds exactly when sum_i a_i u_i = tail(v) with a_i = v_{j_i}, u_i the hidden row tails
   (padded into the common coordinate space of the last row). Also: each row ranges over all of F_q^{f_i}
   independently (the fiber is the full product).
B  Residual frontier. R(t) = min over adaptive t-query strategies of max over W of the number of fiber elements
   still consistent, against the Alon-Furedi minimum product m(t) = min{prod y_i : 1 <= y_i <= q^{f_i},
   sum y_i >= sum q^{f_i} - t}. Same for the decision (rows 1..k-1), against m over the first k-1 rows.
   Also the non-adaptive axis strategy's worst case.
C  Nested caches W1 < W2 with both membership oracles: exact query complexity against
   sum over W2's rows + sum over W1's rows inside W2, and the residual frontier against Alon-Furedi on the joint grid.
D  The advice theorem: the value V_M of a small recognition game by linear programming, the binary-KL rate,
   and the two classical special cases (q-ary guessing: V = 1/q; full recognition: log2(1/V) = log2 tau*).
"""
import os, sys, csv, math, itertools, random
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'hidden_checks.py')).read().split('# ---------------- A: fiber sizes')[0]
ns = {}; exec(src, ns)
all_subspaces, std_flag, profile, dim = ns['all_subspaces'], ns['std_flag'], ns['profile'], ns['dim']
rows = []
rng = random.Random(7)

def cell(n, q, J):
    V, idx, span, levels = all_subspaces(n, q)
    F = std_flag(n, q, span)
    objs = [W for W in levels[len(J)] if profile(W, F, lambda S: dim(S, q)) == J]
    return V, F, objs

def echelon_rows(W, V, J, n, q):
    """reduced echelon rows of W with pivots J (1-based positions in flag order, coordinate j-1)."""
    vecs = [V[i] for i in W]
    out = []
    for j in J:
        cands = [v for v in vecs if v[j - 1] == 1 and all(v[jj - 1] == 0 for jj in J if jj != j) and all(v[c] == 0 for c in range(j, n))]
        assert len(cands) == 1, (J, j, len(cands))
        out.append(cands[0])
    return out

def point_reps(V, q):
    reps = []
    for i, v in enumerate(V):
        if any(v):
            lead = next(c for c in v if c)
            if lead == 1: reps.append(i)
    return reps

# ---------------- A: grid representation ----------------
for n, q, J in [(4, 2, (2, 4)), (5, 2, (2, 4, 5)), (5, 2, (3, 5)), (4, 3, (2, 4)), (4, 3, (2, 3)), (6, 2, (2, 3, 6))]:
    V, F, objs = cell(n, q, J)
    k = len(J); nonpiv = [c for c in range(1, n + 1) if c not in J and c < J[-1]]
    tails = []
    for W in objs:
        R = echelon_rows(W, V, J, n, q)
        tails.append([tuple(r[c - 1] for c in nonpiv) for r in R])
    # product check: each row i ranges over all q^{f_i} tails supported on columns < j_i, independently
    f = [j - i for i, j in enumerate(J, 1)]
    sets = [set(t[i] for t in tails) for i in range(k)]
    product_ok = all(len(sets[i]) == q ** f[i] for i in range(k)) and len(set(map(tuple, tails))) == len(objs) == math.prod(q ** x for x in f)
    support_ok = all(all(t[i][m] == 0 for m, c in enumerate(nonpiv) if c > J[i]) for t in tails for i in range(k))
    bad = 0
    for vi in point_reps(V, q):
        v = V[vi]
        a = [v[j - 1] for j in J]
        beyond = any(v[c] for c in range(J[-1], n))
        tv = tuple(v[c - 1] for c in nonpiv)
        for W, t in zip(objs, tails):
            pred = (not beyond) and any(a) and all((sum(a[i] * t[i][m] for i in range(k)) - tv[m]) % q == 0 for m in range(len(nonpiv)))
            if pred != (vi in W): bad += 1
    rows.append(('A', f'F_{q}^{n}, J={J}, f={tuple(f)}, fiber {len(objs)}', f'product grid: {product_ok}; supports below pivots: {support_ok}',
                 f'membership vs sum a_i u_i = tail(v): {bad} disagreements over {len(point_reps(V, q)) * len(objs)} pairs'))
    print(rows[-1], flush=True)

# ---------------- minimax with a query budget ----------------
def residual(N, masks, labels, T):
    """R[t] = min over adaptive strategies with t queries of max over targets of #distinct labels still consistent."""
    full = (1 << N) - 1
    Q = sorted(set(m for m in masks if m and m != full))
    memo = {}
    def nlab(S): return len({labels[i] for i in range(N) if S >> i & 1})
    def R(S, t):
        key = (S, t)
        if key in memo: return memo[key]
        best = nlab(S)
        if t > 0 and best > 1:
            seen = set()
            for y in Q:
                a = S & y
                if a == 0 or a == S or a in seen: continue
                b = S & ~y; seen.add(a); seen.add(b)
                v = max(R(a, t - 1), R(b, t - 1))
                if v < best:
                    best = v
                    if best == 1: break
        memo[key] = best; return best
    return [R(full, t) for t in range(T + 1)]

def af_min(hs, t):
    """Alon-Furedi minimum product over 1 <= y_i <= h_i with sum y_i >= sum h_i - t (by exhaustive search)."""
    target = sum(hs) - t
    best = math.inf
    for ys in itertools.product(*[range(1, h + 1) for h in hs]):
        if sum(ys) >= target: best = min(best, math.prod(ys))
    return best

def axis_worst(hs, t):
    """non-adaptive axis strategy: best allocation of t coordinate tests, worst case = all answers 'no'"""
    best = math.inf
    for alloc in itertools.product(*[range(0, h) for h in hs]):
        if sum(alloc) <= t: best = min(best, math.prod(h - a for h, a in zip(hs, alloc)))
    return best

# ---------------- B: residual frontier for single cells ----------------
for n, q, J in [(4, 2, (2, 4)), (4, 2, (3, 4)), (5, 2, (2, 5)), (5, 2, (2, 4, 5)), (4, 3, (2, 4)), (3, 3, (3,)), (4, 2, (2, 3, 4)), (4, 3, (2, 3, 4)), (5, 2, (3, 4, 5))]:
    V, F, objs = cell(n, q, J)
    masks = [sum(1 << t for t, W in enumerate(objs) if vi in W) for vi in point_reps(V, q)]
    f = [j - i for i, j in enumerate(J, 1)]; hs = [q ** x for x in f]
    T = sum(h - 1 for h in hs)
    Rr = residual(len(objs), masks, list(range(len(objs))), T)
    AF = [af_min(hs, t) for t in range(T + 1)]
    AX = [axis_worst(hs, t) for t in range(T + 1)]
    keep = F[J[-1] - 1]; lab = [W & keep for W in objs]; mp = {x: i for i, x in enumerate(set(lab))}
    Td = sum(h - 1 for h in hs[:-1])
    Rd = residual(len(objs), masks, [mp[x] for x in lab], Td)
    AFd = [af_min(hs[:-1], t) if hs[:-1] else 1 for t in range(Td + 1)]
    rows.append(('B', f'F_{q}^{n}, J={J}, grid sizes {hs}', f'exact R(t) {Rr}; Alon-Furedi m(t) {AF}; axis {AX}; equal: {Rr == AF == AX}',
                 f'decision R(t) {Rd}; m over first k-1 rows {AFd}; equal: {Rd == AFd}'))
    print(rows[-1], flush=True)

# ---------------- C: nested caches with two membership oracles ----------------
def nested_case(n, q, J2, J1):
    V, idx, span, levels = all_subspaces(n, q)
    F = std_flag(n, q, span)
    h = lambda S: dim(S, q)
    W2s = [W for W in levels[len(J2)] if profile(W, F, h) == J2]
    pairs = [(W1, W2) for W2 in W2s for W1 in levels[len(J1)] if W1 <= W2 and profile(W1, F, h) == J1]
    reps = point_reps(V, q)
    masks = [sum(1 << t for t, p in enumerate(pairs) if vi in p[o]) for o in (0, 1) for vi in reps]
    J1rel = tuple(J2.index(j) + 1 for j in J1)
    f2 = [j - i for i, j in enumerate(J2, 1)]; f1 = [j - i for i, j in enumerate(J1rel, 1)]
    hs = [q ** x for x in f2 + f1]
    pred = sum(x - 1 for x in hs)
    size_ok = len(pairs) == math.prod(hs)
    T = pred
    Rr = residual(len(pairs), masks, list(range(len(pairs))), T)
    AF = [af_min(hs, t) for t in range(T + 1)]
    Q = next(t for t, r in enumerate(Rr) if r == 1)
    rows.append(('C', f'F_{q}^{n}, W2 profile {J2}, W1 profile {J1} (inside W2: {J1rel}), pairs {len(pairs)}',
                 f'size = product of grid sizes {hs}: {size_ok}; exact Q {Q} vs predicted {pred}',
                 f'residual R(t) {Rr}; Alon-Furedi on joint grid {AF}; equal: {Rr == AF}'))
    print(rows[-1], flush=True)
# F_3^4 with W2 = (2,4), W1 = (4) (81 pairs, two oracles) did not finish in six minutes on 2026-12-25; it runs only
# with --hard and is not counted in SCHUBERT_AF.md.
for n, q, J2, J1 in [(4, 2, (2, 4), (2,)), (4, 2, (2, 4), (4,)), (4, 2, (3, 4), (3,)), (4, 2, (2, 3, 4), (3, 4)),
                     (4, 2, (2, 3, 4), (2, 4)), (5, 2, (2, 4, 5), (4,)), (4, 2, (1, 3, 4), (3,))] + \
                    ([(4, 3, (2, 4), (4,))] if '--hard' in sys.argv else []):
    nested_case(n, q, J2, J1)
sys.argv = [a for a in sys.argv if a != '--hard']

# ---------------- D: the advice theorem's ingredients ----------------
def game_value(A):
    """max over mixed strategies mu on columns (strategies) of min over rows (hits) of sum mu_j A[h, j]; LP by scipy."""
    from scipy.optimize import linprog
    H, P = A.shape
    c = np.zeros(P + 1); c[-1] = -1
    A_ub = np.hstack([-A, np.ones((H, 1))]); b_ub = np.zeros(H)
    A_eq = np.hstack([np.ones((1, P)), np.zeros((1, 1))]); b_eq = [1]
    r = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=[(0, None)] * P + [(None, None)])
    return -r.fun
def dkl(a, v):
    t = 0.0
    if a > 0: t += a * math.log2(a / v)
    if a < 1: t += (1 - a) * math.log2((1 - a) / (1 - v))
    return t
for qq in (2, 3, 4):
    A = np.eye(qq)  # guessing: strategy j recognizes hit j only
    Vv = game_value(A)
    a = 0.7
    hq = -(1 - a) * math.log((1 - a) / (qq - 1), qq) - a * math.log(a, qq) if a < 1 else 0
    rows.append(('D', f'{qq}-ary guessing (identity relation)', f'V = {Vv:.4f} (1/q = {1/qq:.4f})',
                 f'D(0.7||V) = {dkl(a, Vv):.4f} bits; (1 - h_q(0.3))*log2 q = {(1 - (-(0.3) * math.log(0.3 / (qq - 1), qq) - 0.7 * math.log(0.7, qq))) * math.log2(qq):.4f}'))
    print(rows[-1], flush=True)
# a random sound-recognition relation: which (hit) pairs each summary strategy recognizes
A = (np.random.default_rng(3).random((5, 7)) < 0.4).astype(float)
A[A.sum(1) == 0, 0] = 1
Vv = game_value(A)
rows.append(('D', 'random 5 hits x 7 strategies relation', f'V = {Vv:.4f}; full recognition rate log2(1/V) = {math.log2(1 / Vv):.4f} = log2 of the fractional cover number',
             f'rates D(a||V) for a = 0.6, 0.8, 0.95: ' + ', '.join(f'{dkl(a, Vv):.4f}' if a > Vv else '0' for a in (0.6, 0.8, 0.95))))
print(rows[-1], flush=True)

if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['part', 'setting', 'result', 'result 2']); w.writerows(rows)
