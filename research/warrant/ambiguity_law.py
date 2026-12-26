"""
ambiguity_law.py: checks for LAW.md section 9 (partially observed change: the ambiguity budget and its extensions).

Model. n positions; the true omitted set S has k elements; a sound annotation U ⊇ S has |U| ≤ L < n. At update j
the true permutation is π_j = σ_j ∘ h_j: σ_j is arbitrary and observed, and h_j is hidden in a known group H_j acting
first. So the system observes the coset σ_j H_j. For uniform blocks, H_j is the Young subgroup of a partition of the
positions into blocks of size b_j.

Requires numpy and scipy.
"""
import itertools
import math
import random
from functools import lru_cache

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

from capability_law import downsets


# ── groups ────────────────────────────────────────────────────────────────────────────────────────────────────
def closure(gens, n):
    idt = tuple(range(n)); G = {idt}; frontier = [idt]
    while frontier:
        new = []
        for g in frontier:
            for s in gens:
                c = tuple(s[g[i]] for i in range(n))
                if c not in G: G.add(c); new.append(c)
        frontier = new
    return sorted(G)


def young(blocks, n):
    gens = []
    for B in blocks:
        B = list(B)
        for a, b in zip(B, B[1:]):
            g = list(range(n)); g[a], g[b] = g[b], g[a]; gens.append(tuple(g))
    return closure(gens, n) if gens else [tuple(range(n))]


def orbit_sizes(G, n):
    seen, sizes = set(), []
    for x in range(n):
        if x not in seen:
            o = {g[x] for g in G}; seen |= o; sizes.append(len(o))
    return sorted(sizes, reverse=True)


# ── worst-case possible-position union (unlimited memory, full knowledge of the start) ─────────────────────────
def g_formula(G, n):
    s = orbit_sizes(G, n)
    return lambda m: sum(s[:m])        # union of the orbits met by an m-set placed in the largest orbits


def g_brute(G, n, m):
    return max(len({g[x] for g in G for x in X}) for X in itertools.combinations(range(n), m))


def worst_union(k, groups, n, g_of=g_formula):
    """Largest union of possible positions after the updates, worst case over S and the observed σ's.
    σ arbitrary means the current union can be placed anywhere, so only its size matters, and g is monotone."""
    u, path = k, [k]
    for G in groups:
        u = g_of(G, n)(u); path.append(u)
    return path


def competent_unlimited(k, L, groups, n):
    return max(worst_union(k, groups, n)) <= L


# ── exact minimum finite memory, by the general law with set-valued (partially observed) updates ───────────────
def solve_sets(initial, set_updates, feasible, h, clock=True):
    """The law of LAW.md Theorem 1, with each update a map from world-sets to world-sets (the union of the images
    under every permutation consistent with the observation)."""
    fam = [feasible] * (h + 1); P = h + 1
    offs = np.cumsum([0] + [len(f) for f in fam]); nv = int(offs[-1])
    sup = [{} for _ in range(P)]
    def supersets(j, S):
        if S not in sup[j]: sup[j][S] = [offs[j] + i for i, Q in enumerate(fam[j]) if S <= Q]
        return sup[j][S]
    R, C, V, lb = [], [], [], []
    def add(e, low):
        r = len(lb)
        for c, v in e.items(): R.append(r); C.append(c); V.append(v)
        lb.append(low)
    for w in initial:
        s = supersets(0, frozenset([w]))
        if not s: return None
        add({i: 1.0 for i in s}, 1)
    for j in range(P - 1):
        for i, Pset in enumerate(fam[j]):
            for img in {F(Pset) for F in set_updates}:
                s = supersets(j + 1, img)     # no feasible superset: this state can never be used (x = 0)
                e = {c: 1.0 for c in s}; e[offs[j] + i] = e.get(offs[j] + i, 0.0) - 1.0; add(e, 0)
    extra = 1 if clock else 0
    if clock:
        for j in range(P):
            e = {i: -1.0 for i in range(offs[j], offs[j + 1])}; e[nv] = 1.0; add(e, 0)
        c = np.r_[np.zeros(nv), 1.0]; integ = np.r_[np.ones(nv), 0]; bounds = Bounds(0, np.r_[np.ones(nv), np.inf])
    else:
        c = np.ones(nv); integ = np.ones(nv); bounds = Bounds(0, 1)
    A = coo_matrix((V, (R, C)), shape=(len(lb), nv + extra)).tocsr()
    res = milp(c=c, constraints=LinearConstraint(A, lb, np.inf), integrality=integ, bounds=bounds)
    return None if res.status != 0 else int(round(res.fun))


