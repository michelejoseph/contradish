"""Exact quantities for the modular-defect investigation (replacement cost throughout unless stated).

delta(A, B) = r(A) + r(B) - r(A v B) - r(A ^ B)  (>= 0 in every geometric lattice; 0 for all pairs iff modular)
For equal-rank flats: replacement cost - acquisition cost = delta.

Computed per instance (fixed nested initial chain, weights c, request sequence):
  gap   = nested OPT - sum_i c_i OPT_i                         (coordination cost)
  Q1    = sum_i c_i * (least accumulated step defect over layer-i optimal trajectories)
  Q2    = least accumulated inter-layer defect sum_t delta(W_1(t), W_2(t)) over pairs of independently optimal trajectories (L = 2)
  Q3    = least number of times t with W_1(t) not inside W_2(t), same pairs (L = 2)
Multi-step (proactive) moves are closed by shortest paths; the defect of a closed move is the least defect sum over its
shortest paths (lexicographic closure).
"""
import itertools
import numpy as np

BIG = 10 ** 4


def flats_from_rank(n, rank):
    E = range(n); fl = {}

    def cl(S):
        r = rank(S); return frozenset(e for e in E if rank(S | {e}) == r)
    fr = {cl(frozenset())}
    for F in fr:
        fl[F] = rank(F)
    while fr:
        nx = set()
        for F in fr:
            for e in E:
                if e not in F:
                    G = cl(F | {e})
                    if G not in fl:
                        fl[G] = rank(G); nx.add(G)
        fr = nx
    return fl


class Lattice:
    def __init__(self, n, rank):
        fl = flats_from_rank(n, rank)
        self.n = n
        self.flats = sorted(fl, key=lambda F: (fl[F], sorted(F)))
        self.rk = {F: fl[F] for F in self.flats}
        self.by_rank = sorted(self.flats, key=lambda F: fl[F])

    def join(self, A, B):
        U = A | B
        for F in self.by_rank:
            if U <= F:
                return F

    def defect(self, A, B):
        return self.rk[A] + self.rk[B] - self.rk[self.join(A, B)] - self.rk[A & B]

    def layer(self, k):
        return [F for F in self.flats if self.rk[F] == k]

    def max_defect(self):
        return max(self.defect(A, B) for A in self.flats for B in self.flats)


def floyd(M):
    M = M.copy()
    for m in range(M.shape[0]):
        M = np.minimum(M, M[:, m:m + 1] + M[m:m + 1, :])
    return M


class Layer:
    def __init__(self, L, k, cost='meet'):
        self.k = k; self.F = L.layer(k); n = len(self.F)
        self.idx = {F: i for i, F in enumerate(self.F)}
        d = np.zeros((n, n), dtype=np.int64); df = np.zeros((n, n), dtype=np.int64)
        for a, A in enumerate(self.F):
            for b, B in enumerate(self.F):
                d[a, b] = (k - L.rk[A & B]) if cost == 'meet' else (L.rk[L.join(A, B)] - k)
                df[a, b] = L.defect(A, B)
        self.D = floyd(d)                      # closed cost
        self.DX = floyd(d * BIG + df)          # lexicographic: cost, then defect along the path
        self.member = lambda x: np.array([x in F for F in self.F], bool)

    def opt(self, start, seq):
        V = np.full(len(self.F), 10 ** 15, dtype=np.int64); V[self.idx[start]] = 0
        VX = V.copy()
        for x in seq:
            ok = self.member(x)
            V = (V[:, None] + self.D).min(0); V[~ok] = 10 ** 15
            VX = (VX[:, None] + self.DX).min(0); VX[~ok] = 10 ** 15
        o = int(V.min()); ox = int(VX.min())
        assert ox // BIG == o
        return o, ox % BIG

    def optimal_transitions(self, start, seq):
        """boolean matrices A[t][u, v]: the transition u -> v serving request t lies on some optimal trajectory"""
        INF = 10 ** 15; T = len(seq); n = len(self.F)
        oks = [self.member(x) for x in seq]
        f = [np.full(n, INF, dtype=np.int64)]; f[0][self.idx[start]] = 0
        for t in range(T):
            v = (f[-1][:, None] + self.D).min(0); v[~oks[t]] = INF; f.append(v)
        b = [None] * (T + 1); b[T] = np.where(oks[T - 1], 0, INF) if T else np.zeros(n, dtype=np.int64)
        for t in range(T, 0, -1):
            nxt = np.where(oks[t - 1], b[t], INF)
            b[t - 1] = (self.D + nxt[None, :]).min(1)
        OPT = int(f[T].min())
        A = []
        for t in range(1, T + 1):
            tot = f[t - 1][:, None] + self.D + np.where(oks[t - 1], b[t], INF)[None, :]
            A.append(tot == OPT)
        return OPT, A


