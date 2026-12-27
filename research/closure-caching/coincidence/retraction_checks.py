"""Exact checks for RETRACTION.md. numpy only, offline.

Model (as in COINCIDENCE.md): two or three nested layers on levels k_i of a finite modular lattice; a request x is
served when x <= W_1; between requests each layer moves along cheapest paths of its cost (service-time convention);
gap = nested OPT - sum of weighted layer optima.

Part A  the user's Boolean instance with a concave upper layer.
Part B  the flag-to-page reduction on GF(2)^n: geometric OPTs (per layer and nested) against the OPTs of the virtual
        paging instance built from complete future flags, for linear, rewrite (q = 2) and the Part A costs, with atom
        and with 2-dimensional requests.
Part C  the stack theorem in non-atomistic modular lattices with ARBITRARY element requests and height cost: the
        explicit nested schedule W_i' = x v (W_i ^ F_e) (truncate-and-join along the future flag) against the sum of
        layer optima; nesting and service are asserted at every step.
Part D  prefix dominance in single-layer paging for several cost shapes.
Part E  top-layer cost shapes on Boolean 5, ranks (2,3): where the gap appears.
"""
import itertools, random, math, sys, csv
import numpy as np
INF = 1e18
rng = random.Random(20261225)
rows = []

def close(D):
    D = D.copy()
    for k in range(len(D)):
        D = np.minimum(D, D[:, [k]] + D[[k], :])
    return D

# ---------------- generic finite lattice (elements are frozensets, meet = intersection) ----------------
class Lat:
    def __init__(self, elems, height, join=None):
        self.E = sorted(set(elems), key=lambda e: (len(e), sorted(e)))
        self.h = {e: height(e) for e in self.E}
        self._join = join
        self.cache = {}
        self.top = max(self.E, key=len); self.bot = min(self.E, key=len)
    def meet(self, a, b): return a & b
    def join(self, a, b):
        if self._join: return self._join(a, b)
        key = (a, b)
        if key not in self.cache:
            u = a | b
            self.cache[key] = next(e for e in self.E if u <= e)
        return self.cache[key]
    def level(self, k): return [e for e in self.E if self.h[e] == k]
    def chain(self, lo, hi):
        """a maximal chain lo = c0 < c1 < ... < hi"""
        out = [lo]; cur = lo
        while cur != hi:
            cur = next(e for e in self.E if cur < e <= hi and self.h[e] == self.h[cur] + 1)
            out.append(cur)
        return out

def future_flags(L, seq):
    """complete flags F^(t) with F^(t) through x_t and F^(t)_{h(x)+..} = x_t v F^(t+1)_j (repeats removed)"""
    T = len(seq); F = [None] * T
    x = seq[-1]; F[-1] = L.chain(L.bot, x) + L.chain(x, L.top)[1:]
    for t in range(T - 2, -1, -1):
        x = seq[t]; G = F[t + 1]
        f = L.chain(L.bot, x)
        for g in G:
            e = L.join(x, g)
            if e != f[-1]: f.append(e)
        F[t] = f
    return F

def profile(L, W, F):
    hs = [L.h[L.meet(W, f)] for f in F]
    return frozenset(j for j in range(1, len(F)) if hs[j] > hs[j - 1])

def relabel(L, x, F, G):
    """position map pi: positions of F -> positions of G, valid for states containing x"""
    hx = L.h[x]
    xpos = [j for j in range(1, len(G)) if L.h[L.meet(x, G[j])] > L.h[L.meet(x, G[j - 1])]]
    nonx = [j for j in range(1, len(G)) if j not in set(xpos)]
    pi = {p: xpos[p - 1] for p in range(1, hx + 1)}
    for r, j in enumerate(nonx, 1): pi[hx + r] = j
    return pi

