"""The discovery environment for any alphabet size q (confidential; offline). A law is a set F of forbidden ordered
pairs over {0..q-1}; arrays avoid F horizontally (left-right) and vertically (top-bottom)."""
import itertools

import numpy as np

P1, P2 = 998_244_353, 1_000_000_007


class Q:
    def __init__(self, q):
        self.q = q
        self.L = tuple(range(q))
        self.PAIRS = [(a, b) for a in self.L for b in self.L]
        self.PERMS = list(itertools.permutations(self.L))
        self._cols = {}

    def law(self, mask):
        return frozenset(p for i, p in enumerate(self.PAIRS) if mask >> i & 1)

    def mask(self, F):
        return sum(1 << self.PAIRS.index(p) for p in F)

    def allowed(self, F):
        A = np.ones((self.q, self.q), dtype=bool)
        for a, b in F:
            A[a, b] = False
        return A

    def perm(self, F, s):
        return frozenset((s[a], s[b]) for a, b in F)

    @staticmethod
    def rev(F):
        return frozenset((b, a) for a, b in F)

    def orbit_key(self, F):
        return min(self.mask(g(self.perm(F, s))) for s in self.PERMS for g in (lambda X: X, self.rev))

    def column_matrix(self, F, m):
        A = self.allowed(F)
        if m not in self._cols:
            self._cols[m] = np.array(list(itertools.product(self.L, repeat=m)), dtype=np.int64)
        C = self._cols[m]
        ok = np.ones(len(C), dtype=bool)
        for r in range(m - 1):
            ok &= A[C[:, r], C[:, r + 1]]
        C = C[ok]
        if len(C) == 0:
            return C, np.zeros((0, 0), dtype=np.int64)
        T = np.ones((len(C), len(C)), dtype=bool)
        for r in range(m):
            T &= A[C[:, r][:, None], C[:, r][None, :]]
        return C, T.astype(np.int64)

    def counts(self, F, m, N, mod=P2):
        C, T = self.column_matrix(F, m)
        if len(C) == 0:
            return (0,) * N
        v = np.ones(len(C), dtype=object) if mod is None else np.ones(len(C), dtype=np.int64)
        Tm = T.astype(object) if mod is None else T
        out = []
        for _ in range(N):
            out.append(int(sum(v)) if mod is None else int(v.sum() % mod))
            v = Tm.dot(v) if mod is None else Tm.dot(v) % mod
        return tuple(out)

    def relabel_csp(self, F, G, period):
        cells = list(itertools.product(range(period), repeat=2))
        Fs = set(F)
        Gs = set(G)

        def ok_pair(s1, s2):
            return all(((a, b) in Fs) == ((s1[a], s2[b]) in Gs) for a, b in self.PAIRS)

        def bt(k, s):
            if k == len(cells):
                return dict(s)
            c = cells[k]
            i, j = c
            for p in self.PERMS:
                good = True
                for nb in (((i) % period, (j + 1) % period), ((i + 1) % period, j % period)):
                    if nb in s and not ok_pair(p, s[nb]):
                        good = False
                        break
                    if nb == c and not ok_pair(p, p):
                        good = False
                        break
                if good:
                    for pv in ((i % period, (j - 1) % period), ((i - 1) % period, j % period)):
                        if pv in s and pv != c and not ok_pair(s[pv], p):
                            good = False
                            break
                if good:
                    s[c] = p
                    r = bt(k + 1, s)
                    if r:
                        return r
                    del s[c]
            return None

        return bt(0, {})

    def explain(self, F, G, max_period=3):
        for target, how in ((G, ""), (self.rev(G), ", then a 180-degree rotation")):
            if F == target:
                return "identical" + how
            for s in self.PERMS:
                if self.perm(F, s) == target:
                    return "letter permutation" + how
            for p in range(2, max_period + 1):
                if self.relabel_csp(F, target, p):
                    return f"periodic relabeling, period {p}" + how
        return None


def _mulmod(T, v, mod):
    out = np.zeros(T.shape[0], dtype=np.int64)
    for i in range(0, T.shape[0], 512):
        out[i:i + 512] = (T[i:i + 512].astype(object).dot(v.astype(object)) % mod).astype(np.int64)
    return out


def twin_switch(Q, F, G):
    """A checkable explanation of equal counts for every rectangle and torus: G is F with the in-neighbourhoods of
    two out-twins redistributed (out-twins: identical rows of the allowed matrix in F and in G; every other column
    identical). Merging the twins gives the same 3-letter model for F and G; a configuration of it counts with weight
    w(cell) = number of twins t whose in-neighbourhood contains every predecessor present (left, upper). The weights
    must agree for every cell type that can occur: no predecessor, one (left or up), or two (left p, up q) where some
    letter d can sit diagonally (d -> q horizontally and d -> p vertically, in the merged model). If they agree, every
    count agrees (a proof for all m, n, rectangles and tori). Returns (twins, letter map) or None."""
    q = Q.q
    for s in Q.PERMS:
        G2 = Q.perm(G, s)
        A, B = Q.allowed(F), Q.allowed(G2)
        for t1, t2 in itertools.combinations(range(q), 2):
            if not (np.array_equal(A[t1], A[t2]) and np.array_equal(B[t1], B[t2]) and np.array_equal(A[t1], B[t1])):
                continue
            others = [x for x in range(q) if x not in (t1, t2)]
            if not all(np.array_equal(A[x, others], B[x, others]) for x in others):
                continue                         # edges among the other letters identical
            if not all(np.array_equal(A[:, x], B[:, x]) for x in others):
                continue                         # edges into the other letters identical (twins' rows are equal)
            if np.array_equal(A, B):
                continue
            # merged letters: others plus Y
            Y = "Y"
            M = others + [Y]
            def rep(x):
                return t1 if x == Y else x
            def merged_allowed(a, b, X):         # a -> b in the merged model (b == Y: into some twin)
                if b == Y:
                    return bool(X[rep(a), t1] or X[rep(a), t2])
                return bool(X[rep(a), b])
            if any(merged_allowed(a, b, A) != merged_allowed(a, b, B) for a in M for b in M):
                continue
            def weight(X, preds):
                return sum(1 for t in (t1, t2) if all(X[rep(p), t] for p in preds))
            ok = True
            cases = [()] + [(p,) for p in M] + [(p, qq) for p in M for qq in M
                                                if any(merged_allowed(d, qq, A) and merged_allowed(d, p, A) for d in M)]
            for preds in cases:
                if weight(A, preds) != weight(B, preds):
                    ok = False
                    break
            if ok:
                return (t1, t2), s
    return None


def explain_twin(Q, F, G):
    for target, how in ((G, ""), (Q.rev(G), " (with a 180-degree rotation)")):
        for src, how2 in ((F, ""), (Q.rev(F), " (reversed: in-twins)")):
            tgt = target if not how2 else Q.rev(target)
            r = twin_switch(Q, src, tgt)
            if r:
                return f"twin switch on letters {r[0]}" + how + how2
    return None
