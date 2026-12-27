"""
capability_law.py: reference solver and checks for research/warrant/LAW.md (the capability-preservation law).

Model (finite, deterministic, worst case):
    worlds    a finite set; the possible worlds at the last refresh are `initial`
    updates   maps world -> world that the system observes when they happen
    phases    0..h between refreshes (h = None: no refresh ever)
    feasible  for each phase, a downward-closed family of world-sets: those for which one response is acceptable
              for every query of that phase in every world of the set (sound and precise enough)

Law (LAW.md, Theorem 1): the minimum number of memory states, with the phase supplied, is
    min max_j |P_j|  over families P_j of feasible sets with  P_0 covering `initial`  and, for every P in P_j and
    every update g, some Q in P_{j+1} containing g(P).
With no refresh, there is one family, closed under the updates into itself.

Requires numpy and scipy (scipy.optimize.milp).
"""
import itertools
import math
import random

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def downsets(maximal):
    """All non-empty subsets of the given maximal feasible sets (a downward-closed family), as frozensets."""
    out = set()
    for M in maximal:
        M = list(M)
        for r in range(1, len(M) + 1):
            for c in itertools.combinations(M, r):
                out.add(frozenset(c))
    return sorted(out, key=lambda s: (len(s), sorted(map(repr, s))))


def solve(initial, updates, feasible, h=None, clock=True):
    """Exact minimum number of memory states.
    feasible: a list of feasible sets (if h is None) or a list of h+1 lists (one per phase)."""
    if h is None:
        fam, phases, cyc = [feasible], 1, True
    else:
        fam = feasible if isinstance(feasible[0], list) else [feasible] * (h + 1)
        phases, cyc = h + 1, False
    offs = np.cumsum([0] + [len(f) for f in fam])
    nv = int(offs[-1])
    sup = [{} for _ in range(phases)]          # superset lists, memoised per image
    def supersets(j, S):
        if S not in sup[j]:
            sup[j][S] = [offs[j] + i for i, Q in enumerate(fam[j]) if S <= Q]
        return sup[j][S]
    from scipy.sparse import coo_matrix
    R, C, V, lb = [], [], [], []
    extra = 1 if clock else 0
    def add(entries, low):
        r = len(lb)
        for col, val in entries.items():
            R.append(r); C.append(col); V.append(val)
        lb.append(low)
    for w in initial:                              # covering at phase 0
        s = supersets(0, frozenset([w]))
        if not s: return None
        add({i: 1.0 for i in s}, 1)
    for j in range(phases if cyc else phases - 1):
        jn = 0 if cyc else j + 1
        for i, P in enumerate(fam[j]):
            for img in {frozenset(g(w) for w in P) for g in updates}:
                e = {i2: 1.0 for i2 in supersets(jn, img)}
                e[offs[j] + i] = e.get(offs[j] + i, 0.0) - 1.0
                add(e, 0)
    if clock:
        for j in range(phases):
            e = {i: -1.0 for i in range(offs[j], offs[j + 1])}; e[nv] = 1.0; add(e, 0)
        c = np.r_[np.zeros(nv), 1.0]; integ = np.r_[np.ones(nv), 0]
        bounds = Bounds(0, np.r_[np.ones(nv), np.inf])
    else:
        c = np.ones(nv); integ = np.ones(nv); bounds = Bounds(0, 1)
    A = coo_matrix((V, (R, C)), shape=(len(lb), nv + extra)).tocsr()
    res = milp(c=c, constraints=LinearConstraint(A, lb, np.inf), integrality=integ, bounds=bounds)
    return None if res.status != 0 else int(round(res.fun))


# ── Special case 1: sound uncertainty annotation (Theorems B, C, 1 of WARRANT.md) ──────────────────────────────

def annotation_model(n, k, L):
    worlds = [frozenset(c) for c in itertools.combinations(range(n), k)]
    maximal = [[w for w in worlds if w <= U] for U in map(frozenset, itertools.combinations(range(n), L))]
    return worlds, downsets(maximal)


def perm_update(p):
    return lambda w: frozenset(p[i] for i in w)


# ── Special case 2: Myhill–Nerode (DFA minimisation) ──────────────────────────────────────────────────────────

def random_dfa(nq, alphabet=2, rng=random):
    delta = [[rng.randrange(nq) for _ in range(alphabet)] for _ in range(nq)]
    accept = [rng.random() < 0.5 for _ in range(nq)]
    return delta, accept


