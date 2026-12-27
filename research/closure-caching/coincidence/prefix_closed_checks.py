"""Is claim (a) a property of prefix-closed rectangle families, or of the geometry? (CERTIFICATES.md section 5)

Nested-flag query families are prefix-closed: if v's level-l query has yes-set Q_0 x ... x Q_l x Omega..., then v's
level-j query (j < l) is Q_0 x ... x Q_j x Omega... (RECTANGLE.md Theorem 1.2). This script draws random
prefix-closed two-factor rectangle families and compares the rectangular value with all queries (L) and with unmixed
queries only (L_unmixed). A family with L < L_unmixed is a prefix-closed counterexample to (a).
Usage: python prefix_closed_checks.py out.csv
"""
import sys, csv, math, random, itertools
from functools import lru_cache

def game(QS, sizes, unmixed_only):
    H = len(sizes)
    @lru_cache(maxsize=None)
    def L(A, t):
        p = math.prod(bin(a).count('1') for a in A)
        if t == 0 or p == 1: return p
        best = L(A, t - 1)
        for Qr in QS:
            if unmixed_only and sum(1 for a, b in zip(A, Qr) if a & ~b) > 1: continue
            resps = []
            y = tuple(a & b for a, b in zip(A, Qr))
            if all(y): resps.append(y)
            for f in range(H):
                d = list(A); d[f] = A[f] & ~Qr[f]
                if d[f]: resps.append(tuple(d))
            if not resps or any(r == A for r in resps): continue
            v = max(L(r, t - 1) for r in resps)
            best = min(best, v)
            if best == 1: break
        return best
    return L

random.seed(3)
rows = []; found = 0; tested = 0
for trial in range(3000):
    n0, n1 = random.randint(3, 6), random.randint(2, 3)
    full0, full1 = (1 << n0) - 1, (1 << n1) - 1
    outer = list({random.randint(1, full0 - 1) for _ in range(random.randint(2, 5))})
    inner = [(random.choice(outer), random.randint(1, full1 - 1)) for _ in range(random.randint(1, 5))]
    QS = sorted({(o, full1) for o in outer} | set(inner))           # prefix-closed: every inner query's truncation present
    sizes = (n0, n1); T = 6
    La = game(tuple(QS), sizes, False); Lu = game(tuple(QS), sizes, True)
    A = (full0, full1)
    fa = [La(A, t) for t in range(T + 1)]; fu = [Lu(A, t) for t in range(T + 1)]
    tested += 1
    if fa != fu:
        found += 1
        if found <= 5:
            rows.append((n0, n1, [bin(o) for o in outer], [(bin(a), bin(b)) for a, b in inner], fa, fu))
            print('PREFIX-CLOSED COUNTEREXAMPLE to (a):', rows[-1], flush=True)
print('random prefix-closed families tested', tested, 'with L < L_unmixed', found, flush=True)
with open(sys.argv[1], 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['n0', 'n1', 'outer sets', 'inner queries', 'L all queries', 'L unmixed only'])
    w.writerows(rows); w.writerow(['summary', '', '', '', f'{tested} tested', f'{found} with L < L_unmixed'])

# Part 2: hyperplane factors with RANDOM coupling. Factor 0 = F_2^d0, factor 1 = F_2^d1; outer queries = all affine
# hyperplanes of factor 0; inner queries = random pairs (affine hyperplane of factor 0, affine hyperplane of factor 1).
# Prefix-closed by construction. A counterexample here means the geometric coupling (not just hyperplanes) matters.
def hyperplanes(d):
    out = []
    for a in range(1, 1 << d):
        for b in (0, 1):
            out.append(sum(1 << x for x in range(1 << d) if bin(a & x).count('1') % 2 == b))
    return out
random.seed(5); tested2 = found2 = 0; ex2 = []
for trial in range(600):
    d0, d1 = random.choice([(2, 1), (2, 2), (3, 1)])
    H0, H1 = hyperplanes(d0), hyperplanes(d1)
    full0, full1 = (1 << (1 << d0)) - 1, (1 << (1 << d1)) - 1
    inner = {(random.choice(H0), random.choice(H1)) for _ in range(random.randint(1, 6))}
    QS = sorted({(h, full1) for h in H0} | inner)
    La = game(tuple(QS), (1 << d0, 1 << d1), False); Lu = game(tuple(QS), (1 << d0, 1 << d1), True)
    A = (full0, full1); T = 6
    fa = [La(A, t) for t in range(T + 1)]; fu = [Lu(A, t) for t in range(T + 1)]
    tested2 += 1
    if fa != fu:
        found2 += 1
        if len(ex2) < 3: ex2.append((d0, d1, sorted(inner), fa, fu)); print('HYPERPLANE COUNTEREXAMPLE to (a):', ex2[-1], flush=True)
print('random hyperplane-coupled families tested', tested2, 'with L < L_unmixed', found2, flush=True)
with open(sys.argv[1], 'a', newline='') as fh:
    w = csv.writer(fh)
    for e in ex2: w.writerow(['hyperplane d0,d1=' + str(e[:2]), '', 'all affine hyperplanes', str(e[2]), str(e[3]), str(e[4])])
    w.writerow(['summary hyperplane families', '', '', '', f'{tested2} tested', f'{found2} with L < L_unmixed'])
