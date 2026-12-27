"""
verify_warrant.py: exact small-case checks for research/warrant/WARRANT.md.

Requires numpy and scipy (scipy.optimize.milp). Runs in under a minute.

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


def hbin(x):
    return 0.0 if x in (0, 1) else -x * math.log2(x) - (1 - x) * math.log2(1 - x)


def log2comb(n, r):
    return (math.lgamma(n + 1) - math.lgamma(r + 1) - math.lgamma(n - r + 1)) / math.log(2)


@__import__("functools").lru_cache(None)
def cover(n, v, w):
    """Classical covering number C(n,v,w) by exact integer program."""
    if v == w: return math.comb(n, w)
    B = [frozenset(c) for c in itertools.combinations(range(n), v)]
    rows = [[1.0 if frozenset(S) <= b else 0.0 for b in B] for S in itertools.combinations(range(n), w)]
    return _solve(np.ones(len(B)), rows, [1] * len(rows), len(B))


def periodic_formula(n, k, L, h):
    """ChatGPT's Theorem 1: min over chains k<=u0<=...<=uh<=L of max_j C(n,u_j,u_{j-1})."""
    best = [None]
    def rec(prev, j, cur):
        if j > h:
            best[0] = cur if best[0] is None else min(best[0], cur); return
        for u in range(prev, L + 1):
            rec(u, j + 1, max(cur, cover(n, u, prev)))
    rec(k, 0, 0)
    return best[0]


def periodic_ilp(n, k, L, h, M, clock=True):
    """Independent exact program (no covering numbers): one block family per phase, closure under the observed
    updates M from phase j to j+1, refresh before phase 0. clock=True: minimise the largest phase; else the union."""
    B = [frozenset(c) for s in range(k, L + 1) for c in itertools.combinations(range(n), s)]
    nb, P = len(B), h + 1; nv = P * nb; extra = 1 if clock else nb
    xi = lambda j, i: j * nb + i
    rows, lb = [], []
    for S in itertools.combinations(range(n), k):
        S = frozenset(S); r = [0.0] * (nv + extra)
        for i, b in enumerate(B):
            if S <= b: r[xi(0, i)] = 1.0
        rows.append(r); lb.append(1)
    for j in range(P - 1):
        for i, b in enumerate(B):
            for img in {act(g, b) for g in M}:
                r = [0.0] * (nv + extra)
                for i2, b2 in enumerate(B):
                    if img <= b2: r[xi(j + 1, i2)] = 1.0
                r[xi(j, i)] -= 1; rows.append(r); lb.append(0)
    if clock:
        for j in range(P):
            r = [0.0] * (nv + extra); r[nv] = 1.0
            for i in range(nb): r[xi(j, i)] -= 1
            rows.append(r); lb.append(0)
        res = milp(c=np.r_[np.zeros(nv), 1.0], constraints=LinearConstraint(np.array(rows), lb, np.inf),
                   integrality=np.r_[np.ones(nv), 0], bounds=Bounds(0, np.r_[np.ones(nv), np.inf]))
    else:
        for j in range(P):
            for i in range(nb):
                r = [0.0] * (nv + extra); r[nv + i] = 1.0; r[xi(j, i)] = -1; rows.append(r); lb.append(0)
        res = milp(c=np.r_[np.zeros(nv), np.ones(nb)], constraints=LinearConstraint(np.array(rows), lb, np.inf),
                   integrality=np.ones(nv + nb), bounds=Bounds(0, 1))
    assert res.status == 0, res.message
    return int(round(res.fun))


def adj_cycle(n):
    out = [tuple(range(n))]
    for i in range(n):
        g = list(range(n)); j = (i + 1) % n; g[i], g[j] = g[j], g[i]; out.append(tuple(g))
    return out


if __name__ == "__main__":
    # Periodic recovery (Theorem 1), formula vs independent program; clock vs no clock
    print("periodic (8,2,6), h=0..4:", [periodic_formula(8, 2, 6, h) for h in range(5)], "(expected 3,7,12,20,28)")
    mism, gaps, cases = [], [], 0
    for n in range(4, 7):
        S = sym(n)
        for k in range(1, 3):
            for L in range(k, n):
                for h in range(0, 3):
                    f, a = periodic_formula(n, k, L, h), periodic_ilp(n, k, L, h, S, True); cases += 1
                    if f != a: mism.append((n, k, L, h, f, a))
                    if h >= 1:
                        b = periodic_ilp(n, k, L, h, S, False)
                        if b != a: gaps.append((n, k, L, h, a, b))
    print(f"Theorem 1: {cases} cases (n<=6, k<=2, h<=2), mismatches {mism}; clock/no-clock differences {gaps}")
    print("local swaps vs arbitrary, (7,2,4), h=0..1:",
          [periodic_ilp(7, 2, 4, h, adj_cycle(7)) for h in range(2)], [periodic_formula(7, 2, 4, h) for h in range(2)],
          "(expected [5, 8] [5, 12])")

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
        rs, rd = hbin(p) - (p + d) * hbin(p / (p + d)), min(hbin(p), hbin(p + d))
        cs = (log2comb(n, k) - log2comb(k + t, k)) / n
        cd = min(log2comb(n, k), log2comb(n, k + t)) / n
        print(f"  p={p} d={d}: static {rs:.5f} (count {cs:.5f})  dynamic {rd:.5f} (count {cd:.5f})")
