"""Independent checks of ChatGPT's multiblock observer results (attachment of 25 Dec 2026; its zip and NOTE.md did
not arrive, so everything is rebuilt from the statements).

 1. f_d = max |D cap S| over all subspaces S of F_2^6 (all 2,825 counted), and that recovery-compatible flats have
    dimension <= 2 (105-obligation family).
 2. Marginal storage construction, m = 2 and 3: M = (E_i + E_1), K = E_1 with E the 3-bit tile label (as an element
    of C). Exact marginal and conditional posteriors, H(K|M), recovery; public time-sharing curve.
 3. Marginal parity construction, m = 2 (all 4,096 inputs) and m = 3 (all 262,144), k = 0..4: rank-4 quotient
    label L with kernel U0 inside a maximizing (2+k)-space D0; public L(X_i)+L(X_1) and 4-k bits of L(X_1),
    private k bits. Exact marginal leakage per block from the pairwise definition, recovery of every block,
    query counts.
 4. Allocation optimum for the all-other-blocks observer: dynamic program against the closed form
    28q + 3(m-q) + g_r - 3, m = 1..20, every integer budget; the average-budget chord.
 5. Extended Reed-Solomon [q+1, 2] codes over F_8 and F_16: all 36 and 136 coordinate pairs are information sets;
    the F_16 code's coordinate maps F_2^8 -> F_2^4 have 4-dim kernels forming a spread (15 * 17 = 255).
 6. The incidence-rank argument at the threshold: for the [9,2] F_8 construction, at a public state, the 64 x 64
    incidence matrices B_i (inputs x private states): row and column sums, cross inner products, centered ranks,
    mutual orthogonality, total rank 63.
Usage: python multiblock_audit.py outdir
"""
import sys, os, json, itertools, math
from fractions import Fraction
from functools import lru_cache
import numpy as np
out = sys.argv[1]
A = [0, 2, 19, 20, 21, 28, 50, 62]; C = [0, 3, 13, 14, 52, 55, 57, 58]
D = sorted({a ^ b for a, b in itertools.combinations(A, 2)}); Dset = set(D)
def dot(u, x): return bin(u & x).count('1') & 1
tilec = {}
for c in C:
    for a in A: tilec[a ^ c] = c
def subspaces(n, d):
    S = {frozenset([0])}
    for _ in range(d): S = {frozenset(W | {w ^ v for w in W}) for W in S for v in range(2 ** n) if v not in W}
    return S
rep = {}
# ---------- 1
allsub = {d: sorted(subspaces(6, d), key=sorted) for d in range(7)}
f = [max(len(Dset & S) for S in allsub[d]) for d in range(7)]
def lab(K):
    reps = {}; L = [0] * 64
    for x in range(64): L[x] = reps.setdefault(min(x ^ k for k in K), len(reps))
    return L
SEL = [L for L in (lab(K) for K in allsub[3]) if len({L[a] for a in A}) <= 4]
assert len(SEL) == 105
def feasible(B): return all(len({L[x] for x in B}) <= 4 for L in SEL)
rep['1'] = dict(n_subspaces=sum(len(v) for v in allsub.values()), f_d=f,
                all_2flats_feasible=all(feasible(W) for W in allsub[2]), any_3flat_feasible=any(feasible(W) for W in allsub[3]))
print(1, rep['1'], flush=True)
# helpers
def fa(a, b):
    s = a + b
    return 0.0 if s == 0 else s * math.log2(s) - (a * math.log2(a) if a else 0) - (b * math.log2(b) if b else 0)
def leak_from_posteriors(posts):  # posts: list of (prob, dict x->q) for one block; leakage = 1 - E F_G / 28
    EF = 0.0
    for pr, q in posts:
        F = 0.0
        for x, qx in q.items():
            for d in D:
                y = x ^ d
                if y > x and y in q: F += fa(qx, q[y])
        EF += pr * F
    return 1 - EF / 28
