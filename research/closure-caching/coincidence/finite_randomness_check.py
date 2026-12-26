"""Checks for ChatGPT's finite-randomness results (attachments of 25 December 2026, evening).

A. One fair bit at k = 1: the complete-pair value F of the posterior (1/2, p/2, (1-p)/2), its maximum
   F* = (1 + 3 h2(1/3))/2 at p = 1/2, and ChatGPT's two-seed construction (P = span(1,2), v in {2,3}, third vertex the
   smallest remaining point), run with the oracle-only protocol of verify_randomized_frontier.py on every input. Also
   every pair of the six k = 1 seeds with every weight p in a grid, as a check of the converse within that family.
B. Partial disclosure (N = 8, B = 2, k = 4, q = 3): L18 three-level columns form OA(18,7,3,2); an OA(54,5,3,3)
   found by integer programming and checked by counting; exact leakage of every block against every set of t known
   inputs, through the reduction verified in partial_disclosure_check.py (an unknown block's transcript law does not
   depend on its seed; a known input and its transcript reveal its seed exactly), so the observer of block i holds
   (T_i, A_S); negative control. Krawtchouk certificate A_3(5,3) <= 18. Majorizer entropies s = 3..7.
C. Finite-seed robustness at N = 8, k = 4 (the three-seed family, r = 6): exact leakage excess Delta of every
   rounding of the uniform three-seed law to M equiprobable seeds (M = 3..64 and M = 2^b, b = 2..12), against the lower
   bound d(r-d)/(4 ln2 N(N-1) M^2), d = NM mod r, and the upper bound (r-1) eta^2/((N-1)(1-eta) ln 2), eta = L/M.
   Also: min over integer vectors of length r with sum C of sum_{i<j}(c_i-c_j)^2 equals j(r-j), j = C mod r (exhaustive,
   r <= 6, C <= 14), and subadditivity of j(r-j) mod r.
Usage: python finite_randomness_check.py comp_dir outdir
"""
import sys, os, json, itertools, math
from fractions import Fraction as Fr
from decimal import Decimal, getcontext
import numpy as np
comp, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
rep = {}
def h2(x): return 0.0 if x <= 0 or x >= 1 else -(x * math.log2(x) + (1 - x) * math.log2(1 - x))
def F(q):
    q = [x for x in q if x > 0]; s = 0.0
    for i in range(len(q)):
        for j in range(i + 1, len(q)):
            a = q[i] + q[j]; s += a * h2(q[i] / a)
    return s
# ---------------- A ----------------
Fstar = (1 + 3 * h2(1 / 3)) / 2
grid = [F([0.5, p / 2, (1 - p) / 2]) for p in np.linspace(0, 1, 2001)]
rep['A_Fstar'] = Fstar; rep['A_F_at_half'] = F([0.5, 0.25, 0.25]); rep['A_grid_max'] = max(grid)
rep['A_grid_argmax'] = float(np.linspace(0, 1, 2001)[int(np.argmax(grid))])
src = open(os.path.join(comp, 'seeds_verify.py')).read()
pre = src[:src.index('rep = {}')]
argv = sys.argv; sys.argv = ['x', comp, os.path.join(comp, 'results', 'randomized')]
G = {'__name__': 'lib'}; exec(compile(pre, 'seeds_verify_defs', 'exec'), G); sys.argv = argv
inst, run, solve_leaf, dot, subspaces = G['inst'], G['run'], G['solve_leaf'], G['dot'], G['subspaces']
def likes_of(seeds, k=1):
    r = k + 2; likes = {}
    for x in range(64):
        L = {}
        for pr, P, v, chooser in seeds:
            z = inst.pi(x); pair = tuple(sorted((z, z ^ v))); S = chooser(pair)
            Pperp = [b for b in range(1, 8) if all(dot(b, p_) == 0 for p_ in P)]
            Z = [zz for zz in range(8) if all(dot(b, zz) == dot(b, z) for b in Pperp)]
            others = sorted(set(Z) - set(pair))
            Slist = [tuple(sorted(set(pair) | set(c))) for c in itertools.combinations(others, r - 2)]
            pub, npriv, forms, _ = run(inst, lambda u: dot(u, x), k, P, v, Slist.index(tuple(sorted(S))))
            y0, dirs = solve_leaf(inst, forms)
            assert len(dirs) == 1 and inst.tile_of(y0) == inst.tile_of(x) and npriv == k
            tau = (tuple(pub), inst.tile_of(y0)); L[tau] = L.get(tau, 0) + pr
        likes[x] = L
    return likes
