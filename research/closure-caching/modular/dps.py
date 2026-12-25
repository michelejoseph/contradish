"""Dynamic packing for closure caching on modular matroids of rank m+1 (confidential, 2026-12-24).
A modular matroid is a direct sum of blocks PG(k-1, q) (a line with l points is k=2, q=l-1; a point is k=1).
State: residual ranks x_b of the blocks inside the current segment; the segment ends when sum(x) = 1.
Symmetric free-re-placement value (water-filling):
    V(x) = lam with sum_b (lam - V(x - e_b))^+ / a_b(x_b) = 1,  a_b(r) = q^(r-1)/[r]_q,  V = terminal on sum(x)=1.
"""
import functools, itertools, math, random
from fractions import Fraction as Fr

def qint(r, q): return sum(q ** i for i in range(r))
def a_miss(r, q, exact=True):
    return Fr(q ** (r - 1), qint(r, q)) if exact else q ** (r - 1) / qint(r, q)
pt = (1, 1)
def L(l): return (2, l - 1)
def PG(dim, q): return (dim + 1, q)

def make_W(blocks, h=None, exact=True):
    """Segment game value with terminal value h[b] (block b holds the last unit); h=None means 0."""
    zero = Fr(0) if exact else 0.0
    @functools.lru_cache(None)
    def W(x):
        if sum(x) == 1:
            if h is None: return zero
            return h[[i for i, v in enumerate(x) if v == 1][0]]
        items = []
        for i, (k, q) in enumerate(blocks):
            if x[i] >= 1:
                y = list(x); y[i] -= 1
                items.append((W(tuple(y)), a_miss(x[i], q, exact)))
        # minimax value: smallest lam >= max_i v_i with sum_i (lam - v_i)/a_i >= 1
        # (the online must keep w_i a_i + v_i <= lam for every i, so lam can never be below any v_i)
        vmax = max(v for v, a in items)
        if sum((vmax - v) / a for v, a in items) >= 1: return vmax
        S_inv = sum(1 / a for v, a in items); S_va = sum(v / a for v, a in items)
        return (1 + S_va) / S_inv
    return W

def hedge(W, blocks, x):
    """Equalizing hedge w_i = (W(x) - W(x - e_i)) / a_i. When every term is >= 0 it is the unique optimal
    hedge and sums to 1; a negative term (or a sum above 1) means the state is clipped at max_i v_i."""
    lam = W(x); w = {}
    for i, (k, q) in enumerate(blocks):
        if x[i] >= 1:
            y = list(x); y[i] -= 1
            w[i] = (lam - W(tuple(y))) / a_miss(x[i], q, isinstance(lam, Fr))
    return w

def clipped_states(blocks, h=None, exact=True):
    """States where the minimax value is max_i v_i rather than the linear water level (equalization fails)."""
    W = make_W(blocks, h, exact); k = tuple(b[0] for b in blocks); bad = 0; n = 0
    for x in itertools.product(*[range(kk + 1) for kk in k]):
        if sum(x) < 2: continue
        n += 1; w = hedge(W, blocks, x)
        s = sum(w.values())
        if min(w.values()) < 0 or (abs(s - 1) > (0 if exact else 1e-12)): bad += 1
    return bad, n

def single_segment_ratio(blocks, exact=True):
    W = make_W(blocks, None, exact); k = tuple(b[0] for b in blocks); best = None
    for j in range(len(blocks)):
        x = list(k); x[j] -= 1
        if sum(x) >= 1:
            v = W(tuple(x)); best = v if best is None or v > best else best
    return 1 + best

def long_run_ratio(blocks, iters=20000, tol=1e-14):
    """Average-cost value: the next segment must start in the block that held the last unit of the previous one."""
    k = tuple(b[0] for b in blocks); nb = len(blocks); h = [0.0] * nb; g = None
    for it in range(iters):
        W = make_W(blocks, tuple(h), exact=False); vals = []
        for j in range(nb):
            x = list(k); x[j] -= 1; vals.append(W(tuple(x)) if sum(x) >= 1 else 0.0)
        g_new = vals[0] - h[0]; h_new = [v - g_new for v in vals]
        if g is not None and max(abs(a - b) for a, b in zip(h_new, h)) < tol and abs(g_new - g) < tol:
            return 1 + g_new, h_new, it
        h = h_new; g = g_new
    return 1 + g, h, iters

def beta(r, q): return Fr(qint(r, q), q ** (r - 1)) if r >= 1 else Fr(0)

