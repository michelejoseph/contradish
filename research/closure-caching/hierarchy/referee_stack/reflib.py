"""Independent referee library for the modular stack theorem (STACK_THEOREM.md).

Written from scratch; imports nothing from stack_greedy.py, hier_solver.py or hier_predictions.py.

Matroids are direct sums of components. Each component is given by its full list of flats (local bitmask, rank).
Global flats are bitmasks over all elements. Meet = intersection; join = closure of union.

Exact solvers:
  * single layer: DP over all rank-k flats; movement cost matrix is the raw cost closed under shortest paths.
  * nested: DP over all nested chains; chain cost = sum_i c_i * RAW d_i, then closed under shortest paths over
    chains (multi-step proactive moves that stay inside valid chains at every intermediate step).
    A 'relaxed' variant (per-layer closure first, as in the authors' code) is also available for comparison.
"""
import itertools, random
import numpy as np


# ---------------------------------------------------------------- components
def comp_uniform(r, n):
    flats = []
    for s in range(r):
        for S in itertools.combinations(range(n), s):
            flats.append((sum(1 << e for e in S), s))
    flats.append(((1 << n) - 1, r))
    return dict(n=n, flats=flats, name=f'U({r},{n})')


def comp_coloop():
    return dict(n=1, flats=[(0, 0), (1, 1)], name='coloop')


def _norm(v, q):
    for a in v:
        if a % q:
            inv = pow(a, q - 2, q)
            return tuple((x * inv) % q for x in v)
    return None


def comp_pg(nd, q):
    """PG(nd-1, q) = lattice of subspaces of GF(q)^nd, q prime. Elements are projective points."""
    vecs = [v for v in itertools.product(range(q), repeat=nd) if any(v)]
    pts = sorted({_norm(v, q) for v in vecs})
    pidx = {p: i for i, p in enumerate(pts)}

    def span(gens):
        S = {tuple([0] * nd)}
        for g in gens:
            S = {tuple((s[i] + c * g[i]) % q for i in range(nd)) for s in S for c in range(q)}
        return S
    flats = {0: 0}
    frontier = [[]]
    for r in range(1, nd + 1):
        nxt = []
        seen_masks = set()
        for gens in frontier:
            cur = span(gens)
            for p in pts:
                if p in cur:
                    continue
                newS = span(gens + [p])
                m = sum(1 << i for i in {pidx[_norm(v, q)] for v in newS if any(v)})
                if m not in flats:
                    flats[m] = r
                    nxt.append(gens + [p])
        frontier = nxt
    return dict(n=len(pts), flats=list(flats.items()), name=f'PG({nd-1},{q})')


def comp_plane_from_lines(npts, lines, name):
    flats = [(0, 0)] + [(1 << p, 1) for p in range(npts)] + [(sum(1 << p for p in L), 2) for L in lines] + \
            [((1 << npts) - 1, 3)]
    return dict(n=npts, flats=flats, name=name)


def nearfield9():
    """Dickson nearfield of order 9 on GF(9) = GF(3)[i], i^2 = -1. Returns (elements, add, mul) with
    mul(a, b) = a*b if b is a nonzero square, a^3 * b otherwise (verified below by brute force)."""
    E = [(a, b) for a in range(3) for b in range(3)]
    def fadd(u, v): return ((u[0] + v[0]) % 3, (u[1] + v[1]) % 3)
    def fmul(u, v): return ((u[0] * v[0] - u[1] * v[1]) % 3, (u[0] * v[1] + u[1] * v[0]) % 3)
    def fpow(u, k):
        r = (1, 0)
        for _ in range(k):
            r = fmul(r, u)
        return r
    squares = {fmul(u, u) for u in E if u != (0, 0)}
    def nmul(a, b):
        if b == (0, 0):
            return (0, 0)
        return fmul(a, b) if b in squares else fmul(fpow(a, 3), b)
    return E, fadd, nmul, fmul