def coset_update(sigma, H):
    """World-set -> world-set: every σ∘h(S) for h in H (h acts first, then the observed σ)."""
    def F(P):
        return frozenset(frozenset(sigma[h[x]] for x in S) for S in P for h in H)
    return F


def annotation_worlds(n, k, L):
    worlds = [frozenset(c) for c in itertools.combinations(range(n), k)]
    maximal = [[w for w in worlds if w <= U] for U in map(frozenset, itertools.combinations(range(n), L))]
    return worlds, downsets(maximal)


@lru_cache(None)
def cover_number(n, v, w):
    if w > v: return None
    if v >= n: return 1
    if v == w: return math.comb(n, w)
    B = [frozenset(c) for c in itertools.combinations(range(n), v)]
    rows = [[1.0 if frozenset(S) <= b else 0.0 for b in B] for S in itertools.combinations(range(n), w)]
    r = milp(c=np.ones(len(B)), constraints=LinearConstraint(np.array(rows), 1, np.inf),
             integrality=np.ones(len(B)), bounds=Bounds(0, 1))
    return int(round(r.fun))


def finite_memory_formula(n, k, L, gs):
    """Conjectured exact minimum (with clock): chains u_0 >= k, u_j >= g_j(u_{j-1}), all <= L;
    cost max(C(n,u_0,k), max_j C(n,u_j,g_j(u_{j-1})))."""
    best = [None]
    def rec(j, prev_u, cur):
        if j > len(gs):
            best[0] = cur if best[0] is None else min(best[0], cur); return
        w = k if j == 0 else gs[j - 1](prev_u)
        for u in range(w, L + 1):
            c = cover_number(n, u, w)
            if c is None: continue
            rec(j + 1, u, max(cur, c))
    rec(0, None, 0)
    return best[0]


