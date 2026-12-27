"""Independent audit of the private-acquisition frontier (ChatGPT track, message of 25 Dec 2026).

Model: X uniform on F_2^6; E(X) = tile label for the tiling A + C. A parity decision tree computes E exactly; each
query is public or private; at most k private queries on every path. The observer sees public query directions and
answers, and E. Leakage = average over the 105 matching obligations of the protected bit = 1 - (1/7) E F_C(q),
with q the observer's posterior on the tile (for deterministic trees: 1 - sum_i z_i(z_i - 1)/56 per tile).
Checks:
 (1) acquisition depth is 5 (no depth-4 tree computes E);
 (2) public-first trees (5-k public levels, then a private depth-k completion) attain 6/7, 6/7, 4/7, 4/7, 3/7, 0;
 (3) the 26,387 affine subspaces count;
 (4) the F_2^3 four-line example: minimum number of split fibers over all public trees computing the fiber label;
 (5) the greedy feasibility criterion against brute force on random partitions of F_2^3 and F_2^4;
 (6) hidden randomness at k = 4: a private-first, randomized-public-choice construction, optimized numerically.
Usage: python acquisition_audit.py outdir
"""
import sys, os, json, itertools, random, math
from functools import lru_cache
import numpy as np
from scipy.optimize import minimize
out = sys.argv[1]
A = [0, 2, 19, 20, 21, 28, 50, 62]; C = [0, 3, 13, 14, 52, 55, 57, 58]
tile = [None] * 64
for j, c in enumerate(C):
    for a in A: tile[a ^ c] = j
FULL = (1 << 64) - 1
def par(u, x): return bin(u & x).count('1') & 1
HALF = {(u, b): sum(1 << x for x in range(64) if par(u, x) == b) for u in range(1, 64) for b in (0, 1)}
def mono(W):
    ts = {tile[x] for x in range(64) if W >> x & 1}
    return len(ts) <= 1
@lru_cache(maxsize=None)
def can(W, r):
    if mono(W): return True
    if r == 0: return False
    for u in range(1, 64):
        W0 = W & HALF[(u, 0)]; W1 = W & HALF[(u, 1)]
        if W0 and W1 and can(W0, r - 1) and can(W1, r - 1): return True
    return False
rep = {}
rep['depth4_possible'] = can(FULL, 4); rep['depth5_possible'] = can(FULL, 5)
print('depth 4 possible:', rep['depth4_possible'], ' depth 5 possible:', rep['depth5_possible'], flush=True)
def score(W):
    z = [0] * 8
    for x in range(64):
        if W >> x & 1: z[tile[x]] += 1
    return sum(v * (v - 1) for v in z)
@lru_cache(maxsize=None)
def best_public(W, j, k):
    if j == 0: return score(W) if can(W, k) else -10 ** 9
    best = -10 ** 9
    for u in range(1, 64):
        W0 = W & HALF[(u, 0)]; W1 = W & HALF[(u, 1)]
        if not (W0 and W1): continue
        v = best_public(W0, j - 1, k) + best_public(W1, j - 1, k)
        best = max(best, v)
    return best
front = {}
for k in range(6):
    s = best_public(FULL, 5 - k, k)
    front[k] = dict(sum_z_z1_over_tiles=s, leakage=f'{1 - s / (8 * 56):.6f}', leakage_fraction=f'{8*56 - s}/{8*56}')
    print('k', k, front[k], flush=True)
rep['public_first_frontier'] = front
# (3) affine subspace count
def gauss(n, d):
    num = den = 1
    for i in range(d): num *= (2 ** (n - i) - 1); den *= (2 ** (d - i) - 1)
    return num // den
rep['affine_subspaces_F2_6'] = sum(2 ** (6 - d) * gauss(6, d) for d in range(7))
# (4) F_2^3 example
fibers = [{0, 1}, {2, 4}, {3, 6}, {5, 7}]
lab = {x: i for i, F in enumerate(fibers) for x in F}
@lru_cache(maxsize=None)
def min_split(W):
    pts = [x for x in range(8) if W >> x & 1]
    if len({lab[x] for x in pts}) <= 1: return 0
    best = 99
    for u in range(1, 8):
        W0 = sum(1 << x for x in pts if par(u, x) == 0); W1 = W & ~W0
        if not (W0 and W1): continue
        sp = sum(1 for F in fibers if F <= set(pts) and len({par(u, x) for x in F}) == 2)
        best = min(best, sp + min_split(W0) + min_split(W1))
    return best
rep['F2_3_example_min_split_fibers'] = min_split(255)
rep['F2_3_example_min_info_bits'] = min_split(255) / 4
# (5) greedy feasibility vs brute force
def greedy_feasible(n, comps, target):
    def rec(cs):
        if len({target[c] for c in cs}) <= 1: return True
        diffs = [a ^ b for c in cs for a in comps[c] for b in comps[c]]
        U = [x for c in cs for x in comps[c]]
        for u in range(1, 1 << n):
            if any(par(u, d) for d in diffs): continue
            vals = {par(u, x) for x in U}
            if len(vals) == 2:
                c0 = [c for c in cs if par(u, comps[c][0]) == 0]; c1 = [c for c in cs if c not in c0]
                return rec(c0) and rec(c1)
        return False
    return rec(list(range(len(comps))))
