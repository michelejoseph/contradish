"""Checks for ChatGPT's partial-disclosure randomness theorem (N = 8, B = 2, k = 4, q = 3 local seeds).

Model: m blocks run the B-family protocol of verify_B_family.py with local seeds A_i (the 3 nonzero elements of
F_2^2), taken from a shared tape. The observer of block 1 sees every block's public transcript (answers and tile
label) and knows the inputs X_j for j in a set S of t other blocks. Optimal leakage is 2/7 (every posterior uniform on
6 points).
1. Structural facts used by the construction: for every transcript value, the number of inputs producing it is the
   same under every seed (unknown blocks reveal nothing about their seed); for every input, the 3 seeds give 3
   distinct transcripts (a known input reveals its seed).
2. Arrays: OA(9,4,3,2) rows (a, b, a+b, a+2b); the 13 projective functionals on F_3^3 (pairwise uniform); rows
   (a, b, c, a+b+c) (strength 3). Nonexistence: no OA(9,5,3,2) (exhaustive: no 9-word ternary code of length 5 with
   distance 4) and no OA(27,5,3,3) (exhaustive over Latin cubes), the classical Rao and Bush bounds in these cases.
3. Exact brute-force leakage of block 1 (all inputs of known blocks, all transcripts, all seeds), for several
   (array, m, S), with negative controls.
4. The heavy-seed entropy bounds for q = 3, s = 2, m = 5..12 (Plotkin), to 40 digits.
Usage: python partial_disclosure_check.py outdir
"""
import sys, os, json, itertools, time
from fractions import Fraction
from decimal import Decimal, getcontext
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'verify_B_family.py')).read()
exec(src[src.index('par = lambda'):src.index('def run(')])
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
N, B = 8, 2; d, b, n = 3, 1, 6
full = (1 << N) - 1
def canon(m): return m ^ full if m >> (N - 1) & 1 else m
def coords(m): return canon(m) & ((1 << n) - 1)
def form(U): return sum(1 << j for j in range(n) if par(U & ((1 << j) | (1 << (N - 2)))))
a_pts = [0] + [coords(1 | (1 << i)) for i in range(1, N)]
phi = [form(sum(1 << i for i in range(N) if i >> j & 1)) for j in range(d)]
pi = lambda y: sum(par(phi[j] & y) << j for j in range(d))
tile = lambda y: y ^ a_pts[pi(y)]
pub = {}
for g in range(1 << (d - b)):
    S_ = [z for z in range(N) if z >> b != g]
    pub[g] = nullspace([a_pts[z] ^ a_pts[S_[0]] for z in S_[1:]], n)
seeds = [1, 2, 3]
def T(x, s):
    z0 = pi(x) & ~1; g = (z0 >> b) ^ s
    return (g, tuple(par(u & x) for u in pub[g]), tile(x))
keys = sorted({T(x, s) for x in range(64) for s in seeds}); kid = {k: i for i, k in enumerate(keys)}
Tm = np.array([[kid[T(x, s)] for s in seeds] for x in range(64)])  # 64 x 3
M = np.zeros((3, len(keys)))
for x in range(64):
    for si in range(3): M[si, Tm[x, si]] += 1
rep = {'n_transcript_values': len(keys)}
rep['unknown_block_reveals_no_seed'] = bool((M == M[0]).all())
rep['known_input_reveals_seed'] = all(len(set(Tm[x])) == 3 for x in range(64))
tile_of_key = np.array([k[2] for k in keys])
# 2. arrays over F_3 (symbols 0,1,2 map to seed indices 0,1,2)
F3 = range(3)
OA9 = [(a, b_, (a + b_) % 3, (a + 2 * b_) % 3) for a in F3 for b_ in F3]
proj = []
for v in itertools.product(F3, repeat=3):
    if v != (0, 0, 0) and v[next(i for i in range(3) if v[i])] == 1: proj.append(v)
A13 = [tuple(sum(x * y for x, y in zip(u, v)) % 3 for v in proj) for u in itertools.product(F3, repeat=3)]
OA27 = [(a, b_, c, (a + b_ + c) % 3) for a in F3 for b_ in F3 for c in F3]
def strength(rows, s):
    m = len(rows[0]); L = len(rows)
    for J in itertools.combinations(range(m), s):
        cnt = {}
        for r in rows: cnt[tuple(r[j] for j in J)] = cnt.get(tuple(r[j] for j in J), 0) + 1
        if len(cnt) != 3 ** s or len(set(cnt.values())) != 1: return False
    return True
rep['OA9_strength2'] = strength(OA9, 2); rep['A13_columns'] = len(proj); rep['A13_strength2'] = strength(A13, 2)
rep['OA27_strength3'] = strength(OA27, 3)
# no 9-word ternary code of length 5 with minimum distance 4
words = list(itertools.product(F3, repeat=5))
dist = lambda u, v: sum(x != y for x, y in zip(u, v))
best = [0]
def grow(code, cand):
    best[0] = max(best[0], len(code))
    if best[0] >= 9: return
    for i, w in enumerate(cand):
        if len(code) + len(cand) - i <= best[0]: return
        grow(code + [w], [v for v in cand[i + 1:] if dist(v, w) >= 4])
