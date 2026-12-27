"""Exact costs of three redundancy architectures for a flag of subspaces over GF(2).

A store is a multiset of nonzero vectors (a count vector over the nonzero vectors of the top level W_L).
t = number of deleted stored elements the store must tolerate (d = t + 1).

Architectures (requirements after any deletion set D):
  independent : one store per level, store j inside W_j, each spans W_j after deletions inside it
  local       : one store; for every j, the survivors inside W_j span W_j
  global      : one store; the survivors span W_L (so every W_j is reconstructible, possibly via higher levels)
  domain      : global requirement, but deletions are budgeted per domain (domain of v = least j with v in W_j)

Costs computed here: storage, worst-case reconstruction reads, rewrites after a one-dimension revision of a level.
"""
import itertools
from functools import lru_cache


def span(vs):
    s = {0}
    for v in vs:
        s |= {x ^ v for x in s}
    return frozenset(s)


def rank(vs):
    b = []
    for v in vs:
        for x in b:
            v = min(v, v ^ x)
        if v:
            b.append(v)
    return len(b)


class Flag:
    def __init__(self, gens):
        """gens: list of generator lists, nested; level j = span(gens[0..j])."""
        self.W = []
        acc = []
        for g in gens:
            acc = acc + list(g)
            self.W.append(span(acc))
        self.k = [rank(list(w - {0})) for w in self.W]
        self.vecs = sorted(self.W[-1] - {0})
        self.idx = {v: i for i, v in enumerate(self.vecs)}
        self.dom = [min(j for j, w in enumerate(self.W) if v in w) for v in self.vecs]

    def hyperplanes(self, j, over=None):
        """Hyperplanes of W_j containing W_{j-1} (over='quot') or all hyperplanes of W_j (over=None)."""
        Wj = self.W[j]; base = self.W[j - 1] if (over == 'quot' and j > 0) else frozenset({0})
        out = set()
        for gens in itertools.combinations(sorted(Wj - {0}), self.k[j] - 1):
            H = span(gens)
            if len(H) == 2 ** (self.k[j] - 1) and base <= H:
                out.add(H)
        return list(out)


def robust_global(F, c, t):
    """survivors span W_L after any t deletions  <=>  every hyperplane of W_L misses at least t+1 stored elements."""
    L = len(F.W) - 1
    return all(sum(c[i] for i, v in enumerate(F.vecs) if v not in H) >= t + 1 for H in F.hyperplanes(L))


def robust_local(F, c, t):
    """every level: survivors inside W_j span W_j  <=>  every quotient code W_j / W_{j-1} has distance >= t+1."""
    for j in range(len(F.W)):
        for H in F.hyperplanes(j, 'quot'):
            if sum(c[i] for i, v in enumerate(F.vecs) if v in F.W[j] and v not in H) < t + 1:
                return False
    return True


def deletions(c, t):
    """all deletion count vectors D <= c with sum <= t"""
    ranges = [range(min(ci, t) + 1) for ci in c]
    out = []

    def rec(i, cur, s):
        if i == len(c):
            out.append(tuple(cur)); return
        for x in ranges[i]:
            if s + x > t:
                break
            cur.append(x); rec(i + 1, cur, s + x); cur.pop()
    rec(0, [], 0)
    return out


def read_cost_table(F):
    """rho[j][support bitmask] = min |T|, T subset of the support, span(T) contains W_j (inf if none)."""
    n = len(F.vecs); INF = 99
    rho = [[INF] * (1 << n) for _ in F.W]
    for size in range(0, max(F.k) + 1):
        for T in itertools.combinations(range(n), size):
            sp = span([F.vecs[i] for i in T]); m = sum(1 << i for i in T)
            for j, w in enumerate(F.W):
                if w <= sp and rho[j][m] > size:
                    rho[j][m] = size
    # monotone closure over supersets
    for j in range(len(F.W)):
        r = rho[j]
        for b in range(n):
            for m in range(1 << n):
                if m >> b & 1:
                    r[m] = min(r[m], r[m ^ (1 << b)])
    return rho


def worst_reads(F, c, t, rho):
    worst = [0] * len(F.W)
    for D in deletions(c, t):
        sup = sum(1 << i for i in range(len(c)) if c[i] - D[i] > 0)
        for j in range(len(F.W)):
            worst[j] = max(worst[j], rho[j][sup])
    return worst


def domain_ok(F, c, budgets):
    """global requirement with at most budgets[j] deletions among stored elements of domain j"""
    L = len(F.W) - 1
    for H in F.hyperplanes(L):
        # adversary deletes, per domain, as many elements outside H as its budget allows
        left = 0
        for j, b in enumerate(budgets):
            out_j = sum(c[i] for i, v in enumerate(F.vecs) if v not in H and F.dom[i] == j)
            left += max(0, out_j - b)
        if left == 0:
            return False
    return True


def count_vectors(n, total):
    for comb in itertools.combinations_with_replacement(range(n), total):
        c = [0] * n
        for i in comb:
            c[i] += 1
        yield c


def robust_horizon(F, c, t, h):
    """level j must be reconstructible from survivors inside W_{h[j]} (h[j] >= j), after any t deletions.
    Fails iff some hyperplane H of W_{h[j]} with W_j not inside H holds every survivor inside W_{h[j]}."""
    for j, hj in enumerate(h):
        Wh = F.W[hj]
        for H in F.hyperplanes(hj):
            if F.W[j] <= H:
                continue
            if sum(c[i] for i, v in enumerate(F.vecs) if v in Wh and v not in H) < t + 1:
                return False
    return True


def writes(c_old, c_new):
    return sum(max(0, b - a) for a, b in zip(c_old, c_new))
