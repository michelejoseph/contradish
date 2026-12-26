"""Audit of ChatGPT's prior-aware operational characterization, on small exact instances.

Instance: V = F_2^2 (4 points, uniform), protected graph K4 (Delta = 3), recovery family F = sets of size <= 2.
R(p) = convex-corner entropy of F = min -sum p log2 a over {0 <= a <= 1, sum a <= 2} (water-filling).
 (a) g_U(h) = max E F(p) s.t. E p = U, E R(p) <= h, by an LP over a grid of posteriors (lower bound), and the
     linear certificate F(p) <= 1 + 2 R(p) checked on the grid and on random p (upper bound): g_U(h) = 1 + 2h on [0,1].
 (b) Single-letter MI-budget scheme at h = 1/2 built as an explicit channel: exact remaining confusion 2 per block.
 (c) Cross-block XOR scheme, m = 2: M = X1 + X2, K = which coset of <e> holds X1. Exact I(X^2;K|M), H(K|M),
     list sizes, and remaining confusion per block for two observers: one holding M only (marginal), one holding
     M and X_{-i} (the observer of INVARIANT.md Theorem 1).
 (d) Nonuniform prior on one edge: g_{P0}(h) versus the profile without the mean constraint.
 (e) Korner entropies of the Z24 pair under nonuniform laws, with Frank-Wolfe duality gaps (follow-up to
     verify_z24_certificate.py).
Usage: python operational_audit.py outdir
"""
import sys, os, json, itertools, math
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
out = sys.argv[1]
def f(a, b):
    s = a + b
    if s == 0: return 0.0
    return s * math.log2(s) - (a * math.log2(a) if a > 0 else 0) - (b * math.log2(b) if b > 0 else 0)
def F(p): return sum(f(p[i], p[j]) for i, j in itertools.combinations(range(len(p)), 2))
def R(p, cap=2):
    p = np.asarray(p, float); n = len(p)
    if (p > 0).sum() <= cap: return 0.0
    # water-filling: a_x = min(1, lam p_x), sum a = cap
    lo, hi = 0.0, 1e9
    for _ in range(200):
        lam = (lo + hi) / 2
        if np.minimum(1, lam * p).sum() > cap: hi = lam
        else: lo = lam
    a = np.minimum(1, lo * p)
    return float(-sum(pi * math.log2(ai) for pi, ai in zip(p, a) if pi > 0))
rep = {}
# (a)
K = 24
grid = [np.array(c) / K for c in itertools.product(range(K + 1), repeat=4) if sum(c) == K]
Fv = np.array([F(p) for p in grid]); Rv = np.array([R(p) for p in grid])
cert_viol = float(max(Fv - (1 + 2 * Rv)))
rng = np.random.default_rng(0); rv = 0.0
for _ in range(20000):
    p = rng.dirichlet(np.ones(4) * rng.choice([0.1, 0.5, 1, 3]))
    rv = max(rv, F(p) - 1 - 2 * R(p))
P = np.array(grid).T
g = {}
for h in (0, 0.25, 0.5, 0.75, 1.0):
    res = linprog(-Fv, A_ub=[Rv], b_ub=[h], A_eq=np.vstack([P, np.ones(len(grid))]), b_eq=np.r_[np.ones(4) / 4, 1],
                  bounds=[(0, None)] * len(grid), method='highs')
    g[str(h)] = -res.fun
rep['a_K4_s2'] = dict(R_uniform=R([.25] * 4), F_uniform=F([.25] * 4), g_lp_lower=g, certificate_F_le_1_plus_2R_max_violation_grid=cert_viol,
                      certificate_max_violation_random=rv, conclusion='g_U(h) = 1 + 2h on [0, 1] if both violations <= 0')
# (b) explicit single-letter scheme at h = 1/2: with prob 1/2 M reveals nothing (K = optimal pair list, I = 1),
# with prob 1/2 M reveals a uniformly random pair containing X (K empty). Pairs: the 6 two-sets.
pts = range(4); pairs = list(itertools.combinations(pts, 2))
# channel x -> m: m = ('none',) w.p. 1/2; m = ('pair', S) w.p. 1/2 * 1/3 for each of the 3 pairs S containing x
joint = {}
for x in pts:
    joint[(x, ('none',))] = Fraction(1, 4) * Fraction(1, 2)
    for S in pairs:
        if x in S: joint[(x, ('pair', S))] = Fraction(1, 4) * Fraction(1, 6)
