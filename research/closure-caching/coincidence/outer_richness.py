"""Follow-up to mixing_mechanism.py (CERTIFICATES.md section 4): is it the richness of the outer query family that
makes mixed queries harmless? Outer factor of 8 points, inner factor of 4 points. Outer family: k random subsets
(random sizes 1..7, or half-size), k in {3, 7, 14, 28}; inner queries pair a random outer set with a random proper
nonempty subset of the inner factor, or a random half of it. Prefix-closed. Counts families with L < L_unmixed at some budget.
Usage: python outer_richness.py out.csv
"""
import sys, csv, math, random
from functools import lru_cache

def game(QS, unmixed_only):          # same game as mixing_mechanism.py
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

rng = random.Random(23)
N0, N1 = 8, 4
full = ((1 << N0) - 1, (1 << N1) - 1)
rows = []
for inner_kind in ('any proper subset', 'half of the inner factor'):
  for shape in ('random sizes', 'half-size'):
    for k in (3, 7, 14, 28):
        trials = 40; found = 0; ex = ''
        for _ in range(trials):
            O = set()
            while len(O) < k:
                size = rng.randint(1, N0 - 1) if shape == 'random sizes' else N0 // 2
                O.add(sum(1 << x for x in rng.sample(range(N0), size)))
            O = sorted(O)
            if inner_kind == 'any proper subset':
                inner = {(rng.choice(O), rng.randint(1, full[1] - 1)) for _ in range(rng.randint(1, 6))}
            else:
                inner = {(rng.choice(O), sum(1 << x for x in rng.sample(range(N1), N1 // 2))) for _ in range(rng.randint(1, 6))}
            QS = tuple(sorted({(h, full[1]) for h in O} | inner))
            T = (N0 - 1) + (N1 - 1)
            La, Lu = game(QS, False), game(QS, True)
            fa = [La(full, t) for t in range(T + 1)]; fu = [Lu(full, t) for t in range(T + 1)]
            if fa != fu:
                found += 1
                if not ex: ex = f'L={fa} L_unmixed={fu}'
        rows.append((inner_kind, shape, k, trials, found, ex)); print(rows[-1], flush=True)
with open(sys.argv[1], 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['inner sets', 'outer sets', 'k outer sets', 'families', 'with L < L_unmixed', 'first example'])
    w.writerows(rows)
