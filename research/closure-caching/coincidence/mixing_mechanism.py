"""Which property of the query family makes claim (a) (mixed queries never help) plausible? (CERTIFICATES.md section 5)

Two-factor prefix-closed families: outer queries H x Omega_1 for H in a family O, inner queries H x K. Four kinds:
  affine:   O = all affine hyperplanes of F_2^d0, inner K random affine hyperplanes of F_2^d1;
  balanced: O = random half-size subsets (as many as there are hyperplanes), inner K random half-size subsets;
  closed:   O = the affine hyperplanes, inner K random half-size subsets (not hyperplanes);
  free:     O = random half-size subsets, inner K random affine hyperplanes.
For each family, L (all queries) is compared with L_unmixed at every budget.
Usage: python mixing_mechanism.py out.csv
"""
import sys, csv, math, random
from functools import lru_cache

def game(QS, unmixed_only):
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
            for f in range(len(A)):
                d = list(A); d[f] = A[f] & ~Qr[f]
                if d[f]: resps.append(tuple(d))
            if not resps or any(r == A for r in resps): continue
            best = min(best, max(L(r, t - 1) for r in resps))
            if best == 1: break
        return best
    return L

def hyperplanes(d):
    return [sum(1 << x for x in range(1 << d) if bin(a & x).count('1') % 2 == b) for a in range(1, 1 << d) for b in (0, 1)]

def affine_subspaces(d, c):
    """All affine subspaces of F_2^d of codimension c, as bitmasks over the 2^d points."""
    pts = range(1 << d); out = set()
    for gens in __import__('itertools').combinations(range(1, 1 << d), d - c):
        span = {0}
        for g in gens: span |= {x ^ g for x in span}
        if len(span) != 1 << (d - c): continue
        for a in pts: out.add(sum(1 << (a ^ x) for x in span))
    return sorted(out)

def halfsets(N, k, rng):
    out = set()
    while len(out) < k:
        out.add(sum(1 << x for x in rng.sample(range(N), N // 2)))
    return list(out)

rng = random.Random(11)
rows = []
# codimension-2 version: outer queries are all codim-2 affine subspaces of F_2^3 (the 28 affine lines),
# inner queries pair one of them with a random codim-1 or codim-2 affine subspace of F_2^2; prefix-closed.
for d1, c1 in ((2, 1), (2, 2)):
    d0, trials = 3, 40
    N0, N1 = 1 << d0, 1 << d1
    full = ((1 << N0) - 1, (1 << N1) - 1)
    O = affine_subspaces(d0, 2); K = affine_subspaces(d1, c1)
    found = 0; ex = ''
    for _ in range(trials):
        inner = {(rng.choice(O), rng.choice(K)) for _ in range(rng.randint(1, 6))}
        QS = tuple(sorted({(h, full[1]) for h in O} | inner))
        La, Lu = game(QS, False), game(QS, True)
        T = (N0 - 1) + (N1 - 1)
        fa = [La(full, t) for t in range(T + 1)]; fu = [Lu(full, t) for t in range(T + 1)]
        if fa != fu:
            found += 1
            if not ex: ex = f'inner={sorted(inner)} L={fa} L_unmixed={fu}'
    rows.append((d0, d1, f'affine codim 2 outer, codim {c1} inner', trials, found, ex))
    print(rows[-1], flush=True)
for d0, d1, trials in ((2, 1, 150), (2, 2, 150), (3, 1, 60), (3, 2, 25)):
    N0, N1 = 1 << d0, 1 << d1
    full = ((1 << N0) - 1, (1 << N1) - 1)
    H0, H1 = hyperplanes(d0), hyperplanes(d1)
    for kind in ('affine', 'balanced', 'closed', 'free'):
        found = 0; ex = ''
        for _ in range(trials):
            O = H0 if kind in ('affine', 'closed') else halfsets(N0, len(H0), rng)
            Ipool = H1 if kind in ('affine', 'free') else halfsets(N1, max(2, len(H1)), rng)
            inner = {(rng.choice(O), rng.choice(Ipool)) for _ in range(rng.randint(1, 6))}
            QS = tuple(sorted({(h, full[1]) for h in O} | inner))
            La, Lu = game(QS, False), game(QS, True)
            T = (N0 - 1) + (N1 - 1)
            fa = [La(full, t) for t in range(T + 1)]; fu = [Lu(full, t) for t in range(T + 1)]
            if fa != fu:
                found += 1
                if not ex: ex = f'inner={sorted(inner)} L={fa} L_unmixed={fu}'
        rows.append((d0, d1, kind, trials, found, ex))
        print(rows[-1], flush=True)
with open(sys.argv[1], 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['d0', 'd1', 'family', 'families tested', 'with L < L_unmixed', 'first example'])
    w.writerows(rows)
