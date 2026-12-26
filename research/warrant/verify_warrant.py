"""
verify_warrant.py: exact small-case checks for research/warrant/WARRANT.md.

Requires numpy and scipy (scipy.optimize.milp). Runs in about 30 s.

Model. n potential restrictions; the true omitted set S has k elements. A memory state m carries an annotation
U(m) with S ⊆ U(m) and |U(m)| ≤ k + t (sound, at most t false alarms). Updates are permutations g of the
restrictions, applied to S; the memory learns g and moves to a new state that depends only on (m, g). There is
no access to the source after encoding.

Exact characterisation (WARRANT.md, Theorems C1 and C2): the minimum number of memory states is the minimum size
of a family of blocks (sizes k..k+t) that covers every k-set and is closed under the group up to inclusion. For a
group, this equals the minimum size of a G-invariant covering design.
"""
import itertools
import math

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def blocks(n, lo, hi):
    return [frozenset(c) for r in range(lo, hi + 1) for c in itertools.combinations(range(n), r)]


def act(g, P):
    return frozenset(g[i] for i in P)


def _solve(c, rows, lb, nvar):
    res = milp(c=c, constraints=LinearConstraint(np.array(rows), lb, np.inf), integrality=np.ones(nvar),
               bounds=Bounds(0, 1))
    assert res.status == 0, res.message
    return int(round(res.fun))


def min_states(n, k, t, G):
    """Minimum family of blocks covering all k-sets, closed under G up to inclusion."""
    B = blocks(n, k, k + t)
    ix = {b: i for i, b in enumerate(B)}
    rows, lb = [], []
    for S in itertools.combinations(range(n), k):
        S = frozenset(S)
        rows.append([1.0 if S <= b else 0.0 for b in B]); lb.append(1)
    for P in B:
        for img in {act(g, P) for g in G}:
            r = [1.0 if img <= b else 0.0 for b in B]
            r[ix[P]] -= 1
            rows.append(r); lb.append(0)
    return _solve(np.ones(len(B)), rows, lb, len(B))


def min_invariant_cover(n, k, t, G):
    """Minimum G-invariant covering design with block sizes k..k+t."""
    B = blocks(n, k, k + t)
    orbits, seen = [], set()
    for b in B:
        if b not in seen:
            o = {act(g, b) for g in G}; seen |= o; orbits.append(o)
    rows = [[1.0 if any(frozenset(S) <= b for b in o) else 0.0 for o in orbits]
            for S in itertools.combinations(range(n), k)]
    return _solve(np.array([len(o) for o in orbits], float), rows, [1] * len(rows), len(orbits))


def min_states_one_step(n, k, t, G):
    """Memory must be sound at encoding and after one update; then the source is consulted again."""
    B = blocks(n, k, k + t); m = len(B); ix = {b: i for i, b in enumerate(B)}
    rows, lb = [], []
    for S in itertools.combinations(range(n), k):
        S = frozenset(S); r = [0.0] * (2 * m)
        for b in B:
            if S <= b: r[m + ix[b]] = 1.0
        rows.append(r); lb.append(1)
    for P in B:
        r = [0.0] * (2 * m); r[ix[P]] = 1; r[m + ix[P]] = -1; rows.append(r); lb.append(0)
        for img in {act(g, P) for g in G}:
            r = [0.0] * (2 * m)
            for b in B:
                if img <= b: r[ix[b]] += 1
            r[m + ix[P]] -= 1; rows.append(r); lb.append(0)
    return _solve(np.r_[np.ones(m), np.zeros(m)], rows, lb, 2 * m)


def sym(n): return list(itertools.permutations(range(n)))
def cyc(n): return [tuple((i + s) % n for i in range(n)) for s in range(n)]
def dih(n): return cyc(n) + [tuple((s - i) % n for i in range(n)) for s in range(n)]
def triv(n): return [tuple(range(n))]