def aligned_formula(n, k, L, bs):
    """Corrected exact minimum (with clock) for uniform hidden blocks b_1..b_h and arbitrary observed σ:
    before each hidden step the memory may take its sets as unions of that step's blocks (aligned forgetting),
    so the hidden step does not enlarge them. With w_0 = k and w_j the aligned set size before step j:
        N = min over w_1..w_h (multiples of b_j, <= L) and u_h in [w_h, L] of
            max( max_j C(n/b_j, w_j/b_j, min(w_{j-1}, n/b_j)),  C(n, u_h, w_h) )."""
    best = [None]
    def rec(j, prev_w, cur):
        if j == len(bs):
            for u in range(prev_w, L + 1):
                c = cover_number(n, u, prev_w)
                if c is not None:
                    v = max(cur, c); best[0] = v if best[0] is None else min(best[0], v)
            return
        b = bs[j]; nb = n // b
        for w in range(b, L + 1, b):
            m = min(prev_w, nb)                  # blocks a worst-case set of the previous size can meet
            c = cover_number(nb, w // b, m)
            if c is None: continue
            rec(j + 1, w, max(cur, c))
    rec(0, k, 0)
    return best[0]


# ── limited-bandwidth evidence: exact minimum union after β bits, for k items each in B possible positions ─────
def evidence_min_union(k, B, beta):
    """Exact: cells may be taken to be boxes (a cell's union depends only on its projections), so the minimum
    largest union is min Σ s_i over side vectors with ∏ ceil(B/s_i) <= 2^beta."""
    best = None
    for s in itertools.product(range(1, B + 1), repeat=k):
        if math.prod(-(-B // si) for si in s) <= 2 ** beta:
            best = sum(s) if best is None else min(best, sum(s))
    return best


def evidence_min_union_brute(k, B, beta):
    """Independent exact check: set-cover ILP over all boxes of the B^k grid, for each candidate union U."""
    cells = list(itertools.product(range(B), repeat=k))
    for U in range(k, k * B + 1):
        boxes = []
        for sides in itertools.product(range(1, B + 1), repeat=k):
            if sum(sides) > U: continue
            for starts in itertools.product(*[range(B - s + 1) for s in sides]):
                boxes.append(frozenset(itertools.product(*[range(a, a + s) for a, s in zip(starts, sides)])))
        boxes = list(set(boxes))
        A = np.array([[1.0 if c in b else 0.0 for b in boxes] for c in cells])
        r = milp(c=np.ones(len(boxes)), constraints=LinearConstraint(A, 1, np.inf), integrality=np.ones(len(boxes)),
                 bounds=Bounds(0, 1))
        if r.status == 0 and round(r.fun) <= 2 ** beta: return U
    return None


# ── nonuniform uncertainty: (1-ε)-support of an item's position after h steps ─────────────────────────────────
def support_size(p, h, eps):
    """Smallest number of h-step displacement sequences carrying probability >= 1-eps (positions are distinct
    sequences when σ spreads them, the worst case)."""
    probs = sorted((math.prod(t) for t in itertools.product(p, repeat=h)), reverse=True)
    acc = 0.0
    for i, q in enumerate(probs):
        acc += q
        if acc >= 1 - eps - 1e-12: return i + 1
    return len(probs)


if __name__ == "__main__":
    import time
    t0 = time.time(); checks = 0; fails = []

    # A. The ambiguity theorem with uniform blocks: competence (unlimited memory) iff k·∏b_j <= L
    for n in (6, 8, 9, 12):
        for b1 in (1, 2, 3, 4):
            for b2 in (1, 2, 3, 4):
                if n % b1 or n % b2: continue
                G1 = young([range(i, i + b1) for i in range(0, n, b1)], n) if b1 > 1 else [tuple(range(n))]
                G2 = young([range(i, i + b2) for i in range(0, n, b2)], n) if b2 > 1 else [tuple(range(n))]
                for k in (1, 2, 3):
                    for L in range(k, n):
                        ok = competent_unlimited(k, L, [G1, G2], n)
                        pred = k * b1 * b2 <= L
                        checks += 1
                        if ok != pred: fails.append(("A", n, k, L, b1, b2, ok, pred))
    print(f"A  ambiguity theorem (uniform blocks, two updates): {checks} cases, failures {fails[:5]}")

    # B. Arbitrary hidden subgroups: g(m) = sum of the m largest point-orbit sizes (brute force), random groups
    rng = random.Random(3); nb = 0; bfails = []
    for _ in range(60):
        n = rng.choice([5, 6, 7])
        gens = []
        for _ in range(rng.choice([1, 2])):
            p = list(range(n)); sub = rng.sample(range(n), rng.choice([2, 3])); rng.shuffle(sub)
            q = list(range(n))
            for a, b in zip(sub, sub[1:] + sub[:1]): q[a] = b
            gens.append(tuple(q))
        G = closure(gens, n)
        for m in range(1, n + 1):
            nb += 1
            if g_brute(G, n, m) != g_formula(G, n)(m): bfails.append((n, m, orbit_sizes(G, n)))
    print(f"B  arbitrary hidden subgroups, union growth = sum of largest orbits: {nb} checks, failures {bfails[:3]}")
    checks += nb; fails += bfails

    # C. Exact minimum finite memory: law (set-valued updates) vs chain formula, uniform blocks
    cfails, nc = [], 0
    cases = [(6, b, k, L, h) for b in (2, 3) for k in (1, 2) for L in range(k, 6) for h in (1, 2)
             if not (k == 2 and L == 5)] + [(6, 1, 2, 3, 1), (6, 1, 1, 3, 2)]
    for (n, b, k, L, h) in cases:
        H = young([range(i, i + b) for i in range(0, n, b)], n) if b > 1 else [tuple(range(n))]
        worlds, feas = annotation_worlds(n, k, L)
        ups = [coset_update(s, H) for s in itertools.permutations(range(n))]
        law = solve_sets(worlds, ups, feas, h)
        g = lambda u, b=b, n=n: min(n, b * u)
        naive = finite_memory_formula(n, k, L, [g] * h)
        form = aligned_formula(n, k, L, [b] * h)
        nc += 1
        if law != form: cfails.append((n, b, k, L, h, law, form))
        print(f"   n={n} b={b} k={k} L={L} h={h}: law {law}  aligned formula {form}  naive chain {naive}")
    print(f"C  finite memory, law vs aligned formula: {nc} cases, failures {cfails}")
    checks += nc; fails += cfails

    # D. Limited-bandwidth evidence: min union = min Σ s_i s.t. ∏ ceil(B/s_i) <= 2^β; compare brute force + bound
    dfails, nd = [], 0
    for k in (1, 2, 3):
        for B in (2, 3, 4):
            for beta in range(0, 5):
                if k == 3 and B == 4: continue
                a, bb = evidence_min_union(k, B, beta), evidence_min_union_brute(k, B, beta)
                lbnd = k * B * 2 ** (-beta / k)
                nd += 1
                if bb < lbnd - 1e-9 or bb > a: dfails.append((k, B, beta, a, bb, round(lbnd, 3)))
                if bb != a: print(f"   uniform-box formula not exact: k={k} B={B} beta={beta}: exact {bb}, uniform boxes {a}")
    print(f"D  evidence: exact (box cover) >= k·B·2^(-β/k) and <= uniform-box formula: {nd} cases, failures {dfails}")
    checks += nd; fails += dfails
    print("   example k=2, B=4:", [(beta, evidence_min_union(2, 4, beta), round(8 * 2 ** (-beta / 2), 2)) for beta in range(5)])

    # E. Equal ambiguity bits, different competence (k=2, L=4): two observation structures with 2 bits each
    A1 = len({0, 1, 2, 3} | {4})          # item 1 among 4 positions, item 2 known: worlds 4, union 5
    A2 = len({0, 1} | {2, 3})             # each item among 2 positions: worlds 4, union 4
    print(f"E  equal ambiguity (2 bits), unions {A1} and {A2}: competent at L=4? {A1 <= 4}, {A2 <= 4}")

    # F. Semigroups: a hidden non-injective step (positions merge) contracts ambiguity
    n = 6; Hexp = young([range(0, 3), range(3, 6)], n)
    merge = [tuple([0, 0, 0, 3, 3, 3])]                     # hidden map: everything in a block lands on its first point
    u = worst_union(1, [Hexp], n)[-1]
    ucon = len({m[x] for m in merge for x in range(u)})
    print(f"F  semigroup: after a hidden block shuffle the union is {u}; a hidden block merge then leaves {ucon}")

    # G. Nonuniform hidden uncertainty: (1-ε)-support grows like 2^{hH(p)}, not b^h
    p = [0.7, 0.1, 0.1, 0.1]; H = -sum(x * math.log2(x) for x in p)
    for h in (2, 4, 6, 8):
        s = support_size(p, h, 0.05)
        print(f"G  b=4, H(p)={H:.3f} bits, h={h}: (1-0.05)-support {s}  vs  b^h={4**h}  2^(hH)={2**(h*H):.0f}  "
              f"log2(support)/h={math.log2(s)/h:.3f}")

    # G2. Long horizons by type classes: log2((1-ε)-support)/h -> H(p)
    from math import lgamma, log
    def support_types(p_heavy, rest, b, h, eps):
        # one heavy symbol with prob p_heavy, (b-1) light symbols with prob rest each
        acc, logcnt = 0.0, -math.inf
        for a in range(h, -1, -1):                     # more heavy symbols = more probable sequences
            logn = lgamma(h + 1) - lgamma(a + 1) - lgamma(h - a + 1) + (h - a) * log(b - 1)
            logp = a * log(p_heavy) + (h - a) * log(rest)
            mass = math.exp(logn + logp)
            if acc + mass >= 1 - eps:
                logneed = log(max(1 - eps - acc, 1e-300)) - logp
                tot = np.logaddexp(logcnt, logneed)
                return tot / log(2)
            acc += mass; logcnt = np.logaddexp(logcnt, logn)
        return logcnt / log(2)
    for h in (10, 100, 1000, 5000):
        r = support_types(0.7, 0.1, 4, h, 0.05) / h
        print(f"G2 h={h}: log2(support)/h = {r:.4f}   (H(p) = {H:.4f}, log2 b = 2)")

    # H. Pairwise discardability is not joint: four worlds (one omitted item among 4 positions), L = 2.
    #    Feasible states: sets of at most 2 worlds. "Forgetting a~b" = some state contains both.
    W = range(4)
    feas = [frozenset(c) for r in (1, 2) for c in itertools.combinations(W, r)]
    def min_states_with(pairs):
        for r in range(1, 5):
            for fam in itertools.combinations(feas, r):
                if all(any(w in f for f in fam) for w in W) and all(any({a, b} <= f for f in fam) for a, b in pairs):
                    return r
    print(f"H  four worlds, L=2: optimum {min_states_with([])} states; forgetting 0~1 {min_states_with([(0, 1)])}; "
          f"forgetting 0~2 {min_states_with([(0, 2)])}; forgetting both {min_states_with([(0, 1), (0, 2)])}")

    # A2. Independent brute force of the full two-update worst case (n=6): max over S and observed σ1
    n = 6; a2fails = 0; na2 = 0
    for b1, b2 in [(2, 2), (2, 3), (3, 2), (3, 3), (1, 3)]:
        G1 = young([range(i, i + b1) for i in range(0, n, b1)], n) if b1 > 1 else [tuple(range(n))]
        G2 = young([range(i, i + b2) for i in range(0, n, b2)], n) if b2 > 1 else [tuple(range(n))]
        for k in (1, 2):
            best = 0
            for S in itertools.combinations(range(n), k):
                X0 = {h[x] for h in G1 for x in S}
                for s1 in itertools.permutations(range(n)):
                    X1 = {s1[x] for x in X0}
                    best = max(best, len({h[x] for h in G2 for x in X1}))
            na2 += 1
            if best != min(n, k * b1 * b2) and not (k * b1 > n):
                a2fails += 1; print("   A2 mismatch", b1, b2, k, best)
    print(f"A2 brute-force worst union after two updates = min(n, k·b1·b2): {na2} cases, failures {a2fails}")
    checks += na2

    print(f"\n{checks} checks, {len(fails)} failures, {time.time() - t0:.0f}s")