def leakage(likes):
    post = {}
    for x, L in likes.items():
        for tau, pr in L.items(): post.setdefault(tau, {})[x] = pr
    EF = 0.0
    for tau, d in post.items():
        m = float(sum(d.values())); EF += m * F([float(v) / m for v in d.values()])
    EF /= 64  # x uniform over 64 points
    return 1 - EF / 7, post
P12 = [P for P in subspaces(3, 2) if set(P) == {0, 1, 2, 3}][0]
def chooser(bit, P=P12):
    def ch(pair):
        z = pair[0]
        Pperp = [b for b in range(1, 8) if all(dot(b, p_) == 0 for p_ in P)]
        Z = [zz for zz in range(8) if all(dot(b, zz) == dot(b, z) for b in Pperp)]
        others = sorted(set(Z) - set(pair)); return tuple(sorted(set(pair) | {others[bit]}))
    return ch
two = [(Fr(1, 2), P12, 2, chooser(0)), (Fr(1, 2), P12, 3, chooser(0))]
lk, post = leakage(likes_of(two))
shapes = sorted({tuple(sorted(d.values(), reverse=True)) for d in post.values()})
rep['A_two_seed_leakage'] = lk; rep['A_bound'] = 1 - Fstar / 7
rep['A_two_seed_posterior_shapes'] = [[str(x) for x in s] for s in shapes]
six = [(P12, v, bit) for v in (1, 2, 3) for bit in (0, 1)]
best = None
for (a, b) in itertools.combinations(six, 2):
    for p in [Fr(i, 20) for i in range(1, 20)]:
        lk_, _ = leakage(likes_of([(p, a[0], a[1], chooser(a[2])), (1 - p, b[0], b[1], chooser(b[2]))]))
        if best is None or lk_ < best[0]: best = (lk_, a[1:], b[1:], str(p))
rep['A_best_pair_of_six_seeds'] = dict(leakage=best[0], seedA=best[1], seedB=best[2], p=best[3])
rep['A_bound_respected_by_all_pairs'] = best[0] >= rep['A_bound'] - 1e-12
print('A', {k: v for k, v in rep.items() if k.startswith('A')}, flush=True)
# ---------------- B ----------------
pdc = open(os.path.join(comp, 'partial_disclosure_check.py')).read()
setup = pdc[pdc.index('here = os.path'):pdc.index('# 2. arrays over F_3')]
argv = sys.argv; sys.argv = ['x', os.path.join(out, '_scratch')]
H = {'__file__': os.path.join(comp, 'partial_disclosure_check.py')}
exec('import os, sys, itertools, json\nimport numpy as np\n' + setup, H); sys.argv = argv
Tm, M3, keys = H['Tm'], H['M'], H['keys']
rep['B_unknown_block_reveals_no_seed'] = bool((M3 == M3[0]).all())
rep['B_known_input_reveals_seed'] = all(len(set(Tm[x])) == 3 for x in range(64))
tile_of_key = [k[2] for k in keys]
def strength(rows, s):
    for J in itertools.combinations(range(len(rows[0])), s):
        cnt = {}
        for r in rows: cnt[tuple(r[j] for j in J)] = cnt.get(tuple(r[j] for j in J), 0) + 1
        if len(cnt) != 3 ** s or len(set(cnt.values())) != 1: return False
    return True
