
"""Primitive search: infinitesimal sufficiency and closure paging. Offline, numpy only (sympy only for the timing baseline)."""
import numpy as np, itertools, time, csv, os
OUT = os.environ.get('PRIM_OUT', 'prim'); os.makedirs(OUT, exist_ok=True)
def wcsv(name, rows):
    with open(os.path.join(OUT, name), 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0].keys())); w.writeheader(); w.writerows(rows)

# ---------- Part 1: a question g answerable from a linear abstraction z = A x ? ----------
# Real field. g depends on x only through U^T x (U: n x k, unknown to the tester); g is a random polynomial
# of degree d in u = U^T x, composed with a random nonlinear wrapper, and evaluated with its exact gradient.
def make_question(n, k, d, rng):
    U = np.linalg.qr(rng.normal(size=(n, k)))[0]
    C = rng.normal(size=(k, d))           # g(x) = sum_j prod_{l} (c_l . u)^... a simple degree-d family
    W = rng.normal(size=(d, k))
    def g(x):
        u = U.T @ x; return float(np.prod(W @ u) + (u ** 2).sum())
    def grad(x):
        u = U.T @ x; v = W @ u; p = np.prod(v)
        gu = sum(p / v[j] * W[j] for j in range(d)) + 2 * u
        return U @ gu
    return g, grad, U

def needed_subspace(grad, n, r, rng, tol=1e-8):
    """Span of gradients at r random points = the directions g depends on (its period space is the orthogonal complement)."""
    G = np.array([grad(rng.normal(size=n)) for _ in range(r)])
    s = np.linalg.svd(G, compute_uv=False)
    rank = int((s > tol * max(1.0, s[0])).sum())
    Vt = np.linalg.svd(G)[2]
    return Vt[:rank].T, rank

def answerable(A, R, tol=1e-8):
    """g factors through z = A x  iff  every needed direction lies in rowspace(A)."""
    if R.shape[1] == 0: return True, 0
    P = A.T @ np.linalg.pinv(A @ A.T) @ A if A.shape[0] else np.zeros((R.shape[0], R.shape[0]))
    res = R - P @ R
    s = np.linalg.svd(res, compute_uv=False)
    missing = int((s > tol).sum())
    return missing == 0, missing   # missing = exact minimal number of extra linear measurements


# ---------- Part 2: closure paging (keep a subspace of dimension <= m; a request is free if it lies in the span) ----------
def span_mask(vecs, n):
    """Set of all GF(2) combinations of vecs, as a 2^n-bit integer mask."""
    S = {0}
    for v in vecs:
        if v not in S: S |= {s ^ v for s in S}
    m = 0
    for s in S: m |= 1 << s
    return m

def dim_of(mask):
    c = bin(mask).count('1'); return c.bit_length() - 1

def all_subspaces(n, mmax):
    seen = {}
    for k in range(0, mmax + 1):
        for vs in itertools.combinations(range(1, 2 ** n), k):
            mk = span_mask(vs, n)
            if dim_of(mk) == k and mk not in seen: seen[mk] = k
    return seen

def opt_cost(reqs, subs, n):
    """Exact offline optimum. cost of moving F -> F' = dim F' - dim(F ∩ F') (dimensions acquired). reqs: list of masks."""
    keys = list(subs); dims = np.array([subs[k] for k in keys])
    inter = np.array([[dim_of(a & b) for b in keys] for a in keys])
    move = dims[None, :] - inter
    INF = 10 ** 9; cost = np.where(np.array(keys) == 1, 0, INF).astype(np.int64)   # start at {0}
    for rq in reqs:
        ok = np.array([(k & rq) == rq for k in keys])
        new = (cost[:, None] + move).min(0)
        cost = np.where(ok, new, INF)
    return int(cost.min())

