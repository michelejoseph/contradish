"""Transfer domain: compositions of n (sequences of parts from a set P, graded by their SUM) versus words over a
binary alphabet avoiding forbidden pairs (graded by LENGTH n - c). The equivalence is between objects measured
differently, so no length-preserving letter map can work; the elementary operations here change length:
  SUB(sigma): replace each part p by a word sigma(p);  DROP(c): delete the last c letters.
The same discovery step as in the word domain is applied: each operation has a signature (here: how output length
depends on the input), the program's signature is computed, and the necessary conditions it implies are solved
before any search. Exact certificate: equal counts for every n (recurrences), sigma(P) a prefix code or a suffix
code, all images and all junctions avoid the forbidden pairs, and when c > 0 every image ends in the same c letters
(so the deleted suffix is constant and nothing is lost)."""
import itertools

Q = 2   # target alphabet size (set by the caller)


def comp_counts(P, N):
    c = [0] * (N + 1); c[0] = 1
    for n in range(1, N + 1):
        c[n] = sum(c[n - p] for p in P if n - p >= 0)
    return c


def word_counts(forb, N):
    """Binary words of length n (n = 0..N) avoiding the forbidden ordered pairs."""
    A = [[(a, b) not in forb for b in range(Q)] for a in range(Q)]
    w = [0] * (N + 1); w[0] = 1
    v = [1] * Q
    for n in range(1, N + 1):
        w[n] = sum(v)
        v = [sum(v[a] for a in range(Q) if A[a][b]) for b in range(Q)]
    return w


def problems(N=30, maxpart=4, maxforb=3, offsets=(0, 1, 2)):
    out = []
    parts = [P for r in range(1, maxpart + 1) for P in itertools.combinations(range(1, maxpart + 1), r)]
    pairs = [(a, b) for a in range(Q) for b in range(Q)]
    forbs = [frozenset(f) for r in range(0, maxforb + 1) for f in itertools.combinations(pairs, r)]
    for P in parts:
        cc = comp_counts(P, N)
        for f in forbs:
            wc = word_counts(f, N)
            for c in offsets:
                if all(cc[n] == wc[n - c] for n in range(max(1, c), N + 1)):
                    if all(cc[n] > 0 for n in range(3, N + 1)):
                        out.append((P, f, c))
    return out


def comps(P, n):
    if n == 0:
        return [()]
    return [(p,) + r for p in P if p <= n for r in comps(P, n - p)]


def words(forb, n):
    out = [()]
    for _ in range(n):
        out = [w + (b,) for w in out for b in range(Q) if not w or (w[-1], b) not in forb]
    return out


def is_prefix_code(ims):
    return all(not (a != b and b[:len(a)] == a) for a in ims for b in ims) and len(set(ims)) == len(ims)


def certificate(P, forb, c, sigma):
    ims = [sigma[p] for p in P]
    if not (is_prefix_code(ims) or is_prefix_code([w[::-1] for w in ims])):
        return False, "not a prefix or suffix code"
    for w in ims:
        if any((w[i], w[i + 1]) in forb for i in range(len(w) - 1)):
            return False, "image has a forbidden pair"
    for u in ims:
        for v in ims:
            if (u[-1], v[0]) in forb:
                return False, "junction forbidden"
    if c and len({w[-c:] for w in ims}) != 1:
        return False, "dropped suffix not constant"
    if c and any(len(w) < c for w in ims):
        return False, "image shorter than drop"
    if any(len(sigma[p]) != p for p in P):
        # lengths must give |output| = n - c for every composition of n (otherwise counts per length are wrong)
        return False, "length signature mismatch"
    return True, "exact"


def brute(P, forb, c, sigma, N=14):
    for n in range(max(1, c), N + 1):
        X = comps(P, n); Y = set(words(forb, n - c))
        img = [tuple(x for p in comp for x in sigma[p])[:len(tuple(x for p in comp for x in sigma[p])) - c] for comp in X]
        if len(set(img)) != len(X) or not set(img) <= Y or len(Y) != len(X):
            return False
    return True


def derive_lengths(P, c, nmax=6):
    """Signature step, computed: the program SUB(sigma) then DROP(d) has output length sum_i l_{p_i} - d, and it
    must equal the target length n - c for every composition of n. Solve these linear equations (from all
    compositions up to nmax) exactly for the unknown image lengths l_p and drop d. Returns the unique solution or
    None if the equations have none (then no program of this shape exists)."""
    import sympy as sp
    ls = {p: sp.Symbol(f"l{p}") for p in P}; d = sp.Symbol("d")
    eqs = []
    for n in range(1, nmax + 1):
        for comp in comps(P, n):
            eqs.append(sp.Eq(sum(ls[p] for p in comp) - d, n - c))
    sol = sp.solve(eqs, list(ls.values()) + [d], dict=True)
    if not sol:
        return None, None
    s0 = sol[0]
    return {p: int(s0[ls[p]]) for p in P}, int(s0[d])


def search(P, forb, c, derived=True, max_len=4, budget_s=30):
    import time
    t0 = time.perf_counter(); tried = 0
    if derived:
        L, dd = derive_lengths(P, c)
        if L is None or any(v < 1 for v in L.values()):
            return dict(result="no program of this shape (derived)", tried=0, t=time.perf_counter() - t0)
        lens = [[L[p]] for p in P]; drops = [dd]
    else:
        lens = [list(range(1, max_len + 1)) for p in P]; drops = [0, 1, 2]
    for lc in itertools.product(*lens):
        for imgs in itertools.product(*[list(itertools.product(range(Q), repeat=l)) for l in lc]):
            sigma = dict(zip(P, imgs))
            if time.perf_counter() - t0 > budget_s:
                return dict(result="budget", tried=tried, t=time.perf_counter() - t0)
            for d in drops:
                tried += 1
                ok, why = certificate(P, forb, d, sigma) if d == c else (False, "drop differs from offset")
                if ok and brute(P, forb, c, sigma):
                    return dict(result="proved", sigma={p: "".join(map(str, w)) for p, w in sigma.items()}, tried=tried, t=time.perf_counter() - t0)
    return dict(result="none", tried=tried, t=time.perf_counter() - t0)
