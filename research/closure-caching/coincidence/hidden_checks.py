"""Exact checks for HIDDEN.md. Standard library and numpy only, offline.

A  Fiber sizes. For every k-subspace W of F_q^n, its profile J relative to the standard flag F_j = <e_1..e_j>;
   the number of subspaces with profile J against q^{sum(j_i - i)}.
B  Safe core. The meet of all elements of a fiber against F_r (r = length of the initial run 1, 2, ..., r of J),
   on irreducible projective geometries (several flags), reducible ones (all flags), distributive and non-complemented
   modular lattices (all flags).
C  Exact deterministic membership-query complexity (adaptive, worst case) of
   - reconstructing W inside its fiber,
   - the furthest-in-future decision W ^ F_{j_k - 1} (what is kept on a fault),
   for points, lines and hyperplanes, and for hyperplanes with s retained linear measurements.
D  One-shot foresight: for a fault at W with request x, each hyperplane H of W is the unique optimal kept part for
   some future, so an online algorithm needs log2 [k]_q bits of advice there.
"""
import itertools, math, sys, csv, random
from functools import lru_cache
import numpy as np
rng = random.Random(20261225)
rows = []

# ---------------- vectors and subspaces over a prime field ----------------
def make_space(n, q):
    V = list(itertools.product(range(q), repeat=n))
    idx = {v: i for i, v in enumerate(V)}
    add = lambda a, b: tuple((x + y) % q for x, y in zip(a, b))
    mul = lambda c, a: tuple((c * x) % q for x in a)
    def span(gens):
        S = {tuple([0] * n)}
        for g in gens:
            S = {add(u, mul(c, g)) for u in S for c in range(q)}
        return frozenset(idx[v] for v in S)
    return V, idx, span
def all_subspaces(n, q):
    V, idx, span = make_space(n, q)
    levels = [{span([])}]
    for k in range(n):
        nxt = set()
        for U in levels[-1]:
            for i, v in enumerate(V):
                if i not in U: nxt.add(frozenset(span_add(U, v, V, idx, q)))
        levels.append(nxt)
    return V, idx, span, levels
def span_add(U, v, V, idx, q):
    n = len(v)
    out = set()
    for u in U:
        for c in range(q):
            out.add(idx[tuple((V[u][t] + c * v[t]) % q for t in range(n))])
    return out
def dim(S, q): return round(math.log(len(S), q))
def std_flag(n, q, span):
    E = [tuple(1 if t == j else 0 for t in range(n)) for j in range(n)]
    return [span(E[:j]) for j in range(n + 1)]
def profile(W, F, h):
    hs = [h(W & f) for f in F]
    return tuple(j for j in range(1, len(F)) if hs[j] > hs[j - 1])
def run_length(J):
    r = 0
    while r < len(J) and J[r] == r + 1: r += 1
    return r

# ---------------- A: fiber sizes ----------------
for n, q in [(3, 2), (4, 2), (5, 2), (3, 3), (4, 3)]:
    V, idx, span, levels = all_subspaces(n, q)
    F = std_flag(n, q, span)
    h = lambda S: dim(S, q)
    bad = 0; cells = 0
    for k in range(1, n):
        cnt = {}
        for W in levels[k]:
            J = profile(W, F, h); cnt[J] = cnt.get(J, 0) + 1
        for J in itertools.combinations(range(1, n + 1), k):
            cells += 1
            if cnt.get(J, 0) != q ** sum(j - i for i, j in enumerate(J, 1)): bad += 1
    rows.append(('A', f'F_{q}^{n}, standard flag, all k and all profiles', f'{cells} cells', f'{bad} disagree with q^sum(j_i - i)'))
    print(rows[-1], flush=True)

# ---------------- B: safe core on general finite lattices ----------------
class FLat:
    def __init__(self, elems, height):
        self.E = list(elems); self.h = {e: height(e) for e in self.E}
        self.bot = min(self.E, key=lambda e: self.h[e]); self.top = max(self.E, key=lambda e: self.h[e])
        self.up = {e: [f for f in self.E if self.h[f] == self.h[e] + 1 and e < f] for e in self.E}
    def flags(self, limit=None):
        out = []
        def rec(ch):
            if limit and len(out) >= limit: return
            if ch[-1] == self.top: out.append(list(ch)); return
            nxt = self.up[ch[-1]][:]
            rng.shuffle(nxt)
            for f in nxt: rec(ch + [f])
        rec([self.bot]); return out
def safe_core_check(L, flags):
    fail = 0; tested = 0; examples = []
    for F in flags:
        fib = {}
        for W in L.E:
            fib.setdefault(profile(W, F, lambda S: L.h[S]), []).append(W)
        for J, Ws in fib.items():
            if not J: continue
            tested += 1
            core = frozenset.intersection(*Ws)
            if core != F[run_length(J)]:
                fail += 1
                if len(examples) < 1: examples.append((J, len(Ws), L.h[core], run_length(J)))
    return tested, fail, examples
def subspace_lattice(n, q):
    V, idx, span, levels = all_subspaces(n, q)
    E = [W for lev in levels for W in lev]
    return FLat(E, lambda S: dim(S, q)), span, V