def h(x):
    return 0.0 if x in (0, 1) else -x * math.log2(x) - (1 - x) * math.log2(1 - x)


def log2comb(n, r):
    return (math.lgamma(n + 1) - math.lgamma(r + 1) - math.lgamma(n - r + 1)) / math.log(2)


if __name__ == "__main__":
    # Theorem B and Theorem C at n=7, k=2, t=1
    print("static  (n=7,k=2,t=1):", min_states(7, 2, 1, triv(7)), "(expected 7: Fano plane)")
    print("dynamic (n=7,k=2,t=1, S7):", min_states(7, 2, 1, sym(7)), "(expected 21)")

    # Theorem C over all n<=7: closed form min_{k<=u<=k+t} C(n,u), and the corollary 2k+t<=n => C(n,k)
    mism, cor, cases = [], [], 0
    for n in range(3, 8):
        S = sym(n)
        for k in range(1, n):
            for t in range(0, n - k + 1):
                d = min_states(n, k, t, S); cases += 1
                if d != min(math.comb(n, u) for u in range(k, k + t + 1)): mism.append((n, k, t, d))
                if 2 * k + t <= n and d != math.comb(n, k): cor.append((n, k, t, d))
    print(f"Theorem C closed form: {cases} cases, mismatches {mism}; corollary violations {cor}")

    # Theorem C2: inclusion-closed minimum == invariant covering minimum, several groups
    diffs, cases = [], 0
    for n in range(4, 8):
        groups = [("triv", triv(n)), ("cyc", cyc(n)), ("dih", dih(n))]
        if n <= 6:
            groups += [("S_n", sym(n)), ("Stab0", [g for g in sym(n) if g[0] == 0])]
        for k in range(1, 4):
            for t in range(0, 3):
                if k + t > n: continue
                for nm, G in groups:
                    cases += 1
                    a, b = min_states(n, k, t, G), min_invariant_cover(n, k, t, G)
                    if a != b: diffs.append((n, k, t, nm, a, b))
    print(f"Theorem C2 reduction: {cases} cases, differences {diffs}")

    # Group structure, not size
    fano = {frozenset(((0 + i) % 7, (1 + i) % 7, (3 + i) % 7)) for i in range(7)}
    autF = [g for g in sym(7) if {act(g, L) for L in fano} == fano]
    for nm, G in [("trivial", triv(7)), ("Z7", cyc(7)), ("D7", dih(7)), ("PSL(3,2)", autF), ("S7", sym(7))]:
        print(f"  n=7,k=2,t=1  {nm:9s} |G|={len(G):5d}  states={min_states(7, 2, 1, G)}")
    print("  n=8,k=2,t=1  trivial", min_states(8, 2, 1, triv(8)), " Z8", min_states(8, 2, 1, cyc(8)),
          " D8", min_states(8, 2, 1, dih(8)))

    # Recovery after every single update
    for (n, k, t) in [(7, 2, 1), (7, 2, 2), (6, 2, 2)]:
        G = sym(n)
        print(f"  recovery each step n={n},k={k},t={t}: static {min_states(n, k, t, triv(n))}, "
              f"one-step {min_states_one_step(n, k, t, G)}, no recovery {min_states(n, k, t, G)}")

    # Rate functions against exact counts at n = 10^6
    for p, d in [(0.05, 0.05), (0.1, 0.1), (0.2, 0.3), (0.3, 0.5)]:
        n = 10 ** 6; k = int(p * n); t = int(d * n)
        rs, rd = h(p) - (p + d) * h(p / (p + d)), min(h(p), h(p + d))
        cs = (log2comb(n, k) - log2comb(k + t, k)) / n
        cd = min(log2comb(n, k), log2comb(n, k + t)) / n
        print(f"  p={p} d={d}: static {rs:.5f} (count {cs:.5f})  dynamic {rd:.5f} (count {cd:.5f})")
