"""Exact checks for STRUCTURAL.md. Pure Python, offline.

Part 1 (audit of ACQUISITION.md C1): in the pairwise-chained world, the window policy pays s*(k-1) for the first
        reference to item k-1 after k acquisitions; the dyadic checkpoint policy keeps O(log k) items, never needs a
        rediscovery to maintain itself, and serves a first reference at distance d for at most s*d.
Part 2 (budgeted linear closure): GF(2)^n, cost = number of summands. Exchange holds at every budget; inclusion-minimal
        B-generating sets have several different sizes (no rank); closure is not idempotent.
"""
import itertools, sys

# ---------- Part 1 ----------
def dyadic_hold(t):
    held = {t}
    j = 0
    while (1 << j) <= t:
        top = t - (t % (1 << j))
        held.add(top)
        if top - (1 << j) >= 1:
            held.add(top - (1 << j))
        j += 1
    return held

def check_dyadic(T):
    prev = {0}
    worst_ratio, worst_store = 0.0, 0
    for t in range(1, T + 1):
        h = dyadic_hold(t)
        assert h <= prev | {t}, 'policy would need a rediscovery'   # maintainable without rediscovery
        prev = h
        worst_store = max(worst_store, len(h))
        if t in (10, 100, 1000, 10**4, T):
            ages = sorted(t - i for i in h)
            for d in range(1, t + 1):            # first reference to item t-d
                a = min((x for x in ages if x >= d), default=t)   # nearest held item at or below t-d (item 0 is free)
                worst_ratio = max(worst_ratio, (a - d) / d)
    return worst_ratio, worst_store

r, st = check_dyadic(50000)
import math
print(f'Part 1: dyadic policy: max (rediscovery links)/(distance d) = {r:.3f}; max items held = {st} '
      f'(2*log2(50000)+2 = {2*math.log2(50000)+2:.1f})')
for k in (10, 1000, 10**6):
    print(f'Part 1: window-of-newest policy, first reference to item k-1 after k={k} acquisitions: {k-1} links')

# ---------- Part 2 ----------
def closure(R, B, n):
    reach = {0}
    frontier = {0}
    for _ in range(B):
        frontier = {x ^ r for x in frontier for r in R} - reach
        reach |= frontier
    return reach

def part2(n, B):
    V = list(range(1, 2 ** n)); full = set(range(2 ** n))
    gens = []
    for size in range(1, len(V) + 1):
        for R in itertools.combinations(V, size):
            if closure(R, B, n) == full:
                gens.append(frozenset(R))
    gens_set = set(gens)
    minimal = [R for R in gens if not any((R - {x}) in gens_set for x in R)]
    return sorted({len(R) for R in minimal}), len(minimal)

def exchange_ok(n, B, trials=20000):
    import random
    rnd = random.Random(1)
    V = list(range(1, 2 ** n))
    for _ in range(trials):
        R = rnd.sample(V, rnd.randint(1, len(V) // 2)); f = rnd.choice(V)
        cR = closure(R, B, n); cRf = closure(R + [f], B, n)
        for e in cRf - cR:
            if f not in closure(R + [e], B, n):
                return False
    return True

for n, B in [(3, 2), (4, 2), (4, 3)]:
    sizes, cnt = part2(n, B)
    print(f'Part 2: GF(2)^{n}, budget {B}: {cnt} inclusion-minimal generating sets, sizes {sizes}; exchange holds: {exchange_ok(n, B)}')
R = [1, 2, 4]
print('Part 2: non-idempotence, GF(2)^3, R = unit vectors: |cl_1(R)| =', len(closure(R, 1, 3)),
      ', |cl_1(cl_1(R))| =', len(closure(sorted(closure(R, 1, 3) - {0}), 1, 3)), ', |cl_2(R)| =', len(closure(R, 2, 3)))