def brute_feasible(n, comps, target):
    @lru_cache(maxsize=None)
    def rec(cs):
        if len({target[c] for c in cs}) <= 1: return True
        diffs = [a ^ b for c in cs for a in comps[c] for b in comps[c]]
        U = [x for c in cs for x in comps[c]]
        for u in range(1, 1 << n):
            if any(par(u, d) for d in diffs): continue
            if len({par(u, x) for x in U}) == 2:
                c0 = tuple(c for c in cs if par(u, comps[c][0]) == 0); c1 = tuple(c for c in cs if c not in c0)
                if rec(c0) and rec(c1): return True
        return False
    return rec(tuple(range(len(comps))))
rng = random.Random(5); agree = disagree = 0; feas = 0
for trial in range(3000):
    n = rng.choice([3, 4]); pts = list(range(1 << n)); rng.shuffle(pts)
    comps = []; i = 0
    while i < len(pts):
        sz = rng.choice([1, 1, 2, 2, 3]); comps.append(tuple(pts[i:i + sz])); i += sz
    target = [rng.randrange(rng.choice([2, 3, len(comps)])) for _ in comps]
    g, b = greedy_feasible(n, comps, target), brute_feasible(n, comps, target)
    agree += g == b; disagree += g != b; feas += b
rep['feasibility_greedy_vs_brute'] = dict(trials=3000, agree=agree, disagree=disagree, feasible=feas)
print(rep['feasibility_greedy_vs_brute'], flush=True)
# (6) hidden randomness, k = 4: four private queries with kernel K0 (2-dim), then one public query chosen at random
#     from those splitting the coset into two monochromatic pairs.
def span(gens):
    S = {0}
    for g in gens: S |= {s ^ g for s in S}
    return frozenset(S)
subs2 = {span([a, b]) for a in range(1, 64) for b in range(1, 64) if a != b and b not in (0, a)}
subs2 = {S for S in subs2 if len(S) == 4}
designs = []
for K0 in subs2:
    cos = {}
    for x in range(64): cos.setdefault(min(x ^ k for k in K0), []).append(x)
    ok = True; allowed = {}
    for r, W in cos.items():
        Wm = sum(1 << x for x in W)
        us = [u for u in range(1, 64) if (Wm & HALF[(u, 0)]) and (Wm & HALF[(u, 1)])
              and mono(Wm & HALF[(u, 0)]) and mono(Wm & HALF[(u, 1)])]
        if not us: ok = False; break
        allowed[r] = (W, us)
    if ok: designs.append((K0, allowed))
rep['k4_private_first_designs'] = len(designs)
print('k=4 private-first kernels with a valid public completion on every coset:', len(designs), flush=True)
def leak_of(allowed, probs):
    # posterior for each (u, b, tile) is proportional to sum over cosets W of pi_W(u) * [x in W, u.x = b]
    post = {}
    for r, (W, us) in allowed.items():
        for u, pw in zip(us, probs[r]):
            if pw <= 0: continue
            for x in W:
                key = (u, par(u, x), tile[x])
                post.setdefault(key, np.zeros(64))[x] += pw
    tot = 0.0
    for key, w in post.items():
        m = w.sum(); q = w[w > 0] / m
        a = q[:, None]; b = q[None, :]; s = a + b
        Fc = ((s * np.log2(s) - a * np.log2(a) - b * np.log2(b)).sum() - np.trace(s * np.log2(s) - 2 * a * np.log2(a))) / 2
        tot += (m / 64) * Fc                # P(tau) = sum_x P(x) P(tau|x) = m/64
    return 1 - tot / 7
best = (9, None)
for K0, allowed in designs:
    keys = sorted(allowed)
    det = {r: np.eye(len(allowed[r][1]))[0] for r in keys}
    uni = {r: np.ones(len(allowed[r][1])) / len(allowed[r][1]) for r in keys}
    for name, pr in (('first choice', det), ('uniform', uni)):
        v = leak_of(allowed, pr)
        if v < best[0]: best = (v, (sorted(K0), name))
    sizes = [len(allowed[r][1]) for r in keys]
    def obj(z):
        pr = {}; i = 0
        for r, s_ in zip(keys, sizes):
            w = np.exp(z[i:i + s_] - z[i:i + s_].max()); pr[r] = w / w.sum(); i += s_
        return leak_of(allowed, pr)
    for t in range(3):
        z0 = np.random.default_rng(t).normal(0, 1, sum(sizes))
        r_ = minimize(obj, z0, method='Powell', options={'maxiter': 4000, 'xtol': 1e-6, 'ftol': 1e-9})
        if r_.fun < best[0]: best = (r_.fun, (sorted(K0), 'optimized'))
rep['k4_hidden_randomness_best_leakage_found'] = best[0]
rep['k4_hidden_randomness_best_design'] = best[1]
rep['k4_deterministic_frontier'] = 3 / 7
rep['k4_randomized_lower_bound'] = 2 / 7
print('k=4 hidden randomness best leakage found', best, ' deterministic 3/7 =', 3 / 7, flush=True)
json.dump(rep, open(os.path.join(out, 'acquisition_audit.json'), 'w'), indent=1, default=str)