# ---------------- geometric DP ----------------
def geom_opt(L, ks, costs, seq, start, w):
    S = [L.level(k) for k in ks]
    D = [close(np.array([[c(L.h[a] - L.h[L.meet(a, b)]) for b in Si] for a in Si], float)) for Si, c in zip(S, costs)]
    ok = [[np.array([x <= a for a in Si]) for x in seq] for Si in S]
    def single(i):
        V = np.full(len(S[i]), INF); V[S[i].index(start[i])] = 0
        for m in ok[i]:
            V = (V[:, None] + D[i]).min(0); V[~m] = INF
        return V.min()
    tuples = [tup for tup in itertools.product(*[range(len(Si)) for Si in S])
              if all(S[i][tup[i]] <= S[i + 1][tup[i + 1]] for i in range(len(S) - 1))]
    P = close(np.array([[sum(w[i] * D[i][p[i], q[i]] for i in range(len(S))) for q in tuples] for p in tuples]))
    V = np.full(len(tuples), INF); V[tuples.index(tuple(S[i].index(start[i]) for i in range(len(S))))] = 0
    okp = [np.array([ok[0][t][p[0]] for p in tuples]) for t in range(len(seq))]
    for m in okp:
        V = (V[:, None] + P).min(0); V[~m] = INF
    return [single(i) for i in range(len(S))], V.min()

# ---------------- virtual paging DP built from the flags ----------------
def page_opt(L, ks, costs, seq, start, w):
    F = future_flags(L, seq); n = len(F[0]) - 1
    S = [[frozenset(c) for c in itertools.combinations(range(1, n + 1), k)] for k in ks]
    idx = [{s: i for i, s in enumerate(Si)} for Si in S]
    D = [close(np.array([[c(len(b - a)) for b in Si] for a in Si], float)) for Si, c in zip(S, costs)]
    blocks = [frozenset(range(1, L.h[x] + 1)) for x in seq]
    pis = [relabel(L, seq[t], F[t], F[t + 1]) for t in range(len(seq) - 1)]
    p0 = [profile(L, start[i], F[0]) for i in range(len(S))]
    def single(i):
        V = np.full(len(S[i]), INF); V[idx[i][p0[i]]] = 0
        for t in range(len(seq)):
            V = (V[:, None] + D[i]).min(0)
            V[[not blocks[t] <= s for s in S[i]]] = INF
            if t < len(seq) - 1:
                V2 = np.full(len(S[i]), INF)
                for j, s in enumerate(S[i]):
                    if V[j] < INF: V2[idx[i][frozenset(pis[t][p] for p in s)]] = V[j]
                V = V2
        return V.min()
    tuples = [tup for tup in itertools.product(*[range(len(Si)) for Si in S])
              if all(S[i][tup[i]] <= S[i + 1][tup[i + 1]] for i in range(len(S) - 1))]
    tix = {tp: j for j, tp in enumerate(tuples)}
    P = close(np.array([[sum(w[i] * D[i][p[i], q[i]] for i in range(len(S))) for q in tuples] for p in tuples]))
    V = np.full(len(tuples), INF); V[tix[tuple(idx[i][p0[i]] for i in range(len(S)))]] = 0
    for t in range(len(seq)):
        V = (V[:, None] + P).min(0)
        V[[not blocks[t] <= S[0][tp[0]] for tp in tuples]] = INF
        if t < len(seq) - 1:
            V2 = np.full(len(tuples), INF)
            for j, tp in enumerate(tuples):
                if V[j] < INF:
                    img = []
                    for i in range(len(S)):
                        moved = frozenset(pis[t][p] for p in S[i][tp[i]])
                        if moved not in idx[i]:
                            raise KeyError((t, i, ks, sorted(S[i][tp[i]]), sorted(moved), pis[t]))
                        img.append(idx[i][moved])
                    V2[tix[tuple(img)]] = V[j]
            V = V2
    return [single(i) for i in range(len(S))], V.min()