def reduced_leakage(rows, i, S):
    """observer of block i sees T_i and the seeds A_j, j in S (exact reduction); rows equiprobable."""
    acc = {}
    for r in rows:
        aS = tuple(r[j] for j in S)
        for x in range(64):
            key = (aS, int(Tm[x, r[i]])); acc.setdefault(key, {}); acc[key][x] = acc[key].get(x, 0) + 1
    EF = 0.0; tot = 64 * len(rows); bad = 0
    for key, d in acc.items():
        m = sum(d.values()); vals = list(d.values())
        if not (len(vals) == 6 and len(set(vals)) == 1): bad += 1
        EF += m * F([v / m for v in vals])
    return 1 - EF / tot / 7, bad
L18 = """1111111 1222222 1333333 2112233 2223311 2331122 3121323 3232131 3313212 1133221 1211332 1322113 2123132 2231213
2312321 3132312 3213123 3321231"""
L18 = [tuple(int(c) - 1 for c in w) for w in L18.split()]
rep['B_L18_rows'] = len(L18); rep['B_L18_strength2'] = strength(L18, 2); rep['B_L18_strength3'] = strength(L18, 3)
def all_observers(rows, t):
    m = len(rows[0]); worst = 0.0; badcells = 0; cases = 0
    for i in range(m):
        for S in itertools.combinations([j for j in range(m) if j != i], t):
            lk, bad = reduced_leakage(rows, i, S); worst = max(worst, lk); badcells += bad; cases += 1
    return dict(cases=cases, worst_leakage=worst, nonuniform_cells=badcells)
rep['B_L18_t1_m7'] = all_observers(L18, 1)
rep['B_L18_t2_m7_control'] = all_observers(L18, 2)
from scipy.optimize import milp, LinearConstraint, Bounds
W = list(itertools.product(range(3), repeat=5))
A = []; bvec = []
for J in itertools.combinations(range(5), 3):
    for sym in itertools.product(range(3), repeat=3):
        A.append([1 if tuple(w[j] for j in J) == sym else 0 for w in W]); bvec.append(2)
res = milp(c=np.zeros(len(W)), constraints=LinearConstraint(np.array(A), bvec, bvec), integrality=np.ones(len(W)),
           bounds=Bounds(0, 1), options=dict(time_limit=600))
OA54 = [W[i] for i in range(len(W)) if res.x is not None and round(res.x[i]) == 1]
rep['B_OA54_rows'] = len(OA54); rep['B_OA54_distinct'] = len(set(OA54)) == len(OA54)
rep['B_OA54_strength3'] = strength(OA54, 3) if OA54 else None
rep['B_OA54_words'] = [''.join(str(c) for c in w) for w in OA54]
rep['B_OA54_t2_m5'] = all_observers(OA54, 2)
OA27 = [(a, b, c, (a + b + c) % 3) for a in range(3) for b in range(3) for c in range(3)]
rep['B_OA27_t2_m4'] = all_observers(OA27, 2)
# divisibility: q^s | M; exact equiprobable minima from saturation nonexistence
rep['B_divisibility'] = dict(q=3, D=Fr(6, math.gcd(6, 8)).__str__(), s2_m5to7_min_M=18, s3_m5_min_M=54)
# Krawtchouk, n = 5, q = 3
def K(j, i, n=5, q=3): return sum((-1) ** l * (q - 1) ** (j - l) * math.comb(i, l) * math.comb(n - i, j - l) for l in range(j + 1))
f = [3 * K(1, i) + K(2, i) + K(5, i) for i in range(6)]
rep['B_krawtchouk_f'] = f
bmax = max(b for b in range(1, 200) if f[0] * b + min(f[3:]) * b * (b - 1) >= 0)
rep['B_LP_code_bound'] = bmax
# exhaustive check that the character sums are nonnegative for random codes (sanity of the identity)
rng = np.random.default_rng(0); ok = True
for _ in range(200):
    C = [W[i] for i in rng.choice(len(W), size=int(rng.integers(2, 30)), replace=False)]
    for j in range(6):
        if sum(K(j, sum(x != y for x, y in zip(u, v))) for u in C for v in C) < 0: ok = False
