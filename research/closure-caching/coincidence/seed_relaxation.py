"""Per-tile combinatorial relaxation of hidden-randomness designs, solved as small MILPs.

A design attaining the randomized frontier is a law on deterministic seeds. On one tile (8 points) each seed splits
the tile into classes (the histories sharing a public transcript); at optimum every transcript-tile cell's posterior
is uniform on r = k + 2 points. Necessary conditions used here (proved in the notes):
  k = 1: each seed is a perfect matching of the tile; each pair lies in one cell (a triangle containing it); a seed
         puts at most one pair in a cell; every cell's three edge weights are equal.
  k = 4: each seed partitions the tile into classes of even size <= 6; each class lies in one cell (a 6-set, the
         complement of a pair); every point of a cell has the same total weight (summed over the transcripts
         whose posterior is that cell).
  k = 3: classes are unions of disjoint pairs inside a 5-point cell; every point of a cell has the same total weight.
  A seed may have several classes in one cell. (An earlier version also imposed one class per seed per cell; that is
  not a proved necessary condition, so it is off by default and available only as CAP=1 for comparison.)
For a given vector of seed probabilities, feasibility is a 0/1 program (HiGHS). Infeasibility of the relaxation for a
probability vector proves no design with those seed probabilities exists (on any tile). Feasibility proves nothing
about realizability by parity protocols.
Tests: k = 1, every probability vector with all parts multiples of 1/24 or 1/16, at least 6 parts, each part <= 1/4,
top-four sum <= 7/8 and entropy below log2 6; k = 4, every vector with parts multiples of 1/12 or 1/8 and entropy
below log2 3; k = 3, ten equal seeds and the sizes s = 2..9 with equal seeds (divisibility predicts infeasible);
k = 3 (PART=k3p), every vector with parts multiples of 1/10 and entropy below 2.922 (the best law found);
sanity: one seed (k = 1, 4) must be infeasible.
Usage: python seed_relaxation.py outdir
"""
import sys, os, json, itertools, math, time
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
out = sys.argv[1]
V = list(range(8))
E = list(itertools.combinations(V, 2))
def H(p): return -sum(x * math.log2(x) for x in p if x > 0)
TL = float(os.environ.get('TL', '600'))
PART = os.environ.get('PART', 'all')
CAP = os.environ.get('CAP', '0') == '1'  # default off: the sound relaxation
def solve(nvar, rows, lo, hi, integrality, time_limit=600):
    A = lil_matrix((len(rows), nvar))
    for i, r in enumerate(rows):
        for j, c in r.items(): A[i, j] = c
    res = milp(c=np.zeros(nvar), constraints=LinearConstraint(A.tocsr(), lo, hi), integrality=integrality,
               bounds=Bounds(np.zeros(nvar), np.ones(nvar) * np.inf), options={'time_limit': time_limit})
    return res.status  # 0 optimal (feasible), 2 infeasible, 1 time limit
def k1(p):
    s = len(p); var = {}
    for j in range(s):
        for e in E:
            for c in V:
                if c not in e: var[(j, e, c)] = len(var)
    rows = []; lo = []; hi = []
    for j in range(s):
        for v in V:
            rows.append({var[(j, e, c)]: 1 for e in E if v in e for c in V if c not in e}); lo.append(1); hi.append(1)
    for T in itertools.combinations(V, 3):
        a, b, c = T
        w = lambda e, x: {var[(j, e, x)]: p[j] for j in range(s)}
        r1 = w((a, b), c); r2 = w((a, c), b); r3 = w((b, c), a)
        rows.append({**r1, **{k_: -v_ for k_, v_ in r2.items()}}); lo.append(0); hi.append(0)
        rows.append({**r1, **{k_: -v_ for k_, v_ in r3.items()}}); lo.append(0); hi.append(0)
    # symmetry breaking (S_8 acts on the tile): the first (largest) atom's matching is {01, 23, 45, 67}
    for e in ((0, 1), (2, 3), (4, 5), (6, 7)):
        rows.append({var[(0, e, c)]: 1 for c in V if c not in e}); lo.append(1); hi.append(1)
    n = len(var); integ = np.ones(n)
    return solve(n, rows, lo, hi, integ, TL)
def classes_cells(r, maxpairs):
    cells = list(itertools.combinations(V, r))
    cls = [C for size in range(2, 2 * maxpairs + 1, 2) for C in itertools.combinations(V, size)]
    return cells, cls
def kgen(p, r, maxpairs):
    s = len(p); cells, cls = classes_cells(r, maxpairs); var = {}
    for j in range(s):
        for C in cls:
            for cell in cells:
                if set(C) <= set(cell): var[(j, C, cell)] = len(var)
    tvar = {cell: len(var) + i for i, cell in enumerate(cells)}
    n = len(var) + len(cells)
    rows = []; lo = []; hi = []
    for j in range(s):
        for y in V:
            rows.append({var[(j, C, cell)]: 1 for C in cls if y in C for cell in cells if (j, C, cell) in var}); lo.append(1); hi.append(1)
        if CAP:  # optional extra restriction (one class per seed per cell); NOT a proved necessary condition
            for cell in cells:
                rows.append({var[(j, C, cell)]: 1 for C in cls if (j, C, cell) in var}); lo.append(0); hi.append(1)
    for cell in cells:
        for y in cell:
            rw = {var[(j, C, cell)]: p[j] for j in range(s) for C in cls if y in C and (j, C, cell) in var}
            rw[tvar[cell]] = -1; rows.append(rw); lo.append(0); hi.append(0)
    integ = np.r_[np.ones(len(var)), np.zeros(len(cells))]
    return solve(n, rows, lo, hi, integ, TL)