def comp_nearfield_plane9(check=True):
    E, add, mul, fmul = nearfield9()
    zero = (0, 0)
    neg = lambda u: ((-u[0]) % 3, (-u[1]) % 3)
    if check:
        for a in E:
            for b in E:
                for c in E:
                    assert mul(add(a, b), c) == add(mul(a, c), mul(b, c)), 'right distributivity'
                    if a != zero and b != zero and c != zero:
                        assert mul(mul(a, b), c) == mul(a, mul(b, c)), 'associativity'
        # it is not a field: left distributivity fails somewhere
        assert any(mul(a, add(b, c)) != add(mul(a, b), mul(a, c)) for a in E for b in E for c in E)
    # points: affine (x,y), slopes (m), infinity
    pts = [('a', x, y) for x in E for y in E] + [('s', m) for m in E] + [('inf',)]
    idx = {p: i for i, p in enumerate(pts)}
    lines = []
    for m in E:
        for b in E:
            L = [idx[('a', x, add(mul(x, m), b))] for x in E] + [idx[('s', m)]]
            lines.append(frozenset(L))
    for c in E:
        lines.append(frozenset([idx[('a', c, y)] for y in E] + [idx[('inf',)]]))
    lines.append(frozenset([idx[('s', m)] for m in E] + [idx[('inf',)]]))
    if check:
        assert len(pts) == 91 and len(set(lines)) == 91 and all(len(L) == 10 for L in lines)
        cnt = {}
        for L in lines:
            for p, q2 in itertools.combinations(sorted(L), 2):
                cnt[(p, q2)] = cnt.get((p, q2), 0) + 1
        assert len(cnt) == 91 * 90 // 2 and set(cnt.values()) == {1}, 'two points on exactly one line'
    return comp_plane_from_lines(91, [sorted(L) for L in lines], 'NearfieldPlane(9)'), pts, lines


def desargues_failure(npts, lines, trials=200000, seed=0):
    """Search for a counterexample to Desargues' theorem; return one if found."""
    rng = random.Random(seed)
    lines = [frozenset(L) for L in lines]
    line_of = {}
    for li, L in enumerate(lines):
        for p, q in itertools.combinations(L, 2):
            line_of[(p, q)] = li; line_of[(q, p)] = li
    J = lambda p, q: lines[line_of[(p, q)]]
    def meet(L1, L2):
        s = L1 & L2
        return next(iter(s)) if len(s) == 1 else None
    for _ in range(trials):
        O, A, B, C = rng.sample(range(npts), 4)
        if len({line_of[(O, A)], line_of[(O, B)], line_of[(O, C)]}) < 3:
            continue
        if C in J(A, B):
            continue
        A2 = rng.choice([p for p in J(O, A) if p not in (O, A)])
        B2 = rng.choice([p for p in J(O, B) if p not in (O, B)])
        C2 = rng.choice([p for p in J(O, C) if p not in (O, C)])
        if C2 in J(A2, B2):
            continue
        P = meet(J(A, B), J(A2, B2)); Q = meet(J(A, C), J(A2, C2)); R = meet(J(B, C), J(B2, C2))
        if None in (P, Q, R) or len({P, Q, R}) < 3:
            continue
        if R not in J(P, Q):
            return (O, A, B, C, A2, B2, C2)
    return None


# ---------------------------------------------------------------- direct sums
class Matroid:
    def __init__(self, comps):
        self.comps = comps
        self.off = []; o = 0
        for c in comps:
            self.off.append(o); o += c['n']
        self.n = o
        self.cflats = [sorted(c['flats'], key=lambda t: t[1]) for c in comps]
        self.crank = [dict(c['flats']) for c in comps]
        self.cmask = [((1 << c['n']) - 1) << off for c, off in zip(comps, self.off)]
        self._ccache = [dict() for _ in comps]
        self.full = (1 << self.n) - 1
        self.r = sum(max(r for m, r in c['flats']) for c in comps)
        # all global flats with ranks
        self.rank_of = {}
        for combo in itertools.product(*[c['flats'] for c in comps]):
            m = 0; r = 0
            for (fm, fr), off in zip(combo, self.off):
                m |= fm << off; r += fr
            self.rank_of[m] = r
        self.name = ' + '.join(c['name'] for c in comps)

    def _cclos(self, ci, lm):
        cache = self._ccache[ci]
        if lm in cache:
            return cache[lm]
        for fm, fr in self.cflats[ci]:
            if lm & ~fm == 0:
                cache[lm] = (fm, fr); return fm, fr
        raise ValueError

    def closure(self, mask):
        out = 0
        for ci, off in enumerate(self.off):
            lm = (mask >> off) & ((1 << self.comps[ci]['n']) - 1)
            fm, fr = self._cclos(ci, lm)
            out |= fm << off
        return out

    def rank(self, mask):
        return self.rank_of[self.closure(mask)]

    def join(self, a, b):
        return self.closure(a | b)

    def flats_of_rank(self, k):
        return sorted(m for m, r in self.rank_of.items() if r == k)

    def is_loop(self, e):
        return self.rank(1 << e) == 0


def bits(m):
    out = []; i = 0
    while m:
        if m & 1:
            out.append(i)
        m >>= 1; i += 1
    return out