def direct_sum(parts):
    """parts: list of (n, q); element = tagged union of subspaces, meet = intersection"""
    comps = []
    for t, (n, q) in enumerate(parts):
        V, idx, span, levels = all_subspaces(n, q)
        comps.append([(frozenset((t, i) for i in W), dim(W, q)) for lev in levels for W in lev])
    E = {}
    for combo in itertools.product(*comps):
        E[frozenset().union(*[c[0] for c in combo])] = sum(c[1] for c in combo)
    return FLat(list(E), lambda S: E[S])
def downsets(n, rel):
    pred = {b: {a for (a, c) in rel if c == b} for b in range(n)}
    for _ in range(n):
        for b in range(n):
            for a in list(pred[b]): pred[b] |= pred[a]
    D = [frozenset(s) for r in range(n + 1) for s in itertools.combinations(range(n), r) if all(pred[x] <= set(s) for x in s)]
    return FLat(D, len)
def subgroups(mods, p):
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
    return FLat(subs, lambda H: round(math.log(len(H), p)))

cases = [('irreducible PG(2,2) = F_2^3', subspace_lattice(3, 2)[0], 40),
         ('irreducible PG(3,2) = F_2^4', subspace_lattice(4, 2)[0], 25),
         ('irreducible PG(2,3) = F_3^3', subspace_lattice(3, 3)[0], 25),
         ('irreducible PG(3,3) = F_3^4', subspace_lattice(4, 3)[0], 6),
         ('reducible PG(1,2) + PG(1,2)', direct_sum([(2, 2), (2, 2)]), None),
         ('reducible PG(2,2) + point', direct_sum([(3, 2), (1, 2)]), None),
         ('reducible PG(1,3) + PG(1,3)', direct_sum([(2, 3), (2, 3)]), None),
         ('Boolean 4 (thin)', direct_sum([(1, 2)] * 4), None),
         ('distributive: two 2-chains', downsets(4, {(0, 1), (2, 3)}), None),
         ('modular, not complemented: Z4 x Z2', subgroups((4, 2), 2), None),
         ('modular, not complemented: Z4 x Z4', subgroups((4, 4), 2), None)]
for name, L, lim in cases:
    fl = L.flags(limit=lim)
    tested, fail, ex = safe_core_check(L, fl)
    rows.append(('B', name, f'{len(fl)} flags, {tested} nonempty fibers', f'{fail} fibers whose meet is not F_r', str(ex)))
    print(rows[-1], flush=True)

# ---------------- C: membership-query complexity ----------------
def minimax(objs, queries, f):
    """objs: list of states; queries: list of predicates as bitmasks over objs; f: list of labels.
    Exact worst-case number of adaptive queries until f is constant on the consistent set."""
    N = len(objs); full = (1 << N) - 1
    Q = sorted(set(queries))
    memo = {}
    def labels(S):
        return {f[i] for i in range(N) if S >> i & 1}
    def val(S):
        if S in memo: return memo[S]
        L = labels(S)
        if len(L) <= 1: memo[S] = 0; return 0
        lb = math.ceil(math.log2(len(L)))
        best = math.inf
        seen = set()
        for y in Q:
            a = S & y
            if a == 0 or a == S or a in seen: continue
            seen.add(a); seen.add(S & ~y)
            v = 1 + max(val(a), val(S & ~y))
            if v < best:
                best = v
                if best == lb: break
        memo[S] = best; return best
    return val(full)
def fiber(levels, F, k, J, q):
    return [W for W in levels[k] if profile(W, F, lambda S: dim(S, q)) == J]
def membership_masks(objs, V, q):
    pts = {}
    for i, v in enumerate(V):
        if any(v):
            lead = next(c for c in v if c)
            rep = tuple((x * pow(lead, q - 2, q)) % q for x in v)
            pts[rep] = i
    return [sum(1 << t for t, W in enumerate(objs) if i in W) for i in pts.values()]
def query_case(n, q, k, J, label):
    V, idx, span, levels = all_subspaces(n, q)
    F = std_flag(n, q, span)
    objs = fiber(levels, F, k, J, q)
    masks = membership_masks(objs, V, q)
    d = sum(j - i for i, j in enumerate(J, 1))
    recon = minimax(objs, masks, list(range(len(objs))))
    keep = F[J[-1] - 1]
    dec_labels = [W & keep for W in objs]
    lab = {x: i for i, x in enumerate(set(dec_labels))}
    dec = minimax(objs, masks, [lab[x] for x in dec_labels])
    d_dec = sum(j - i for i, j in enumerate(J[:-1], 1))
    rows.append(('C', f'{label}: F_{q}^{n}, k={k}, J={J}, d={d}, fiber {len(objs)}',
                 f'reconstruction {recon} (d(q-1) = {d*(q-1)}, q^d-1 = {q**d-1})',
                 f'decision W^F_{J[-1]-1}: {dec} (decision coordinates {d_dec}, d_dec(q-1) = {d_dec*(q-1)})'))
    print(rows[-1], flush=True)
