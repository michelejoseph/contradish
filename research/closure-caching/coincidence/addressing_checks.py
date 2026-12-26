"""Addressing dichotomy checks (FOUNDATIONS.md section 2).

A. Absolutely addressed hierarchies (Theorem A): nested subsets W_{h-1} c ... c W_0 of [n], membership queries
   "e in W_l". The state is the level function lambda: [n] -> {0..h}, every query touches one coordinate.
   Checks: exact adaptive frontier = min over budget splits of the product of per-element binary-search frontiers,
   adaptive complexity n*ceil(log2(h+1)), non-adaptive complexity n*h.
B. The same with fixed sizes |W_l| (the Boolean analogue of a Schubert profile): not a product any more; exact
   adaptive and non-adaptive complexities reported against log2(#states).
C. Random products of two factor query systems with single-factor queries: exact frontier against the split-product
   formula min_k R_1(k) R_2(t - k) (Theorem 1.1(d)); seed 1. (Pure indirection, the prefix family, is checked in
   nested_checks.py.)
Usage: python addressing_checks.py out.csv
"""
import os, sys, csv, math, itertools, runpy
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
here = os.path.dirname(os.path.abspath(__file__))
L = runpy.run_path(os.path.join(here, 'frontier_certificates.py'), run_name='lib')
minimax = L['minimax']
rows = []

def nonadaptive(N, masks):
    masks = sorted(set(m for m in masks if m and m != (1 << N) - 1))
    A = np.array([[1 if ((m >> s) & 1) != ((m >> t) & 1) else 0 for m in masks] for s, t in itertools.combinations(range(N), 2)])
    r = milp(c=np.ones(len(masks)), constraints=LinearConstraint(A, lb=1, ub=np.inf), integrality=np.ones(len(masks)), bounds=Bounds(0, 1))
    return int(round(r.fun))

def split_product(n, h, t):
    # min over t_1 + ... + t_n = t of prod ceil((h+1)/2^{t_i})
    best = None
    for split in itertools.product(range(t + 1), repeat=n):
        if sum(split) != t: continue
        v = math.prod(math.ceil((h + 1) / 2 ** k) for k in split)
        best = v if best is None else min(best, v)
    return best

# A: unconstrained level functions
for n, h in [(2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (4, 1), (2, 4)]:
    states = list(itertools.product(range(h + 1), repeat=n)); N = len(states)
    masks = [sum(1 << s for s, lam in enumerate(states) if lam[e] >= l + 1) for e in range(n) for l in range(h)]
    T = n * math.ceil(math.log2(h + 1))
    R = minimax(N, masks, T + 1)
    S = [split_product(n, h, t) for t in range(T + 2)]
    Qad = next(t for t, r in enumerate(R) if r == 1)
    rows.append(('A', f'n={n}, h={h}, {N} states', f'adaptive frontier {R}; split-product formula {S}; equal {R == S}',
                 f'adaptive Q {Qad} (n*ceil(log2(h+1)) = {T}); non-adaptive {nonadaptive(N, masks)} (n*h = {n * h})'))
    print(rows[-1], flush=True)

# B: fixed sizes |W_l| = k_l (k_0 > k_1 > ...), chains of subsets
for n, ks in [(4, (2,)), (4, (3, 1)), (5, (3, 1)), (5, (4, 2)), (6, (3,)), (5, (3, 2, 1))]:
    states = []
    def extend(prefix, avail, level):
        if level == len(ks): states.append(tuple(prefix)); return
        for W in itertools.combinations(sorted(avail), ks[level]): extend(prefix + [frozenset(W)], set(W), level + 1)
    extend([], set(range(n)), 0); N = len(states)
    masks = [sum(1 << s for s, ch in enumerate(states) if e in ch[l]) for e in range(n) for l in range(len(ks))]
    R = minimax(N, masks, 3 * n)
    Qad = next(t for t, r in enumerate(R) if r == 1)
    rows.append(('B', f'n={n}, sizes {ks}, {N} states', f'adaptive Q {Qad}; log2(#states) = {math.log2(N):.2f}',
                 f'non-adaptive {nonadaptive(N, masks)}; ratio {nonadaptive(N, masks) / Qad:.2f}'))
    print(rows[-1], flush=True)

# C: random products with absolute (single-factor) queries
import random
random.seed(1); tested = mism = 0
for trial in range(400):
    n1 = random.randint(3, 6); n2 = random.randint(2, 4)
    m1 = list({random.randint(1, (1 << n1) - 2) for _ in range(random.randint(2, 5))})
    m2 = list({random.randint(1, (1 << n2) - 2) for _ in range(random.randint(1, 3))})
    T = 8; R1 = minimax(n1, m1, T); R2 = minimax(n2, m2, T)
    if R1[-1] != 1 or R2[-1] != 1: continue
    M = [sum(1 << (a * n2 + b) for a in range(n1) for b in range(n2) if (m >> a) & 1) for m in m1] + \
        [sum(1 << (a * n2 + b) for a in range(n1) for b in range(n2) if (m >> b) & 1) for m in m2]
    R = minimax(n1 * n2, M, T); tested += 1
    S = [min(R1[k] * R2[t - k] for k in range(t + 1)) for t in range(T + 1)]
    if R != S: mism += 1; rows.append(('C', f'mismatch n1={n1} m1={m1} n2={n2} m2={m2}', str(R), str(S)))
rows.append(('C', 'random products, seed 1', f'{tested} products tested', f'{mism} mismatches with the split-product formula'))
print(rows[-1], flush=True)

with open(sys.argv[1], 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['part', 'setting', 'result', 'result 2']); w.writerows(rows)