def phase_span(reqs_vecs, n, m):
    cost = 0; phase = []; F = 1
    for R in reqs_vecs:                     # R: list of basis vectors of the requested subspace
        rm = span_mask(R, n)
        if (F & rm) == rm: phase.append(R); continue
        cand = span_mask([v for P in phase for v in P] + R, n)
        if dim_of(cand) <= m:
            cost += dim_of(cand) - dim_of(F & cand); F = cand; phase.append(R)
        else:
            F = rm; cost += dim_of(rm); phase = [R]
    return cost

def lru_basis(reqs_vecs, n, m):
    cost = 0; basis = []
    for R in reqs_vecs:
        F = span_mask(basis, n); rm = span_mask(R, n)
        if (F & rm) == rm: continue
        for v in R:
            if not (span_mask(basis, n) >> v) & 1:
                basis.append(v); cost += 1
                while len(basis) > m: basis.pop(0)
    return cost

def coord_lru(reqs_vecs, n, m):
    """Cache of m coordinates; answering needs every coordinate in the support of the requested vectors."""
    cost = 0; cache = []
    for R in reqs_vecs:
        sup = sorted({i for v in R for i in range(n) if (v >> i) & 1})
        for i in sup:
            if i in cache: cache.remove(i); cache.append(i)
            else:
                cost += 1; cache.append(i)
        while len(cache) > max(m, len(sup)): cache.pop(0)
    return cost


# ---------- Part 3: randomized lower bounds over F_q (general prime q) ----------
def rank_q(vecs, q):
    if len(vecs) == 0: return 0
    M = np.array(vecs, dtype=np.int64) % q; r = 0; rows, cols = M.shape
    for c in range(cols):
        piv = next((i for i in range(r, rows) if M[i, c] % q), None)
        if piv is None: continue
        M[[r, piv]] = M[[piv, r]]; inv = pow(int(M[r, c]), q - 2, q); M[r] = (M[r] * inv) % q
        for i in range(rows):
            if i != r and M[i, c]: M[i] = (M[i] - M[i, c] * M[r]) % q
        r += 1
        if r == rows: break
    return r

def in_span(v, basis, q):
    return rank_q(list(basis) + [v], q) == rank_q(list(basis), q)

def rand_in(basis, q, rng):
    c = rng.integers(0, q, size=len(basis)); return (c @ np.array(basis)) % q

def rand_outside(U, H, q, rng):
    while True:
        v = rand_in(H, q, rng)
        if not in_span(v, U, q): return v

def random_hyperplane_basis(n, q, rng, d):
    while True:
        B = rng.integers(0, q, size=(d, n))
        if rank_q(list(B), q) == d: return [b for b in B]

class FIFOBasis:
    def __init__(s, m, q): s.m, s.q, s.C = m, q, []
    def serve(s, v):
        if in_span(v, s.C, s.q): return 0
        s.C.append(v)
        if len(s.C) > s.m: s.C.pop(0)
        return 1

class PhaseSpan:
    def __init__(s, m, q): s.m, s.q, s.P = m, q, []
    def serve(s, v):
        if in_span(v, s.P, s.q): return 0
        if rank_q(s.P + [v], s.q) <= s.m: s.P.append(v)
        else: s.P = [v]
        return 1

class RandomFlat:
    """On a miss: keep a uniformly random (m-1)-dim subspace of the current flat, add the request, pad randomly to dim m."""
    def __init__(s, m, q, n, rng): s.m, s.q, s.n, s.rng, s.C = m, q, n, rng, []
    def serve(s, v):
        if in_span(v, s.C, s.q): return 0
        keep = []
        if s.C:
            for _ in range(50):
                cand = [rand_in(s.C, s.q, s.rng) for _ in range(s.m - 1)]
                if rank_q(cand, s.q) == min(s.m - 1, rank_q(s.C, s.q)): keep = cand; break
        C = keep + [v]
        while rank_q(C, s.q) < s.m:
            w = s.rng.integers(0, s.q, size=s.n)
            if not in_span(w, C, s.q): C.append(w)
        s.C = C; return 1

