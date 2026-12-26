"""Probe of the sharp conjecture F_G(p) <= 7 + 7 R(p) under a reconstructed definition (no archive available).

Reconstruction:
  D = {a xor a' : a != a' in A}, the 28 protected directions (distinct, since A is a circuit);
  F_G(p) = sum over unordered pairs {x, y} with x xor y in D of f(p_x, p_y),
           f(a, b) = (a + b) h2(a / (a + b)) in bits;
  F = the feasible posterior supports: sets B with |L(B)| <= 4 for each of the 105 selected L (hereditary);
  R(p) = min over q in conv{1_B : B in F} of sum_x p_x log2(1/q_x)   (convex-corner entropy);
  R8(p) = the same over {q : 0 <= q <= 1, sum q <= 8} (water filling).
Sanity: p uniform on A gives F_G = 7, R = 0; p uniform on F_2^6 gives F_G = 28, R = 3. Both tight.
Tests here: (1) Cayley-graph spectrum of D; (2) p uniform on every linear subspace W (then F_G = |D meet W| and
R8 = log2(|W|/8)), against both bounds, with the exact R computed by Frank-Wolfe for the worst ones.
Usage: python sharp_inequality_probe.py outdir   (reads outdir/selected_obligations.txt)
"""
import sys, os, json, math, itertools, collections
import numpy as np
out = sys.argv[1]
A = [0, 2, 19, 20, 21, 28, 50, 62]
D = sorted({a ^ b for a, b in itertools.combinations(A, 2)})
assert len(D) == 28
rep = {}
# (1) spectrum: lambda_chi = sum_{d in D} (-1)^{<chi, d>}
lam = {chi: sum((-1) ** bin(chi & d).count('1') for d in D) for chi in range(64)}
rep['eigenvalue_multiset'] = dict(sorted(collections.Counter(lam.values()).items()))
print('eigenvalues', rep['eigenvalue_multiset'], flush=True)
# feasible-support test from the selected obligations
SEL = [frozenset(map(int, l.split())) for l in open(os.path.join(out, 'selected_obligations.txt'))]
def label(K):
    lab = [0] * 64; reps = {}
    for x in range(64):
        r = min(x ^ k for k in K); lab[x] = reps.setdefault(r, len(reps))
    return lab
LABS = [label(K) for K in SEL]
def feasible(B): return all(len({lab[x] for x in B}) <= 4 for lab in LABS)

def rank(vs):
    rows = []
    for v in vs:
        for r in rows: v = min(v, v ^ r)
        if v: rows.append(v)
    return len(rows)
def span(gens):
    S = {0}
    for g in gens: S |= {s ^ g for s in S}
    return frozenset(S)
subspaces = {0: {frozenset([0])}}
for d in range(1, 6):            # grow each (d-1)-dim subspace by one vector outside it
    subspaces[d] = {frozenset(W | {w ^ v for w in W}) for W in subspaces[d - 1] for v in range(64) if v not in W}
assert [len(subspaces[d]) for d in range(1, 6)] == [63, 651, 1395, 651, 63]
# all feasible supports, as 64-bit masks: DFS for those containing 0, then all translates (translation invariance)
feas0 = []
def dfs0(B, labsets, start):
    feas0.append(sum(1 << x for x in B))
    for x in range(start, 64):
        nl = []; ok = True
        for lab, s in zip(LABS, labsets):
            t = s | (1 << lab[x])
            if bin(t).count('1') > 4: ok = False; break
            nl.append(t)
        if ok: dfs0(B + [x], nl, x + 1)
dfs0([0], [1 << lab[0] for lab in LABS], 1)
allfeas = set()
for m in feas0:
    pts = [x for x in range(64) if m >> x & 1]
    for v in range(64): allfeas.add(sum(1 << (x ^ v) for x in pts))
allfeas = np.array(sorted(allfeas), dtype=np.uint64)
MAT = ((allfeas[:, None] >> np.arange(64, dtype=np.uint64)[None, :]) & np.uint64(1)).astype(np.float32)
print('feasible supports', len(allfeas), flush=True)
def max_weight_feasible(ground, w):
    j = int(np.argmax(MAT @ w.astype(np.float32)))
    return [x for x in range(64) if MAT[j, x] > 0]