def partitions(total, maxpart, minparts, maxparts):
    res = []
    def rec(rem, mx, cur):
        if rem == 0:
            if minparts <= len(cur) <= maxparts: res.append(tuple(cur))
            return
        if len(cur) >= maxparts: return
        for x in range(min(rem, mx), 0, -1): rec(rem - x, x, cur + [x])
    rec(total, maxpart, [])
    return res
rep = {'k1': [], 'k4': [], 'k3': [], 'sanity': {}, 'cap': CAP}
STATUS = {0: 'feasible', 2: 'infeasible', 1: 'time limit'}
rep['sanity']['k1_one_seed'] = STATUS.get(k1([1.0]), '?')
rep['sanity']['k4_one_seed'] = STATUS.get(kgen([1.0], 6, 3), '?')
rep['sanity']['k1_six_equal'] = STATUS.get(k1([1 / 6] * 6), '?')
rep['sanity']['k4_three_equal'] = STATUS.get(kgen([1 / 3] * 3, 6, 3), '?')
print(rep['sanity'], flush=True)
seen = set()
for den in ((16, 24) if PART in ('all', 'k1') else ()):
    for part in partitions(den, den // 4, 6, 10):
        p = tuple(sorted((x / den for x in part), reverse=True))
        key = tuple(round(x, 9) for x in p)
        if key in seen: continue
        seen.add(key)
        if sum(p[:4]) > 7 / 8 + 1e-12 or H(p) >= math.log2(6) - 1e-9: continue
        t0 = time.time(); st = k1(list(p))
        rep['k1'].append(dict(p=[f'{x * den:.0f}/{den}' for x in p], H=H(p), status=STATUS.get(st, '?'), seconds=round(time.time() - t0, 1)))
        print('k1', rep['k1'][-1], flush=True)
        json.dump(rep, open(os.path.join(out, f'seed_relaxation_{PART}.json'), 'w'), indent=1)
if PART == 'k3one':  # one k = 3 vector, e.g. VEC=6,3,1 DEN=10, for reruns of time-limited cases
    den = int(os.environ['DEN']); part = [int(x) for x in os.environ['VEC'].split(',')]
    p = sorted((x / den for x in part), reverse=True)
    t0 = time.time(); st = kgen(p, 5, 2)
    rep['k3p'] = [dict(p=[f'{x * den:.0f}/{den}' for x in p], H=H(p), status=STATUS.get(st, '?'), seconds=round(time.time() - t0, 1), time_limit=TL)]
    print('k3p', rep['k3p'][-1], flush=True)
    json.dump(rep, open(os.path.join(out, f'seed_relaxation_k3one_{"_".join(map(str, part))}_{den}.json'), 'w'), indent=1)
if PART == 'k1one':  # one k = 1 vector, e.g. VEC=3,3,3,3,2,2 DEN=16, for reruns of time-limited cases
    den = int(os.environ['DEN']); part = [int(x) for x in os.environ['VEC'].split(',')]
    p = sorted((x / den for x in part), reverse=True)
    t0 = time.time(); st = k1(p)
    rep['k1'].append(dict(p=[f'{x * den:.0f}/{den}' for x in p], H=H(p), status=STATUS.get(st, '?'), seconds=round(time.time() - t0, 1), time_limit=TL))
    print('k1', rep['k1'][-1], flush=True)
    json.dump(rep, open(os.path.join(out, f'seed_relaxation_k1one_{"_".join(map(str, part))}_{den}.json'), 'w'), indent=1)
seen = set()
for den in ((8, 12) if PART in ('all', 'k4') else ()):
    for part in partitions(den, den - 1, 2, 8):
        p = tuple(sorted((x / den for x in part), reverse=True))
        key = tuple(round(x, 9) for x in p)
        if key in seen or H(p) >= math.log2(3) - 1e-9: continue
        seen.add(key)
        t0 = time.time(); st = kgen(list(p), 6, 3)
        rep['k4'].append(dict(p=[f'{x * den:.0f}/{den}' for x in p], H=H(p), status=STATUS.get(st, '?'), seconds=round(time.time() - t0, 1)))
        print('k4', rep['k4'][-1], flush=True)
        json.dump(rep, open(os.path.join(out, f'seed_relaxation_{PART}.json'), 'w'), indent=1)
seen = set()
for den in ((10,) if PART in ('all', 'k3p') else ()):
    for part in partitions(den, den - 1, 2, 10):
        p = tuple(sorted((x / den for x in part), reverse=True))
        key = tuple(round(x, 9) for x in p)
        if key in seen or H(p) >= 2.9219 : continue
        seen.add(key)
        t0 = time.time(); st = kgen(list(p), 5, 2)
        rep.setdefault('k3p', []).append(dict(p=[f'{x * den:.0f}/{den}' for x in p], H=H(p), status=STATUS.get(st, '?'), seconds=round(time.time() - t0, 1)))
        print('k3p', rep['k3p'][-1], flush=True)
        json.dump(rep, open(os.path.join(out, f'seed_relaxation_{PART}.json'), 'w'), indent=1)
for s in (range(2, 11) if PART in ('all', 'k3') else ()):
    t0 = time.time(); st = kgen([1 / s] * s, 5, 2)
    rep['k3'].append(dict(s=s, status=STATUS.get(st, '?'), seconds=round(time.time() - t0, 1)))
    print('k3', rep['k3'][-1], flush=True)
if PART not in ('k1one', 'k3one'):
    json.dump(rep, open(os.path.join(out, f'seed_relaxation_{PART}.json'), 'w'), indent=1)
