
"""Direct sums of t copies of PG(k-1,q): exact lower bound (cocircuit-packing game, Yao) and upper bound (explicit algorithm).
q = 1 means Boolean blocks. Exact rational arithmetic. Offline, standard library only."""
from functools import lru_cache
from fractions import Fraction as Fr
def qint(r, q): return r if q == 1 else (q ** r - 1) // (q - 1)
def mu(rho, q): return Fr(1, rho) if q == 1 else Fr(q ** (rho - 1), qint(rho, q))
def bounds_direct_sum(k, t, q, policy='harmonic'):
    m = k * t - 1
    def total(c): return sum(r * c[r] for r in range(k + 1))
    def active(c): return [r for r in range(k) if c[r] > 0]
    @lru_cache(None)
    def LB(c):
        if total(c) == m: return Fr(0)
        nxt = {}
        for r in active(c):
            c2 = list(c); c2[r] -= 1; c2[r + 1] += 1; nxt[r] = LB(tuple(c2))
        a = {r: mu(k - r, q) for r in active(c)}
        denom = sum(Fr(c[r]) / a[r] for r in active(c))
        return max(max(nxt.values()), (1 + sum(Fr(c[r]) * nxt[r] / a[r] for r in active(c))) / denom)
    def pi(c):
        act = active(c)
        w = {r: (1 / mu(k - r, q)) if policy == 'harmonic' else Fr(qint(k - r, q)) for r in act}
        Z = sum(c[r] * w[r] for r in act); return {r: w[r] / Z for r in act}
    @lru_cache(None)
    def UB(c):
        if total(c) == m: return Fr(0)
        p = pi(c); best = Fr(0)
        for r in active(c):
            c2 = list(c); c2[r] -= 1; c2[r + 1] += 1; c2 = tuple(c2); p2 = pi(c2) if total(c2) < m + 1 else {}
            ms = mu(k - r, q); cost = p[r] * ms; shift = Fr(0)
            for l in active(c):
                cnt = c[l] - (1 if l == r else 0)
                if cnt > 0: shift += cnt * max(Fr(0), p[l] - p2.get(l, Fr(0)))
            shift += max(Fr(0), p[r] * (1 - ms) - p2.get(r + 1, Fr(0)))
            best = max(best, cost + shift + UB(c2))
        return best
    c0 = [0] * (k + 1); c0[0] = t - 1; c0[1] = 1; c0 = tuple(c0)
    return float(1 + LB(c0)), float(1 + UB(c0)), m

def kappa_graphic(n):
    """Exact expected cost per complete segment of the isolate-a-random-component algorithm on K_n, cache rank n-2."""
    return float(sum(Fr(3 * c - 4, c * (c - 1)) for c in range(3, n)) + 1 + Fr(1, n - 1))