def last_probs(blocks):
    """P(x)[b] = probability that block b holds the last unit in the continuous-time decay
    (block b at residual r decays at rate beta_b(r) = [r]_q / q^(r-1)); exact rationals."""
    @functools.lru_cache(None)
    def P(x):
        if sum(x) == 1: return tuple(Fr(1) if v == 1 else Fr(0) for v in x)
        Bt = sum(beta(x[i], blocks[i][1]) for i in range(len(x))); acc = [Fr(0)] * len(x)
        for i in range(len(x)):
            if x[i] >= 1:
                y = list(x); y[i] -= 1; p = P(tuple(y)); wt = beta(x[i], blocks[i][1]) / Bt
                acc = [a + wt * b for a, b in zip(acc, p)]
        return tuple(acc)
    return P

def solve_linear_exact(A, b):
    n = len(A); M = [row[:] + [bb] for row, bb in zip(A, b)]
    for c in range(n):
        p = next(i for i in range(c, n) if M[i][c] != 0); M[c], M[p] = M[p], M[c]
        piv = M[c][c]; M[c] = [v / piv for v in M[c]]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c]; M[i] = [a - f * bb for a, bb in zip(M[i], M[c])]
    return [M[i][n] for i in range(n)]

def long_run_exact(blocks):
    """Exact g and relative values h from the block chain: g + h_j = r_j + sum_b P(j, b) h_b, h_0 = 0,
    with r_j = V(k - e_j) and P(j, b) = probability that block b holds the last unit from k - e_j."""
    k = tuple(b[0] for b in blocks); nb = len(blocks); V = make_W(blocks, None, True); P = last_probs(blocks)
    r = []; T = []
    for j in range(nb):
        x = list(k); x[j] -= 1; x = tuple(x); r.append(V(x) if sum(x) >= 1 else Fr(0)); T.append(list(P(x)) if sum(x) >= 1 else [Fr(0)] * nb)
    # unknowns: g, h_1..h_{nb-1}  (h_0 = 0)
    A = []; bvec = []
    for j in range(nb):
        row = [Fr(1)] + [(Fr(1) if j == c else Fr(0)) - T[j][c] for c in range(1, nb)]
        A.append(row); bvec.append(r[j])
    sol = solve_linear_exact(A, bvec)
    return 1 + sol[0], tuple([Fr(0)] + sol[1:]), r, T

def vhedge_upper_bound(blocks):
    """Rigorous upper bound using the proven-monotone single-segment hedge: per segment cost 1 + V(x0) on every
    path, the adversary choosing the last block freely; value = 1 + maximum cycle mean of r over feasible transitions."""
    k = tuple(b[0] for b in blocks); nb = len(blocks); V = make_W(blocks, None, True); r = []; feas = []
    for j in range(nb):
        x = list(k); x[j] -= 1; r.append(V(tuple(x)) if sum(x) >= 1 else Fr(0)); feas.append([b for b in range(nb) if x[b] >= 1])
    # Karp's maximum mean cycle, exact
    n = nb; NEG = None; D = [[NEG] * n for _ in range(n + 1)]
    for v in range(n): D[0][v] = Fr(0)
    for s in range(1, n + 1):
        for v in range(n):
            best = NEG
            for u in range(n):
                if D[s - 1][u] is not None and v in feas[u]:
                    val = D[s - 1][u] + r[u]
                    if best is None or val > best: best = val
            D[s][v] = best
    lam = None
    for v in range(n):
        if D[n][v] is None: continue
        worst = None
        for s in range(n):
            if D[s][v] is not None:
                val = (D[n][v] - D[s][v]) / (n - s)
                if worst is None or val < worst: worst = val
        if worst is not None and (lam is None or worst > lam): lam = worst
    return 1 + lam

def monotone_violations(blocks, h=None, exact=True):
    """Check that the water-filling hedge can be followed with transport cost equal to the miss mass:
    per-hyperplane mass w_b/[x_b]_q never decreases on hyperplanes that survive a request."""
    W = make_W(blocks, h, exact); k = tuple(b[0] for b in blocks); bad = 0; n = 0
    for x in itertools.product(*[range(kk + 1) for kk in k]):
        if sum(x) < 2: continue
        w = hedge(W, blocks, x)
        for i, (ki, qi) in enumerate(blocks):
            if x[i] < 1: continue
            y = list(x); y[i] -= 1; y = tuple(y)
            if sum(y) < 2: continue
            w2 = hedge(W, blocks, y); n += 1
            for j, (kj, qj) in enumerate(blocks):
                if x[j] < 1 or j not in w: continue
                if j == i:
                    if x[i] >= 2 and w2.get(i, 0) / qint(x[i] - 1, qi) < w[i] / qint(x[i], qi) - (0 if exact else 1e-12): bad += 1
                elif w2.get(j, 0) < w[j] - (0 if exact else 1e-12): bad += 1
    return bad, n