def popcount(m):
    return bin(m).count('1')


# ---------------------------------------------------------------- costs and exact solvers
def floyd(D):
    D = D.copy()
    for m in range(D.shape[0]):
        D = np.minimum(D, D[:, m:m + 1] + D[m:m + 1, :])
    return D


def layer_data(M, k, cost='meet'):
    fl = M.flats_of_rank(k)
    n = len(fl)
    D = np.zeros((n, n))
    for a, A in enumerate(fl):
        for b, B in enumerate(fl):
            if cost == 'meet':
                D[a, b] = k - M.rank_of[A & B]
            else:
                D[a, b] = M.rank_of[M.join(A, B)] - k
    Dc = floyd(D)
    return dict(k=k, flats=fl, pos={f: i for i, f in enumerate(fl)}, raw=D, closed=Dc,
                metric=bool(np.all(Dc == D)))


def contains_vec(flats, x):
    return np.array([(f >> x) & 1 for f in flats], dtype=bool)


def dp_run(Cm, okf, seq, V0):
    V = V0.copy()
    for x in seq:
        V = (V[:, None] + Cm).min(0)
        V[~okf(x)] = np.inf
    return V.min()


def single_opt(LD, seq, init=None):
    """init: a flat mask (fixed start) or None (free start at cost k, first state must contain x_1)."""
    fl = LD['flats']; okc = {}
    def okf(x):
        if x not in okc:
            okc[x] = contains_vec(fl, x)
        return okc[x]
    if init is None:
        if not seq:
            return 0.0
        V0 = np.full(len(fl), float(LD['k'])); V0[~okf(seq[0])] = np.inf
        return dp_run(LD['closed'], okf, seq[1:], V0)
    V0 = np.full(len(fl), np.inf); V0[LD['pos'][init]] = 0.0
    return dp_run(LD['closed'], okf, seq, V0)


def build_chains(LDs):
    chains = []
    def ext(prefix, lev):
        if lev == len(LDs):
            chains.append(tuple(prefix)); return
        for gi, g in enumerate(LDs[lev]['flats']):
            if not prefix or (LDs[lev - 1]['flats'][prefix[-1]] & ~g) == 0:
                ext(prefix + [gi], lev + 1)
    ext([], 0)
    return chains


def nested_data(LDs, cs, relaxed=False):
    chains = build_chains(LDs)
    C = np.zeros((len(chains), len(chains)))
    for l, (LD, c) in enumerate(zip(LDs, cs)):
        a = np.array([ch[l] for ch in chains])
        Dl = LD['closed'] if relaxed else LD['raw']
        C += c * Dl[np.ix_(a, a)]
    Cc = floyd(C) if len(chains) <= 2500 else C
    return dict(chains=chains, C=Cc, cpos={ch: i for i, ch in enumerate(chains)}, cs=cs, LDs=LDs,
                closed=len(chains) <= 2500)


def nested_opt(ND, seq, init=None):
    LDs = ND['LDs']; chains = ND['chains']
    bottom = np.array([ch[0] for ch in chains]); okc = {}
    def okf(x):
        if x not in okc:
            okc[x] = contains_vec(LDs[0]['flats'], x)[bottom]
        return okc[x]
    if init is None:
        if not seq:
            return 0.0
        V0 = np.full(len(chains), float(sum(c * LD['k'] for c, LD in zip(ND['cs'], LDs))))
        V0[~okf(seq[0])] = np.inf
        return dp_run(ND['C'], okf, seq[1:], V0)
    key = tuple(LD['pos'][w] for LD, w in zip(LDs, init))
    V0 = np.full(len(chains), np.inf); V0[ND['cpos'][key]] = 0.0
    return dp_run(ND['C'], okf, seq, V0)