query_case(4, 2, 3, (2, 3, 4), 'hyperplane')
query_case(4, 2, 3, (1, 3, 4), 'hyperplane')
query_case(3, 3, 2, (2, 3), 'hyperplane')
query_case(4, 3, 3, (2, 3, 4), 'hyperplane')
query_case(5, 2, 4, (2, 3, 4, 5), 'hyperplane')
query_case(4, 2, 1, (4,), 'point')
query_case(3, 3, 1, (3,), 'point')
query_case(4, 2, 2, (2, 4), 'line')
query_case(4, 2, 2, (3, 4), 'line')
query_case(5, 2, 2, (2, 5), 'line')
query_case(5, 2, 2, (3, 5), 'line')
query_case(5, 2, 3, (2, 4, 5), 'plane')
query_case(4, 3, 2, (2, 4), 'line')

# retained measurements for hyperplanes: c in F_q^d, W_c = {x : x_m = sum_{l>m} c_l x_l}; s known functionals of c
def retained(n, q, m, s, trials=3):
    d = n - m
    V = list(itertools.product(range(q), repeat=n))
    pts = [v for v in V if any(v) and next(c for c in v if c) == 1]
    out = []
    for _ in range(trials):
        while True:
            Lm = [[rng.randrange(q) for _ in range(d)] for _ in range(s)]
            # rank check over F_q (prime): Gaussian elimination
            M = [r[:] for r in Lm]; rk = 0
            for col in range(d):
                piv = next((r for r in range(rk, s) if M[r][col] % q), None)
                if piv is None: continue
                M[rk], M[piv] = M[piv], M[rk]
                inv = pow(M[rk][col], q - 2, q)
                M[rk] = [(x * inv) % q for x in M[rk]]
                for r in range(s):
                    if r != rk and M[r][col]:
                        fct = M[r][col]; M[r] = [(a - fct * b) % q for a, b in zip(M[r], M[rk])]
                rk += 1
            if rk == s: break
        c0 = [rng.randrange(q) for _ in range(d)]
        b = [sum(a * x for a, x in zip(r, c0)) % q for r in Lm]
        cs = [c for c in itertools.product(range(q), repeat=d) if all(sum(a * x for a, x in zip(r, c)) % q == bb for r, bb in zip(Lm, b))]
        member = lambda c, v: v[m - 1] % q == sum(cl * v[m + t] for t, cl in enumerate(c)) % q
        masks = [sum(1 << t for t, c in enumerate(cs) if member(c, v)) for v in pts]
        out.append(minimax(cs, masks, list(range(len(cs)))))
    rows.append(('C', f'hyperplane F_{q}^{n}, missing position {m}, d={d}, {s} retained independent measurements',
                 f'reconstruction over {trials} random measurement sets: {out}', f'(d-s)(q-1) = {(d - s) * (q - 1)}'))
    print(rows[-1], flush=True)
for n, q, m, s in [(4, 2, 1, 1), (4, 2, 1, 2), (4, 3, 1, 1), (4, 3, 1, 2), (5, 2, 1, 2), (5, 3, 2, 1)]:
    retained(n, q, m, s)

# ---------------- D: one-shot foresight ----------------
def unique_optimal_kept(n, q, k):
    V, idx, span, levels = all_subspaces(n, q)
    S = list(levels[k]); h = lambda X: dim(X, q)
    Dm = np.array([[k - h(a & b) for b in S] for a in S], float)
    E = [tuple(1 if t == j else 0 for t in range(n)) for j in range(n)]
    W = span(E[:k]); x = span([E[k]])
    hyper = [H for H in levels[k - 1] if H <= W]
    kept = []
    ok = True
    for H in hyper:
        pts = [p for p in levels[1] if p <= H]
        seq = [x] + pts * 2
        Vv = np.zeros(len(S))
        for r in reversed(seq[1:]):
            Vv = (Dm + np.where([r <= s for s in S], Vv, np.inf)[None, :]).min(1)
        i0 = S.index(W)
        tot = np.array([Dm[i0, j] + Vv[j] if x <= S[j] else np.inf for j in range(len(S))])
        opt = [S[j] for j in range(len(S)) if tot[j] <= tot.min() + 1e-9]
        if len(opt) != 1 or opt[0] & W != H: ok = False
        kept.append(opt[0] & W if opt else None)
    distinct = len(set(kept))
    rows.append(('D', f'F_{q}^{n}, k={k}: fault at W=<e1..ek>, request e_(k+1)', f'{len(hyper)} hyperplanes of W ([k]_q)',
                 f'each the unique optimal kept part for its future: {ok}; distinct decisions {distinct}; advice >= log2 {distinct} = {math.log2(distinct):.3f} bits'))
    print(rows[-1], flush=True)
for n, q, k in [(4, 2, 2), (4, 2, 3), (3, 3, 2), (5, 2, 3)]:
    unique_optimal_kept(n, q, k)

if len(sys.argv) > 1:
    with open(sys.argv[1], 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['part', 'setting', 'result', 'result 2', 'note']); w.writerows(rows)