rep['B_krawtchouk_sums_nonneg_on_random_codes'] = ok
getcontext().prec = 40
lg = lambda x: x.ln() / Decimal(2).ln()
maj = {}
for s in range(3, 8):
    L = 3 ** s; parts = [(Fr(1, L), 2 * L // 3), (Fr(3, 4 * L), 4 * L // 9)]
    tot = sum(p * c for p, c in parts)
    Hs = sum(c * (-Decimal(p.numerator) / Decimal(p.denominator)) * lg(Decimal(p.numerator) / Decimal(p.denominator)) for p, c in parts)
    maj[s] = dict(mass=str(tot), H=str(Hs)[:16], gap_over_s_log2_3=str(Hs - s * lg(Decimal(3)))[:16])
rep['B_majorizers'] = maj
print('B', {k: v for k, v in rep.items() if k.startswith('B') and k != 'B_OA54_words'}, flush=True)
# ---------------- C ----------------
N, r = 8, 6
def tile_model(pi):
    """per tile: points z in F_2^3, block h = z >> 1, transcript g (excluded block); likelihood pi[h ^ g] if h != g."""
    L = {}
    for z in range(8):
        h = z >> 1
        for g in range(4):
            if g != h: L.setdefault(g, {})[z] = pi[(h ^ g) - 1]
    return L
def exact_leak(pi):
    L = tile_model(pi); EF = 0.0
    for g, d in L.items():
        m = float(sum(d.values())); EF += m * F([float(v) / m for v in d.values()])
    return 1 - EF / N / (N - 1)
opt = 1 - (r - 1) / (N - 1)
def rounding(M):
    base = [M // 3] * 3
    for i in range(M - 3 * (M // 3)): base[i] += 1
    return [Fr(x, M) for x in base]
rows = []
for M in sorted(set(list(range(3, 65)) + [2 ** b for b in range(2, 13)])):
    pi = rounding(M); D = exact_leak(pi) - opt
    dM = (N * M) % r
    lower = dM * (r - dM) / (4 * math.log(2) * N * (N - 1) * M * M)
    eta = 3 / M
    upper = (r - 1) * eta ** 2 / ((N - 1) * (1 - eta) * math.log(2)) if eta < 1 else float('inf')
    # Delta from the count formula
    counts = {g: {z: int(v * M) for z, v in d.items()} for g, d in tile_model(pi).items()}
    s = 0.0
    for g, d in counts.items():
        c = list(d.values()) + [0] * (r - len(d))
        for a, b in itertools.combinations(c, 2):
            if a + b: s += (a + b) * (1 - h2(a / (a + b)))
    Dformula = s / (N * M * (N - 1))
    rows.append(dict(M=M, delta=D, delta_formula=Dformula, lower=lower, upper=upper,
                     ok=lower <= D + 1e-15 and D <= upper + 1e-15 and abs(D - Dformula) < 1e-12))
rep['C_rows'] = rows; rep['C_all_ok'] = all(x['ok'] for x in rows)
rep['C_zero_iff_3_divides_M'] = all((abs(x['delta']) < 1e-14) == (x['M'] % 3 == 0) for x in rows)
b_rows = [x for x in rows if x['M'] >= 4 and (x['M'] & (x['M'] - 1)) == 0]
rep['C_powers_of_two_delta_times_M2'] = {x['M']: x['delta'] * x['M'] ** 2 for x in b_rows}
okmin = True
for rr in range(2, 7):
    for C in range(0, 15):
        best_ = min(sum((a - b) ** 2 for a, b in itertools.combinations(c, 2))
                    for c in itertools.product(range(C + 1), repeat=rr) if sum(c) == C)
        j = C % rr
        if best_ != j * (rr - j): okmin = False
rep['C_integer_min_is_j_r_minus_j'] = okmin
rep['C_subadditive'] = all((a % rr) * (rr - a % rr) + (b % rr) * (rr - b % rr) >= ((a + b) % rr) * (rr - (a + b) % rr)
                           for rr in range(2, 12) for a in range(rr) for b in range(rr))
print('C', {k: v for k, v in rep.items() if k.startswith('C') and k != 'C_rows'}, flush=True)
json.dump(rep, open(os.path.join(out, 'finite_randomness_check.json'), 'w'), indent=1, default=str)