def lb_phase_requests(construction, m, q, N, rng, Hprev):
    """construction 'hyperplane' (the user's): ambient m+1, uniform random hyperplane, uniform random ordered basis.
    construction 'fresh': H_next = K + <v>, K uniform hyperplane of Hprev, v uniform outside Hprev in F_q^N; requests v, then a uniform
    random completion to an ordered basis of H_next."""
    if construction == 'hyperplane':
        H = random_hyperplane_basis(m + 1, q, rng, m)
        U = []; reqs = []
        for _ in range(m):
            v = rand_outside(U, H, q, rng); reqs.append(v); U.append(v)
        return reqs, H
    Ivec = [np.eye(N, dtype=np.int64)[i] for i in range(N)]
    v = rand_outside(Hprev, Ivec, q, rng)
    while True:
        K = [rand_in(Hprev, q, rng) for _ in range(m - 1)]
        if rank_q(K, q) == m - 1: break
    H = K + [v]; U = [v]; reqs = [v]
    for _ in range(m - 1):
        u = rand_outside(U, H, q, rng); reqs.append(u); U.append(u)
    return reqs, H


# ---------- Part 4: span-aware LRU with refresh on hits (GF(2), vectors as ints) ----------
def represent(v, cache):
    """Indices of a subset of cache whose XOR is v, choosing pivots from the most recent vector first; None if v not in span."""
    basis = []   # (vector, set of indices)
    for idx in range(len(cache) - 1, -1, -1):
        w, S = cache[idx], {idx}
        for b, Sb in basis:
            if w ^ b < w: w ^= b; S ^= Sb
        if w: basis.append((w, S)); basis.sort(key=lambda t: -t[0])
    x, S = v, set()
    for b, Sb in basis:
        if x ^ b < x: x ^= b; S ^= Sb
    return S if x == 0 else None

def refresh_lru(reqs, m):
    cache = []; cost = 0
    for R in reqs:
        v = R[0]
        S = represent(v, cache)
        if S is not None:
            used = [cache[i] for i in sorted(S)]; rest = [cache[i] for i in range(len(cache)) if i not in S]
            cache = rest + used
        else:
            cache.append(v); cost += 1
            if len(cache) > m: cache.pop(0)
    return cost


def opt_schedule(reqs, subs, n):
    """Offline optimum with the flat held at each step (backtracking DP)."""
    keys = list(subs); dims = np.array([subs[k] for k in keys])
    inter = np.array([[dim_of(a & b) for b in keys] for a in keys]); move = dims[None, :] - inter
    INF = 10 ** 9; cost = np.where(np.array(keys) == 1, 0, INF).astype(np.int64); back = []
    for rq in reqs:
        ok = np.array([(k & rq) == rq for k in keys]); tot = cost[:, None] + move
        arg = tot.argmin(0); new = tot.min(0); back.append(arg); cost = np.where(ok, new, INF)
    j = int(cost.argmin()); sched = [None] * len(reqs)
    for t in range(len(reqs) - 1, -1, -1):
        sched[t] = keys[j]; j = int(back[t][j])
    return int(cost.min()), sched

def follow_prediction(actual, predicted, subs, n, m):
    """Hold the predicted optimum's flat; if the actual request is outside it, swap one dimension for the request (cost 1),
    then return to the schedule at the next step (cost of re-acquiring what was dropped is counted in the move)."""
    _, sched = opt_schedule([span_mask(R, n) for R in predicted], subs, n)
    cur = 1; cost = 0
    for t, R in enumerate(actual):
        tgt = sched[t]; rm = span_mask(R, n)
        cost += dim_of(tgt) - dim_of(cur & tgt); cur = tgt
        if (cur & rm) != rm:
            v = R[0]
            elems = [x for x in range(1, 2 ** n) if (cur >> x) & 1]
            # keep a hyperplane of cur (dim m-1) and add v
            best = None
            for sub in subs:
                if subs[sub] == max(subs[cur] - 1, 0) and (sub & cur) == sub:
                    best = sub; break
            new = span_mask([x for x in range(1, 2 ** n) if (best >> x) & 1] + [v], n) if best is not None else rm
            if dim_of(new) > m: new = rm
            cost += dim_of(new) - dim_of(cur & new); cur = new
    return cost