# ---------------- lattices ----------------
def gf2_lattice(n):
    def span(vs):
        s = {0}
        for v in vs: s |= {y ^ v for y in s}
        return frozenset(s)
    subs = {span(g) for r in range(n + 1) for g in itertools.combinations(range(1, 2 ** n), r) if len(span(g)) == 2 ** r}
    return Lat(subs, lambda S: len(S).bit_length() - 1, join=lambda a, b: span(a | b)), span
def boolean_lattice(n):
    E = [frozenset(s) for r in range(n + 1) for s in itertools.combinations(range(n), r)]
    return Lat(E, len, join=lambda a, b: a | b)
def downset_lattice(n, rel):
    pred = {b: {a for (a, c) in rel if c == b} for b in range(n)}
    for _ in range(n):
        for b in range(n):
            for a in list(pred[b]): pred[b] |= pred[a]
    D = [frozenset(s) for r in range(n + 1) for s in itertools.combinations(range(n), r) if all(pred[x] <= set(s) for x in s)]
    return Lat(D, len, join=lambda a, b: a | b)
def subgroup_lattice(mods, p):
    G = list(itertools.product(*[range(m) for m in mods]))
    add = lambda x, y: tuple((a + b) % m for a, b, m in zip(x, y, mods))
    def gen(gs):
        S = {tuple(0 for _ in mods)}; fr = list(S)
        while fr:
            nf = []
            for s in fr:
                for g in gs:
                    t = add(s, g)
                    if t not in S: S.add(t); nf.append(t)
            fr = nf
        return frozenset(S)
    subs = {gen(gs) for r in range(3) for gs in itertools.combinations(G, r)}
    changed = True
    while changed:
        changed = False
        for A, B in itertools.combinations(list(subs), 2):
            C = gen(list(A | B))
            if C not in subs: subs.add(C); changed = True
    return Lat(subs, lambda H: int(round(math.log(len(H), p))))

lin = lambda s: float(s)
def tab(vals): return lambda s: 0.0 if s == 0 else float(vals[s - 1])
R2 = {k: tab([2 ** (k - s) * (2 ** s - 1) for s in range(1, k + 1)]) for k in range(1, 6)}   # rewrite cost q = 2

# ---------------- Part A ----------------
B5 = boolean_lattice(5)
seqA = [frozenset({x}) for x in (4, 3, 2, 0, 1, 0, 4)]
startA = (frozenset({0, 1}), frozenset({0, 1, 2}))
upper = tab([8 - 2 ** (3 - s) for s in (1, 2, 3)])
(o1, o2), nest = geom_opt(B5, (2, 3), [lin, upper], seqA, startA, (1, 1))
rows.append(('A', 'Boolean 5, ranks (2,3), lower s, upper 8-2^(3-s); requests 4,3,2,0,1,0,4', o1, o2, nest, nest - o1 - o2))
print(rows[-1], flush=True)

# ---------------- Part B ----------------
for n, ks, costname, costs, reqdim, N in [
        (4, (1, 2), 'linear', [lin, lin], 1, 60), (4, (2, 3), 'linear', [lin, lin], 1, 60),
        (4, (1, 2), 'rewrite q=2', [R2[1], R2[2]], 1, 60), (4, (2, 3), 'rewrite q=2', [R2[2], R2[3]], 1, 60),
        (4, (2, 3), 'lower linear, upper 4,6,7', [lin, upper], 1, 60),
        (5, (2, 3), 'rewrite q=2', [R2[2], R2[3]], 1, 25), (5, (2, 3), 'lower linear, upper 4,6,7', [lin, upper], 1, 25),
        (4, (2, 3), 'rewrite q=2', [R2[2], R2[3]], 2, 40), (4, (1, 3), 'concave 1,1.5,1.75', [lin, tab([1, 1.5, 1.75])], 1, 40)]:
    L, span = gf2_lattice(n)
    worst = 0.0; gaps = 0
    reqs = [e for e in L.E if L.h[e] == reqdim and L.h[e] <= ks[0]]
    pairs = [(a, b) for a in L.level(ks[0]) for b in L.level(ks[1]) if a <= b]
    for _ in range(N):
        seq = [rng.choice(reqs) for _ in range(rng.randint(4, 7))]
        start = rng.choice(pairs)
        w = (1.0, rng.choice([1.0, 0.5, 2.0]))
        g1, gn = geom_opt(L, ks, costs, seq, start, w)
        p1, pn = page_opt(L, ks, costs, seq, start, w)
        worst = max(worst, abs(g1[0] - p1[0]), abs(g1[1] - p1[1]), abs(gn - pn))
        if gn - w[0] * g1[0] - w[1] * g1[1] > 1e-9: gaps += 1
    rows.append(('B', f'GF(2)^{n} ranks {ks}, {costname}, request dim {reqdim}, {N} instances',
                 'max |geom - paging| over OPT1, OPT2, nested', worst, 'instances with a gap', gaps))
    print(rows[-1], flush=True)