class Hierarchy:
    def __init__(self, L, ks, cs, cost='meet'):
        self.L = L; self.ks = ks; self.cs = cs
        self.layers = [Layer(L, k, cost) for k in ks]
        lay = [l.F for l in self.layers]
        chains = []

        def ext(prefix, i):
            if i == len(ks):
                chains.append(tuple(prefix)); return
            for F in lay[i]:
                if not prefix or prefix[-1] <= F:
                    ext(prefix + [F], i + 1)
        ext([], 0)
        self.chains = chains; self.cidx = {c: i for i, c in enumerate(chains)}
        C = np.zeros((len(chains), len(chains)), dtype=np.int64)
        for i, (c, l) in enumerate(zip(cs, self.layers)):
            a = np.array([l.idx[ch[i]] for ch in chains])
            # direct (unclosed) layer costs; multi-step chain moves are handled by relaxation in nested_opt
            k = l.k; Fs = l.F
            dd = np.array([[k - L.rk[A & B] if cost == 'meet' else L.rk[L.join(A, B)] - k for B in Fs] for A in Fs], dtype=np.int64)
            C += c * dd[np.ix_(a, a)]
        self.C = C

    def nested_opt(self, init, seq):
        INF = 10 ** 15
        V = np.full(len(self.chains), INF, dtype=np.int64); V[self.cidx[tuple(init)]] = 0
        for x in seq:
            V = (V[:, None] + self.C).min(0)
            while True:                                   # proactive multi-step moves through any chains
                W = np.minimum(V, (V[:, None] + self.C).min(0))
                if (W == V).all(): break
                V = W
            V[~np.array([x in ch[0] for ch in self.chains], bool)] = INF
        return int(V.min())

    def analyse(self, init, seq):
        nest = self.nested_opt(init, seq)
        opts, q1 = [], 0
        for c, l, w in zip(self.cs, self.layers, init):
            o, dmin = l.opt(w, seq); opts.append(o); q1 += c * dmin
        gap = nest - sum(c * o for c, o in zip(self.cs, opts))
        out = dict(nested=nest, opts=opts, gap=gap, Q1=q1)
        if len(self.ks) == 2:
            out.update(self.coupling(init, seq))
        return out

    def coupling(self, init, seq):
        """Q2 (inter-layer defect) and Q3 (non-nesting count), minimised over pairs of independently optimal trajectories"""
        INF = 10 ** 9; L = self.L
        l1, l2 = self.layers
        _, A1 = l1.optimal_transitions(init[0], seq); _, A2 = l2.optimal_transitions(init[1], seq)
        dq = np.array([[L.defect(a, b) for b in l2.F] for a in l1.F], dtype=np.int64)
        nq = np.array([[0 if a <= b else 1 for b in l2.F] for a in l1.F], dtype=np.int64)
        res = {}
        for name, q in (('Q2', dq), ('Q3', nq)):
            V = np.full((len(l1.F), len(l2.F)), INF, dtype=np.int64); V[l1.idx[init[0]], l2.idx[init[1]]] = 0
            for t in range(len(seq)):
                M1 = np.where(A1[t], 0, INF); M2 = np.where(A2[t], 0, INF)
                T1 = (V[:, None, :] + M1[:, :, None]).min(0)            # [v1, u2]
                V = (T1[:, :, None] + M2[None, :, :]).min(1) + q        # [v1, v2]
                V = np.minimum(V, INF)
            res[name] = int(V.min())
        return res