grow([words[0]], [v for v in words[1:] if dist(v, words[0]) >= 4])
rep['max_ternary_code_len5_dist4'] = best[0]; rep['OA9_5_3_2_exists'] = best[0] >= 9
# no OA(27,5,3,3): rows indexed by (a,b,c); columns 4, 5 are Latin cubes f, g with every 3 columns a bijection
cells = list(itertools.product(F3, repeat=3))
def latin_cubes():
    res = []
    def rec(i, f):
        if i == 27: res.append(dict(f)); return
        a, b_, c = cells[i]
        for v in F3:
            ok = all(not (f.get((x, b_, c)) == v) for x in F3 if (x, b_, c) in f) and \
                 all(not (f.get((a, y, c)) == v) for y in F3 if (a, y, c) in f) and \
                 all(not (f.get((a, b_, z)) == v) for z in F3 if (a, b_, z) in f)
            if ok: f[(a, b_, c)] = v; rec(i + 1, f); del f[(a, b_, c)]
    rec(0, {}); return res
LC = latin_cubes(); rep['latin_cubes_order3'] = len(LC)
def inj(pairs): return len(set(pairs)) == 27
cnt = 0
for f in LC:
    for g in LC:
        if all(inj([(cell[i], f[cell], g[cell]) for cell in cells]) for i in range(3)) and \
           all(inj([(cell[i], cell[j], g[cell]) for cell in cells]) for i, j in ((0, 1), (0, 2), (1, 2))): cnt += 1
rep['OA27_5_3_3_count'] = cnt
# 3. exact leakage of block 1
def leak_block1(rows, m, S):
    """rows: list of seed tuples (symbols 0..2), equiprobable; S: indices (1-based blocks 2..m) of known inputs."""
    U = [k for k in range(2, m + 1) if k not in S]
    P = 1.0 / len(rows); acc = {}
    for xs in itertools.product(range(64), repeat=len(S)):
        for r in rows:
            tS = tuple(int(Tm[x, r[j - 1]]) for x, j in zip(xs, S))
            w = P
            wt = None
            for k in U:
                wt = M[r[k - 1]] / 64 if wt is None else np.multiply.outer(wt, M[r[k - 1]] / 64)
            for x1 in range(64):
                key = (xs, tS, int(Tm[x1, r[0]]))
                if key not in acc: acc[key] = {}
                acc[key][x1] = acc[key].get(x1, 0) + (w if wt is None else w * wt)
    bad = 0; EF = 0.0; tot = 0.0
    for key, dct in acc.items():
        xs_ = sorted(dct); arr = np.array([np.atleast_1d(dct[x]) for x in xs_])  # points x unknown-transcript cells
        arr = arr.reshape(len(xs_), -1)
        for col in range(arr.shape[1]):
            v = arr[:, col]; mass = v.sum()
            if mass <= 0: continue
            nz = v[v > 1e-15]
            uniform6 = len(nz) == 6 and nz.max() - nz.min() < 1e-12 * nz.max()
            if not uniform6: bad += 1
            qd = nz / mass; F = 0.0
            for i in range(len(qd)):
                for j in range(i + 1, len(qd)):
                    s_ = qd[i] + qd[j]; a_, b2 = qd[i] / s_, qd[j] / s_
                    F += s_ * (-(a_ * np.log2(a_) + b2 * np.log2(b2)))
            EF += mass * F; tot += mass
    return dict(posteriors=sum(np.atleast_1d(next(iter(dc.values()))).size for dc in acc.values()),
                not_uniform_on_6=bad, leakage=1 - EF / tot / 7)
cases = []
single = [(s,) * 4 for s in range(3)]
for label, rows, m, S in (('t=0 m=3 one shared seed', single, 3, ()),
                          ('t=1 m=3 OA9 cols 1-3, know X2', OA9, 3, (2,)), ('t=1 m=3 OA9 cols 1-3, know X3', OA9, 3, (3,)),
                          ('t=1 m=4 OA9, know X2', OA9, 4, (2,)), ('t=1 m=4 OA9, know X4', OA9, 4, (4,)),
                          ('t=2 m=4 (a,b,c,a+b+c), know X2,X3', OA27, 4, (2, 3)), ('t=2 m=4, know X3,X4', OA27, 4, (3, 4)),
                          ('control: t=1 m=3 one shared seed, know X2', single, 3, (2,)),
                          ('control: t=2 m=3 OA9 cols 1-3 (strength 2 only), know X2,X3', OA9, 3, (2, 3))):
    t0 = time.time(); r_ = leak_block1(rows, m, S); r_['label'] = label; r_['seconds'] = round(time.time() - t0, 1)
    cases.append(r_); print(r_, flush=True)
rep['leakage_cases'] = cases; rep['frontier'] = 2 / 7
# 4. heavy-seed bounds
getcontext().prec = 40
def lg(x): return x.ln() / Decimal(2).ln()
q, s = 3, 2; L = q ** s; c = Fraction(q, (q + 1) * L)
hb = {}
for m in range(5, 13):
    B0 = (3 * (m - 1)) // (m - 3)
    rest = 1 - Fraction(B0, L); nc = int(rest / c); rem = rest - nc * c
    parts = [Fraction(1, L)] * B0 + [c] * nc + ([rem] if rem > 0 else [])
    H = sum(-Decimal(p_.numerator) / Decimal(p_.denominator) * lg(Decimal(p_.numerator) / Decimal(p_.denominator)) for p_ in parts)
    hb[m] = dict(B0=B0, n_c=nc, remainder=str(rem), H=str(H)[:16])
rep['heavy_seed_bounds'] = hb; rep['upper_bound_m_le_13'] = str(3 * lg(Decimal(3)))[:16]
json.dump(rep, open(os.path.join(out, 'partial_disclosure_check.json'), 'w'), indent=1, default=str)
for k_, v_ in rep.items():
    if k_ != 'leakage_cases': print(k_, v_)