# ---------------- Part C ----------------
def realized_fif(L, ks, seq, start, w):
    F = future_flags(L, seq); W = list(start); cost = 0.0
    for t, x in enumerate(seq):
        f = F[t]; hx = L.h[x]
        new = []
        for i, Wi in enumerate(W):
            if x <= Wi: new.append(Wi); continue
            e = next(e for e in range(hx, len(f)) if L.h[L.join(x, L.meet(Wi, f[e]))] == ks[i])
            Wn = L.join(x, L.meet(Wi, f[e]))
            assert L.h[Wn] == ks[i]
            cost += w[i] * (ks[i] - L.h[L.meet(Wi, Wn)])
            new.append(Wn)
        W = new
        assert x <= W[0] and all(W[i] <= W[i + 1] for i in range(len(W) - 1))
    return cost
def single_opt(L, k, seq, s0):
    S = L.level(k); D = np.array([[L.h[a] - L.h[L.meet(a, b)] for b in S] for a in S], float)
    V = np.full(len(S), INF); V[S.index(s0)] = 0
    for x in seq:
        V = (V[:, None] + D).min(0); V[[not x <= a for a in S]] = INF
    return V.min()
latsC = [('distributive: two chains 3+3', downset_lattice(6, {(0, 1), (1, 2), (3, 4), (4, 5)})),
         ('distributive: crown', downset_lattice(6, {(0, 3), (1, 3), (1, 4), (2, 4), (2, 5), (0, 5)})),
         ('distributive: seven elements', downset_lattice(7, {(0, 2), (1, 2), (2, 5), (3, 5), (4, 6), (1, 6)})),
         ('abelian Z4xZ4', subgroup_lattice((4, 4), 2)), ('abelian Z4xZ2xZ2', subgroup_lattice((4, 2, 2), 2)),
         ('abelian Z8xZ2', subgroup_lattice((8, 2), 2)), ('abelian Z9xZ3', subgroup_lattice((9, 3), 3)),
         ('abelian Z4xZ4xZ2', subgroup_lattice((4, 4, 2), 2)), ('GF(2)^4', gf2_lattice(4)[0])]
for name, L in latsC:
    top = L.h[L.top]
    for ks in [(1, 2), (2, 3), (1, 3), (2, 4), (1, 2, 3), (1, 3, 4), (2, 3, 4)]:
        if ks[-1] >= top or any(not L.level(k) for k in ks): continue
        worst = 0.0; N = 150
        for _ in range(N):
            reqs = [e for e in L.E if 1 <= L.h[e] <= ks[0]]
            seq = [rng.choice(reqs) for _ in range(rng.randint(5, 12))]
            st = [rng.choice(L.level(ks[-1]))]
            for k in reversed(ks[:-1]):
                st.insert(0, rng.choice([e for e in L.level(k) if e <= st[0]]))
            w = [rng.choice([1.0, 0.5, 2.0, 3.0]) for _ in ks]
            real = realized_fif(L, ks, seq, st, w)
            opt = sum(w[i] * single_opt(L, ks[i], seq, st[i]) for i in range(len(ks)))
            worst = max(worst, abs(real - opt))
        rows.append(('C', f'{name}, ranks {ks}, arbitrary element requests, {N} instances',
                     'max |realized nested schedule - sum of weighted layer optima|', worst, '', ''))
        print(rows[-1], flush=True)