# ---------- 2. marginal storage construction
cidx = {c: i for i, c in enumerate(C)}
st = {}
for m in (2, 3):
    # enumerate label tuples (E_1..E_m) as elements of C (XOR group); within-tile positions are independent uniform,
    # so posteriors on X_i are uniform on the union of tiles whose label has positive posterior weight
    joint = {}
    for Es in itertools.product(C, repeat=m):
        M = tuple(Es[i] ^ Es[0] for i in range(1, m)); K = Es[0]
        joint[(M, K, Es)] = Fraction(1, 8 ** m)
    # H(K|M)
    pM = {}; pMK = {}
    for (M, K, Es), p in joint.items(): pM[M] = pM.get(M, 0) + p; pMK[(M, K)] = pMK.get((M, K), 0) + p
    HKM = -sum(float(p) * math.log2(float(p / pM[M])) for (M, K), p in pMK.items())
    recover = all(len({Es for (M2, K2, Es) in joint if (M2, K2) == (M, K)}) == 1 for (M, K) in pMK)
    # marginal posterior of E_i given M
    marg_uniform = True
    for M in pM:
        for i in range(m):
            d = {}
            for (M2, K2, Es), p in joint.items():
                if M2 == M: d[Es[i]] = d.get(Es[i], 0) + p
            marg_uniform &= len(d) == 8 and len(set(d.values())) == 1
    # conditional observer (holds M and the other blocks): E_i determined -> posterior uniform on the tile -> 3/4
    st[m] = dict(H_K_given_M=HKM, recovers_all_labels=recover, marginal_label_posterior_uniform=marg_uniform,
                 marginal_leakage=0.0 if marg_uniform else None, conditional_observer_leakage=0.75,
                 conditional_frontier_at_this_h=max(0, 0.75 - HKM / (4 * m)),
                 time_sharing=[dict(h=3 * (1 - lam), marginal_leakage=0.75 * lam) for lam in (0, 0.25, 0.5, 0.75, 1)])
rep['2'] = st
print(2, st, flush=True)
# ---------- 3. marginal parity construction
def basis_of(S):
    B = []; sp = {0}
    for v in sorted(S):
        if v not in sp: B.append(v); sp |= {s ^ v for s in sp}
    return B
par3 = {}
for k in range(5):
    D0 = max(allsub[2 + k], key=lambda S: len(Dset & S))
    U0 = next(V for V in allsub[2] if V <= D0)
    # L: F_2^6 -> F_2^4 with kernel U0: 4 functionals spanning U0-perp
    Uperp = [u for u in range(1, 64) if all(dot(u, v) == 0 for v in U0)]
    Lf = basis_of(set(Uperp) | {0}); assert len(Lf) == 4
    Lx = lambda x: sum(dot(u, x) << t for t, u in enumerate(Lf))
    LD0 = {Lx(v) for v in D0}  # k-dim subspace of F_2^4
    ann = [b for b in range(1, 16) if all(dot(b, w) == 0 for w in LD0)]
    pub1 = basis_of(set(ann) | {0}); assert len(pub1) == 4 - k
    rest = []
    sp = set();
    allb = basis_of(set(pub1) | {0})
    cur = {0}
    for b in pub1: cur |= {c ^ b for c in cur}
    for b in range(1, 16):
        if b not in cur: rest.append(b); cur |= {c ^ b for c in cur}
    assert len(rest) == k
    res = {}
    for m in (2, 3):
        groups = {}
        for xs in itertools.product(range(64), repeat=m):
            L1 = Lx(xs[0])
            tau = tuple(Lx(xs[i]) ^ L1 for i in range(1, m)) + tuple(dot(b, L1) for b in pub1)
            groups.setdefault(tau, []).append(xs)
        # recovery: full transcript (public + private bits of L1) determines every L(X_i), i.e. a coset of U0
        rec = True
        for tau, xs_list in list(groups.items())[:50]:
            sub = {}
            for xs in xs_list:
                key = tuple(dot(b, Lx(xs[0])) for b in rest); sub.setdefault(key, []).append(xs)
            for key, lst in sub.items():
                for i in range(m):
                    proj = {xs[i] for xs in lst}
                    rec &= len({Lx(y) for y in proj}) == 1 and feasible(proj)
        leaks = []
        for i in range(m):
            posts = []
            tot = 64 ** m
            for tau, xs_list in groups.items():
                cnt = {}
                for xs in xs_list: cnt[xs[i]] = cnt.get(xs[i], 0) + 1
                s = sum(cnt.values()); posts.append((s / tot, {x: c / s for x, c in cnt.items()}))
            leaks.append(leak_from_posteriors(posts))
        res[m] = dict(public_queries=4 * (m - 1) + (4 - k), private_queries=k, total=4 * m, recovery_ok=rec,
                      marginal_leakage_per_block=leaks)
    par3[k] = dict(target=f'{28 - f[2 + k]}/28', target_float=1 - f[2 + k] / 28, by_m=res)
    print(3, k, par3[k], flush=True)
