"""
evidence_law.py: checks for LAW.md section 6.6 (evidence, disclosure and memory for tracking under permutations).

Setting (reconstructed from the statement). An evidence source knows a permutation π of n positions. The tracker
knows which item x matters and must output a set of at most L positions that surely contains π(x) (zero error).
The source sends b bits; the tracker may send feedback that discloses information about x.

One-way and feedback bounds are checked against exact minimum cover numbers for small n.
Requires numpy and scipy.
"""
import itertools
import math

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix


def c(n, L):
    return math.log2(math.factorial(n)) / n - math.log2(math.factorial(L)) / L


def min_cells(n, L, rows):
    """Minimum number of message cells (a cover of S_n) such that, inside each cell, every row in `rows` has at
    most L possible images. Cells may be taken maximal: one L-subset of images per constrained row."""
    perms = list(itertools.permutations(range(n)))
    pidx = {p: i for i, p in enumerate(perms)}
    subsets = list(itertools.combinations(range(n), L))
    R, C, cols = [], [], 0
    for choice in itertools.product(subsets, repeat=len(rows)):
        allowed = [set(range(n))] * n
        allowed = list(allowed)
        for r, s in zip(rows, choice):
            allowed[r] = set(s)
        members = [pidx[p] for p in perms if all(p[r] in allowed[r] for r in rows)]
        if not members:
            continue
        for m in members:
            R.append(m); C.append(cols)
        cols += 1
    A = coo_matrix((np.ones(len(R)), (R, C)), shape=(len(perms), cols)).tocsr()
    res = milp(c=np.ones(cols), constraints=LinearConstraint(A, 1, np.inf), integrality=np.ones(cols),
               bounds=Bounds(0, 1))
    return int(round(res.fun))


from functools import lru_cache


@lru_cache(None)
def cells_by_size(n, L, r):
    """By symmetry the minimum depends only on how many rows are constrained."""
    return min_cells(n, L, list(range(r))) if r > 0 else 1


def block_cells(n, L, rows):
    """Explicit deterministic protocol: partition positions into blocks of size L (last may be smaller) and send,
    for each constrained row, the block its image lies in. Number of distinct messages."""
    blk = [p // L for p in range(n)]
    return len({tuple(blk[p[r]] for r in rows) for p in itertools.permutations(range(n))})


if __name__ == "__main__":
    import time
    t0 = time.time()
    print("one-way (no disclosure): exact minimum cells vs Brégman–Minc bound and the block protocol")
    for n, L in [(3, 1), (3, 2), (4, 1), (4, 2), (4, 3), (5, 1), (5, 4)]:
        rows = list(range(n))
        exact = cells_by_size(n, L, n)
        lb = n * c(n, L)
        blk = block_cells(n, L, rows)
        ok = math.log2(exact) >= lb - 1e-9
        print(f"  n={n} L={L}: exact cells {exact} (log2 {math.log2(exact):.3f})  bound n·c = {lb:.3f}  "
              f"block protocol {blk} cells  bound holds: {ok}", flush=True)
    print("feedback a bits (tracker names one of 2^a row classes): b_exact · 2^a vs n·c")
    for n, L, a in [(4, 1, 1), (4, 2, 1), (4, 3, 1), (4, 1, 2), (4, 2, 2), (5, 1, 1), (5, 4, 1), (5, 1, 2), (5, 2, 2), (5, 3, 2)]:
        best = None
        for labels in itertools.product(range(2 ** a), repeat=n):
            classes = [[r for r in range(n) if labels[r] == j] for j in range(2 ** a)]
            if any(not cl for cl in classes): continue
            worst = max(math.ceil(math.log2(cells_by_size(n, L, len(cl)))) for cl in classes)
            best = worst if best is None else min(best, worst)
        print(f"  n={n} L={L} a={a}: optimal worst-case b = {best}; b·2^a = {best * 2 ** a}  vs  n·c = {n*c(n,L):.3f}  "
              f"holds: {best * 2 ** a >= n * c(n, L) - 1e-9}", flush=True)
    print("asymptotics: block protocol b = r·log2(n/L) vs lower bound r·c(n,L), L = n/4")
    for n in (16, 64, 256, 1024, 4096):
        L = n // 4
        print(f"  n={n}: c(n,L) = {c(n, L):.4f}   log2(n/L) = {math.log2(n / L):.4f}   ratio {math.log2(n/L)/c(n,L):.4f}")
    print(f"done in {time.time() - t0:.0f}s")
