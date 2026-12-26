"""Test the RECTANGLE.md section 2 candidate potential on the 512-state cell (CERTIFICATES.md section 4).

RECTANGLE.md states the candidate only informally: "F evaluated on A, with each factor's number of remaining values
replaced by its Alon-Furedi-effective size; an inner row's test available only when the forms it needs are constant on
A_0". Two precise readings are tested.
  Phi1(A, t): the refined allocation F (frontier_certificates.formula) on the rows of the cell, with each row's size
              replaced by the number of distinct values that row's coordinate takes on A (projection size). A row
              constant on A has size 1, so it is resolved at zero cost and unlocks the inner tests that need it.
  Phi2(A, t): min(Phi1(A, t), |A_0| |A_1| |A_2|), which repairs Phi1 at t = 0.
A valid potential must satisfy Phi <= L on every rectangle the game can reach (by induction from the two potential
conditions), and the one-step condition: for every query some legal response A' has Phi(A', t-1) >= Phi(A, t).
The one-step condition is checked on all rectangles reachable from the root in <= DEPTH answered queries; Phi <= L
on a fixed random sample of 1,500 of them.
Usage: python potential_candidate.py out.csv
"""
import os, sys, csv, math, itertools, runpy
from functools import lru_cache
here = os.path.dirname(os.path.abspath(__file__))
RC = runpy.run_path(os.path.join(here, 'rect_checks.py'), run_name='lib')
FC = runpy.run_path(os.path.join(here, 'frontier_certificates.py'), run_name='lib')
n, q, profs = 5, 2, ((3, 4, 5), (4, 5), (5,))
sizes, rects, checked, rows_, sub = RC['factors'](n, q, profs)
chains, rows = FC['chain_states'](n, q, profs)
H = len(sizes)
QS = sorted({tuple(int(s[::-1], 2) for s in r) for r in rects})
FULL = tuple((1 << s) - 1 for s in sizes)
T = 9

def factor_points(level):
    J = profs[level]
    prevJ = profs[level - 1] if level else None
    if level == 0:
        free = [len([c for c in range(j - 1) if (c + 1) not in J]) for j in J]
    else:
        free = [len([c for c in prevJ if c < j and c not in J]) for j in J]
    return free, list(itertools.product(*[list(itertools.product(range(q), repeat=f)) for f in free]))

PTS = []
for l in range(H):
    free, pts = factor_points(l)
    assert len(pts) == sizes[l], (l, len(pts), sizes[l])
    assert [r[0] for r in rows[l]] == [q ** f for f in free], (l, rows[l], free)
    PTS.append(pts)

@lru_cache(maxsize=None)
def Lval(A, t):
    p = math.prod(bin(a).count('1') for a in A)
    if t == 0 or p == 1: return p
    best = Lval(A, t - 1)
    for Qr in QS:
        resps = legal(A, Qr)
        if not resps: continue
        best = min(best, max(Lval(r, t - 1) for r in resps))
        if best == 1: break
    return best

def legal(A, Qr):
    resps = []
    y = tuple(a & b for a, b in zip(A, Qr))
    if all(y): resps.append(y)
    for f in range(H):
        d = list(A); d[f] = A[f] & ~Qr[f]
        if d[f]: resps.append(tuple(d))
    if any(r == A for r in resps): return None          # uninformative
    return resps

@lru_cache(maxsize=None)
def phi1(A, t):
    rws = []
    for l in range(H):
        members = [PTS[l][i] for i in range(sizes[l]) if A[l] >> i & 1]
        lev = []
        for m, (s, p, fr) in enumerate(rows[l]):
            lev.append((len({x[m] for x in members}), p, fr))
        rws.append(lev)
    return FC['formula'](rws, q, t)

def phi2(A, t): return min(phi1(A, t), math.prod(bin(a).count('1') for a in A))

# rectangles reachable in <= DEPTH answers
DEPTH = 3
reach = {(FULL, T)}; frontier = [(FULL, T)]
for d in range(DEPTH):
    nxt = []
    for A, t in frontier:
        for Qr in QS:
            rs = legal(A, Qr)
            for r in rs or []:
                if (r, t - 1) not in reach: reach.add((r, t - 1)); nxt.append((r, t - 1))
    frontier = nxt
print('reachable rectangles', len(reach), flush=True)
# 1. one-step condition: needs Phi only, checked on every reachable rectangle
# 2. Phi <= L: needs the exact game value; checked on a fixed random sample (Python minimax is slow)
import random
sample = random.Random(1).sample(sorted(reach, key=str), 1500)
out = []
for name, phi in (('Phi1', phi1), ('Phi2', phi2)):
    step = []
    for A, t in reach:
        if t == 0: continue
        for Qr in QS:
            rs = legal(A, Qr)
            if rs and max(phi(r, t - 1) for r in rs) < phi(A, t): step.append((A, t, Qr)); break
    ex_s = ''
    if step:
        A, t, Qr = step[0]
        ex_s = (f'A={[bin(a) for a in A]} t={t} Phi={phi(A, t)}; query {[bin(x) for x in Qr]}: responses '
                f'{[phi(r, t - 1) for r in legal(A, Qr)]}')
    print(name, 'root', phi(FULL, T), 'one-step failures', len(step), ex_s, flush=True)
    out.append([name, len(reach), phi(FULL, T), len(step), ex_s])
for row, (name, phi) in zip(out, (('Phi1', phi1), ('Phi2', phi2))):
    over = []
    for k, (A, t) in enumerate(sample):
        if phi(A, t) > Lval(A, t): over.append((A, t))
        if k % 250 == 0: print(name, 'compared', k, 'over', len(over), flush=True)
    ex_o = ''
    if over:
        A, t = over[0]; ex_o = f'A={[bin(a) for a in A]} t={t}: Phi={phi(A, t)} > L={Lval(A, t)}'
    row += [len(sample), len(over), ex_o]
    print(row, flush=True)
with open(sys.argv[1], 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['potential', 'reachable rectangles (<= 3 answers)', 'Phi(root, 9)', 'one-step failures', 'example',
                'sampled rectangles compared with L', 'with Phi > L', 'example'])
    w.writerows(out)