def R_exact(p, iters=300):
    """Frank-Wolfe for max_q sum p log2 q over conv of feasible indicators; returns (upper bound, FW gap)."""
    S = [x for x in range(64) if p[x] > 0]
    q = np.zeros(64); q[S] = 1.0 / len(S)            # mixture of singletons is in the corner
    for k in range(iters):
        grad = np.zeros(64); grad[S] = p[S] / q[S]
        v = np.zeros(64); v[max_weight_feasible(S, grad)] = 1.0
        lo, hi = 0.0, 1.0
        for _ in range(50):
            m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            f1 = np.sum(p[S] * np.log2((1 - m1) * q[S] + m1 * v[S]))
            f2 = np.sum(p[S] * np.log2((1 - m2) * q[S] + m2 * v[S]))
            if f1 < f2: lo = m1
            else: hi = m2
        q = (1 - lo) * q + lo * v
    primal = -np.sum(p[S] * np.log2(q[S]))
    grad = np.zeros(64); grad[S] = p[S] / q[S] / math.log(2)
    v = np.zeros(64); v[max_weight_feasible(S, grad)] = 1.0
    return primal, float(np.dot(grad, v - q))
def f(a, b): return 0.0 if a == 0 or b == 0 else (a + b) * math.log2(a + b) - a * math.log2(a) - b * math.log2(b)
def FG(p): return sum(f(p[x], p[x ^ d]) for x in range(64) for d in D if x < x ^ d)
def R8(p):
    ps = sorted((v for v in p if v > 0), reverse=True)
    # water filling: q_x proportional to p_x, capped at 1, total 8
    n = len(ps)
    for k in range(n + 1):          # k largest capped at 1
        rest = sum(ps[k:])
        if rest == 0: return 0.0
        c = (8 - k) / rest
        if k == n or ps[k] * c <= 1:
            if k > 0 and ps[k - 1] * c < 1 - 1e-12: continue
            return -sum(v * math.log2(min(1, v * c)) for v in ps)
    return 0.0
rows = []
for d in range(1, 6):
    for W in subspaces[d]:
        p = np.zeros(64); p[list(W)] = 1 / len(W)
        rows.append((d, len(D) and sum(1 for x in D if x in W), W))
worst = {}
for d, dw, W in rows:
    worst.setdefault(d, []).append((dw, W))
summary = {}
for d in range(1, 6):
    vals = sorted(worst[d], key=lambda t: -t[0])
    top = vals[0]
    p = np.zeros(64); p[list(top[1])] = 1 / len(top[1])
    fg = FG(p); r8 = R8(p)
    prim, gap = R_exact(p)
    summary[d] = dict(points=2 ** d, max_D_in_W=top[0], distribution_of_D_in_W=dict(sorted(collections.Counter(v for v, _ in vals).items())),
                      FG=round(fg, 6), R8=round(r8, 6), bound_R8=round(7 + 7 * r8, 6), R_upper=round(prim, 6),
                      R_lower=round(prim - gap, 6), bound_R_upper=round(7 + 7 * prim, 6), slack_R8=round(7 + 7 * r8 - fg, 6))
rep['uniform_on_subspaces'] = summary
# sanity cases
pa = np.zeros(64); pa[A] = 1 / 8
pu = np.full(64, 1 / 64)
rep['sanity'] = dict(FG_unif_A=FG(pa), R8_unif_A=R8(pa), FG_unif_all=FG(pu), R8_unif_all=R8(pu), R_unif_all=R_exact(pu, 50))
for k, v in rep.items(): print(k, ':', v, flush=True)
json.dump({k: ({str(a): b for a, b in v.items()} if isinstance(v, dict) else v) for k, v in rep.items()},
          open(os.path.join(out, 'sharp_inequality_probe.json'), 'w'), indent=1, default=str)