# ---------------- Part D: prefix dominance in single-layer paging ----------------
def values_before(n, k, phi, seq):
    S = [frozenset(c) for c in itertools.combinations(range(n), k)]
    D = close(np.array([[phi(len(b - a)) for b in S] for a in S], float))
    V = np.zeros(len(S))
    for x in reversed(seq):
        Vs = np.where([x in s for s in S], V, INF)
        V = (D + Vs[None, :]).min(1)
    return S, V
def nextuse(seq, p):
    return next((t for t, x in enumerate(seq) if x == p), math.inf)
for phiname, phi in [('linear', lin), ('concave 1,1.5,1.75', tab([1, 1.5, 1.75])), ('concave 1,1,1', tab([1, 1, 1])),
                     ('convex 1,4,9', tab([1, 4, 9]))]:
    viol = 0; worst = 0.0; checked = 0
    for _ in range(80):
        seq = [rng.randrange(6) for _ in range(9)]
        S, V = values_before(6, 3, phi, seq)
        key = [sorted(nextuse(seq, p) for p in s) for s in S]
        for a in range(len(S)):
            for b in range(len(S)):
                if a != b and all(ka <= kb for ka, kb in zip(key[a], key[b])):
                    checked += 1
                    if V[a] > V[b] + 1e-9: viol += 1; worst = max(worst, V[a] - V[b])
    rows.append(('D', f'paging n=6 k=3, cost {phiname}: dominating cache never costs more', 'violations / pairs checked',
                 f'{viol} / {checked}', 'largest excess', worst))
    print(rows[-1], flush=True)

# ---------------- Part E: top-layer shapes on Boolean 5 ----------------
for a in (1.25, 1.5, 1.75, 2.0):
    for b in (1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0):
        if b < a: continue
        S1, S2 = B5.level(2), B5.level(3)
        D1 = close(np.array([[len(y - x) for y in S1] for x in S1], float))
        f = tab([1, a, b])
        D2 = close(np.array([[f(len(y - x)) for y in S2] for x in S2], float))
        pairs = [(i, j) for i, x in enumerate(S1) for j, y in enumerate(S2) if x <= y]
        P = close(np.array([[D1[p[0], q[0]] + D2[p[1], q[1]] for q in pairs] for p in pairs]))
        ok1 = {e: np.array([e in s for s in S1]) for e in range(5)}; ok2 = {e: np.array([e in s for s in S2]) for e in range(5)}
        okp = {e: np.array([ok1[e][p[0]] for p in pairs]) for e in range(5)}
        s1, s2 = S1.index(frozenset({0, 1})), S2.index(frozenset({0, 1, 2})); sp = pairs.index((s1, s2))
        def run(Dm, okd, s0, seq):
            V = np.full(len(Dm), INF); V[s0] = 0
            for x in seq:
                V = (V[:, None] + Dm).min(0); V[~okd[x]] = INF
            return V.min()
        worst, arg = 0.0, None
        for ln in range(1, 8):
            for seq in itertools.product(range(5), repeat=ln):
                g = run(P, okp, sp, seq) - run(D1, ok1, s1, seq) - run(D2, ok2, s2, seq)
                if g > worst + 1e-9: worst, arg = g, seq
        rows.append(('E', f'Boolean 5 ranks (2,3), lower linear, upper (1, {a}, {b})', 'exhaustive length <= 7, fixed start',
                     worst, 'worst sequence', arg))
        print(rows[-1], flush=True)

if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', newline='') as fh:
        wr = csv.writer(fh); wr.writerow(['part', 'setting', 'measure', 'value', 'measure 2', 'value 2']); wr.writerows(rows)