# ---------- Part 6: exact randomized ratio in ambient dimension m+1 (and q -> 1 paging) ----------
from fractions import Fraction as Fr
def qint(j, q): return sum(q ** t for t in range(j))
def R_star(m, q):               # (1-1/q) * sum 1/(1-q^-j) = sum q^(j-1)/[j]_q ; q = 1 gives H_m
    return sum(Fr(q ** (j - 1), qint(j, q)) for j in range(1, m + 1))
def pL(m, q):
    p = Fr(q ** (m + 1) - q ** m, q ** (m + 1) - 1)
    L = sum(Fr(q ** (m + 1) - 1, q ** (m + 1) - q ** i) for i in range(1, m + 1))
    return p * L

def all_vectors(n, q): return [tuple(v) for v in itertools.product(range(q), repeat=n)]
def span_set(vecs, q, n):
    S = {tuple([0] * n)}
    for v in vecs:
        if v in S: continue
        S = {tuple((a + c * b) % q for a, b in zip(s, v)) for s in S for c in range(q)}
    return frozenset(S)
def dim_set(S, q):
    return int(round(np.log(len(S)) / np.log(q)))
def subspaces_upto(n, q, m):
    V = [v for v in all_vectors(n, q) if any(v)]
    subs = {span_set([], q, n)}
    frontier = set(subs)
    for d in range(m):
        new = set()
        for S in frontier:
            for v in V:
                if v not in S: new.add(span_set(list(S) + [v], q, n) if len(S) < 64 else None)
        new.discard(None); subs |= new; frontier = new
    return list(subs)

class Flats:
    """Exact offline DP over flats of rank <= m, given as frozensets of elements (vectors or projective points)."""
    def __init__(s, flats, rank):
        s.F = flats; s.r = np.array([rank(f) for f in flats])
        s.inter = np.array([[rank(a & b) for b in flats] for a in flats]); s.move = s.r[None, :] - s.inter
        s.start = [i for i, f in enumerate(flats) if s.r[i] == 0][0]
    def opt(s, reqs):
        INF = 10 ** 9; cost = np.full(len(s.F), INF, dtype=np.int64); cost[s.start] = 0
        mem = {}
        for e in reqs:
            if e not in mem: mem[e] = np.array([e in f for f in s.F])
            cost = np.where(mem[e], (cost[:, None] + s.move).min(0), INF)
        return int(cost.min())

def greedy_segments(reqs, q, n, m):
    segs = 0; U = None
    for e in reqs:
        if U is None: U = span_set([e], q, n); segs = 1; continue
        if e in U: continue
        U2 = span_set(list(U) + [e], q, n)
        if dim_set(U2, q) <= m: U = U2
        else: U = span_set([e], q, n); segs += 1
    return segs

def alg_expected(reqs, q, n, m):
    """Exact expected cost of the random-hyperplane algorithm (ambient n = m+1), from the empty cache."""
    E = Fr(0); U = None
    for e in reqs:
        if U is None: U = span_set([e], q, n); E += m; continue     # first request: acquire a hyperplane containing e
        if e in U: continue
        i = dim_set(U, q); U2 = span_set(list(U) + [e], q, n)
        if dim_set(U2, q) <= m:
            E += Fr(q ** (m + 1 - i) - q ** (m - i), q ** (m + 1 - i) - 1); U = U2
        else:
            E += 1; U = span_set([e], q, n)                           # compulsory boundary miss
    return E
