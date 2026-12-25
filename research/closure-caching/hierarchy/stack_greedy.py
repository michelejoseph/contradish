"""The nested furthest-in-future rule of the modular stack theorem (STACK_THEOREM.md), implemented on any
matroid given by its flats, and compared with the exact solver of hier_solver.py.

A flat is a bitmask over elements. Ranks come from the list of flats. Two movement costs are supported:
  'meet': d(A,B) = k - r(A ^ B)              (replacement cost; the cost used throughout HIERARCHY.md)
  'join': d(A,B) = r(A v B) - r(A)           (acquisition cost: rank newly added by B over A)
They coincide in modular lattices and can differ otherwise.
"""
import itertools
import numpy as np


class FlatLattice:
    def __init__(self, flats, elems):
        self.masks = [m for m, r in flats]; self.rk = {m: r for m, r in flats}; self.elems = elems
        self.full = max(self.masks, key=lambda m: self.rk[m])
        self.by_rank = sorted(self.masks, key=lambda m: self.rk[m])

    def closure(self, mask):
        best = None
        for m in self.by_rank:
            if mask & ~m == 0:
                return m
        raise ValueError('no flat contains the set')

    def rank_set(self, mask):
        return self.rk[self.closure(mask)]

    def meet(self, a, b):
        return a & b                       # intersection of flats is a flat

    def join(self, a, b):
        return self.closure(a | b)


def extend_basis(L, S, flat, base):
    """Extend the independent set S (over the contraction by `base`) to a basis of flat/base."""
    S = list(S); cur = L.closure(base | sum(1 << e for e in S))
    for e in L.elems:
        if (flat >> e) & 1 and not (cur >> e) & 1:
            S.append(e); cur = L.closure(cur | (1 << e))
    return S


def adapted_basis(L, U, F, base):
    """Common adapted basis, in the contraction by `base`, of two chains of flats U[0] <= ... and F[0] <= ...
    (all containing base). Grid construction of the lemma; asserts independence of every union."""
    nU, nF = len(U), len(F)
    B = {}
    for i in range(-1, nU):
        for j in range(-1, nF):
            if i < 0 or j < 0:
                B[(i, j)] = []
                continue
            union = list(dict.fromkeys(B[(i - 1, j)] + B[(i, j - 1)]))
            # independence check in the contraction: rank of base v union equals r(base) + |union|
            r_union = L.rank_set(base | sum(1 << e for e in union)) - L.rk[base]
            assert r_union == len(union), 'union not independent: modular rank identity failed'
            B[(i, j)] = extend_basis(L, union, L.meet(U[i], F[j]), base)
    return B[(nU - 1, nF - 1)]


def greedy_nested(L, ks, cs, init, seq, cost='meet'):
    """Run the nested furthest-in-future rule from the nested initial chain `init`; return total weighted cost
    and the per-layer costs."""
    W = list(init); per = [0] * len(ks)
    for t, x in enumerate(seq):
        X = L.closure(1 << x)
        U = [L.join(w, X) for w in W]
        # future-prefix flags beginning with X, then the top
        F = [X]
        for y in seq[t + 1:]:
            nxt = L.join(F[-1], L.closure(1 << y))
            if nxt != F[-1]:
                F.append(nxt)
        if F[-1] != L.full:
            F.append(L.full)
        Bas = adapted_basis(L, U, F, X)
        entry = {e: min(j for j, f in enumerate(F) if (f >> e) & 1) for e in Bas}
        order = sorted(Bas, key=lambda e: (entry[e], e))
        newW = []
        for i, k in enumerate(ks):
            keep = [e for e in order if (U[i] >> e) & 1][:k - 1]
            Wn = L.closure(X | sum(1 << e for e in keep))
            assert L.rk[Wn] == k
            newW.append(Wn)
        for i in range(len(ks) - 1):
            assert newW[i] & ~newW[i + 1] == 0, 'greedy truncations not nested'
        for i, k in enumerate(ks):
            if cost == 'meet':
                d = k - L.rk[L.meet(W[i], newW[i])]
            else:
                d = L.rk[L.join(W[i], newW[i])] - L.rk[W[i]]
            per[i] += d
        W = newW
    return sum(c * p for c, p in zip(cs, per)), per


def dist_matrix(L, ids, cost):
    k_of = [L.rk[L.masks[i]] for i in ids]
    D = np.zeros((len(ids), len(ids)))
    for a, i in enumerate(ids):
        for b, j in enumerate(ids):
            A, Bm = L.masks[i], L.masks[j]
            D[a, b] = (L.rk[Bm] - L.rk[A & Bm]) if cost == 'meet' else (L.rk[L.join(A, Bm)] - L.rk[A])
    for m in range(len(ids)):                         # proactive multi-step moves, charged in full
        D = np.minimum(D, D[:, m:m + 1] + D[m:m + 1, :])
    return D


def exact_fixed_start(L, ks, cs, init, seq, cost='meet'):
    """Exact nested optimum and single-layer optima from the fixed nested initial chain `init`."""
    lay = [[i for i, m in enumerate(L.masks) if L.rk[m] == k] for k in ks]
    chains = []

    def ext(prefix, level):
        if level == len(ks):
            chains.append(tuple(prefix)); return
        for g in lay[level]:
            if not prefix or (L.masks[prefix[-1]] & ~L.masks[g]) == 0:
                ext(prefix + [g], level + 1)
    ext([], 0)
    Ds = [dist_matrix(L, ids, cost) for ids in lay]
    pos = [{g: a for a, g in enumerate(ids)} for ids in lay]
    C = np.zeros((len(chains), len(chains)))
    for l, c in enumerate(cs):
        a = np.array([pos[l][ch[l]] for ch in chains]); C += c * Ds[l][np.ix_(a, a)]
    if len(chains) <= 1500:
        for m in range(len(chains)):
            C = np.minimum(C, C[:, m:m + 1] + C[m:m + 1, :])
    idx_of = {m: i for i, m in enumerate(L.masks)}
    start = chains.index(tuple(idx_of[w] for w in init))

    def run(Cm, okfun, s0):
        V = np.full(Cm.shape[0], np.inf); V[s0] = 0.0
        for x in seq:
            V = (V[:, None] + Cm).min(0); V[~okfun(x)] = np.inf
        return V.min()
    nest = run(C, lambda x: np.array([(L.masks[ch[0]] >> x) & 1 for ch in chains], bool), start)
    singles = []
    for l in range(len(ks)):
        ids = lay[l]
        singles.append(run(Ds[l], lambda x, ids=ids: np.array([(L.masks[i] >> x) & 1 for i in ids], bool), pos[l][idx_of[init[l]]]))
    return nest, singles, chains, lay