# ---------------------------------------------------------------- the rule (independent implementation)
def common_adapted_basis(M, Uch, Fch, X, rng):
    """Uch, Fch: chains of flats starting at X (bottom of [X,1]). Grid construction with RANDOM extension order.
    Returns the final basis (set of elements) and checks adaptedness for every cell."""
    rX = M.rank_of[X]
    def rk(S):  # rank in M/X of a set of elements
        return M.rank(X | sum(1 << e for e in S)) - rX
    n, m = len(Uch), len(Fch)
    G = [[None] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            if i == 0 or j == 0:
                G[i][j] = set(); continue
            base = G[i - 1][j] | G[i][j - 1]
            if rk(base) != len(base):
                raise AssertionError('union not independent (Lemma A fails)')
            tgt = Uch[i] & Fch[j]
            cand = [e for e in bits(tgt & ~X)]
            rng.shuffle(cand)
            S = set(base); r0 = len(S)
            for e in cand:
                if e in S:
                    continue
                if rk(S | {e}) == len(S) + 1:
                    S.add(e)
            assert rk(S) == M.rank_of[tgt] - rX
            G[i][j] = S
    B = G[n - 1][m - 1]
    for i in range(n):
        for j in range(m):
            cell = Uch[i] & Fch[j]
            inside = {e for e in B if (cell >> e) & 1}
            assert len(inside) == M.rank_of[cell] - rX and rk(inside) == len(inside), 'not adapted'
    return B


def future_chain(M, X, future):
    F = [X]
    for y in future:
        nx = M.join(F[-1], 1 << y)
        if nx != F[-1]:
            F.append(nx)
    if F[-1] != M.full:
        F.append(M.full)
    return F


def rule_step(M, W, ks, x, future, rng, order_mode='entry', per_layer_basis=False, check=True):
    X = M.closure(1 << x)
    assert M.rank_of[X] == 1
    U = [M.join(w, X) for w in W]
    F = future_chain(M, X, future)
    a = [0 if (w >> x) & 1 else 1 for w in W]
    def pick(Bset, Ui, k, tb):
        entry = {e: min(j for j, f in enumerate(F) if (f >> e) & 1) for e in Bset}
        if order_mode == 'entry':
            key = lambda e: (entry[e], tb[e])
        elif order_mode == 'latest':
            key = lambda e: (-entry[e], tb[e])
        else:
            key = lambda e: tb[e]
        order = sorted(Bset, key=key)
        S = [e for e in order if (Ui >> e) & 1][:k - 1]
        return M.closure(X | sum(1 << e for e in S))
    newW = []
    if not per_layer_basis:
        Bset = common_adapted_basis(M, [X] + U, F, X, rng)
        tb = {e: rng.random() for e in Bset}
        for i, k in enumerate(ks):
            newW.append(pick(Bset, U[i], k, tb))
    else:
        for i, k in enumerate(ks):
            Bset = common_adapted_basis(M, [X, U[i]], F, X, rng)
            tb = {e: rng.random() for e in Bset}
            newW.append(pick(Bset, U[i], k, tb))
    nested_ok = all(newW[i] & ~newW[i + 1] == 0 for i in range(len(ks) - 1))
    lemmaB_ok = True; cost_ok = True
    if check:
        for i, k in enumerate(ks):
            assert M.rank_of[newW[i]] == k and (newW[i] >> x) & 1
            if k - M.rank_of[W[i] & newW[i]] != a[i]:
                cost_ok = False
            for f in F:
                if M.rank_of[newW[i] & f] != min(k, M.rank_of[W[i] & f] + a[i]):
                    lemmaB_ok = False
    cst = [k - M.rank_of[W[i] & newW[i]] for i, k in enumerate(ks)]
    return newW, cst, dict(nested=nested_ok, lemmaB=lemmaB_ok, cost=cost_ok)


def run_rule(M, ks, init, seq, rng, **kw):
    W = list(init); per = [0] * len(ks); flags = dict(nested=True, lemmaB=True, cost=True)
    for t, x in enumerate(seq):
        W, c, fl = rule_step(M, W, ks, x, seq[t + 1:], rng, **kw)
        per = [p + q for p, q in zip(per, c)]
        for key in flags:
            flags[key] &= fl[key]
    return per, flags


def free_start_chain(M, ks, seq, rng):
    """Corollary (free start): initial chain = spans of initial segments of a basis adapted to the prefixes."""
    F = [0]
    for y in seq:
        nx = M.join(F[-1], 1 << y)
        if nx != F[-1]:
            F.append(nx)
    if F[-1] != M.full:
        F.append(M.full)
    B = common_adapted_basis(M, [0, M.full], F, 0, rng)
    entry = {e: min(j for j, f in enumerate(F) if (f >> e) & 1) for e in B}
    tb = {e: rng.random() for e in B}
    order = sorted(B, key=lambda e: (entry[e], tb[e]))
    return [M.closure(sum(1 << e for e in order[:k])) for k in ks]


def random_nested_chain(M, LDs, rng):
    while True:
        top = rng.choice(LDs[-1]['flats']); ch = [top]; ok = True
        for LD in reversed(LDs[:-1]):
            cands = [f for f in LD['flats'] if f & ~ch[0] == 0]
            if not cands:
                ok = False; break
            ch.insert(0, rng.choice(cands))
        if ok:
            return ch