rep['3'] = par3
# ---------- 4. allocation optimum
g = [f[2 + j] for j in range(5)]  # 3, 6, 10, 16, 28
ok4 = True; worst = []
for m in range(1, 21):
    best = [-1] * (4 * m + 1); best[0] = 0
    dp = {0: 0}
    for _ in range(m):
        nd = {}
        for used, val in dp.items():
            for j in range(5):
                if used + j <= 4 * m:
                    nd[used + j] = max(nd.get(used + j, -1), val + g[j])
        dp = nd
    for k in range(0, 4 * m + 1):
        opt = max(v for u, v in dp.items() if u <= k)
        q, r = divmod(k, 4)
        closed = 28 * q + 3 * (m - q) + g[r] - 3 if q < m else 28 * m
        if opt != closed: ok4 = False; worst.append((m, k, opt, closed))
chord_ok = all(abs((1 - (3 * m + 25 * k / 4) / (28 * m)) - (25 / 28) * (1 - k / (4 * m))) < 1e-12 for m in range(1, 21) for k in range(4 * m + 1))
rep['4'] = dict(increments=[g[i + 1] - g[i] for i in range(4)], closed_form_matches_dp=ok4, mismatches=worst[:5],
                average_budget_chord_identity=chord_ok)
print(4, rep['4'], flush=True)
# ---------- 5. extended RS over F_8 and F_16
def gf(qbits, poly):
    q = 1 << qbits
    def mul(a, b):
        r = 0
        while b:
            if b & 1: r ^= a
            b >>= 1; a <<= 1
            if a & q: a ^= poly
        return r
    return q, mul
res5 = {}
for name, qbits, poly in (('F8', 3, 0b1011), ('F16', 4, 0b10011)):
    q, mul = gf(qbits, poly)
    cols = [(1, a) for a in range(q)] + [(0, 1)]
    def det(c1, c2): return mul(c1[0], c2[1]) ^ mul(c1[1], c2[0])
    pairs = list(itertools.combinations(range(len(cols)), 2))
    ok = all(det(cols[i], cols[j]) != 0 for i, j in pairs)
    entry = dict(length=len(cols), pairs=len(pairs), all_pairs_information_sets=ok)
    if name == 'F16':
        # coordinate maps F_2^8 = F_16^2 -> F_16 = F_2^4, (a, b) -> c0*a + c1*b; kernels as sets of 8-bit vectors
        kers = []
        for c in cols:
            K = frozenset(a | (b << 4) for a in range(16) for b in range(16) if (mul(c[0], a) ^ mul(c[1], b)) == 0)
            kers.append(K)
        entry.update(kernel_sizes=sorted({len(K) for K in kers}),
                     pairwise_trivial=all(len(K1 & K2) == 1 for K1, K2 in itertools.combinations(kers, 2)),
                     nonzero_vectors_covered=len(set().union(*[K - {0} for K in kers])))
    res5[name] = entry
rep['5'] = res5
print(5, res5, flush=True)
# ---------- 6. incidence matrices at the threshold, [9,2] over F_8
q, mul = gf(3, 0b1011)
cols = [(1, a) for a in range(8)] + [(0, 1)]
labels = C  # tile label alphabet, identified with F_8 via index
tiles_of = {c: [x for x in range(64) if tilec[x] == c] for c in C}
# public state: syndrome s; label tuple E = s-offset + codeword; take the zero coset (s = 0) w.l.o.g. by translation
kappas = [(a, b) for a in range(8) for b in range(8)]
B = []
for i, c in enumerate(cols):
    M_ = np.zeros((64, 64))
    for kk, (a, b) in enumerate(kappas):
        E = mul(c[0], a) ^ mul(c[1], b)  # label of block i under private state kappa
        for x in tiles_of[C[E]]: M_[x, kk] = 1
    B.append(M_)
rows = all((M_.sum(axis=1) == 8).all() and (M_.sum(axis=0) == 8).all() for M_ in B)
cross = all((B[i] @ B[j].T == 1).all() for i, j in itertools.combinations(range(9), 2))
Cc = [M_ - 1 / 8 for M_ in B]
ranks = [int(np.linalg.matrix_rank(M_, tol=1e-8)) for M_ in Cc]
orth = all(np.allclose(Cc[i] @ Cc[j].T, 0) for i, j in itertools.combinations(range(9), 2))
allrank = int(np.linalg.matrix_rank(np.vstack(Cc), tol=1e-8))
rep['6'] = dict(row_col_sums_8=rows, cross_inner_products_1=cross, centered_ranks=ranks, pairwise_orthogonal=orth,
                rank_of_all_centered_rows=allrank, frobenius_sq=[float((M_ ** 2).sum()) for M_ in B[:1]],
                operator_norm_sq=[float(np.linalg.norm(M_, 2) ** 2) for M_ in B[:1]])
print(6, rep['6'], flush=True)
json.dump(rep, open(os.path.join(out, 'multiblock_audit.json'), 'w'), indent=1, default=str)