post = {}
for (x, m), pr in joint.items(): post.setdefault(m, {})[x] = post.setdefault(m, {}).get(x, 0) + pr
EF = sum(sum(d.values()) * F([float(d.get(x, 0) / sum(d.values())) for x in pts]) for d in post.values())
# K given m='none': optimal list channel for uniform: S uniform among pairs containing x (I = 2 - 1 = 1 bit)
I_K = Fraction(1, 2) * 1
rep['b_single_letter_scheme'] = dict(E_F_remaining=EF, I_X_K_given_M=str(I_K), leakage=1 - EF / 3)
# (c) XOR scheme on F_2^2 x F_2^2, e = 1
e = 1; tot = {}
for x1 in pts:
    for x2 in pts:
        m = x1 ^ x2; k = min(x1, x1 ^ e)
        tot[(x1, x2, m, k)] = Fraction(1, 16)
def H(dist):
    return -sum(float(p) * math.log2(float(p)) for p in dist.values() if p > 0)
def marg(keys):
    d = {}
    for t, p in tot.items(): kk = tuple(t[i] for i in keys); d[kk] = d.get(kk, 0) + p
    return d
H_K_given_M = H(marg([2, 3])) - H(marg([2]))
I_X_K_given_M = H(marg([0, 1, 2])) + H(marg([2, 3])) - H(marg([2])) - H(marg([0, 1, 2, 3]))
list_sizes = set()
for m in pts:
    for k in set(t[3] for t in tot if t[2] == m):
        L1 = {t[0] for t in tot if t[2] == m and t[3] == k}; L2 = {t[1] for t in tot if t[2] == m and t[3] == k}
        list_sizes.add((len(L1), len(L2)))
def remaining(obs_keys, block):
    acc = 0.0
    for o, po in marg(obs_keys).items():
        d = {}
        for t, p in tot.items():
            if tuple(t[i] for i in obs_keys) == o: d[t[block]] = d.get(t[block], 0) + p
        s = sum(d.values()); acc += float(po) * F([float(d.get(x, 0) / s) for x in pts])
    return acc
rep['c_xor_scheme'] = dict(I_X_K_given_M_total_bits=I_X_K_given_M, H_K_given_M_total_bits=H_K_given_M,
                           per_block_budget=I_X_K_given_M / 2, list_sizes_per_block=sorted(list_sizes),
                           remaining_marginal_observer_block1=remaining([2], 0), remaining_marginal_observer_block2=remaining([2], 1),
                           remaining_with_other_block_block1=remaining([2, 1], 0), remaining_with_other_block_block2=remaining([2, 0], 1),
                           single_letter_bound_g_U_half=g['0.5'])
# (d) one edge, P0 = (0.9, 0.1), F = singletons: F(p) = h2(p_a) = R(p) = H(p)
hP0 = -(0.9 * math.log2(0.9) + 0.1 * math.log2(0.1))
rep['d_nonuniform_prior'] = dict(g_P0_at_1=hP0, profile_without_mean_constraint_at_1=1.0,
                                 reason='E F = E H(p) <= H(P0) by concavity, attained by p = P0 with K = X (cost H(P0) <= 1)')
# (e) Korner entropy nonuniform, with gaps
N = 24
def cay(S):
    S = {s % N for s in S} | {(-s) % N for s in S}
    return [[(j - i) % N in S for j in range(N)] for i in range(N)]
def maximal_indep(A):
    res = []
    def rec(Rr, Pp, X):
        if not Pp and not X: res.append(Rr); return
        for v in list(Pp):
            nb = {u for u in range(N) if A[v][u]}
            rec(Rr | {v}, Pp - nb - {v}, X - nb - {v}); Pp = Pp - {v}; X = X | {v}
    rec(frozenset(), set(range(N)), set()); return res
def korner(A, Pr, iters=20000):
    sets = maximal_indep(A); M = np.array([[1.0 if v in S else 0.0 for v in range(N)] for S in sets])
    a = M.mean(axis=0)
    for t in range(iters):
        gr = -Pr / a; k = int(np.argmin(M @ gr)); step = 2 / (t + 3); a = (1 - step) * a + step * M[k]
    val = float(-(Pr * np.log2(a)).sum()); gr = -Pr / a / math.log(2)
    return val, float(a @ gr - (M @ gr).min())
G1, G2 = cay([1, 3, 10, 11]), cay([1, 2, 3, 11])
r2 = np.random.default_rng(1); kk = []
for _ in range(6):
    Pr = r2.dirichlet(np.ones(N)); v1, g1 = korner(G1, Pr); v2, g2 = korner(G2, Pr)
    kk.append(dict(H_G1_upper=v1, H_G1_lower=v1 - g1, H_G2_upper=v2, H_G2_lower=v2 - g2,
                   certified_different=bool(v1 - g1 > v2 or v2 - g2 > v1)))
rep['e_korner_nonuniform'] = kk
print(json.dumps(rep, indent=1, default=str))
json.dump(rep, open(os.path.join(out, 'operational_audit.json'), 'w'), indent=1, default=str)