def minimal_dfa_size(delta, accept):
    """Moore's algorithm on the reachable part: number of Myhill–Nerode classes."""
    nq, A = len(delta), len(delta[0])
    reach, stack = {0}, [0]
    while stack:
        q = stack.pop()
        for a in range(A):
            if delta[q][a] not in reach: reach.add(delta[q][a]); stack.append(delta[q][a])
    part = {q: accept[q] for q in reach}
    while True:
        sig = {q: (part[q],) + tuple(part[delta[q][a]] for a in range(A)) for q in reach}
        ids = {s: i for i, s in enumerate(sorted(set(sig.values()), key=repr))}
        new = {q: ids[sig[q]] for q in reach}
        if len(set(new.values())) == len(set(part.values())): return len(set(new.values()))
        part = new


def dfa_law(delta, accept):
    """The law with no refresh: worlds = DFA states (histories up to Nerode-irrelevant detail), updates = input
    symbols, feasible = sets of states that agree on acceptance now; initial world = start state."""
    nq, A = len(delta), len(delta[0])
    maximal = [[q for q in range(nq) if accept[q]], [q for q in range(nq) if not accept[q]]]
    feas = downsets([m for m in maximal if m])
    ups = [(lambda a: (lambda q: delta[q][a]))(a) for a in range(A)]
    return solve([0], ups, feas, h=None, clock=False)


# ── Value of foresight ────────────────────────────────────────────────────────────────────────────────────────

def block_need_model(n, k, blocks):
    """Worlds: k-sets of [n]. Need i: know S ∩ B_i exactly (feasible = sets agreeing on S ∩ B_i)."""
    worlds = [frozenset(c) for c in itertools.combinations(range(n), k)]
    def feas_for(Bs):
        classes = {}
        for w in worlds:
            classes.setdefault(tuple(frozenset(w & B) for B in Bs), []).append(w)
        return downsets(list(classes.values()))
    return worlds, feas_for


if __name__ == "__main__":
    import time
    t0 = time.time()

    # 1. Annotation special case reproduces WARRANT.md (Theorem B static; Theorem C via generators; Theorem 1)
    w, F = annotation_model(7, 2, 3)
    sym_gens = [perm_update((1, 0, 2, 3, 4, 5, 6)), perm_update((1, 2, 3, 4, 5, 6, 0))]   # transposition, 7-cycle
    print("annotation (7,2,3): static", solve(w, [], F, h=0), "(expect 7);  no refresh under S7 generators",
          solve(w, sym_gens, F, h=None, clock=False), "(expect 21)")
    for (n, k, L, h, expect) in [(5, 1, 3, 1, 4), (5, 2, 4, 1, 4), (6, 2, 4, 1, 6), (5, 1, 4, 2, 4)]:
        w, F = annotation_model(n, k, L)
        allp = [perm_update(p) for p in itertools.permutations(range(n))]
        print(f"annotation ({n},{k},{L}) h={h}: law {solve(w, allp, F, h=h)}  (Theorem 1 formula: {expect})")

    # 2. Myhill–Nerode: law with no refresh == minimal DFA size, random DFAs
    rng = random.Random(7); bad = 0; trials = 60
    for _ in range(trials):
        nq = rng.randint(2, 7); d, a = random_dfa(nq, 2, rng)
        if dfa_law(d, a) != minimal_dfa_size(d, a): bad += 1
    print(f"Myhill–Nerode: {trials} random DFAs, law != minimal DFA size in {bad}")

    # 3. Value of foresight: three needs on 2-sets of [6], blocks {0,1},{2,3},{4,5}
    blocks = [frozenset({0, 1}), frozenset({2, 3}), frozenset({4, 5})]
    w, feas_for = block_need_model(6, 2, blocks)
    cyc = [perm_update(tuple((i + s) % 6 for i in range(6))) for s in range(6)]
    for h, ups, name in [(0, [], "static"), (1, cyc, "one observed rotation")]:
        single = [solve(w, ups, feas_for([B]), h=h) for B in blocks]
        known = max(single)
        unknown = solve(w, ups, feas_for(blocks), h=h)
        print(f"foresight, {name}: need known {single} -> {known} states; unknown {unknown} states; "
              f"product bound {math.prod(single)}; value {math.log2(unknown / known):.2f} bits")

    # 4. Counterexample search: N_unknown <= product of N_need, and >= max, on random instances
    rng = random.Random(11); viol = 0; checked = 0
    for _ in range(40):
        n = 5; k = rng.choice([1, 2])
        Bs = [frozenset(rng.sample(range(n), rng.choice([1, 2, 3]))) for _ in range(2)]
        w, feas_for = block_need_model(n, k, Bs)
        perm = list(range(n)); rng.shuffle(perm)
        ups = [perm_update(tuple(perm))]
        for h in (0, 1, 2):
            a = [solve(w, ups, feas_for([B]), h=h) for B in Bs]
            u = solve(w, ups, feas_for(Bs), h=h); checked += 1
            if not (max(a) <= u <= math.prod(a)): viol += 1
    print(f"foresight bounds max <= N_unknown <= product: {checked} random checks, violations {viol}")
    print(f"done in {time.time() - t0:.0f}s")
