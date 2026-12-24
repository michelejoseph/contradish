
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
